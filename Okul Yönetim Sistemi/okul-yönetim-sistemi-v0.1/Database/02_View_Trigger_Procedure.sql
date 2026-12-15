-- ============================================================================
-- PROJE: OkulYonetimDB
-- DOSYA: 02_View_Trigger_Procedure.sql
-- ACIKLAMA: Raporlama View'lari, Otomasyon Trigger'lari ve Stored Procedure'ler
-- ============================================================================

USE OkulYonetimDB;
GO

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
