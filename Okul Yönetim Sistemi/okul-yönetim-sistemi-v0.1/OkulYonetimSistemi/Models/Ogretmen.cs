namespace OkulYonetimSistemi.Models
{
    public class Ogretmen : Kisi
    {
        public string Unvan { get; set; } = "Öğr. Gör.";
        public string Brans { get; set; } = string.Empty;
        public int HaftalikDersSaati { get; set; } = 12;

        public string UnvanliAdSoyad => $"{Unvan} {TamAd}".Trim();

        public override string BilgiOzetiGetir()
        {
            return $"{UnvanliAdSoyad} - {Brans} ({HaftalikDersSaati} Saat/Hafta)";
        }
    }
}
