-- ============================================================================
-- PROJE: OkulYonetimDB (15 Tablolu Iliskisel Veritabani Mimarisi)
-- DOSYA: 01_Semalar_ve_Tablolar.sql
-- SURUM: v3.1 (Hatasiz Temiz Kurulum)
-- HEDEF SUNUCU: SQL Server / LocalDB ((localdb)\MSSQLLocalDB)
-- ============================================================================

USE master;
GO

IF DB_ID(N'OkulYonetimDB') IS NOT NULL
BEGIN
    ALTER DATABASE OkulYonetimDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE OkulYonetimDB;
END
GO

CREATE DATABASE OkulYonetimDB;
GO

USE OkulYonetimDB;
GO

-- 1. ROLLER TABLOSU
CREATE TABLE dbo.Roller (
    Id INT IDENTITY(1,1) NOT NULL,
    RolAdi NVARCHAR(50) NOT NULL,
    Aciklama NVARCHAR(200) NULL,
    OlusturmaTarihi DATETIME2 NOT NULL CONSTRAINT DF_Roller_OlusturmaTarihi DEFAULT SYSDATETIME(),
    CONSTRAINT PK_Roller PRIMARY KEY (Id),
    CONSTRAINT UQ_Roller_RolAdi UNIQUE (RolAdi)
);
GO

-- 2. KULLANICILAR TABLOSU
CREATE TABLE dbo.Kullanicilar (
    Id INT IDENTITY(1,1) NOT NULL,
    KullaniciAdi NVARCHAR(50) NOT NULL,
    SifreHash NVARCHAR(256) NOT NULL,
    Eposta NVARCHAR(100) NOT NULL,
    RolId INT NOT NULL,
    AktifMi BIT NOT NULL CONSTRAINT DF_Kullanicilar_AktifMi DEFAULT 1,
    SonGirisTarihi DATETIME2 NULL,
    OlusturmaTarihi DATETIME2 NOT NULL CONSTRAINT DF_Kullanicilar_OlusturmaTarihi DEFAULT SYSDATETIME(),
    CONSTRAINT PK_Kullanicilar PRIMARY KEY (Id),
    CONSTRAINT UQ_Kullanicilar_KullaniciAdi UNIQUE (KullaniciAdi),
    CONSTRAINT UQ_Kullanicilar_Eposta UNIQUE (Eposta),
    CONSTRAINT FK_Kullanicilar_Roller FOREIGN KEY (RolId) REFERENCES dbo.Roller(Id)
);
GO

-- 3. BOLUMLER TABLOSU
CREATE TABLE dbo.Bolumler (
    Id INT IDENTITY(1,1) NOT NULL,
    BolumKodu NVARCHAR(20) NOT NULL,
    BolumAdi NVARCHAR(120) NOT NULL,
    FakulteAdi NVARCHAR(120) NOT NULL,
    AktifMi BIT NOT NULL CONSTRAINT DF_Bolumler_AktifMi DEFAULT 1,
    CONSTRAINT PK_Bolumler PRIMARY KEY (Id),
    CONSTRAINT UQ_Bolumler_BolumKodu UNIQUE (BolumKodu),
    CONSTRAINT UQ_Bolumler_BolumAdi UNIQUE (BolumAdi)
);
GO

-- 4. DONEMLER TABLOSU
CREATE TABLE dbo.Donemler (
    Id INT IDENTITY(1,1) NOT NULL,
    DonemAdi NVARCHAR(60) NOT NULL,
    BaslangicTarihi DATE NOT NULL,
    BitisTarihi DATE NOT NULL,
    AktifMi BIT NOT NULL CONSTRAINT DF_Donemler_AktifMi DEFAULT 0,
    CONSTRAINT PK_Donemler PRIMARY KEY (Id),
    CONSTRAINT UQ_Donemler_DonemAdi UNIQUE (DonemAdi),
    CONSTRAINT CK_Donemler_Tarih CHECK (BitisTarihi > BaslangicTarihi)
);
GO

