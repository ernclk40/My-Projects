using System;

namespace OkulYonetimSistemi.Models
{
    public class Ogrenci : Kisi
    {
        public string OgrenciNo { get; set; } = string.Empty;
        public int? DanismanId { get; set; }
        public string DanismanAdSoyad { get; set; } = string.Empty;
        public byte SinifDuzeyi { get; set; } = 1;
        public bool AktifMi { get; set; } = true;
        public DateTime KayitTarihi { get; set; } = DateTime.Today;

        public override string BilgiOzetiGetir()
        {
            return $"[{OgrenciNo}] {TamAd} - {BolumAdi} ({SinifDuzeyi}. Sınıf)";
        }
    }
}
