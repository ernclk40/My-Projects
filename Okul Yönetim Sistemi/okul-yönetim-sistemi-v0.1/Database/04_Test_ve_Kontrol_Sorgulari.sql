-- ============================================================================
-- PROJE: OkulYonetimDB
-- DOSYA: 04_Test_ve_Kontrol_Sorgulari.sql
-- ACIKLAMA: Kurulum sonrasi tablo sayilari, View ve Stored Procedure testleri
-- ============================================================================

USE OkulYonetimDB;
GO

SELECT '1. Roller'                AS TabloAdi, COUNT(*) AS KayitSayisi FROM dbo.Roller
UNION ALL SELECT '2. Kullanicilar',          COUNT(*) FROM dbo.Kullanicilar
UNION ALL SELECT '3. Bolumler',              COUNT(*) FROM dbo.Bolumler
UNION ALL SELECT '4. Donemler',              COUNT(*) FROM dbo.Donemler
UNION ALL SELECT '5. Ogretmenler',           COUNT(*) FROM dbo.Ogretmenler
UNION ALL SELECT '6. Ogrenciler',            COUNT(*) FROM dbo.Ogrenciler
UNION ALL SELECT '7. Derslikler',            COUNT(*) FROM dbo.Derslikler
UNION ALL SELECT '8. Dersler',               COUNT(*) FROM dbo.Dersler
UNION ALL SELECT '9. DersProgrami',          COUNT(*) FROM dbo.DersProgrami
UNION ALL SELECT '10. OgrenciDersKayitlari', COUNT(*) FROM dbo.OgrenciDersKayitlari
UNION ALL SELECT '11. Sinavlar',             COUNT(*) FROM dbo.Sinavlar
UNION ALL SELECT '12. Notlar',               COUNT(*) FROM dbo.Notlar
UNION ALL SELECT '13. Devamsizliklar',       COUNT(*) FROM dbo.Devamsizliklar
UNION ALL SELECT '14. Duyurular',            COUNT(*) FROM dbo.Duyurular
UNION ALL SELECT '15. SistemLoglari',        COUNT(*) FROM dbo.SistemLoglari;
GO

SELECT * FROM dbo.vw_OgrenciTranskript;
SELECT * FROM dbo.vw_DersProgramiDetay;
SELECT * FROM dbo.vw_DevamsizlikOzet;
GO

EXEC dbo.sp_OgrenciKarneGetir @OgrenciNo = N'363425018';
EXEC dbo.sp_SinavTakvimiListele @DonemId = 2;
GO