-- 5. OGRETMENLER TABLOSU
CREATE TABLE dbo.Ogretmenler (
    Id INT IDENTITY(1,1) NOT NULL,
    KullaniciId INT NULL,
    BolumId INT NOT NULL,
    Unvan NVARCHAR(50) NOT NULL,
    Ad NVARCHAR(60) NOT NULL,
    Soyad NVARCHAR(60) NOT NULL,
    TCKN CHAR(11) NOT NULL,
    Telefon NVARCHAR(20) NULL,
    Brans NVARCHAR(120) NOT NULL,
    HaftalikDersSaati INT NOT NULL CONSTRAINT DF_Ogretmenler_Saat DEFAULT 12,
    CONSTRAINT PK_Ogretmenler PRIMARY KEY (Id),
    CONSTRAINT UQ_Ogretmenler_TCKN UNIQUE (TCKN),
    CONSTRAINT CK_Ogretmenler_TCKN CHECK (LEN(TCKN) = 11 AND TCKN NOT LIKE '%[^0-9]%'),
    CONSTRAINT CK_Ogretmenler_Saat CHECK (HaftalikDersSaati BETWEEN 0 AND 40),
    CONSTRAINT FK_Ogretmenler_Kullanicilar FOREIGN KEY (KullaniciId) REFERENCES dbo.Kullanicilar(Id),
    CONSTRAINT FK_Ogretmenler_Bolumler FOREIGN KEY (BolumId) REFERENCES dbo.Bolumler(Id)
);
GO

-- 6. OGRENCILER TABLOSU
CREATE TABLE dbo.Ogrenciler (
    Id INT IDENTITY(1,1) NOT NULL,
    KullaniciId INT NULL,
    OgrenciNo NVARCHAR(20) NOT NULL,
    Ad NVARCHAR(60) NOT NULL,
    Soyad NVARCHAR(60) NOT NULL,
    TCKN CHAR(11) NOT NULL,
    Telefon NVARCHAR(20) NULL,
    BolumId INT NOT NULL,
    DanismanId INT NULL,
    SinifDuzeyi TINYINT NOT NULL CONSTRAINT DF_Ogrenciler_Sinif DEFAULT 1,
    AktifMi BIT NOT NULL CONSTRAINT DF_Ogrenciler_AktifMi DEFAULT 1,
    KayitTarihi DATE NOT NULL CONSTRAINT DF_Ogrenciler_KayitTarihi DEFAULT CAST(GETDATE() AS DATE),
    CONSTRAINT PK_Ogrenciler PRIMARY KEY (Id),
    CONSTRAINT UQ_Ogrenciler_OgrenciNo UNIQUE (OgrenciNo),
    CONSTRAINT UQ_Ogrenciler_TCKN UNIQUE (TCKN),
    CONSTRAINT CK_Ogrenciler_TCKN CHECK (LEN(TCKN) = 11 AND TCKN NOT LIKE '%[^0-9]%'),
    CONSTRAINT CK_Ogrenciler_Sinif CHECK (SinifDuzeyi BETWEEN 1 AND 4),
    CONSTRAINT FK_Ogrenciler_Kullanicilar FOREIGN KEY (KullaniciId) REFERENCES dbo.Kullanicilar(Id),
    CONSTRAINT FK_Ogrenciler_Bolumler FOREIGN KEY (BolumId) REFERENCES dbo.Bolumler(Id),
    CONSTRAINT FK_Ogrenciler_Danisman FOREIGN KEY (DanismanId) REFERENCES dbo.Ogretmenler(Id)
);
GO

-- 7. DERSLIKLER TABLOSU
CREATE TABLE dbo.Derslikler (
    Id INT IDENTITY(1,1) NOT NULL,
    DerslikKodu NVARCHAR(20) NOT NULL,
    BlokAdi NVARCHAR(50) NOT NULL,
    Kapasite INT NOT NULL,
    DerslikTipi NVARCHAR(60) NOT NULL,
    CONSTRAINT PK_Derslikler PRIMARY KEY (Id),
    CONSTRAINT UQ_Derslikler_Kod UNIQUE (DerslikKodu),
    CONSTRAINT CK_Derslikler_Kapasite CHECK (Kapasite > 0)
);
GO

