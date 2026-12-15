namespace OkulYonetimSistemi.Models
{
    public class Ders
    {
        public int Id { get; set; }
        public string DersKodu { get; set; } = string.Empty;
        public string DersAdi { get; set; } = string.Empty;
        public int BolumId { get; set; }
        public string BolumAdi { get; set; } = string.Empty;
        public byte Akts { get; set; } = 5;
        public int Kontenjan { get; set; } = 40;
        public byte HaftalikSaat { get; set; } = 4;
        public int OgretmenId { get; set; }
        public string OgretmenAdSoyad { get; set; } = string.Empty;
        public int DonemId { get; set; }
        public string DonemAdi { get; set; } = string.Empty;
    }
}
