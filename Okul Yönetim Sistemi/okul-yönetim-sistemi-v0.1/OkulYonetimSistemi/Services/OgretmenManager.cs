using System;
using System.Collections.Generic;
using System.Data;
using Microsoft.Data.SqlClient;
using OkulYonetimSistemi.Interfaces;
using OkulYonetimSistemi.Models;

namespace OkulYonetimSistemi.Services
{
    public class OgretmenManager : BaseService, IYonetilebilir<Ogretmen>
    {
        public List<Ogretmen> TumunuGetir()
        {
            const string sql = @"
                SELECT 
                    og.Id, og.KullaniciId, og.BolumId, b.BolumAdi,
                    og.Unvan, og.Ad, og.Soyad, og.TCKN, og.Telefon,
                    og.Brans, og.HaftalikDersSaati
                FROM dbo.Ogretmenler og
                INNER JOIN dbo.Bolumler b ON og.BolumId = b.Id
                ORDER BY og.Id DESC;";

            DataTable dt = TabloGetir(sql);
            var liste = new List<Ogretmen>();

            foreach (DataRow row in dt.Rows)
            {
                liste.Add(new Ogretmen
                {
                    Id = Convert.ToInt32(row["Id"]),
                    KullaniciId = row["KullaniciId"] == DBNull.Value ? null : Convert.ToInt32(row["KullaniciId"]),
                    BolumId = Convert.ToInt32(row["BolumId"]),
                    BolumAdi = row["BolumAdi"].ToString() ?? string.Empty,
                    Unvan = row["Unvan"].ToString() ?? string.Empty,
                    Ad = row["Ad"].ToString() ?? string.Empty,
                    Soyad = row["Soyad"].ToString() ?? string.Empty,
                    TCKN = row["TCKN"].ToString() ?? string.Empty,
                    Telefon = row["Telefon"] == DBNull.Value ? null : row["Telefon"].ToString(),
                    Brans = row["Brans"].ToString() ?? string.Empty,
                    HaftalikDersSaati = Convert.ToInt32(row["HaftalikDersSaati"])
                });
            }

            return liste;
        }

        public void Ekle(Ogretmen og)
        {
            const string sql = @"
                INSERT INTO dbo.Ogretmenler (BolumId, Unvan, Ad, Soyad, TCKN, Telefon, Brans, HaftalikDersSaati)
                VALUES (@BolumId, @Unvan, @Ad, @Soyad, @TCKN, @Telefon, @Brans, @HaftalikDersSaati);";

            SorguYurut(sql,
                new SqlParameter("@BolumId", og.BolumId),
                new SqlParameter("@Unvan", og.Unvan.Trim()),
                new SqlParameter("@Ad", og.Ad.Trim()),
                new SqlParameter("@Soyad", og.Soyad.Trim()),
                new SqlParameter("@TCKN", og.TCKN),
                new SqlParameter("@Telefon", string.IsNullOrWhiteSpace(og.Telefon) ? DBNull.Value : og.Telefon.Trim()),
                new SqlParameter("@Brans", og.Brans.Trim()),
                new SqlParameter("@HaftalikDersSaati", og.HaftalikDersSaati));
        }

        public void Guncelle(Ogretmen og)
        {
            const string sql = @"
                UPDATE dbo.Ogretmenler
                SET BolumId = @BolumId,
                    Unvan = @Unvan,
                    Ad = @Ad,
                    Soyad = @Soyad,
                    TCKN = @TCKN,
                    Telefon = @Telefon,
                    Brans = @Brans,
                    HaftalikDersSaati = @HaftalikDersSaati
                WHERE Id = @Id;";

            SorguYurut(sql,
                new SqlParameter("@Id", og.Id),
                new SqlParameter("@BolumId", og.BolumId),
                new SqlParameter("@Unvan", og.Unvan.Trim()),
                new SqlParameter("@Ad", og.Ad.Trim()),
                new SqlParameter("@Soyad", og.Soyad.Trim()),
                new SqlParameter("@TCKN", og.TCKN),
                new SqlParameter("@Telefon", string.IsNullOrWhiteSpace(og.Telefon) ? DBNull.Value : og.Telefon.Trim()),
                new SqlParameter("@Brans", og.Brans.Trim()),
                new SqlParameter("@HaftalikDersSaati", og.HaftalikDersSaati));
        }

        public void Sil(int id)
        {
            const string sql = "DELETE FROM dbo.Ogretmenler WHERE Id = @Id;";
            SorguYurut(sql, new SqlParameter("@Id", id));
        }
    }
}
