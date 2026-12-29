using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Identity;
using Microsoft.Data.SqlClient;
using System.Security.Claims;

[Authorize]
public class HomeController : Controller
{
    readonly Db db;
    public HomeController(Db db) { this.db=db; db.SelectCampus(); }
    int UserId => int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);
    bool Admin => User.IsInRole("Admin");
    bool Teacher => User.IsInRole("Öğretim Görevlisi");

    [AllowAnonymous,HttpGet]
    public IActionResult Giris() => View();

    [AllowAnonymous,HttpPost]
    public async Task<IActionResult> Giris(string hesap,string sifre)
    {
        var users=db.Query("SELECT k.*,r.Ad FROM Kullanicilar k JOIN Roller r ON r.Id=k.RolId WHERE Hesap=@p0",hesap??"");
        if(users.Rows.Count==1){
            var row=users.Rows[0];
            if(row["SifreHash"] is string hash && db.Hasher.VerifyHashedPassword((string)row["Hesap"],hash,sifre??"")!=PasswordVerificationResult.Failed){
                var claims=new Claim[]{
                    new(ClaimTypes.NameIdentifier,row["Id"].ToString()!),
                    new(ClaimTypes.Name,(string)row["AdSoyad"]),
                    new(ClaimTypes.Role,(string)row["Ad"])};
                db.Query("INSERT SistemLoglari(KullaniciId,Islem) VALUES(@p0,N'Oturum açıldı')",row["Id"]);
                await HttpContext.SignInAsync("Kampus",new ClaimsPrincipal(new ClaimsIdentity(claims,"Kampus")));
                return Redirect("/");
            }
        }
        ViewBag.Error="Kullanıcı adı veya parola hatalı.";
        return View();
    }
    [HttpPost]
    public async Task<IActionResult> Cikis(){
        await HttpContext.SignOutAsync("Kampus");
        return Redirect("/");
    }

    [HttpGet("/"),HttpGet("/panel/{sayfa}")]
    public IActionResult Index(int id=0,string sayfa="anasayfa",int sinif=0){
        var menu=new Dictionary<string,string>{
            ["anasayfa"]="Ana sayfa", ["dersler"]=Admin?"Ders yönetimi":"Derslerim",
            ["program"]="Ders programı",["sinavlar"]="Sınav takvimi",
            ["notlar"]=Admin||Teacher?"Not girişi":"Sınav sonuçları",
            ["devam"]=Admin||Teacher?"Yoklama":"Devamsızlık",
            ["kayit"]=Admin||Teacher?"Danışman onayı":"Ders kaydı",
            ["takvim"]="Akademik takvim",["duyurular"]="Duyurular"
        };
        if(Admin){
            menu.Add("ogrenciler","Öğrenciler");
            menu.Add("ekle","Ders ekle");
            menu.Add("gunluk","Sistem günlüğü");
        }
        menu.Add("profil","Profilim");
        if(!Admin && !Teacher) menu.Add("gecmis","Dönem geçmişi");
        if(Admin){
            menu.Add("birimler","Akademik birimler");
            menu.Add("kadro","Akademik kadro");
            ViewBag.Faculties=db.Query("SELECT * FROM Fakulteler ORDER BY Ad");
            ViewBag.Units=db.Query("""
                SELECT f.Ad Fakulte,f.Id FakulteId,b.Ad,b.Id,b.Sure,s.Seviye,s.Id SinifId,
                (SELECT COUNT(*) FROM Ogrenciler o WHERE o.SinifId=s.Id) Kisi
                FROM Fakulteler f JOIN Bolumler b ON b.FakulteId=f.Id JOIN Siniflar s ON s.BolumId=b.Id
                ORDER BY f.Ad,b.Ad,s.Seviye
                """);
            if(id>0) sinif=Convert.ToInt32(db.Query("SELECT ISNULL(MAX(SinifId),0) FROM Dersler WHERE Id=@p0",id).Rows[0][0]);
            if(sinif==0 && int.TryParse(Request.Cookies["KampusSinif"],out var saved) &&
               ((System.Data.DataTable)ViewBag.Units).Select("SinifId="+saved).Length>0) sinif=saved;
            if(sinif==0) sinif=(int)db.Query("SELECT o.SinifId FROM Ogrenciler o JOIN Kullanicilar k ON k.Id=o.Id WHERE k.Hesap='ogrenci'").Rows[0][0];
            var selection=((System.Data.DataTable)ViewBag.Units).Select("SinifId="+sinif);
            if(selection.Length==0)return NotFound();
            ViewBag.Selected=selection[0];
            Response.Cookies.Append("KampusSinif",sinif.ToString(),new CookieOptions{HttpOnly=true,SameSite=SameSiteMode.Lax});
            ViewBag.Summary=db.Query("""
                SELECT (SELECT COUNT(*) FROM Ogrenciler) Ogrenci,(SELECT COUNT(*) FROM OgretimElemanlari) Hoca,
                (SELECT COUNT(*) FROM Dersler WHERE DonemId=1) Ders,(SELECT COUNT(*) FROM Bolumler) Bolum,
                (SELECT COUNT(*) FROM Fakulteler) Birim,(SELECT COUNT(*) FROM Siniflar) Sinif
                """).Rows[0];
        }
        if(sayfa=="profil")ViewBag.Profile=db.Query("""
            SELECT k.Hesap,k.AdSoyad,o.Numara,f.Ad Fakulte,b.Ad Bolum,s.Seviye,u.AdSoyad Danisman,
             (SELECT COUNT(*) FROM Ogrenciler WHERE DanismanId=k.Id) Danisan
            FROM Kullanicilar k LEFT JOIN Ogrenciler o ON o.Id=k.Id
            LEFT JOIN OgretimElemanlari h ON h.Id=k.Id LEFT JOIN Bolumler b ON b.Id=COALESCE(o.BolumId,h.BolumId)
            LEFT JOIN Fakulteler f ON f.Id=b.FakulteId LEFT JOIN Siniflar s ON s.Id=o.SinifId
            LEFT JOIN Kullanicilar u ON u.Id=o.DanismanId WHERE k.Id=@p0
            """,UserId).Rows[0];
        if(sayfa=="gecmis" && !Teacher && !Admin)ViewBag.History=db.Query("""
            SELECT d.Ad,d.Kod,d.AKTS,d.Yariyil,y.Ad Yil,t.Ad Donem,
            MAX(CASE WHEN x.Tur='Vize' THEN n.Puan END) Vize,MAX(CASE WHEN x.Tur='Final' THEN n.Puan END) FinalNotu
            FROM Notlar n JOIN Dersler d ON d.Id=n.DersId JOIN Sinavlar x ON x.Id=n.SinavId
            JOIN Donemler t ON t.Id=d.DonemId JOIN AkademikYillar y ON y.Id=t.YilId
            WHERE n.OgrenciId=@p0 AND d.DonemId=3 GROUP BY d.Ad,d.Kod,d.AKTS,d.Yariyil,y.Ad,t.Ad
            """,UserId);
        if(!menu.ContainsKey(sayfa)) return NotFound();
        ViewBag.Menu=menu;
        ViewBag.Page=sayfa;
        if(sayfa=="takvim") ViewBag.Calendar=db.Query("SELECT * FROM AkademikTakvim ORDER BY Baslangic");
        if(sayfa=="kayit"){
            ViewBag.Requests=Admin||Teacher ? db.Query("""
                SELECT t.*,u.AdSoyad,o.Numara,d.Ad,d.Kod FROM DersTalepleri t JOIN Ogrenciler o ON o.Id=t.OgrenciId
                JOIN Kullanicilar u ON u.Id=o.Id JOIN Dersler d ON d.Id=t.DersId
                WHERE (@p0=0 OR o.DanismanId=@p0) AND t.Durum=0
                """,Admin?0:UserId) : db.Query("""
                SELECT d.Id,d.Kod,d.Ad,d.AKTS,d.Secmeli,t.Durum FROM Dersler d JOIN Ogrenciler o ON d.BolumId=o.BolumId
                LEFT JOIN DersTalepleri t ON t.DersId=d.Id AND t.OgrenciId=o.Id
                WHERE o.Id=@p0 AND d.SinifId=o.SinifId AND d.DonemId=1 AND (d.Secmeli=0 OR NOT EXISTS(SELECT 1 FROM DersKayitlari k JOIN Dersler a ON a.Id=k.DersId WHERE k.OgrenciId=o.Id AND a.DonemId=1 AND a.Secmeli=1)) AND NOT EXISTS(SELECT 1 FROM DersKayitlari k WHERE k.OgrenciId=o.Id AND k.DersId=d.Id)
                """,UserId);
        }
        string scope=Admin?$"d.SinifId={sinif}":Teacher?"d.HocaId=@p0":"EXISTS(SELECT 1 FROM DersKayitlari k WHERE k.DersId=d.Id AND k.OgrenciId=@p0)";
        scope="d.DonemId=1 AND "+scope;
        var courses=db.Query($"""
            SELECT d.*,u.AdSoyad,y.Ad Yil,t.Ad Donem,b.Ad Bolum,
            (SELECT SUM(a.Saat) FROM Devamsizliklar a WHERE a.DersId=d.Id AND a.OgrenciId=@p0) Devam,
            (SELECT COUNT(*) FROM Sinavlar x JOIN DersKayitlari r ON r.DersId=x.DersId
             LEFT JOIN Notlar n ON n.SinavId=x.Id AND n.OgrenciId=r.OgrenciId
             WHERE x.DersId=d.Id AND x.Tarih<=SYSDATETIME() AND n.Puan IS NULL) Eksik,
            (SELECT MIN(x.Tarih) FROM Sinavlar x WHERE x.DersId=d.Id AND x.Tarih>=SYSDATETIME()) Sonraki,
            (SELECT COUNT(*) FROM DersKayitlari k WHERE k.DersId=d.Id) Kisi
            FROM Dersler d JOIN Kullanicilar u ON u.Id=d.HocaId JOIN Donemler t ON t.Id=d.DonemId
            JOIN AkademikYillar y ON y.Id=t.YilId JOIN Bolumler b ON b.Id=d.BolumId
            WHERE {scope} ORDER BY d.Kod
            """,UserId);
        ViewBag.Schedule=db.Query($"""
            SELECT x.*,d.Ad,d.Kod FROM Sinavlar x JOIN Dersler d ON d.Id=x.DersId
            WHERE {scope} ORDER BY x.Tarih
            """,UserId);
        ViewBag.Program=db.Query($"""
            SELECT p.*,d.Ad,l.Ad Yer FROM DersProgrami p JOIN Dersler d ON d.Id=p.DersId
            JOIN Derslikler l ON l.Id=p.DerslikId WHERE {scope} ORDER BY Gun,Baslangic
            """,UserId);
        ViewBag.News=db.Query("SELECT TOP 15 a.*,u.AdSoyad FROM Duyurular a JOIN Kullanicilar u ON u.Id=a.YazarId ORDER BY a.Id DESC");
        if(!Admin && !Teacher){
            ViewBag.Results=db.Query("""
                SELECT n.Puan,x.Tur,x.Tarih,d.Ad,d.Id FROM Notlar n JOIN Sinavlar x ON x.Id=n.SinavId
                JOIN Dersler d ON d.Id=n.DersId WHERE d.DonemId=1 AND n.OgrenciId=@p0 ORDER BY x.Tarih DESC
                """,UserId);
        }
        if(Admin){
            ViewBag.Logs=db.Query("SELECT TOP 30 l.*,u.AdSoyad FROM SistemLoglari l JOIN Kullanicilar u ON u.Id=l.KullaniciId ORDER BY l.Id DESC");
            ViewBag.Students=db.Query("SELECT o.Id,o.Numara,u.AdSoyad FROM Ogrenciler o JOIN Kullanicilar u ON u.Id=o.Id WHERE o.SinifId=@p1 AND NOT EXISTS(SELECT 1 FROM Dersler d WHERE d.Id=@p0 AND d.Secmeli=1 AND EXISTS(SELECT 1 FROM DersKayitlari r JOIN Dersler a ON a.Id=r.DersId WHERE r.OgrenciId=o.Id AND a.Secmeli=1 AND a.DonemId=1)) AND NOT EXISTS (SELECT 1 FROM DersKayitlari k WHERE k.DersId=@p0 AND k.OgrenciId=o.Id) ORDER BY u.AdSoyad",id,sinif);
            ViewBag.Teachers=db.Query("SELECT u.Id,u.AdSoyad FROM OgretimElemanlari h JOIN Kullanicilar u ON u.Id=h.Id WHERE h.BolumId=(SELECT BolumId FROM Siniflar WHERE Id=@p0) ORDER BY u.AdSoyad",sinif);
            ViewBag.Departments=db.Query("SELECT b.Id,b.Ad,f.Ad Fakulte FROM Bolumler b JOIN Fakulteler f ON f.Id=b.FakulteId WHERE b.Id=(SELECT BolumId FROM Siniflar WHERE Id=@p0)",sinif);
            ViewBag.Terms=db.Query("SELECT t.Id,y.Ad Yil,t.Ad FROM Donemler t JOIN AkademikYillar y ON y.Id=t.YilId WHERE t.Id=1");
        }
        if(id!=0){
            var selected=courses.Select($"Id={id}");
            if(selected.Length==0) return NotFound();
            ViewBag.Course=selected[0];
            ViewBag.Absences=db.Query("SELECT * FROM Devamsizliklar WHERE DersId=@p0 AND (@p1=0 OR OgrenciId=@p1) ORDER BY Tarih DESC",id,Admin||Teacher?0:UserId);
            ViewBag.Exams=db.Query("SELECT * FROM Sinavlar WHERE DersId=@p0 ORDER BY Tarih",id);
            ViewBag.People=db.Query("""
                SELECT k.OgrenciId,u.AdSoyad,o.Numara,
                ISNULL((SELECT SUM(Saat) FROM Devamsizliklar a WHERE a.OgrenciId=k.OgrenciId AND a.DersId=k.DersId),0) Saat
                FROM DersKayitlari k JOIN Kullanicilar u ON u.Id=k.OgrenciId JOIN Ogrenciler o ON o.Id=u.Id
                WHERE k.DersId=@p0 AND (@p1=0 OR k.OgrenciId=@p1)
                """,id,Admin||Teacher?0:UserId);
            ViewBag.Grades=db.Query("SELECT * FROM Notlar WHERE DersId=@p0 AND (@p1=0 OR OgrenciId=@p1)",id,Admin||Teacher?0:UserId);
        }
        return View(courses);
    }
    [HttpPost,Authorize(Roles="Admin")]
    public IActionResult Birim(int fakulte,int bolum,string ad,int sure=4){
        if(string.IsNullOrWhiteSpace(ad)||ad.Length>120||sure<2||sure>6)return BadRequest();
        try{
            if(bolum>0)db.Query("UPDATE Bolumler SET Ad=@p0 WHERE Id=@p1",ad.Trim(),bolum);
            else if(fakulte>0 && Request.Form.ContainsKey("yeni"))
                db.Query("""
                    SET XACT_ABORT ON;
                    BEGIN TRANSACTION;
                    INSERT Bolumler VALUES(@p0,@p1,@p2);
                    DECLARE @b int=SCOPE_IDENTITY();
                    INSERT Siniflar SELECT @b,i FROM (VALUES(1),(2),(3),(4),(5),(6))v(i) WHERE i<=@p2;
                    COMMIT;
                    """,ad.Trim(),fakulte,sure);
            else if(fakulte>0)db.Query("UPDATE Fakulteler SET Ad=@p0 WHERE Id=@p1",ad.Trim(),fakulte);
            else db.Query("INSERT Fakulteler VALUES(@p0)",ad.Trim());
            TempData["Info"]="Kaydedildi.";
        }catch(SqlException ex) when(ex.Number is 2627 or 2601){TempData["Info"]="Bu ad zaten kullanımda.";}
        return Redirect("/panel/birimler");
    }
    [HttpPost,Authorize(Roles="Admin")]
    public IActionResult Akademisyen(int sinif,string ad,string hesap,string parola){
        if(!ModelState.IsValid||parola.Length<8||ad.Length>100||hesap.Length>60)return BadRequest();
        try{
            db.Query("""
                SET XACT_ABORT ON;
                BEGIN TRANSACTION;
                INSERT Kullanicilar VALUES(@p0,@p1,2,@p2);
                INSERT OgretimElemanlari VALUES(SCOPE_IDENTITY(),(SELECT BolumId FROM Siniflar WHERE Id=@p3));
                COMMIT;
                """,hesap,ad,db.Hasher.HashPassword(hesap,parola),sinif);
            TempData["Info"]="Akademisyen eklendi.";
        }catch(SqlException ex) when(ex.Number is 2627 or 2601){TempData["Info"]="Bu hesap zaten var.";}
        return Redirect("/panel/kadro?sinif="+sinif);
    }
    [HttpPost]
    public IActionResult Talep(int ders,int ogrenci,int karar){
        if(!Teacher && !Admin){
            ogrenci=UserId;
            if(karar==3){
                db.Query("DELETE FROM DersTalepleri WHERE OgrenciId=@p0 AND DersId=@p1 AND Durum=0",UserId,ders);
                return Redirect("/panel/kayit");
            }
            karar=0;
        }
        else if(karar is not (1 or 2)) return BadRequest();
        db.Query("""
            SET XACT_ABORT ON;
            BEGIN TRANSACTION;
            IF NOT EXISTS(SELECT 1 FROM Ogrenciler o WITH(UPDLOCK,HOLDLOCK) JOIN Dersler d ON d.SinifId=o.SinifId
                WHERE o.Id=@p1 AND d.Id=@p0 AND d.DonemId=1 AND (d.Secmeli=0 OR NOT EXISTS(
                    SELECT 1 FROM DersKayitlari k JOIN Dersler a ON a.Id=k.DersId WHERE k.OgrenciId=o.Id AND a.DonemId=1 AND a.Secmeli=1)))
            BEGIN ROLLBACK; RETURN; END
            IF @p2=0 AND EXISTS(SELECT 1 FROM Ogrenciler o JOIN Dersler d ON d.BolumId=o.BolumId WHERE o.Id=@p1 AND d.Id=@p0)
              AND NOT EXISTS(SELECT 1 FROM DersKayitlari WITH(UPDLOCK,HOLDLOCK) WHERE DersId=@p0 AND OgrenciId=@p1)
            BEGIN
              IF EXISTS(SELECT 1 FROM DersTalepleri t JOIN Dersler a ON a.Id=t.DersId JOIN Dersler d ON d.Id=@p0
                        WHERE t.OgrenciId=@p1 AND t.Durum=0 AND a.Secmeli=1 AND d.Secmeli=1 AND a.DonemId=1)
              BEGIN ROLLBACK; RETURN; END
              UPDATE DersTalepleri WITH(UPDLOCK,HOLDLOCK) SET Durum=0 WHERE DersId=@p0 AND OgrenciId=@p1;
              IF @@ROWCOUNT=0 INSERT DersTalepleri VALUES(@p1,@p0,0);
            END
            ELSE IF @p2 IN (1,2)
            BEGIN
              UPDATE DersTalepleri SET Durum=@p2 WHERE DersId=@p0 AND OgrenciId=@p1 AND Durum=0
                 AND EXISTS(SELECT 1 FROM Ogrenciler WHERE Id=@p1 AND (@p3=0 OR DanismanId=@p3));
              IF @@ROWCOUNT=0 BEGIN ROLLBACK; RETURN; END
              IF @p2=1 AND NOT EXISTS(SELECT 1 FROM DersKayitlari WHERE DersId=@p0 AND OgrenciId=@p1)
                INSERT DersKayitlari VALUES(@p1,@p0);
            END
            ELSE BEGIN ROLLBACK; RETURN; END
            INSERT SistemLoglari(KullaniciId,Islem) VALUES(@p4,CONCAT(N'Ders talebi · ',@p0,N' · ',CASE @p2 WHEN 0 THEN N'Gönderildi' WHEN 1 THEN N'Onaylandı' ELSE N'Reddedildi' END));
            COMMIT;
            """,ders,ogrenci,karar,Admin?0:UserId,UserId);
        return Redirect("/panel/kayit");
    }

    [HttpPost,Authorize(Roles="Admin,Öğretim Görevlisi")]
    public IActionResult Kaydet(string islem,int id,int ogrenci,int sinav,int deger,DateTime tarih,
        string? ad,string? metin,int bolum,int hoca,int donem,string? parola,int sinif,bool secmeli)
    {
        if(!ModelState.IsValid || (islem is "Sınav" or "Devamsızlık" && tarih==default))
            return Error("Alanları kontrol edin.",id);
        if(islem=="Devamsızlık" && (tarih.Date>DateTime.Today || deger<0 || deger>12 || !Request.Form.ContainsKey("deger")))
            return Error("Geçerli bir tarih ve 0–12 arasında saat girin.",id);
        if(islem=="Not" && (!Request.Form.ContainsKey("deger") || db.Query("SELECT Id FROM Sinavlar WHERE DersId=@p0 AND Id=@p1 AND Tarih<=SYSDATETIME()",id,sinav).Rows.Count==0))
            return Error("Sınav başlamadan not girilemez.",id);
        if(Teacher && islem!="Duyuru" && db.Query("SELECT Id FROM Dersler WHERE Id=@p0 AND HocaId=@p1",id,UserId).Rows.Count==0)
            return Forbid();
        ad=ad?.Trim();
        metin=metin?.Trim();
        if(islem is "Duyuru" or "Ders" or "Öğrenci" or "Sınav" && string.IsNullOrEmpty(ad))
            return Error("Ad veya başlık gerekli.",id);
        if(islem is "Duyuru" or "Ders" or "Öğrenci" && string.IsNullOrEmpty(metin))
            return Error("Eksik alan var.",id);
        try{
            db.Query("SET XACT_ABORT ON; BEGIN TRANSACTION");
            if(islem is "Ders" or "Öğrenci"){
                if(db.Query("SELECT s.Id FROM Siniflar s JOIN OgretimElemanlari h ON h.BolumId=s.BolumId WHERE s.Id=@p0 AND s.BolumId=@p1 AND h.Id=@p2",sinif,bolum,hoca).Rows.Count==0 ||
                    (islem=="Öğrenci" && (int)db.Query("SELECT COUNT(*) FROM Ogrenciler WITH(UPDLOCK,HOLDLOCK) WHERE SinifId=@p0",sinif).Rows[0][0]>=40)){
                    db.Query("ROLLBACK");return Error("Sınıf dolu veya bölüm bilgileri eşleşmiyor.",0);
                }
            }
            switch(islem){
                case "Duyuru":
                    db.Query("INSERT Duyurular(YazarId,Baslik,Icerik) VALUES(@p0,@p1,@p2)",UserId,ad!,metin!);
                    break;
                case "Ders" when Admin:
                    db.Query("INSERT Dersler SELECT @p0,@p1,@p2,1,@p3,@p4,Id,@p5,Seviye*2-1 FROM Siniflar WHERE Id=@p6",metin!,ad!,bolum,hoca,deger,secmeli,sinif);
                    break;
                case "Öğrenci" when Admin && parola?.Length>=8:
                    db.Query("""
                        INSERT Kullanicilar(Hesap,AdSoyad,RolId,SifreHash) VALUES(@p0,@p1,3,@p2);
                        INSERT Ogrenciler VALUES(SCOPE_IDENTITY(),@p0,@p3,@p4,@p5);
                        """,metin!,ad!,db.Hasher.HashPassword(metin!,parola),bolum,hoca,sinif);
                    break;
                case "Kayıt" when Admin:
                    if(db.Query("SELECT o.Id FROM Ogrenciler o WITH(UPDLOCK,HOLDLOCK) JOIN Dersler d ON d.SinifId=o.SinifId WHERE o.Id=@p0 AND d.Id=@p1 AND d.DonemId=1 AND (d.Secmeli=0 OR NOT EXISTS(SELECT 1 FROM DersKayitlari k JOIN Dersler a ON a.Id=k.DersId WHERE k.OgrenciId=o.Id AND a.Secmeli=1 AND a.DonemId=1))",ogrenci,id).Rows.Count==0){
                        db.Query("ROLLBACK");return Error("Sınıf veya seçmeli ders çakışması.",id);
                    }
                    db.Query("INSERT DersKayitlari VALUES(@p0,@p1); UPDATE DersTalepleri SET Durum=1 WHERE OgrenciId=@p0 AND DersId=@p1",ogrenci,id);
                    break;
                case "Sınav":
                    if(db.Query("SELECT x.Id FROM Sinavlar x WITH(UPDLOCK,HOLDLOCK) JOIN Dersler a ON a.Id=x.DersId JOIN Dersler d ON d.Id=@p0 WHERE x.Tarih=@p1 AND (a.SinifId=d.SinifId OR a.HocaId=d.HocaId)",id,tarih).Rows.Count>0){
                        db.Query("ROLLBACK");return Error("Bu saatte sınıfın veya öğretim görevlisinin başka bir sınavı var.",id);
                    }
                    db.Query("INSERT Sinavlar VALUES(@p0,@p1,@p2)",id,ad!,tarih);
                    break;
                case "Not":
                    db.Query("""
                        UPDATE Notlar SET Puan=@p3 WHERE SinavId=@p0 AND OgrenciId=@p1 AND DersId=@p2;
                        IF @@ROWCOUNT=0 INSERT Notlar VALUES(@p0,@p1,@p2,@p3);
                        """,sinav,ogrenci,id,deger);
                    break;
                case "Devamsızlık":
                    db.Query("""
                        IF @p3=0 DELETE FROM Devamsizliklar WHERE OgrenciId=@p0 AND DersId=@p1 AND Tarih=@p2;
                        ELSE BEGIN
                        UPDATE Devamsizliklar SET Saat=@p3 WHERE OgrenciId=@p0 AND DersId=@p1 AND Tarih=@p2;
                        IF @@ROWCOUNT=0 INSERT Devamsizliklar VALUES(@p0,@p1,@p2,@p3); END;
                        """,ogrenci,id,tarih.Date,deger);
                    break;
                default: db.Query("ROLLBACK"); return BadRequest();
            }
            db.Query("INSERT SistemLoglari(KullaniciId,Islem) VALUES(@p0,@p1); COMMIT",UserId,
                islem+(id>0?$" · Ders #{id}":"")+(ogrenci>0?$" · Öğrenci #{ogrenci}":""));
            TempData["Info"]="Kaydedildi.";
            var target=islem switch {"Not"=>"notlar","Devamsızlık"=>"devam","Duyuru"=>"duyurular","Öğrenci"=>"ogrenciler","Sınav"=>"sinavlar",_=>"dersler"};
            return Redirect("/panel/"+target+"?sinif="+sinif+"&id="+id+(ogrenci>0 ? "#ogrenci-"+ogrenci : ""));
        }catch(SqlException e) when(e.Number is 2627 or 2601 or 547 or 2628 or 8152){
            db.Query("IF @@TRANCOUNT>0 ROLLBACK");
            return Error("Kayıt tekrarlanıyor veya alanlar geçersiz.",id);
        }
    }
    IActionResult Error(string message,int id){
        TempData["Info"]=message;
        var page=Request.Form["islem"].ToString() switch {
            "Not"=>"notlar","Devamsızlık"=>"devam","Duyuru"=>"duyurular","Öğrenci"=>"ogrenciler","Sınav"=>"sinavlar","Ders"=>"ekle",_=>"dersler"};
        return Redirect("/panel/"+page+"?id="+id);
    }
}
