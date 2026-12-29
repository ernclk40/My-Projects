USE master;
GO
IF DB_ID('KampusMarmara03') IS NULL EXEC('CREATE DATABASE KampusMarmara03');
GO
USE KampusMarmara03;
GO
SET XACT_ABORT ON;
IF OBJECT_ID('dbo.Roller') IS NOT NULL RETURN;
BEGIN TRANSACTION;
CREATE TABLE Roller(Id int PRIMARY KEY, Ad nvarchar(40) UNIQUE NOT NULL);
CREATE TABLE Kullanicilar(Id int IDENTITY PRIMARY KEY, Hesap nvarchar(60) UNIQUE NOT NULL,
 AdSoyad nvarchar(100) NOT NULL, RolId int NOT NULL REFERENCES Roller, SifreHash nvarchar(512) NULL);
CREATE TABLE Fakulteler(Id int IDENTITY PRIMARY KEY, Ad nvarchar(120) UNIQUE NOT NULL);
CREATE TABLE Bolumler(Id int IDENTITY PRIMARY KEY, Ad nvarchar(120) NOT NULL, FakulteId int NOT NULL REFERENCES Fakulteler, Sure int NOT NULL DEFAULT 4 CHECK(Sure BETWEEN 2 AND 6), UNIQUE(FakulteId,Ad));
CREATE TABLE Siniflar(Id int IDENTITY PRIMARY KEY,BolumId int NOT NULL REFERENCES Bolumler,Seviye int NOT NULL,UNIQUE(BolumId,Seviye),UNIQUE(Id,BolumId));
CREATE TABLE AkademikYillar(Id int IDENTITY PRIMARY KEY, Ad char(9) UNIQUE NOT NULL);
CREATE TABLE Donemler(Id int IDENTITY PRIMARY KEY, YilId int NOT NULL REFERENCES AkademikYillar, Ad nvarchar(20) NOT NULL, UNIQUE(YilId,Ad));
CREATE TABLE OgretimElemanlari(Id int PRIMARY KEY REFERENCES Kullanicilar, BolumId int NOT NULL REFERENCES Bolumler);
CREATE TABLE Ogrenciler(Id int PRIMARY KEY REFERENCES Kullanicilar, Numara varchar(20) UNIQUE NOT NULL,
 BolumId int NOT NULL REFERENCES Bolumler, DanismanId int NULL REFERENCES OgretimElemanlari,SinifId int NOT NULL,FOREIGN KEY(SinifId,BolumId) REFERENCES Siniflar(Id,BolumId));
CREATE TABLE Derslikler(Id int IDENTITY PRIMARY KEY, Ad nvarchar(50) UNIQUE NOT NULL, Kapasite int NOT NULL CHECK(Kapasite>0));
CREATE TABLE Dersler(Id int IDENTITY PRIMARY KEY, Kod nvarchar(20) NOT NULL, Ad nvarchar(100) NOT NULL,
 BolumId int NOT NULL REFERENCES Bolumler, DonemId int NOT NULL REFERENCES Donemler,
 HocaId int NOT NULL REFERENCES OgretimElemanlari, AKTS int NOT NULL CHECK(AKTS BETWEEN 1 AND 30),
 SinifId int NOT NULL,Secmeli bit NOT NULL,Yariyil int NOT NULL,
 FOREIGN KEY(SinifId,BolumId) REFERENCES Siniflar(Id,BolumId), UNIQUE(Kod,DonemId,HocaId));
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
CREATE TABLE AkademikTakvim(Id int IDENTITY PRIMARY KEY, Ad nvarchar(120) NOT NULL, Baslangic date NOT NULL, Bitis date NOT NULL, CHECK(Bitis>=Baslangic));
CREATE TABLE DersTalepleri(OgrenciId int REFERENCES Ogrenciler, DersId int REFERENCES Dersler,
 Durum tinyint NOT NULL DEFAULT 0 CHECK(Durum BETWEEN 0 AND 2), PRIMARY KEY(OgrenciId,DersId));
