USE master;
GO
IF DB_ID('KampusV02') IS NULL EXEC('CREATE DATABASE KampusV02');
GO
USE KampusV02;
GO
SET XACT_ABORT ON;
IF OBJECT_ID('dbo.Roller') IS NOT NULL RETURN;
BEGIN TRANSACTION;
CREATE TABLE Roller(Id int PRIMARY KEY, Ad nvarchar(40) UNIQUE NOT NULL);
CREATE TABLE Kullanicilar(Id int IDENTITY PRIMARY KEY, Hesap nvarchar(60) UNIQUE NOT NULL,
 AdSoyad nvarchar(100) NOT NULL, RolId int NOT NULL REFERENCES Roller, SifreHash nvarchar(512) NULL);
CREATE TABLE Fakulteler(Id int IDENTITY PRIMARY KEY, Ad nvarchar(120) UNIQUE NOT NULL);
CREATE TABLE Bolumler(Id int IDENTITY PRIMARY KEY, Ad nvarchar(120) NOT NULL, FakulteId int NOT NULL REFERENCES Fakulteler, UNIQUE(FakulteId,Ad));
CREATE TABLE AkademikYillar(Id int IDENTITY PRIMARY KEY, Ad char(9) UNIQUE NOT NULL);
CREATE TABLE Donemler(Id int IDENTITY PRIMARY KEY, YilId int NOT NULL REFERENCES AkademikYillar, Ad nvarchar(20) NOT NULL, UNIQUE(YilId,Ad));
CREATE TABLE OgretimElemanlari(Id int PRIMARY KEY REFERENCES Kullanicilar, BolumId int NOT NULL REFERENCES Bolumler);
CREATE TABLE Ogrenciler(Id int PRIMARY KEY REFERENCES Kullanicilar, Numara varchar(20) UNIQUE NOT NULL,
 BolumId int NOT NULL REFERENCES Bolumler, DanismanId int NULL REFERENCES OgretimElemanlari);
CREATE TABLE Derslikler(Id int IDENTITY PRIMARY KEY, Ad nvarchar(50) UNIQUE NOT NULL, Kapasite int NOT NULL CHECK(Kapasite>0));
CREATE TABLE Dersler(Id int IDENTITY PRIMARY KEY, Kod nvarchar(20) NOT NULL, Ad nvarchar(100) NOT NULL,
 BolumId int NOT NULL REFERENCES Bolumler, DonemId int NOT NULL REFERENCES Donemler,
 HocaId int NOT NULL REFERENCES OgretimElemanlari, AKTS int NOT NULL CHECK(AKTS BETWEEN 1 AND 30),
 UNIQUE(Kod,DonemId,HocaId));
CREATE TABLE DersProgrami(Id int IDENTITY PRIMARY KEY, DersId int NOT NULL REFERENCES Dersler,
 DerslikId int NOT NULL REFERENCES Derslikler, Gun int NOT NULL CHECK(Gun BETWEEN 1 AND 7),
 Baslangic time(0) NOT NULL, Bitis time(0) NOT NULL, CHECK(Bitis>Baslangic), UNIQUE(DersId,Gun,Baslangic));
CREATE TABLE DersKayitlari(OgrenciId int REFERENCES Ogrenciler, DersId int REFERENCES Dersler, PRIMARY KEY(OgrenciId,DersId));
CREATE TABLE Sinavlar(Id int IDENTITY PRIMARY KEY, DersId int NOT NULL REFERENCES Dersler,
 Tur nvarchar(40) NOT NULL, Tarih datetime2 NOT NULL, UNIQUE(Id,DersId), UNIQUE(DersId,Tur));
CREATE TABLE Notlar(SinavId int, OgrenciId int, DersId int NOT NULL, Puan decimal(5,2) NOT NULL CHECK(Puan BETWEEN 0 AND 100),
 PRIMARY KEY(SinavId,OgrenciId), FOREIGN KEY(SinavId,DersId) REFERENCES Sinavlar(Id,DersId),
 FOREIGN KEY(OgrenciId,DersId) REFERENCES DersKayitlari);
CREATE TABLE Devamsizliklar(OgrenciId int, DersId int, Tarih date, Saat int NOT NULL CHECK(Saat BETWEEN 1 AND 12),
 PRIMARY KEY(OgrenciId,DersId,Tarih), FOREIGN KEY(OgrenciId,DersId) REFERENCES DersKayitlari);
CREATE TABLE Duyurular(Id int IDENTITY PRIMARY KEY, YazarId int NOT NULL REFERENCES Kullanicilar,
 Baslik nvarchar(120) NOT NULL, Icerik nvarchar(1500) NOT NULL, Tarih datetime2 NOT NULL DEFAULT SYSDATETIME());
CREATE TABLE SistemLoglari(Id int IDENTITY PRIMARY KEY, KullaniciId int NOT NULL REFERENCES Kullanicilar,
 Islem nvarchar(250) NOT NULL, Tarih datetime2 NOT NULL DEFAULT SYSDATETIME());

INSERT Roller VALUES(1,'Admin'),(2,N'Öğretim Görevlisi'),(3,N'Öğrenci');
INSERT Kullanicilar(Hesap,AdSoyad,RolId) VALUES ('admin',N'Ece Deniz',1),('hoca',N'Selin Kaya',2),('ogrenci',N'Arda Yılmaz',3),('2026002',N'İpek Can',3);
INSERT Fakulteler VALUES(N'Mühendislik Fakültesi');
INSERT Bolumler VALUES(N'Bilgisayar Mühendisliği',1);
INSERT AkademikYillar VALUES('2026-2027');
INSERT Donemler VALUES(1,N'Güz'),(1,N'Bahar');
INSERT OgretimElemanlari VALUES(2,1);
INSERT Ogrenciler VALUES(3,'2026001',1,2),(4,'2026002',1,2);
INSERT Derslikler VALUES('B-204',48),('Lab 03',30);
INSERT Dersler VALUES('BLM301',N'Veritabanı Sistemleri',1,1,2,6),('BLM303',N'Web Programlama',1,1,2,5),('BLM305',N'Bilgisayar Ağları',1,1,2,4);
INSERT DersProgrami VALUES(1,1,1,'09:00','11:00'),(2,2,3,'13:00','16:00'),(3,1,4,'10:00','12:00');
INSERT DersKayitlari VALUES(3,1),(3,2),(4,1),(4,3);
INSERT Sinavlar VALUES(1,'Vize',DATETIMEFROMPARTS(2026,11,16,9,0,0,0)),(2,'Vize',DATETIMEFROMPARTS(2026,11,18,13,0,0,0)),(1,'Final',DATETIMEFROMPARTS(2027,1,11,9,0,0,0));
INSERT Notlar VALUES(1,3,1,86),(2,3,2,92),(1,4,1,78);
INSERT Devamsizliklar VALUES(3,1,'20261102',2);
INSERT Duyurular(YazarId,Baslik,Icerik) VALUES(1,N'Final takvimi',N'Sınav tarihlerini derslerinizin detay sayfasından takip edebilirsiniz.'),(2,N'Web Programlama',N'Çarşamba günü proje sunumları Lab 03’te yapılacak.');
COMMIT;
