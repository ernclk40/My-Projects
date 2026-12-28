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

    [HttpGet]
    public IActionResult Index(int id=0){
        string scope=Admin?"1=1":Teacher?"d.HocaId=@p0":"EXISTS(SELECT 1 FROM DersKayitlari k WHERE k.DersId=d.Id AND k.OgrenciId=@p0)";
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
        ViewBag.Program=db.Query($"""
            SELECT p.*,d.Ad,l.Ad Yer FROM DersProgrami p JOIN Dersler d ON d.Id=p.DersId
            JOIN Derslikler l ON l.Id=p.DerslikId WHERE {scope} ORDER BY Gun,Baslangic
            """,UserId);
        ViewBag.News=db.Query("SELECT TOP 15 a.*,u.AdSoyad FROM Duyurular a JOIN Kullanicilar u ON u.Id=a.YazarId ORDER BY a.Id DESC");
        if(!Admin && !Teacher){
            ViewBag.Results=db.Query("""
                SELECT n.Puan,x.Tur,x.Tarih,d.Ad,d.Id FROM Notlar n JOIN Sinavlar x ON x.Id=n.SinavId
                JOIN Dersler d ON d.Id=n.DersId WHERE n.OgrenciId=@p0 ORDER BY x.Tarih DESC
                """,UserId);
        }
        if(Admin){
            ViewBag.Logs=db.Query("SELECT TOP 30 l.*,u.AdSoyad FROM SistemLoglari l JOIN Kullanicilar u ON u.Id=l.KullaniciId ORDER BY l.Id DESC");
            ViewBag.Students=db.Query("SELECT o.Id,o.Numara,u.AdSoyad FROM Ogrenciler o JOIN Kullanicilar u ON u.Id=o.Id WHERE NOT EXISTS (SELECT 1 FROM DersKayitlari k WHERE k.DersId=@p0 AND k.OgrenciId=o.Id) ORDER BY u.AdSoyad",id);
            ViewBag.Teachers=db.Query("SELECT u.Id,u.AdSoyad FROM OgretimElemanlari h JOIN Kullanicilar u ON u.Id=h.Id");
            ViewBag.Departments=db.Query("SELECT b.Id,b.Ad,f.Ad Fakulte FROM Bolumler b JOIN Fakulteler f ON f.Id=b.FakulteId");
            ViewBag.Terms=db.Query("SELECT t.Id,y.Ad Yil,t.Ad FROM Donemler t JOIN AkademikYillar y ON y.Id=t.YilId");
        }
        if(id!=0){
            var selected=courses.Select($"Id={id}");
            if(selected.Length==0) return NotFound();
            ViewBag.Course=selected[0];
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
[HttpPost,Authorize(Roles="Admin,Öğretim Görevlisi")]
    public IActionResult Kaydet(string islem,int id,int ogrenci,int sinav,int deger,DateTime tarih,
        string? ad,string? metin,int bolum,int hoca,int donem,string? parola)
    {
        if(!ModelState.IsValid || (islem is "Sınav" or "Devamsızlık" && tarih==default))
            return Error("Alanları kontrol edin.",id);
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
            switch(islem){
                case "Duyuru":
                    db.Query("INSERT Duyurular(YazarId,Baslik,Icerik) VALUES(@p0,@p1,@p2)",UserId,ad!,metin!);
                    break;
                case "Ders" when Admin:
                    db.Query("INSERT Dersler VALUES(@p0,@p1,@p2,@p3,@p4,@p5)",metin!,ad!,bolum,donem,hoca,deger);
                    break;
                case "Öğrenci" when Admin && parola?.Length>=8:
                    db.Query("""
                        INSERT Kullanicilar(Hesap,AdSoyad,RolId,SifreHash) VALUES(@p0,@p1,3,@p2);
                        INSERT Ogrenciler VALUES(SCOPE_IDENTITY(),@p0,@p3,@p4);
                        """,metin!,ad!,db.Hasher.HashPassword(metin!,parola),bolum,hoca);
                    break;
                case "Kayıt" when Admin:
                    db.Query("INSERT DersKayitlari VALUES(@p0,@p1)",ogrenci,id);
                    break;
                case "Sınav":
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
                        UPDATE Devamsizliklar SET Saat=@p3 WHERE OgrenciId=@p0 AND DersId=@p1 AND Tarih=@p2;
                        IF @@ROWCOUNT=0 INSERT Devamsizliklar VALUES(@p0,@p1,@p2,@p3);
                        """,ogrenci,id,tarih.Date,deger);
                    break;
                default: db.Query("ROLLBACK"); return BadRequest();
            }
            db.Query("INSERT SistemLoglari(KullaniciId,Islem) VALUES(@p0,@p1); COMMIT",UserId,
                islem+(id>0?$" · Ders #{id}":"")+(ogrenci>0?$" · Öğrenci #{ogrenci}":""));
            TempData["Info"]="Kaydedildi.";
            return Redirect("/?id="+id+(ogrenci>0 && islem!="Kayıt" ? "#ogrenci-"+ogrenci : ""));
        }catch(SqlException e) when(e.Number is 2627 or 2601 or 547 or 2628 or 8152){
            db.Query("IF @@TRANCOUNT>0 ROLLBACK");
            return Error("Kayıt tekrarlanıyor veya alanlar geçersiz.",id);
        }
    }
    IActionResult Error(string message,int id){
        TempData["Info"]=message;
        return Redirect("/?id="+id);
    }
}
