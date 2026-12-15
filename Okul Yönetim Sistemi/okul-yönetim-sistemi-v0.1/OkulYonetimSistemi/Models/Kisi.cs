using System;

namespace OkulYonetimSistemi.Models
{
    /// <summary>
    /// Kalıtım (Inheritance) ve Kapsülleme (Encapsulation) sağlayan temel kişi sınıfı.
    /// </summary>
    public abstract class Kisi
    {
        private string _tckn = string.Empty;

        public int Id { get; set; }
        public int? KullaniciId { get; set; }
        public string Ad { get; set; } = string.Empty;
        public string Soyad { get; set; } = string.Empty;

        public string TCKN
        {
            get => _tckn;
            set
            {
                string temiz = (value ?? string.Empty).Trim();
                if (temiz.Length != 11 || !long.TryParse(temiz, out _))
                    throw new ArgumentException("TCKN tam olarak 11 haneli rakamlardan oluşmalıdır.");
                _tckn = temiz;
            }
        }

        public string? Telefon { get; set; }
        public int BolumId { get; set; }
        public string BolumAdi { get; set; } = string.Empty;

        public string TamAd => $"{Ad} {Soyad}".Trim();

        /// <summary>
        /// Çok biçimlilik (Polymorphism) için alt sınıflarda ezilen özet metodu.
        /// </summary>
        public virtual string BilgiOzetiGetir()
        {
            return $"{TamAd} ({BolumAdi})";
        }
    }
}