INSERT AkademikTakvim VALUES
(N'Güz · Ders kaydı','20260921','20260927'),(N'Güz · Dersler','20260928','20270103'),
(N'Güz · Ekleme ve çıkarma','20261012','20261016'),(N'Güz · Ara sınavlar','20261116','20261122'),
(N'Güz · Final sınavları','20270104','20270117'),(N'Güz · Bütünlemeler','20270118','20270124'),
(N'Bahar · Ders kaydı','20270118','20270129'),(N'Bahar · Dersler','20270125','20270502'),
(N'Bahar · Ekleme ve çıkarma','20270208','20270212'),(N'Bahar · Final sınavları','20270503','20270515'),
(N'Bahar · Bütünlemeler','20270524','20270530');
DECLARE @f int=1;
INSERT Fakulteler VALUES(N'Atatürk Eğitim Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Almanca Öğretmenliği',@f,4),
(N'Bilgisayar ve Öğretim Teknolojileri Öğretmenliği',@f,4),
(N'Biyoloji Öğretmenliği',@f,4),
(N'Coğrafya Öğretmenliği',@f,4),
(N'Din Kültürü ve Ahlak Bilgisi Öğretmenliği',@f,4),
(N'Fen Bilgisi Öğretmenliği',@f,4),
(N'Fizik Öğretmenliği',@f,4),
(N'Fransızca Öğretmenliği',@f,4),
(N'Halk Eğitimi',@f,4),
(N'İlköğretim Matematik Öğretmenliği',@f,4),
(N'İngilizce Öğretmenliği',@f,4),
(N'Kimya Öğretmenliği',@f,4),
(N'Matematik Öğretmenliği',@f,4),
(N'Müzik Öğretmenliği',@f,4),
(N'Okul Öncesi Öğretmenliği',@f,4),
(N'Özel Eğitim Öğretmenliği',@f,4),
(N'Rehberlik ve Psikolojik Danışmanlık',@f,4),
(N'Resim-İş Öğretmenliği',@f,4),
(N'Sınıf Öğretmenliği',@f,4),
(N'Sosyal Bilgiler Öğretmenliği',@f,4),
(N'Tarih Öğretmenliği',@f,4),
(N'Türk Dili ve Edebiyatı Öğretmenliği',@f,4),
(N'Türkçe Öğretmenliği',@f,4),
(N'Zihin Engelliler Öğretmenliği',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Diş Hekimliği Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Diş Hekimliği',@f,5);
SET @f+=1;
INSERT Fakulteler VALUES(N'Eczacılık Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Eczacılık',@f,5);
SET @f+=1;
INSERT Fakulteler VALUES(N'Fen Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Biyoloji',@f,4),
(N'Fizik',@f,4),
(N'İstatistik',@f,4),
(N'Kimya',@f,4),
(N'Matematik',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Finansal Bilimler Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Aktüerya Bilimleri',@f,4),
(N'Bankacılık',@f,4),
(N'Sermaye Piyasası',@f,4),
(N'Sigortacılık',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Güzel Sanatlar Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Radyo, Televizyon ve Sinema',@f,4),
(N'Canlandırma Film',@f,4),
(N'Endüstriyel Tasarım',@f,4),
(N'Film Tasarımı',@f,4),
(N'Film Tasarımı ve Yönetimi',@f,4),
(N'Fotoğraf',@f,4),
(N'Geleneksel Türk Sanatları',@f,4),
(N'Grafik Sanatlar',@f,4),
(N'Heykel',@f,4),
(N'İç Mimarlık',@f,4),
(N'Müzik',@f,4),
(N'Resim',@f,4),
(N'Seramik ve Cam',@f,4),
(N'Tekstil',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Hukuk Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Hukuk',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'İktisat Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Çalışma Ekonomisi ve Endüstri İlişkileri',@f,4),
(N'Ekonometri',@f,4),
(N'İktisat',@f,4),
(N'İktisat (İngilizce)',@f,4),
(N'Maliye',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'İlahiyat Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'İlahiyat',@f,4),
(N'İlahiyat (Arapça)',@f,4),
(N'İlahiyat (İngilizce)',@f,4),
(N'Uluslararası İlahiyat',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'İletişim Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Gazetecilik',@f,4),
(N'Halkla İlişkiler ve Tanıtım',@f,4),
(N'Radyo, Televizyon ve Sinema',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'İnsan ve Toplum Bilimleri Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Alman Dili ve Edebiyatı',@f,4),
(N'Almanca Mütercim ve Tercümanlık',@f,4),
(N'Bilgi ve Belge Yönetimi',@f,4),
(N'Coğrafya',@f,4),
(N'Felsefe (İngilizce)',@f,4),
(N'Fransızca Mütercim ve Tercümanlık',@f,4),
(N'İngiliz Dili ve Edebiyatı (İngilizce)',@f,4),
(N'İngilizce Mütercim ve Tercümanlık',@f,4),
(N'Psikoloji',@f,4),
(N'Psikoloji (İngilizce)',@f,4),
(N'Sanat Tarihi',@f,4),
(N'Sosyoloji (İngilizce)',@f,4),
(N'Tarih',@f,4),
(N'Türk Dili ve Edebiyatı',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'İşletme Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'İşletme',@f,4),
(N'İşletme (Almanca)',@f,4),
(N'İşletme (İngilizce)',@f,4),
(N'Uluslararası Finans',@f,4),
(N'Yönetim Bilişim Sistemleri (Almanca)',@f,4),
(N'Yönetim Bilişim Sistemleri (İngilizce)',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Mimarlık ve Tasarım Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Endüstriyel Tasarım (İngilizce)',@f,4),
(N'İç Mimarlık ve Çevre Tasarımı',@f,4),
(N'Mimarlık',@f,4),
(N'Mimarlık (İngilizce)',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Mühendislik Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Bilgisayar Mühendisliği (İngilizce)',@f,4),
(N'Biyomühendislik (İngilizce)',@f,4),
(N'Çevre Mühendisliği (İngilizce)',@f,4),
(N'Elektrik-Elektronik Mühendisliği (İngilizce)',@f,4),
(N'Endüstri Mühendisliği (İngilizce)',@f,4),
(N'İnşaat Mühendisliği (İngilizce)',@f,4),
(N'Kimya Mühendisliği',@f,4),
(N'Makine Mühendisliği (İngilizce)',@f,4),
(N'Metalurji ve Malzeme Mühendisliği (İngilizce)',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Sağlık Bilimleri Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Beslenme ve Diyetetik',@f,4),
(N'Dil ve Konuşma Terapisi',@f,4),
(N'Ebelik',@f,4),
(N'Fizyoterapi ve Rehabilitasyon',@f,4),
(N'Hemşirelik',@f,4),
(N'Odyoloji',@f,4),
(N'Sağlık Yönetimi',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Siyasal Bilgiler Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Kamu Yönetimi',@f,4),
(N'Kamu Yönetimi (Fransızca)',@f,4),
(N'Siyaset Bilimi ve Kamu Yönetimi',@f,4),
(N'Siyaset Bilimi ve Kamu Yönetimi (Fransızca)',@f,4),
(N'Siyaset Bilimi ve Uluslararası İlişkiler',@f,4),
(N'Siyaset Bilimi ve Uluslararası İlişkiler (İngilizce)',@f,4),
(N'Uluslararası İlişkiler',@f,4),
(N'Yerel Yönetimler',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Spor Bilimleri Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Antrenörlük Eğitimi',@f,4),
(N'Beden Eğitimi ve Spor Öğretmenliği',@f,4),
(N'Spor Yöneticiliği',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Teknoloji Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Bilgisayar Mühendisliği',@f,4),
(N'Elektrik-Elektronik Mühendisliği',@f,4),
(N'Makine Mühendisliği',@f,4),
(N'Mekatronik Mühendisliği',@f,4),
(N'Metalurji ve Malzeme Mühendisliği',@f,4),
(N'Siber Güvenlik Mühendisliği',@f,4),
(N'Tekstil Mühendisliği',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Tıp Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Tıp (İngilizce)',@f,6);
SET @f+=1;
INSERT Fakulteler VALUES(N'Uygulamalı Bilimler Fakültesi');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Basım Teknolojileri',@f,4),
(N'Dijital Oyun Tasarımı',@f,4),
(N'Kuyumculuk ve Mücevher Tasarımı',@f,4),
(N'Saç ve Güzellik Uygulamaları',@f,4),
(N'Turizm ve Gastronomi Yönetimi Programları (İngilizce)',@f,4),
(N'Yapay Zeka ve Makine Öğrenmesi',@f,4);
SET @f+=1;
INSERT Fakulteler VALUES(N'Adalet Meslek Yüksekokulu');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Adalet',@f,2),
(N'Ceza İnfaz ve Güvenlik Hizmetleri Programı',@f,2);
SET @f+=1;
INSERT Fakulteler VALUES(N'Sağlık Hizmetleri Meslek Yüksekokulu');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Ağız ve Diş Sağlığı',@f,2),
(N'Anestezi',@f,2),
(N'Diş Protez Teknolojisi',@f,2),
(N'Diyaliz',@f,2),
(N'Fizyoterapi',@f,2),
(N'Hemşirelik',@f,2),
(N'İlk ve Acil Yardım',@f,2),
(N'Odyometri',@f,2),
(N'Patoloji Laboratuvar Teknikleri',@f,2),
(N'Tıbbi Dökümantasyon ve Sekreterlik',@f,2),
(N'Tıbbi Görüntüleme Teknikleri',@f,2),
(N'Tıbbi Laboratuvar Teknikleri',@f,2);
SET @f+=1;
INSERT Fakulteler VALUES(N'Sosyal Bilimler Meslek Yüksekokulu');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Bankacılık ve Sigortacılık',@f,2),
(N'Büro Yönetimi ve Yönetici Asistanlığı',@f,2),
(N'Ceza İnfaz ve Güvenlik Hizmetleri',@f,2),
(N'Dış Ticaret',@f,2),
(N'Dış Ticaret (Uzaktan Öğretim)',@f,2),
(N'Muhasebe ve Vergi Uygulamaları',@f,2),
(N'Muhasebe ve Vergi Uygulamaları (Uzaktan Öğretim)',@f,2),
(N'Ofis Teknolojileri ve Veri Yönetimi',@f,2),
(N'Pazarlama',@f,2),
(N'Pazarlama (Uzaktan Öğretim)',@f,2),
(N'Turist Rehberliği',@f,2),
(N'Turizm Rehberliği',@f,2),
(N'Turizm ve Otel İşletmeciliği',@f,2),
(N'Turizm ve Seyahat Hizmetleri',@f,2),
(N'Yerel Yönetimler',@f,2);
SET @f+=1;
INSERT Fakulteler VALUES(N'Teknik Bilimler Meslek Yüksekokulu');
INSERT Bolumler(Ad,FakulteId,Sure) VALUES
(N'Basım ve Yayım Teknolojileri',@f,2),
(N'Bilgisayar Programcılığı',@f,2),
(N'Bilgisayar Programcılığı (Uzaktan Öğretim)',@f,2),
(N'CNC Programlama ve Operatörlüğü',@f,2),
(N'Elektrik',@f,2),
(N'Elektrik Enerjisi Üretim, İletim ve Dağıtımı',@f,2),
(N'Elektronik Haberleşme Teknolojisi',@f,2),
(N'Elektronik Teknolojisi',@f,2),
(N'Giyim Üretim Teknolojisi',@f,2),
(N'İş Sağlığı ve Güvenliği',@f,2),
(N'İş Sağlığı ve Güvenliği (Uzaktan Öğretim)',@f,2),
(N'Kontrol ve Otomasyon Teknolojisi',@f,2),
(N'Kuyumculuk ve Takı Tasarımı',@f,2),
(N'Makine',@f,2),
(N'Moda Tasarımı',@f,2),
(N'Moda Tasarımı (Uzaktan Öğretim)',@f,2),
(N'Su Ürünleri',@f,2),
(N'Yapay Zeka Operatörlüğü',@f,2);
SET @f+=1;

INSERT AkademikYillar VALUES('2026-2027'),('2025-2026');
INSERT Donemler VALUES(1,N'Güz'),(1,N'Bahar'),(2,N'Bahar');
INSERT Siniflar(BolumId,Seviye)
SELECT b.Id,v.i FROM Bolumler b CROSS JOIN (VALUES(1),(2),(3),(4),(5),(6)) v(i) WHERE v.i<=b.Sure;
DECLARE @demo int=(SELECT s.Id FROM Siniflar s JOIN Bolumler b ON b.Id=s.BolumId WHERE b.Ad=N'Bilgisayar Mühendisliği (İngilizce)' AND s.Seviye=2);
DECLARE @isim TABLE(i int identity,ad nvarchar(40));
DECLARE @soy TABLE(i int identity,ad nvarchar(40));
INSERT @isim VALUES (N'Arda'),(N'Elif'),(N'Zeynep'),(N'Deniz'),(N'Ege'),(N'Duru'),(N'Aslı'),(N'Yağız'),(N'İpek'),(N'Eren'),(N'Yiğit'),(N'Tolga'),(N'Ayşe'),(N'Ezgi'),(N'Kemal'),(N'Can'),(N'Mert'),(N'Selin'),(N'Pınar'),(N'Selim'),(N'Zeki'),(N'Mina'),(N'Dilara'),(N'Ezgi'),(N'Umut'),(N'Engin'),(N'Hasan'),(N'Damla'),(N'Ceren'),(N'Onur'),(N'Baran'),(N'Berk'),(N'Esra'),(N'Ozan'),(N'Irmak'),(N'İrem'),(N'Naz'),(N'Simge'),(N'Ece'),(N'Gökhan');
INSERT @soy VALUES (N'Yılmaz'),(N'Kaya'),(N'Polat'),(N'Kurt'),(N'Toprak'),(N'Güler'),(N'Çelik'),(N'Bulut'),(N'Yalçın'),(N'Demir'),(N'Uslu'),(N'Deniz'),(N'Koç'),(N'Yıldız'),(N'Özkan'),(N'Şahin'),(N'Aksoy'),(N'Doğan'),(N'Turan'),(N'Şen'),(N'Çetin'),(N'Demirci'),(N'Can'),(N'Aydın'),(N'Aslan'),(N'Güven'),(N'Uçar'),(N'Tunç'),(N'Duman'),(N'Erdoğan'),(N'Kılıç'),(N'Arslan'),(N'Acar'),(N'Taş'),(N'Ergin'),(N'Çakır'),(N'Topal'),(N'Karaca'),(N'Kaplan'),(N'Öz');
INSERT Kullanicilar(Hesap,AdSoyad,RolId) VALUES('admin',N'Ece Deniz',1);
INSERT Kullanicilar(Hesap,AdSoyad,RolId)
SELECT CASE WHEN s.Id=@demo AND v.i=0 THEN 'hoca' ELSE CONCAT('ak',s.Id,'-',v.i) END,
CASE WHEN s.Id=@demo AND v.i=0 THEN N'Selin Kaya' ELSE CONCAT(a.ad,' ',z.ad) END,2
FROM Siniflar s CROSS JOIN (VALUES(0),(1)) v(i) JOIN @isim a ON a.i=1+(s.Id*7+v.i*13)%40 JOIN @soy z ON z.i=1+(s.Id/7+v.i*17)%40;
INSERT OgretimElemanlari SELECT k.Id,s.BolumId FROM Siniflar s CROSS JOIN (VALUES(0),(1)) v(i)
JOIN Kullanicilar k ON k.Hesap=CASE WHEN s.Id=@demo AND v.i=0 THEN 'hoca' ELSE CONCAT('ak',s.Id,'-',v.i) END;
INSERT Kullanicilar(Hesap,AdSoyad,RolId)
SELECT CASE WHEN s.Id=@demo AND a.i=1 THEN 'ogrenci' ELSE CONCAT(2027-s.Seviye,FORMAT(s.Id,'000'),FORMAT(a.i,'00')) END,
CASE WHEN s.Id=@demo AND a.i=1 THEN N'Arda Yılmaz' ELSE CONCAT(a.ad,' ',z.ad) END,3
FROM Siniflar s CROSS JOIN @isim a JOIN @soy z ON z.i=1+(s.Id+a.i*13)%40 WHERE a.i<=36+s.Id%5;
INSERT Ogrenciler
SELECT k.Id,num.no,s.BolumId,h.Id,s.Id FROM Siniflar s CROSS JOIN @isim a
CROSS APPLY(SELECT CONCAT(2027-s.Seviye,FORMAT(s.Id,'000'),FORMAT(a.i,'00')) no) num
JOIN Kullanicilar k ON k.Hesap=CASE WHEN s.Id=@demo AND a.i=1 THEN 'ogrenci' ELSE num.no END
JOIN Kullanicilar h ON h.Hesap=CASE WHEN s.Id=@demo AND a.i%2=1 THEN 'hoca' ELSE CONCAT('ak',s.Id,'-',(a.i+1)%2) END;
INSERT Derslikler SELECT CONCAT('D-',Id),40 FROM Siniflar;
INSERT Dersler(Kod,Ad,BolumId,DonemId,HocaId,AKTS,SinifId,Secmeli,Yariyil)
SELECT CONCAT('P',b.Id,'-',y.no,'0',v.i),
LEFT(CASE WHEN b.Ad LIKE N'Bilgisayar Mühendisliği%' AND y.no=3 THEN
 CHOOSE(v.i,N'Veri Yapıları',N'Sayısal Tasarım',N'Ayrık Matematik',N'Nesne Yönelimli Programlama',N'Olasılık ve İstatistik',N'Web Teknolojileri',N'Bilgi Güvenliği')
 ELSE CONCAT(CHOOSE(v.i, N'Alan Bilgisi',N'Uygulama',N'Kuram ve Yöntem',N'Araştırma Teknikleri',N'Proje Atölyesi',N'Mesleki Etik',N'Dijital Uygulamalar'),' ',y.no,N' · ',b.Ad) END,100),
 b.Id,t.d,h.Id,5,s.Id,IIF(v.i>5,1,0),y.no
FROM Siniflar s JOIN Bolumler b ON b.Id=s.BolumId
CROSS JOIN (VALUES(1),(2),(3),(4),(5),(6),(7)) v(i)
CROSS JOIN (VALUES(1),(3)) t(d)
CROSS APPLY(SELECT 2*s.Seviye-IIF(t.d=1,1,2) no)y
JOIN Kullanicilar h ON h.Hesap=CASE WHEN s.Id=@demo AND v.i%2=1 THEN 'hoca' ELSE CONCAT('ak',s.Id,'-',(v.i+1)%2) END
WHERE y.no>0;
UPDATE d SET Ad=CONCAT(CASE
WHEN b.Ad LIKE N'Bilgisayar %' OR b.Ad LIKE N'%Yapay Zeka%' OR b.Ad LIKE N'Siber%' THEN CHOOSE(v.i,N'Programlama',N'Algoritmalar',N'Veritabanı Sistemleri',N'Bilgisayar Ağları',N'Yazılım Projesi',N'Mobil Programlama',N'Web Tasarımı')
WHEN f.Ad LIKE N'Atatürk Eğitim%' THEN CHOOSE(v.i,N'Eğitim Psikolojisi',N'Öğretim İlke ve Yöntemleri',N'Sınıf Yönetimi',N'Ölçme ve Değerlendirme',N'Öğretim Tasarımı',N'Kapsayıcı Eğitim',N'Eğitim Teknolojileri')
WHEN f.Ad LIKE N'Diş Hekimliği%' THEN CHOOSE(v.i,N'Oral Anatomi',N'Diş Morfolojisi',N'Ağız Biyolojisi',N'Dental Materyaller',N'Preklinik Uygulamalar',N'Koruyucu Diş Hekimliği',N'Dental Görüntüleme')
WHEN f.Ad LIKE N'Eczacılık%' THEN CHOOSE(v.i,N'Farmasötik Kimya',N'Farmakoloji',N'Farmakognozi',N'İlaç Analizi',N'Farmasötik Teknoloji',N'Fitoterapi',N'İlaç Güvenliği')
WHEN f.Ad LIKE N'Fen Fakültesi%' THEN CHOOSE(v.i,N'Matematiksel Yöntemler',N'Bilimsel Hesaplama',N'Veri Analizi',N'Deney Tasarımı',N'Modelleme',N'Bilim Tarihi',N'Sayısal Yöntemler')
WHEN f.Ad LIKE N'Finansal%' THEN CHOOSE(v.i,N'Finansal Matematik',N'Risk Analizi',N'Muhasebe',N'Finansal Piyasalar',N'İstatistik',N'Portföy Yönetimi',N'Finansal Teknolojiler')
WHEN f.Ad LIKE N'Güzel Sanatlar%' THEN CHOOSE(v.i,N'Sanat Tarihi',N'Görsel Kültür',N'Kompozisyon',N'Tasarım İlkeleri',N'Atölye',N'Çağdaş Sanat',N'Dijital Sanat')
WHEN f.Ad LIKE N'Hukuk%' THEN CHOOSE(v.i,N'Medeni Hukuk',N'Anayasa Hukuku',N'Ceza Hukuku',N'Borçlar Hukuku',N'İdare Hukuku',N'Bilişim Hukuku',N'İnsan Hakları Hukuku')
WHEN f.Ad LIKE N'İktisat%' THEN CHOOSE(v.i,N'Mikroiktisat',N'Makroiktisat',N'Ekonometri',N'Kamu Maliyesi',N'İktisadi Düşünce',N'Emek Ekonomisi',N'Uluslararası Ticaret')
WHEN f.Ad LIKE N'İlahiyat%' THEN CHOOSE(v.i,N'Tefsir',N'Hadis',N'İslam Tarihi',N'Arapça',N'Din Felsefesi',N'Din Sosyolojisi',N'İslam Sanatları')
WHEN f.Ad LIKE N'İletişim%' THEN CHOOSE(v.i,N'İletişim Kuramları',N'Medya Tarihi',N'Haber Yazımı',N'Medya Hukuku',N'Görsel Anlatım',N'Dijital Yayıncılık',N'Belgesel Sinema')
WHEN f.Ad LIKE N'İnsan ve Toplum%' THEN CHOOSE(v.i,N'Sosyal Bilimlerde Yöntem',N'Kültür Tarihi',N'Metin Çözümleme',N'Akademik Yazım',N'Kaynak İnceleme',N'Kent Çalışmaları',N'Dijital Beşeri Bilimler')
WHEN f.Ad LIKE N'İşletme%' THEN CHOOSE(v.i,N'İşletme Yönetimi',N'Genel Muhasebe',N'Pazarlama',N'Örgütsel Davranış',N'Finansal Yönetim',N'Girişimcilik',N'İş Analitiği')
WHEN f.Ad LIKE N'Mimarlık%' THEN CHOOSE(v.i,N'Tasarım Stüdyosu',N'Mekân Tasarımı',N'Teknik Çizim',N'Malzeme Bilgisi',N'Tasarım Tarihi',N'Sürdürülebilir Tasarım',N'Üç Boyutlu Modelleme')
WHEN f.Ad LIKE N'Mühendislik%' THEN CHOOSE(v.i,N'Mühendislik Matematiği',N'Fizik',N'Sayısal Analiz',N'Sistem Tasarımı',N'Mühendislik Projesi',N'Kalite Yönetimi',N'Optimizasyon')
WHEN f.Ad LIKE N'Sağlık%' THEN CHOOSE(v.i,N'Anatomi',N'Fizyoloji',N'Sağlık Terminolojisi',N'Halk Sağlığı',N'Mesleki Uygulama',N'Hasta Güvenliği',N'Sağlıkta İletişim')
WHEN f.Ad LIKE N'Siyasal%' THEN CHOOSE(v.i,N'Siyaset Bilimi',N'Kamu Yönetimi',N'Siyasi Tarih',N'Anayasa Hukuku',N'Uluslararası İlişkiler',N'Yerel Yönetimler',N'Avrupa Çalışmaları')
WHEN f.Ad LIKE N'Spor%' THEN CHOOSE(v.i,N'Spor Anatomisi',N'Egzersiz Fizyolojisi',N'Antrenman Bilimi',N'Spor Psikolojisi',N'Hareket Eğitimi',N'Spor Beslenmesi',N'Spor Yönetimi')
WHEN f.Ad LIKE N'Teknoloji%' THEN CHOOSE(v.i,N'Mühendislik Matematiği',N'Malzeme Bilimi',N'Uygulamalı Fizik',N'Sistem Analizi',N'Laboratuvar',N'Üretim Planlama',N'Endüstriyel Otomasyon')
WHEN f.Ad LIKE N'Tıp Fakültesi%' THEN CHOOSE(v.i,N'Anatomi',N'Histoloji',N'Biyokimya',N'Fizyoloji',N'Klinik Beceriler',N'Tıp Tarihi',N'Biyoetik')
WHEN f.Ad LIKE N'Uygulamalı%' THEN CHOOSE(v.i,N'Tasarım Süreçleri',N'Üretim Yönetimi',N'Mesleki Uygulama',N'Kalite Yönetimi',N'Proje Geliştirme',N'Marka Yönetimi',N'Girişimcilik')
WHEN f.Ad LIKE N'Adalet%' THEN CHOOSE(v.i,N'Hukukun Temelleri',N'Adli Yazışmalar',N'Ceza Hukuku',N'Klavye Teknikleri',N'İcra Hukuku',N'Hukuk Dili',N'Adli Bilişim')
WHEN f.Ad LIKE N'Sosyal Bilimler%' THEN CHOOSE(v.i,N'Genel İşletme',N'Temel Hukuk',N'Muhasebe',N'Ticari Matematik',N'Mesleki Uygulama',N'E-Ticaret',N'İş İletişimi')
WHEN f.Ad LIKE N'Teknik Bilimler%' THEN CHOOSE(v.i,N'Teknik Matematik',N'İş Güvenliği',N'Teknik Resim',N'Malzeme Bilgisi',N'Atölye Uygulamaları',N'Üretim Teknolojileri',N'Kalite Kontrol')
ELSE N'Mesleki Uygulama' END,' ',d.Yariyil)
FROM Dersler d JOIN Bolumler b ON b.Id=d.BolumId JOIN Fakulteler f ON f.Id=b.FakulteId
CROSS APPLY(SELECT TRY_CAST(RIGHT(d.Kod,1) AS int) i)v
WHERE d.Ad LIKE N'% · %' AND d.Kod LIKE 'P%-%' AND v.i BETWEEN 1 AND 7;
INSERT DersProgrami
SELECT d.Id,l.Id,1+(v.i-1)%5,IIF(v.i<=5,'09:00','13:00'),IIF(v.i<=5,'12:00','16:00')
FROM Dersler d JOIN Derslikler l ON l.Ad=CONCAT('D-',d.SinifId)
CROSS APPLY(SELECT CAST(RIGHT(d.Kod,1) AS int) i)v WHERE DonemId=1;
INSERT DersKayitlari
SELECT o.Id,d.Id FROM Ogrenciler o JOIN Dersler d ON d.SinifId=o.SinifId
WHERE d.Secmeli=0 OR (RIGHT(d.Kod,1)=6+CAST(RIGHT(o.Numara,2) AS int)%2 AND (d.DonemId=3 OR RIGHT(o.Numara,2)<>'01'));
INSERT Sinavlar
SELECT d.Id,v.t,DATEADD(hour,9+IIF(i>5,4,0),DATEADD(day,(i-1)%5,CAST(CASE WHEN d.DonemId=1 THEN v.g ELSE v.b END AS datetime)))
FROM Dersler d CROSS APPLY(SELECT CAST(RIGHT(d.Kod,1) AS int)i) a
CROSS JOIN (VALUES('Vize','20261116','20260406'),('Final','20270104','20260601')) v(t,g,b);
INSERT Notlar
SELECT x.Id,k.OgrenciId,k.DersId,50+ABS(CHECKSUM(k.OgrenciId,x.Id)%51)
FROM DersKayitlari k JOIN Sinavlar x ON x.DersId=k.DersId WHERE x.Tarih<'20270101';
INSERT Devamsizliklar SELECT k.OgrenciId,k.DersId,DATEADD(day,p.Gun-1,CAST('20261102' AS date)),2
FROM DersKayitlari k JOIN DersProgrami p ON p.DersId=k.DersId WHERE (k.OgrenciId+k.DersId)%5=0;
INSERT Duyurular(YazarId,Baslik,Icerik) VALUES(1,N'Güz dönemi finalleri',N'4–17 Ocak tarihleri arasındaki sınavlarınızı sınav takviminde inceleyebilirsiniz.'),(1,N'Bahar dönemi kayıtları',N'Ders kayıtları 18–29 Ocak tarihleri arasında yapılacaktır.');
CREATE INDEX IX_KayitDers ON DersKayitlari(DersId);
CREATE INDEX IX_DersSinif ON Dersler(SinifId,DonemId);
CREATE INDEX IX_NotOgrenci ON Notlar(OgrenciId);
CREATE INDEX IX_OgrenciSinif ON Ogrenciler(SinifId);
COMMIT;