-- 8. DERSLER TABLOSU
CREATE TABLE dbo.Dersler (
    Id INT IDENTITY(1,1) NOT NULL,
    DersKodu NVARCHAR(20) NOT NULL,
    DersAdi NVARCHAR(120) NOT NULL,
    BolumId INT NOT NULL,
    Akts TINYINT NOT NULL,
    Kontenjan INT NOT NULL,
    HaftalikSaat TINYINT NOT NULL,
    OgretmenId INT NOT NULL,
    DonemId INT NOT NULL,
    CONSTRAINT PK_Dersler PRIMARY KEY (Id),
    CONSTRAINT UQ_Dersler_Kod_Donem UNIQUE (DersKodu, DonemId),
    CONSTRAINT CK_Dersler_Akts CHECK (Akts BETWEEN 1 AND 30),
    CONSTRAINT CK_Dersler_Kontenjan CHECK (Kontenjan > 0),
    CONSTRAINT CK_Dersler_Saat CHECK (HaftalikSaat BETWEEN 1 AND 12),
    CONSTRAINT FK_Dersler_Bolumler FOREIGN KEY (BolumId) REFERENCES dbo.Bolumler(Id),
    CONSTRAINT FK_Dersler_Ogretmenler FOREIGN KEY (OgretmenId) REFERENCES dbo.Ogretmenler(Id),
    CONSTRAINT FK_Dersler_Donemler FOREIGN KEY (DonemId) REFERENCES dbo.Donemler(Id)
);
GO

-- 9. DERS PROGRAMI TABLOSU
CREATE TABLE dbo.DersProgrami (
    Id INT IDENTITY(1,1) NOT NULL,
    DersId INT NOT NULL,
    DerslikId INT NOT NULL,
    Gun NVARCHAR(20) NOT NULL,
    BaslangicSaati TIME(0) NOT NULL,
    BitisSaati TIME(0) NOT NULL,
    CONSTRAINT PK_DersProgrami PRIMARY KEY (Id),
    CONSTRAINT CK_DersProgrami_Gun CHECK (Gun IN (N'Pazartesi', N'Salı', N'Çarşamba', N'Perşembe', N'Cuma', N'Cumartesi')),
    CONSTRAINT CK_DersProgrami_Saat CHECK (BitisSaati > BaslangicSaati),
    CONSTRAINT FK_DersProgrami_Dersler FOREIGN KEY (DersId) REFERENCES dbo.Dersler(Id),
    CONSTRAINT FK_DersProgrami_Derslikler FOREIGN KEY (DerslikId) REFERENCES dbo.Derslikler(Id)
);
GO

-- 10. OGRENCI DERS KAYITLARI TABLOSU
CREATE TABLE dbo.OgrenciDersKayitlari (
    Id INT IDENTITY(1,1) NOT NULL,
    OgrenciId INT NOT NULL,
    DersId INT NOT NULL,
    KayitTarihi DATETIME2 NOT NULL CONSTRAINT DF_Kayit_Tarih DEFAULT SYSDATETIME(),
    Durum NVARCHAR(30) NOT NULL CONSTRAINT DF_Kayit_Durum DEFAULT N'Onaylandı',
    CONSTRAINT PK_OgrenciDersKayitlari PRIMARY KEY (Id),
    CONSTRAINT UQ_Ogrenci_Ders UNIQUE (OgrenciId, DersId),
    CONSTRAINT CK_Kayit_Durum CHECK (Durum IN (N'Beklemede', N'Onaylandı', N'Bırakıldı')),
    CONSTRAINT FK_Kayit_Ogrenciler FOREIGN KEY (OgrenciId) REFERENCES dbo.Ogrenciler(Id),
    CONSTRAINT FK_Kayit_Dersler FOREIGN KEY (DersId) REFERENCES dbo.Dersler(Id)
);
GO

-- 11. SINAVLAR TABLOSU
CREATE TABLE dbo.Sinavlar (
    Id INT IDENTITY(1,1) NOT NULL,
    DersId INT NOT NULL,
    SinavTuru NVARCHAR(30) NOT NULL,
    SinavTarihi DATE NOT NULL,
    BaslangicSaati TIME(0) NOT NULL,
    DerslikId INT NOT NULL,
    EtkiOrani TINYINT NOT NULL,
    CONSTRAINT PK_Sinavlar PRIMARY KEY (Id),
    CONSTRAINT CK_Sinavlar_Tur CHECK (SinavTuru IN (N'Vize', N'Final', N'Bütünleme', N'Quiz', N'Proje')),
    CONSTRAINT CK_Sinavlar_Oran CHECK (EtkiOrani BETWEEN 1 AND 100),
    CONSTRAINT FK_Sinav_Dersler FOREIGN KEY (DersId) REFERENCES dbo.Dersler(Id),
    CONSTRAINT FK_Sinav_Derslikler FOREIGN KEY (DerslikId) REFERENCES dbo.Derslikler(Id)
);
GO

