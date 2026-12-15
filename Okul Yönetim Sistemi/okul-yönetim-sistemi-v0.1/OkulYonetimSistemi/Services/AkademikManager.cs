using System;
using System.Data;
using Microsoft.Data.SqlClient;
using OkulYonetimSistemi.Data;

namespace OkulYonetimSistemi.Services
{
    public class AkademikManager : BaseService
    {
        public (int OgrenciSayisi, int OgretmenSayisi, int DersSayisi, int SinavSayisi) OzetIstatistikGetir()
        {
            int ogrenci = Convert.ToInt32(DatabaseHelper.TekDegerGetir("SELECT COUNT(*) FROM dbo.Ogrenciler;") ?? 0);
            int ogretmen = Convert.ToInt32(DatabaseHelper.TekDegerGetir("SELECT COUNT(*) FROM dbo.Ogretmenler;") ?? 0);
            int ders = Convert.ToInt32(DatabaseHelper.TekDegerGetir("SELECT COUNT(*) FROM dbo.Dersler;") ?? 0);
            int sinav = Convert.ToInt32(DatabaseHelper.TekDegerGetir("SELECT COUNT(*) FROM dbo.Sinavlar;") ?? 0);
            return (ogrenci, ogretmen, ders, sinav);
        }

        public DataTable SistemLoglariGetir() =>
            TabloGetir("SELECT TOP 50 Id, TabloAdi, IslemTuru, KayitId, Aciklama, IslemTarihi FROM dbo.SistemLoglari ORDER BY Id DESC;");

        public DataTable TranskriptGetir() =>
            TabloGetir("SELECT * FROM dbo.vw_OgrenciTranskript ORDER BY OgrenciNo, DersKodu;");

        public DataTable DevamsizlikOzetGetir() =>
            TabloGetir("SELECT * FROM dbo.vw_DevamsizlikOzet ORDER BY OgrenciNo, DersKodu;");

        public DataTable SinavListesiGetir() =>
            TabloGetir(@"
                SELECT 
                    s.Id, d.DersKodu, d.DersAdi, s.SinavTuru, s.SinavTarihi,
                    CONVERT(VARCHAR(5), s.BaslangicSaati, 108) AS Saat,
                    dl.DerslikKodu, s.EtkiOrani
                FROM dbo.Sinavlar s
                INNER JOIN dbo.Dersler d ON s.DersId = d.Id
                INNER JOIN dbo.Derslikler dl ON s.DerslikId = dl.Id
                ORDER BY s.SinavTarihi, s.BaslangicSaati;");

        public DataTable KayitListesiGetir() =>
            TabloGetir(@"
                SELECT 
                    odk.Id,
                    o.OgrenciNo + N' - ' + o.Ad + N' ' + o.Soyad + N' | ' + d.DersKodu + N' - ' + d.DersAdi AS Tanim
                FROM dbo.OgrenciDersKayitlari odk
                INNER JOIN dbo.Ogrenciler o ON odk.OgrenciId = o.Id
                INNER JOIN dbo.Dersler d ON odk.DersId = d.Id
                WHERE odk.Durum = N'Onaylandı'
                ORDER BY odk.Id DESC;");

        public DataTable SinavSecimListesiGetir() =>
            TabloGetir(@"
                SELECT 
                    s.Id,
                    d.DersKodu + N' - ' + d.DersAdi + N' (' + s.SinavTuru + N')' AS Tanim
                FROM dbo.Sinavlar s
                INNER JOIN dbo.Dersler d ON s.DersId = d.Id
                ORDER BY s.Id DESC;");

        public void SinavEkle(int dersId, string sinavTuru, DateTime tarih, string saat, int derslikId, byte etkiOrani)
        {
            const string sql = @"
                INSERT INTO dbo.Sinavlar (DersId, SinavTuru, SinavTarihi, BaslangicSaati, DerslikId, EtkiOrani)
                VALUES (@DersId, @SinavTuru, @SinavTarihi, @BaslangicSaati, @DerslikId, @EtkiOrani);";

            SorguYurut(sql,
                new SqlParameter("@DersId", dersId),
                new SqlParameter("@SinavTuru", sinavTuru),
                new SqlParameter("@SinavTarihi", tarih.Date),
                new SqlParameter("@BaslangicSaati", TimeSpan.Parse(saat)),
                new SqlParameter("@DerslikId", derslikId),
                new SqlParameter("@EtkiOrani", etkiOrani));
        }

        public void NotKaydet(int ogrenciDersKayitId, int sinavId, decimal puan)
        {
            // Kayit varsa gunceller, yoksa ekler (Trigger otomatik harf notu hesaplar ve loglar)
            const string sql = @"
                IF EXISTS (SELECT 1 FROM dbo.Notlar WHERE OgrenciDersKayitId = @KayitId AND SinavId = @SinavId)
                    UPDATE dbo.Notlar SET Puan = @Puan, GirisTarihi = SYSDATETIME()
                    WHERE OgrenciDersKayitId = @KayitId AND SinavId = @SinavId;
                ELSE
                    INSERT INTO dbo.Notlar (OgrenciDersKayitId, SinavId, Puan)
                    VALUES (@KayitId, @SinavId, @Puan);";

            SorguYurut(sql,
                new SqlParameter("@KayitId", ogrenciDersKayitId),
                new SqlParameter("@SinavId", sinavId),
                new SqlParameter("@Puan", puan));
        }

        public void DevamsizlikEkle(int ogrenciDersKayitId, DateTime tarih, byte saatSayisi, bool mazeretliMi, string aciklama)
        {
            const string sql = @"
                INSERT INTO dbo.Devamsizliklar (OgrenciDersKayitId, Tarih, SaatSayisi, MazeretliMi, Aciklama)
                VALUES (@KayitId, @Tarih, @SaatSayisi, @MazeretliMi, @Aciklama);";

            SorguYurut(sql,
                new SqlParameter("@KayitId", ogrenciDersKayitId),
                new SqlParameter("@Tarih", tarih.Date),
                new SqlParameter("@SaatSayisi", saatSayisi),
                new SqlParameter("@MazeretliMi", mazeretliMi),
                new SqlParameter("@Aciklama", string.IsNullOrWhiteSpace(aciklama) ? DBNull.Value : aciklama.Trim()));
        }
    }
}
