-- ============================================================================
-- PROJE: OkulYonetimDB
-- DOSYA: 03_Ornek_Veriler.sql
-- ACIKLAMA: Foreign Key sirasina %100 uyumlu baslangic verileri
-- ============================================================================

USE OkulYonetimDB;
GO

INSERT INTO dbo.Roller (RolAdi, Aciklama) VALUES
(N'Admin',    N'Sistem yöneticisi ve tam yetkili kullanıcı'),
(N'Ogretmen', N'Akademik personel ve ders sorumlusu'),
(N'Ogrenci',  N'Kayıtlı önlisans / lisans öğrencisi');
GO

INSERT INTO dbo.Kullanicilar (KullaniciAdi, SifreHash, Eposta, RolId, AktifMi) VALUES
(N'admin',        N'HASH_ADMIN_2026',   N'admin@okulyonetim.edu.tr',        1, 1),
(N'ahmet.yilmaz', N'HASH_OGRETMEN_01',  N'ahmet.yilmaz@okulyonetim.edu.tr', 2, 1),
(N'zeynep.kaya',  N'HASH_OGRENCI_01',   N'zeynep.kaya@ogrenci.edu.tr',      3, 1),
(N'selin.demir',  N'HASH_OGRETMEN_02',  N'selin.demir@okulyonetim.edu.tr',  2, 1),
(N'eren.celik',   N'HASH_OGRENCI_02',   N'eren.celik@ogrenci.edu.tr',       3, 1);
GO

INSERT INTO dbo.Bolumler (BolumKodu, BolumAdi, FakulteAdi, AktifMi) VALUES
(N'YZO', N'Yapay Zeka Operatörlüğü',     N'Teknik Bilimler Meslek Yüksekokulu', 1),
(N'BM',  N'Bilgisayar Mühendisliği',     N'Mühendislik Fakültesi',               1),
(N'YBS', N'Yönetim Bilişim Sistemleri',  N'İşletme Fakültesi',                   1);
GO

INSERT INTO dbo.Donemler (DonemAdi, BaslangicTarihi, BitisTarihi, AktifMi) VALUES
(N'2025-2026 Bahar', '2026-02-16', '2026-06-19', 0),
(N'2026-2027 Güz',   '2026-09-21', '2027-01-15', 1);
GO

INSERT INTO dbo.Ogretmenler (KullaniciId, BolumId, Unvan, Ad, Soyad, TCKN, Telefon, Brans, HaftalikDersSaati) VALUES
(2,    1, N'Dr. Öğr. Üyesi', N'Ahmet', N'Yılmaz',  '10000000001', N'0532 111 22 33', N'Nesne Yönelimli Programlama',  20),
(4,    1, N'Öğr. Gör.',      N'Selin', N'Demir',   '10000000002', N'0533 222 33 44', N'Veri Tabanı Yönetim Sistemleri', 18),
(NULL, 1, N'Doç. Dr.',       N'Murat', N'Korkmaz', '10000000003', N'0534 333 44 55', N'Yapay Zeka ve Makine Öğrenmesi', 14);
GO

INSERT INTO dbo.Ogrenciler (KullaniciId, OgrenciNo, Ad, Soyad, TCKN, Telefon, BolumId, DanismanId, SinifDuzeyi, AktifMi) VALUES
(3,    N'20261001', N'Zeynep', N'Kaya',   '20000000001', N'0541 444 55 66', 1, 1, 1, 1),
(NULL, N'20261002', N'Emre',   N'Arslan', '20000000002', N'0542 555 66 77', 2, 2, 2, 1),
(NULL, N'20261003', N'Elif',   N'Şahin',  '20000000003', N'0543 666 77 88', 1, 1, 1, 1),
(NULL, N'20261004', N'Burak',  N'Öztürk', '20000000004', N'0544 777 88 99', 3, 3, 2, 1),
(5,    N'363425018', N'Eren',  N'Çelik',  '20000000005', N'0545 888 99 00', 1, 2, 2, 1);
GO

INSERT INTO dbo.Derslikler (DerslikKodu, BlokAdi, Kapasite, DerslikTipi) VALUES
(N'LAB-101', N'A Blok',  45, N'Bilgisayar Laboratuvarı'),
(N'LAB-102', N'A Blok',  40, N'Bilgisayar Laboratuvarı'),
(N'AMFI-1',  N'B Blok', 120, N'Amfi');
GO

INSERT INTO dbo.Dersler (DersKodu, DersAdi, BolumId, Akts, Kontenjan, HaftalikSaat, OgretmenId, DonemId) VALUES
(N'YZO101', N'Nesne Yönelimli Programlama',   1, 5, 45, 4, 1, 2),
(N'YZO102', N'Veri Tabanı Yönetim Sistemleri', 1, 6, 40, 4, 2, 2),
(N'YZO201', N'Derin Öğrenme Uygulamaları',     1, 6, 40, 4, 3, 2),
(N'BM204',  N'Algoritma ve Veri Yapıları',     2, 5, 60, 3, 1, 2);
GO

INSERT INTO dbo.DersProgrami (DersId, DerslikId, Gun, BaslangicSaati, BitisSaati) VALUES
(1, 1, N'Pazartesi', '09:00', '12:50'),
(2, 2, N'Salı',      '13:00', '16:50'),
(3, 1, N'Çarşamba',  '10:00', '13:50'),
(4, 3, N'Perşembe',  '09:00', '11:50');
GO

INSERT INTO dbo.OgrenciDersKayitlari (OgrenciId, DersId, Durum) VALUES
(1, 1, N'Onaylandı'),
(1, 2, N'Onaylandı'),
(2, 4, N'Onaylandı'),
(3, 1, N'Onaylandı'),
(5, 1, N'Onaylandı'),
(5, 2, N'Onaylandı');
GO

INSERT INTO dbo.Sinavlar (DersId, SinavTuru, SinavTarihi, BaslangicSaati, DerslikId, EtkiOrani) VALUES
(1, N'Vize',  '2026-11-10', '10:00', 1, 40),
(1, N'Final', '2027-01-05', '10:00', 3, 60),
(2, N'Vize',  '2026-11-12', '14:00', 2, 40),
(3, N'Vize',  '2026-11-14', '11:00', 1, 40);
GO

INSERT INTO dbo.Notlar (OgrenciDersKayitId, SinavId, Puan) VALUES
(1, 1, 88.50),
(2, 3, 92.00),
(5, 1, 84.00),
(6, 3, 95.00);
GO

INSERT INTO dbo.Devamsizliklar (OgrenciDersKayitId, Tarih, SaatSayisi, MazeretliMi, Aciklama) VALUES
(1, '2026-10-05', 2, 0, N'Sabah dersine katılım sağlanmadı'),
(2, '2026-10-13', 4, 1, N'Sağlık raporu sunuldu'),
(6, '2026-11-03', 2, 0, N'Geç kalma nedeniyle yok yazıldı');
GO

INSERT INTO dbo.Duyurular (Baslik, Icerik, YayinlayanKullaniciId, HedefRolId, AktifMi) VALUES
(N'2026-2027 Güz Dönemi Vize Takvimi Yayınlandı', N'Tüm bölümlerin vize sınav tarihleri ve derslik bilgileri sisteme tanımlanmıştır.', 1, NULL, 1),
(N'Veri Tabanı Proje Teslimi Hakkında', N'OkulYonetimDB ilişkisel veritabanı projelerinin son teslim tarihi duyurulmuştur.', 4, 3, 1);
GO