-- 12. NOTLAR TABLOSU
CREATE TABLE dbo.Notlar (
    Id INT IDENTITY(1,1) NOT NULL,
    OgrenciDersKayitId INT NOT NULL,
    SinavId INT NOT NULL,
    Puan DECIMAL(5,2) NOT NULL,
    HarfNotu CHAR(2) NULL,
    GectiMi BIT NULL,
    GirisTarihi DATETIME2 NOT NULL CONSTRAINT DF_Notlar_GirisTarihi DEFAULT SYSDATETIME(),
    CONSTRAINT PK_Notlar PRIMARY KEY (Id),
    CONSTRAINT UQ_Notlar_Kayit_Sinav UNIQUE (OgrenciDersKayitId, SinavId),
    CONSTRAINT CK_Notlar_Puan CHECK (Puan BETWEEN 0 AND 100),
    CONSTRAINT FK_Notlar_Kayit FOREIGN KEY (OgrenciDersKayitId) REFERENCES dbo.OgrenciDersKayitlari(Id),
    CONSTRAINT FK_Notlar_Sinavlar FOREIGN KEY (SinavId) REFERENCES dbo.Sinavlar(Id)
);
GO

-- 13. DEVAMSIZLIKLAR TABLOSU
CREATE TABLE dbo.Devamsizliklar (
    Id INT IDENTITY(1,1) NOT NULL,
    OgrenciDersKayitId INT NOT NULL,
    Tarih DATE NOT NULL,
    SaatSayisi TINYINT NOT NULL,
    MazeretliMi BIT NOT NULL CONSTRAINT DF_Devamsizlik_Mazeret DEFAULT 0,
    Aciklama NVARCHAR(200) NULL,
    CONSTRAINT PK_Devamsizliklar PRIMARY KEY (Id),
    CONSTRAINT CK_Devamsizlik_Saat CHECK (SaatSayisi BETWEEN 1 AND 12),
    CONSTRAINT FK_Devamsizlik_Kayit FOREIGN KEY (OgrenciDersKayitId) REFERENCES dbo.OgrenciDersKayitlari(Id)
);
GO

-- 14. DUYURULAR TABLOSU
CREATE TABLE dbo.Duyurular (
    Id INT IDENTITY(1,1) NOT NULL,
    Baslik NVARCHAR(150) NOT NULL,
    Icerik NVARCHAR(MAX) NOT NULL,
    YayinlayanKullaniciId INT NOT NULL,
    HedefRolId INT NULL,
    YayinTarihi DATETIME2 NOT NULL CONSTRAINT DF_Duyurular_Tarih DEFAULT SYSDATETIME(),
    AktifMi BIT NOT NULL CONSTRAINT DF_Duyurular_Aktif DEFAULT 1,
    CONSTRAINT PK_Duyurular PRIMARY KEY (Id),
    CONSTRAINT FK_Duyurular_Kullanici FOREIGN KEY (YayinlayanKullaniciId) REFERENCES dbo.Kullanicilar(Id),
    CONSTRAINT FK_Duyurular_Rol FOREIGN KEY (HedefRolId) REFERENCES dbo.Roller(Id)
);
GO

-- 15. SISTEM LOGLARI TABLOSU
CREATE TABLE dbo.SistemLoglari (
    Id INT IDENTITY(1,1) NOT NULL,
    TabloAdi NVARCHAR(60) NOT NULL,
    IslemTuru NVARCHAR(20) NOT NULL,
    KayitId INT NULL,
    Aciklama NVARCHAR(300) NOT NULL,
    IslemTarihi DATETIME2 NOT NULL CONSTRAINT DF_Log_Tarih DEFAULT SYSDATETIME(),
    CONSTRAINT PK_SistemLoglari PRIMARY KEY (Id)
);
GO

-- ============================================================================
-- PROJE: OkulYonetimDB
-- DOSYA: 02_View_Trigger_Procedure.sql
-- ACIKLAMA: Raporlama View'lari, Otomasyon Trigger'lari ve Stored Procedure'ler
-- ============================================================================


