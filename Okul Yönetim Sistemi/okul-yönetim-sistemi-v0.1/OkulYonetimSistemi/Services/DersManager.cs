using System;
using System.Collections.Generic;
using System.Data;
using Microsoft.Data.SqlClient;
using OkulYonetimSistemi.Interfaces;
using OkulYonetimSistemi.Models;

namespace OkulYonetimSistemi.Services
{
    public class DersManager : BaseService, IYonetilebilir<Ders>
    {
        public List<Ders> TumunuGetir()
        {
            const string sql = @"
                SELECT 
                    d.Id, d.DersKodu, d.DersAdi, d.BolumId, b.BolumAdi,
                    d.Akts, d.Kontenjan, d.HaftalikSaat,
                    d.OgretmenId, og.Unvan + N' ' + og.Ad + N' ' + og.Soyad AS OgretmenAdSoyad,
                    d.DonemId, dn.DonemAdi
                FROM dbo.Dersler d
                INNER JOIN dbo.Bolumler b ON d.BolumId = b.Id
                INNER JOIN dbo.Ogretmenler og ON d.OgretmenId = og.Id
                INNER JOIN dbo.Donemler dn ON d.DonemId = dn.Id
                ORDER BY d.Id DESC;";

            DataTable dt = TabloGetir(sql);
            var liste = new List<Ders>();

            foreach (DataRow row in dt.Rows)
            {
                liste.Add(new Ders
                {
                    Id = Convert.ToInt32(row["Id"]),
                    DersKodu = row["DersKodu"].ToString() ?? string.Empty,
                    DersAdi = row["DersAdi"].ToString() ?? string.Empty,
                    BolumId = Convert.ToInt32(row["BolumId"]),
                    BolumAdi = row["BolumAdi"].ToString() ?? string.Empty,
                    Akts = Convert.ToByte(row["Akts"]),
                    Kontenjan = Convert.ToInt32(row["Kontenjan"]),
                    HaftalikSaat = Convert.ToByte(row["HaftalikSaat"]),
                    OgretmenId = Convert.ToInt32(row["OgretmenId"]),
                    OgretmenAdSoyad = row["OgretmenAdSoyad"].ToString() ?? string.Empty,
                    DonemId = Convert.ToInt32(row["DonemId"]),
                    DonemAdi = row["DonemAdi"].ToString() ?? string.Empty
                });
            }

            return liste;
        }

        public void Ekle(Ders d)
        {
            const string sql = @"
                INSERT INTO dbo.Dersler (DersKodu, DersAdi, BolumId, Akts, Kontenjan, HaftalikSaat, OgretmenId, DonemId)
                VALUES (@DersKodu, @DersAdi, @BolumId, @Akts, @Kontenjan, @HaftalikSaat, @OgretmenId, @DonemId);";

            SorguYurut(sql,
                new SqlParameter("@DersKodu", d.DersKodu.Trim().ToUpperInvariant()),
                new SqlParameter("@DersAdi", d.DersAdi.Trim()),
                new SqlParameter("@BolumId", d.BolumId),
                new SqlParameter("@Akts", d.Akts),
                new SqlParameter("@Kontenjan", d.Kontenjan),
                new SqlParameter("@HaftalikSaat", d.HaftalikSaat),
                new SqlParameter("@OgretmenId", d.OgretmenId),
                new SqlParameter("@DonemId", d.DonemId));
        }

        public void Guncelle(Ders d)
        {
            const string sql = @"
                UPDATE dbo.Dersler
                SET DersKodu = @DersKodu,
                    DersAdi = @DersAdi,
                    BolumId = @BolumId,
                    Akts = @Akts,
                    Kontenjan = @Kontenjan,
                    HaftalikSaat = @HaftalikSaat,
                    OgretmenId = @OgretmenId,
                    DonemId = @DonemId
                WHERE Id = @Id;";

            SorguYurut(sql,
                new SqlParameter("@Id", d.Id),
                new SqlParameter("@DersKodu", d.DersKodu.Trim().ToUpperInvariant()),
                new SqlParameter("@DersAdi", d.DersAdi.Trim()),
                new SqlParameter("@BolumId", d.BolumId),
                new SqlParameter("@Akts", d.Akts),
                new SqlParameter("@Kontenjan", d.Kontenjan),
                new SqlParameter("@HaftalikSaat", d.HaftalikSaat),
                new SqlParameter("@OgretmenId", d.OgretmenId),
                new SqlParameter("@DonemId", d.DonemId));
        }

        public void Sil(int id)
        {
            const string sql = "DELETE FROM dbo.Dersler WHERE Id = @Id;";
            SorguYurut(sql, new SqlParameter("@Id", id));
        }

        public void OgrenciDerseKaydet(int ogrenciId, int dersId)
        {
            ProsedurYurut("dbo.sp_OgrenciDersKaydiYap",
                new SqlParameter("@OgrenciId", ogrenciId),
                new SqlParameter("@DersId", dersId));
        }

        public DataTable BolumleriGetir() =>
            TabloGetir("SELECT Id, BolumKodu + N' - ' + BolumAdi AS Ad FROM dbo.Bolumler WHERE AktifMi = 1 ORDER BY BolumAdi;");

        public DataTable DonemleriGetir() =>
            TabloGetir("SELECT Id, DonemAdi FROM dbo.Donemler ORDER BY Id DESC;");

        public DataTable DerslikleriGetir() =>
            TabloGetir("SELECT Id, DerslikKodu + N' (' + BlokAdi + N' - Kap: ' + CAST(Kapasite AS NVARCHAR(10)) + N')' AS Ad FROM dbo.Derslikler ORDER BY DerslikKodu;");

        public DataTable DersProgramiGetir() =>
            TabloGetir("SELECT * FROM dbo.vw_DersProgramiDetay ORDER BY Gun, SaatAraligi;");
    }
}
