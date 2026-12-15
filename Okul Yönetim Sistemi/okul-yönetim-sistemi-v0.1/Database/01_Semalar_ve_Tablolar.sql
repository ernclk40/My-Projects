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