CREATE OR ALTER VIEW dbo.vw_OgrenciTranskript
AS
SELECT 
    o.OgrenciNo,
    o.Ad + N' ' + o.Soyad AS OgrenciAdSoyad,
    b.BolumAdi,
    dn.DonemAdi,
    d.DersKodu,
    d.DersAdi,
    d.Akts,
    s.SinavTuru,
    s.EtkiOrani,
    n.Puan,
    n.HarfNotu,
    CASE WHEN n.GectiMi = 1 THEN N'Geçti' ELSE N'Kaldı' END AS Durum
FROM dbo.Notlar n
INNER JOIN dbo.OgrenciDersKayitlari odk ON n.OgrenciDersKayitId = odk.Id
INNER JOIN dbo.Ogrenciler o ON odk.OgrenciId = o.Id
INNER JOIN dbo.Dersler d ON odk.DersId = d.Id
INNER JOIN dbo.Bolumler b ON d.BolumId = b.Id
INNER JOIN dbo.Donemler dn ON d.DonemId = dn.Id
INNER JOIN dbo.Sinavlar s ON n.SinavId = s.Id;
GO

CREATE OR ALTER VIEW dbo.vw_DersProgramiDetay
AS
SELECT 
    dp.Id AS ProgramId,
    dn.DonemAdi,
    b.BolumAdi,
    dp.Gun,
    CONVERT(VARCHAR(5), dp.BaslangicSaati, 108) + N' - ' + CONVERT(VARCHAR(5), dp.BitisSaati, 108) AS SaatAraligi,
    d.DersKodu,
    d.DersAdi,
    og.Unvan + N' ' + og.Ad + N' ' + og.Soyad AS OgretimElemani,
    dl.DerslikKodu,
    dl.BlokAdi
FROM dbo.DersProgrami dp
INNER JOIN dbo.Dersler d ON dp.DersId = d.Id
INNER JOIN dbo.Donemler dn ON d.DonemId = dn.Id
INNER JOIN dbo.Bolumler b ON d.BolumId = b.Id
INNER JOIN dbo.Ogretmenler og ON d.OgretmenId = og.Id
INNER JOIN dbo.Derslikler dl ON dp.DerslikId = dl.Id;
GO

CREATE OR ALTER VIEW dbo.vw_DevamsizlikOzet
AS
SELECT 
    o.OgrenciNo,
    o.Ad + N' ' + o.Soyad AS OgrenciAdSoyad,
    d.DersKodu,
    d.DersAdi,
    d.HaftalikSaat,
    ISNULL(SUM(dv.SaatSayisi), 0) AS ToplamDevamsizlikSaati,
    ISNULL(SUM(CASE WHEN dv.MazeretliMi = 1 THEN dv.SaatSayisi ELSE 0 END), 0) AS MazeretliSaat,
    ISNULL(SUM(CASE WHEN dv.MazeretliMi = 0 THEN dv.SaatSayisi ELSE 0 END), 0) AS MazeretsizSaat
FROM dbo.OgrenciDersKayitlari odk
INNER JOIN dbo.Ogrenciler o ON odk.OgrenciId = o.Id
INNER JOIN dbo.Dersler d ON odk.DersId = d.Id
LEFT JOIN dbo.Devamsizliklar dv ON dv.OgrenciDersKayitId = odk.Id
GROUP BY o.OgrenciNo, o.Ad, o.Soyad, d.DersKodu, d.DersAdi, d.HaftalikSaat;
GO

CREATE OR ALTER TRIGGER dbo.trg_Notlar_HarfNotuVeLog
ON dbo.Notlar
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE n
    SET 
        HarfNotu = CASE 
            WHEN i.Puan >= 90 THEN 'AA'
            WHEN i.Puan >= 85 THEN 'BA'
            WHEN i.Puan >= 80 THEN 'BB'
            WHEN i.Puan >= 75 THEN 'CB'
            WHEN i.Puan >= 70 THEN 'CC'
            WHEN i.Puan >= 60 THEN 'DC'
            WHEN i.Puan >= 50 THEN 'DD'
            ELSE 'FF'
        END,
        GectiMi = CASE WHEN i.Puan >= 50 THEN 1 ELSE 0 END
    FROM dbo.Notlar n
    INNER JOIN inserted i ON n.Id = i.Id;

    INSERT INTO dbo.SistemLoglari (TabloAdi, IslemTuru, KayitId, Aciklama)
    SELECT 
        N'Notlar',
        N'INSERT/UPDATE',
        i.Id,
        N'Not kaydı işlendi. Puan: ' + CAST(i.Puan AS NVARCHAR(10))
    FROM inserted i;
