# Okul Yönetim Sistemi — Komple Veritabanı ve C# Windows Forms Projesi

## Klasör Yapısı
* **`Database/`**
  * `00_TEK_TIKLA_TAM_KURULUM.sql` — 15 tabloyu, kısıtları, view'ları, trigger'ları, stored procedure'leri ve başlangıç verilerini sıfırdan kuran ana SQL scriptidir.
  * `01_Semalar_ve_Tablolar.sql` — Yalnızca 15 tablonun şema tanımlarını içerir.
  * `02_View_Trigger_Procedure.sql` — Raporlama view'ları, otomatik harf notu/kontenjan/log trigger'ları ve prosedürleri içerir.
  * `03_Ornek_Veriler.sql` — `FOREIGN KEY` sırasına uygun örnek verileri içerir.
  * `04_Test_ve_Kontrol_Sorgulari.sql` — 15 tablo ve prosedür doğrulama sorgularını içerir.
* **`OkulYonetimSistemi.sln`** — Visual Studio çözüm dosyası.
* **`OkulYonetimSistemi/`** — Katmanlı mimariye sahip C# (.NET 8.0 Windows Forms) kaynak kodları:
  * `Data/DatabaseHelper.cs` — `(localdb)\MSSQLLocalDB` bağlantı ve ADO.NET yardımcı katmanı.
  * `Models/` — `Kisi` (abstract temel sınıf), `Ogrenci`, `Ogretmen`, `Ders`.
  * `Interfaces/` — `IYonetilebilir<T>` generic arayüz sözleşmesi.
  * `Services/` — `BaseService`, `OgrenciManager`, `OgretmenManager`, `DersManager`, `AkademikManager`.
  * `Forms/` — `Form1.cs` ve `Form1.Designer.cs` (5 sekmeli yönetim arayüzü).

## Kurulum ve Çalıştırma Adımları
1. ZIP arşivini masaüstünde bir klasöre çıkartın.
2. Visual Studio veya SSMS üzerinden **`(localdb)\MSSQLLocalDB`** sunucusuna bağlanın ve **`Database/00_TEK_TIKLA_TAM_KURULUM.sql`** dosyasını açıp **`F5` (Yürüt)** tuşuna basın.
3. **`OkulYonetimSistemi.sln`** dosyasını Visual Studio ile açın.
4. `Microsoft.Data.SqlClient` NuGet paketinin otomatik geri yüklenmesini bekleyin ve **`F5` (Başlat)** tuşuna basarak uygulamayı çalıştırın.
