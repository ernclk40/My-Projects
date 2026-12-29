# Kampüs v0.3 · Üniversite bilgi sistemi

ASP.NET Core MVC ve SQL Server LocalDB örneği. Kampus.csproj dosyasını Visual Studio ile açın veya klasörde dotnet run çalıştırın. http://localhost:5183 adresinde demo rolünü seçip giriş yapın. Mobil menü sol üstteki düğmeyle açılır.

## Veri kapsamı

İlk çalıştırmada Database/Kurulum.sql ayrı KampusMarmara03 veritabanını oluşturur. Eski KampusV03 kayıtlarını taşımaz. 19 temel tablo ve Siniflar ile toplam 20 tablo kullanılır.

- Aday öğrenci sayfasındaki 20 fakülte ve dört meslek yüksekokulu esas alındı. MEOBS programları dil seçenekleriyle eşlendi, aynı adlar tekilleştirildi ve ortak uluslararası programlar dışarıda bırakıldı. Bu liste güncel öğrenci alım kılavuzu değildir.
- Kişiler, öğrenci numaraları, akademisyen atamaları, ders adları, saatler, derslikler ve puanlar kurgusaldır. Resmî BYS ile bağlantı yoktur.
- Örnek dönem 2026–2027 güz. Her sınıfta başlangıçta 36–40 öğrenci, iki akademisyen ve yedi ders bulunur. Beş zorunlu ve bir seçmeli ders toplam 30 AKTS eder. Her sınıfta bir öğrencinin seçimi danışman onayı akışını göstermek için açık bırakıldı.
- Üst sınıfların geçmişinde 2025–2026 bahar örneği bulunur. Birinci sınıfta önceki dönem yoktur.
- Demo hesapları admin, hoca ve ogrenci. Ortak parola Kampus!26. Toplu üretilen diğer kişilere giriş parolası atanmaz.
- Admin, Akademik birimler sayfasında program ve sınıfları inceleyebilir. Yeni bölüm için önce Akademik kadro sayfasından akademisyen ekleyin. Yeni derslerin program ve sınav zamanları otomatik üretilmez.

## Resmî kaynaklar

- https://aday.marmara.edu.tr/fakulteler
- https://meobs.marmara.edu.tr/Program/programlar-hakkinda-bilgi/lisans-900002
- https://meobs.marmara.edu.tr/Program/programlar-hakkinda-bilgi/on-lisans-900001
- https://takvim.marmara.edu.tr/year/2026/summary
