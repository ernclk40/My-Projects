using System;
using System.Collections.Generic;
using System.Data;
using Microsoft.Data.SqlClient;
using OkulYonetimSistemi.Interfaces;
using OkulYonetimSistemi.Models;

namespace OkulYonetimSistemi.Services
{
    public class OgrenciManager : BaseService, IYonetilebilir<Ogrenci>
    {
        public List<Ogrenci> TumunuGetir()
        {
            const string sql = @"
                SELECT 
                    o.Id, o.KullaniciId, o.OgrenciNo, o.Ad, o.Soyad, o.TCKN, o.Telefon,
                    o.BolumId, b.BolumAdi, o.DanismanId,
                    ISNULL(og.Unvan + N' ' + og.Ad + N' ' + og.Soyad, N'Atanmadı') AS DanismanAdSoyad,
                    o.SinifDuzeyi, o.AktifMi, o.KayitTarihi
                FROM dbo.Ogrenciler o
                INNER JOIN dbo.Bolumler b ON o.BolumId = b.Id
                LEFT JOIN dbo.Ogretmenler og ON o.DanismanId = og.Id
                ORDER BY o.Id DESC;";

            DataTable dt = TabloGetir(sql);
            var liste = new List<Ogrenci>();

            foreach (DataRow row in dt.Rows)
            {
                liste.Add(new Ogrenci
                {
                    Id = Convert.ToInt32(row["Id"]),
                    KullaniciId = row["KullaniciId"] == DBNull.Value ? null : Convert.ToInt32(row["KullaniciId"]),
                    OgrenciNo = row["OgrenciNo"].ToString() ?? string.Empty,
                    Ad = row["Ad"].ToString() ?? string.Empty,
                    Soyad = row["Soyad"].ToString() ?? string.Empty,
                    TCKN = row["TCKN"].ToString() ?? string.Empty,
                    Telefon = row["Telefon"] == DBNull.Value ? null : row["Telefon"].ToString(),
                    BolumId = Convert.ToInt32(row["BolumId"]),
                    BolumAdi = row["BolumAdi"].ToString() ?? string.Empty,
                    DanismanId = row["DanismanId"] == DBNull.Value ? null : Convert.ToInt32(row["DanismanId"]),
                    DanismanAdSoyad = row["DanismanAdSoyad"].ToString() ?? string.Empty,
                    SinifDuzeyi = Convert.ToByte(row["SinifDuzeyi"]),
                    AktifMi = Convert.ToBoolean(row["AktifMi"]),
                    KayitTarihi = Convert.ToDateTime(row["KayitTarihi"])
                });
            }

            return liste;
        }

        public void Ekle(Ogrenci o)
        {
            const string sql = @"
                INSERT INTO dbo.Ogrenciler (OgrenciNo, Ad, Soyad, TCKN, Telefon, BolumId, DanismanId, SinifDuzeyi, AktifMi)
                VALUES (@OgrenciNo, @Ad, @Soyad, @TCKN, @Telefon, @BolumId, @DanismanId, @SinifDuzeyi, @AktifMi);";

            SorguYurut(sql,
                new SqlParameter("@OgrenciNo", o.OgrenciNo.Trim()),
                new SqlParameter("@Ad", o.Ad.Trim()),
                new SqlParameter("@Soyad", o.Soyad.Trim()),
                new SqlParameter("@TCKN", o.TCKN),
                new SqlParameter("@Telefon", string.IsNullOrWhiteSpace(o.Telefon) ? DBNull.Value : o.Telefon.Trim()),
                new SqlParameter("@BolumId", o.BolumId),
                new SqlParameter("@DanismanId", o.DanismanId.HasValue && o.DanismanId.Value > 0 ? o.DanismanId.Value : DBNull.Value),
                new SqlParameter("@SinifDuzeyi", o.SinifDuzeyi),
                new SqlParameter("@AktifMi", o.AktifMi));
        }

        public void Guncelle(Ogrenci o)
        {
            const string sql = @"
                UPDATE dbo.Ogrenciler
                SET OgrenciNo = @OgrenciNo,
                    Ad = @Ad,
                    Soyad = @Soyad,
                    TCKN = @TCKN,
                    Telefon = @Telefon,
                    BolumId = @BolumId,
                    DanismanId = @DanismanId,
                    SinifDuzeyi = @SinifDuzeyi,
                    AktifMi = @AktifMi
                WHERE Id = @Id;";

            SorguYurut(sql,
                new SqlParameter("@Id", o.Id),
                new SqlParameter("@OgrenciNo", o.OgrenciNo.Trim()),
                new SqlParameter("@Ad", o.Ad.Trim()),
                new SqlParameter("@Soyad", o.Soyad.Trim()),
                new SqlParameter("@TCKN", o.TCKN),
                new SqlParameter("@Telefon", string.IsNullOrWhiteSpace(o.Telefon) ? DBNull.Value : o.Telefon.Trim()),
                new SqlParameter("@BolumId", o.BolumId),
                new SqlParameter("@DanismanId", o.DanismanId.HasValue && o.DanismanId.Value > 0 ? o.DanismanId.Value : DBNull.Value),
                new SqlParameter("@SinifDuzeyi", o.SinifDuzeyi),
                new SqlParameter("@AktifMi", o.AktifMi));
        }

        public void Sil(int id)
        {
            const string sql = "DELETE FROM dbo.Ogrenciler WHERE Id = @Id;";
            SorguYurut(sql, new SqlParameter("@Id", id));
        }
    }
}
