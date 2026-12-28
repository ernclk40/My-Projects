# Kampüs v0.2

C# ve ASP.NET Core MVC ile hazırlanmış yerel üniversite demosu. .NET 10 destekli SDK, ASP.NET Core 10 ve SQL Server Express LocalDB gerektirir.

## Çalıştırma

Visual Studio ile Kampus.csproj dosyasını açıp F5 ile başlatın. Terminalden bu klasörde `dotnet run` komutunu da kullanabilirsiniz. Tarayıcıda [Kampüs](http://localhost:5182) adresini açın.

İlk açılışta uygulama Database/Kurulum.sql betiğiyle `(localdb)\MSSQLLocalDB` üzerinde KampusV02 veritabanını, 17 tabloyu ve örnek kayıtları oluşturur. Demo parolalarının özetlerini C# kodu kaydeder. Roller tablosu varsa betik mevcut kurulumu korur. SSMS üzerinden aynı sunucuya bağlanarak tabloları inceleyebilirsiniz.

## Örnek kullanım

Ortak demo parolası `Kampus!26`. Örnek hesapların parolası giriş ekranında gösterildiği için bu sürümü yerel sunumda kullanın.

1. `admin` hesabıyla Yönetim bölümünde öğrenci ekleyin. Numarası aynı zamanda giriş adıdır. Ders kartını açıp öğrenciyi derse kaydedin.
2. `hoca` hesabıyla Veritabanı Sistemleri dersine girin. Bir öğrencinin vize notunu kaydedin. Devamsızlık için aynı tarihe tekrar giriş yaparsanız günlük toplam güncellenir.
3. `ogrenci` hesabıyla Arda Yılmaz'ın derslerini, sonuçlarını ve toplam devamsızlığını görüntüleyin.
4. Admin hesabında Yönetim bölümündeki sistem günlüğünü açın.

Dersler dönem ve öğretim görevlisi bilgilerini içerir. Fakülte, bölüm, dönem, öğretim görevlisi, derslik ve haftalık program kayıtları bu sürümde SQL üzerinden yönetilir. Duyurular tüm hesaplara görünür.