END;
GO

CREATE OR ALTER TRIGGER dbo.trg_OgrenciDersKayit_KontenjanKontrol
ON dbo.OgrenciDersKayitlari
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM dbo.Dersler d
        INNER JOIN (SELECT DISTINCT DersId FROM inserted) ins ON d.Id = ins.DersId
        WHERE (
            SELECT COUNT(*) 
            FROM dbo.OgrenciDersKayitlari odk 
            WHERE odk.DersId = d.Id AND odk.Durum = N'Onaylandı'
        ) > d.Kontenjan
    )
    BEGIN
        RAISERROR(N'Ders kontenjanı dolu olduğu için öğrenci kaydı tamamlanamadı!', 16, 1);
        ROLLBACK TRANSACTION;
        RETURN;
    END

    INSERT INTO dbo.SistemLoglari (TabloAdi, IslemTuru, KayitId, Aciklama)
    SELECT 
        N'OgrenciDersKayitlari',
        N'INSERT',
        i.Id,
        N'Öğrenci ID ' + CAST(i.OgrenciId AS NVARCHAR(10)) + N', Ders ID ' + CAST(i.DersId AS NVARCHAR(10)) + N' dersine kaydedildi.'
    FROM inserted i;
END;
GO

CREATE OR ALTER TRIGGER dbo.trg_Devamsizlik_Log
ON dbo.Devamsizliklar
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.SistemLoglari (TabloAdi, IslemTuru, KayitId, Aciklama)
    SELECT 
        N'Devamsizliklar',
        N'INSERT',
        i.Id,
        N'Kayıt ID ' + CAST(i.OgrenciDersKayitId AS NVARCHAR(10)) + N' için ' + CAST(i.SaatSayisi AS NVARCHAR(5)) + N' saat devamsızlık eklendi.'
    FROM inserted i;
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_OgrenciDersKaydiYap
    @OgrenciId INT,
    @DersId INT
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM dbo.OgrenciDersKayitlari WHERE OgrenciId = @OgrenciId AND DersId = @DersId)
    BEGIN
        RAISERROR(N'Bu öğrenci seçilen derse zaten kayıtlı!', 16, 1);
        RETURN;
    END

    INSERT INTO dbo.OgrenciDersKayitlari (OgrenciId, DersId, Durum)
    VALUES (@OgrenciId, @DersId, N'Onaylandı');
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_OgrenciKarneGetir
    @OgrenciNo NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT * FROM dbo.vw_OgrenciTranskript WHERE OgrenciNo = @OgrenciNo;
    SELECT * FROM dbo.vw_DevamsizlikOzet WHERE OgrenciNo = @OgrenciNo;
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_SinavTakvimiListele
    @DonemId INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        s.Id AS SinavId,
        d.DersKodu,
        d.DersAdi,
        s.SinavTuru,
        s.SinavTarihi,
        CONVERT(VARCHAR(5), s.BaslangicSaati, 108) AS BaslangicSaati,
        dl.DerslikKodu,
        dl.BlokAdi,
        s.EtkiOrani,
        og.Unvan + N' ' + og.Ad + N' ' + og.Soyad AS DersSorumlusu
    FROM dbo.Sinavlar s
    INNER JOIN dbo.Dersler d ON s.DersId = d.Id
    INNER JOIN dbo.Derslikler dl ON s.DerslikId = dl.Id
    INNER JOIN dbo.Ogretmenler og ON d.OgretmenId = og.Id
    WHERE d.DonemId = @DonemId
    ORDER BY s.SinavTarihi, s.BaslangicSaati;
END;
GO

-- ============================================================================
-- PROJE: OkulYonetimDB
-- DOSYA: 03_Ornek_Veriler.sql
-- ACIKLAMA: Foreign Key sirasina %100 uyumlu baslangic verileri
-- ============================================================================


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
