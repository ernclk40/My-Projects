using System.Collections.Generic;

namespace OkulYonetimSistemi.Interfaces
{
    /// <summary>
    /// Tüm servis yöneticileri için standart CRUD sözleşmesi.
    /// </summary>
    public interface IYonetilebilir<T>
    {
        List<T> TumunuGetir();
        void Ekle(T varlik);
        void Guncelle(T varlik);
        void Sil(int id);
    }
}
