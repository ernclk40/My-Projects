using System;
using System.Data;
using System.Drawing;
using System.Windows.Forms;
using OkulYonetimSistemi.Data;
using OkulYonetimSistemi.Models;
using OkulYonetimSistemi.Services;

namespace OkulYonetimSistemi.Forms
{
    public partial class Form1 : Form
    {
        private readonly OgrenciManager _ogrenciManager = new();
        private readonly OgretmenManager _ogretmenManager = new();
        private readonly DersManager _dersManager = new();
        private readonly AkademikManager _akademikManager = new();

        private int _seciliOgrenciId = 0;
        private int _seciliOgretmenId = 0;

        public Form1()
        {
            InitializeComponent();
            KontrolleriYerlestir();
        }

        private void KontrolleriYerlestir()
        {
            // Öğrenci Form Alanları
            int y = 30;
            EkleAlan(grpOgrenciForm, "Öğrenci No:", txtOgrNo, ref y);
            EkleAlan(grpOgrenciForm, "Ad:", txtOgrAd, ref y);
            EkleAlan(grpOgrenciForm, "Soyad:", txtOgrSoyad, ref y);
            EkleAlan(grpOgrenciForm, "TCKN (11 Hane):", txtOgrTckn, ref y);
            txtOgrTckn.MaxLength = 11;
            EkleAlan(grpOgrenciForm, "Telefon:", txtOgrTelefon, ref y);
            EkleAlan(grpOgrenciForm, "Bölüm:", cmbOgrBolum, ref y);
            EkleAlan(grpOgrenciForm, "Danışman:", cmbOgrDanisman, ref y);

            numOgrSinif.Minimum = 1;
            numOgrSinif.Maximum = 4;
            numOgrSinif.Value = 1;
            EkleAlan(grpOgrenciForm, "Sınıf Düzeyi:", numOgrSinif, ref y);

            chkOgrAktif.Text = "Aktif Öğrenci";
            chkOgrAktif.Checked = true;
            chkOgrAktif.Location = new Point(16, y);
            chkOgrAktif.AutoSize = true;
            grpOgrenciForm.Controls.Add(chkOgrAktif);
            y += 35;

            btnOgrEkle.Text = "Ekle";
            btnOgrEkle.BackColor = Color.FromArgb(46, 125, 50);
            btnOgrEkle.ForeColor = Color.White;
            btnOgrEkle.FlatStyle = FlatStyle.Flat;
            btnOgrEkle.SetBounds(16, y, 145, 34);
            btnOgrEkle.Click += btnOgrEkle_Click;

            btnOgrGuncelle.Text = "Güncelle";
            btnOgrGuncelle.BackColor = Color.FromArgb(25, 118, 210);
            btnOgrGuncelle.ForeColor = Color.White;
            btnOgrGuncelle.FlatStyle = FlatStyle.Flat;
            btnOgrGuncelle.SetBounds(172, y, 145, 34);
            btnOgrGuncelle.Click += btnOgrGuncelle_Click;
            y += 42;

            btnOgrSil.Text = "Seçiliyi Sil";
            btnOgrSil.BackColor = Color.FromArgb(198, 40, 40);
            btnOgrSil.ForeColor = Color.White;
            btnOgrSil.FlatStyle = FlatStyle.Flat;
            btnOgrSil.SetBounds(16, y, 145, 34);
            btnOgrSil.Click += btnOgrSil_Click;

            btnOgrTemizle.Text = "Formu Temizle";
            btnOgrTemizle.SetBounds(172, y, 145, 34);
            btnOgrTemizle.Click += (_, _) => OgrenciFormuTemizle();

            grpOgrenciForm.Controls.AddRange(new Control[] { btnOgrEkle, btnOgrGuncelle, btnOgrSil, btnOgrTemizle });

            // Öğretmen Form Alanları
            int yo = 30;
            cmbOgrtUnvan.Items.AddRange(new object[] { "Prof. Dr.", "Doç. Dr.", "Dr. Öğr. Üyesi", "Öğr. Gör.", "Arş. Gör." });
            cmbOgrtUnvan.SelectedIndex = 3;
            EkleAlan(grpOgretmenForm, "Unvan:", cmbOgrtUnvan, ref yo);
            EkleAlan(grpOgretmenForm, "Ad:", txtOgrtAd, ref yo);
            EkleAlan(grpOgretmenForm, "Soyad:", txtOgrtSoyad, ref yo);
            EkleAlan(grpOgretmenForm, "TCKN (11 Hane):", txtOgrtTckn, ref yo);
            txtOgrtTckn.MaxLength = 11;
            EkleAlan(grpOgretmenForm, "Telefon:", txtOgrtTelefon, ref yo);
            EkleAlan(grpOgretmenForm, "Branş:", txtOgrtBrans, ref yo);
            EkleAlan(grpOgretmenForm, "Bölüm:", cmbOgrtBolum, ref yo);

            numOgrtSaat.Minimum = 0;
            numOgrtSaat.Maximum = 40;
            numOgrtSaat.Value = 16;
            EkleAlan(grpOgretmenForm, "Haftalık Ders Saati:", numOgrtSaat, ref yo);

            btnOgrtEkle.Text = "Ekle";
            btnOgrtEkle.BackColor = Color.FromArgb(46, 125, 50);
            btnOgrtEkle.ForeColor = Color.White;
            btnOgrtEkle.FlatStyle = FlatStyle.Flat;
            btnOgrtEkle.SetBounds(16, yo, 145, 34);
            btnOgrtEkle.Click += btnOgrtEkle_Click;

            btnOgrtGuncelle.Text = "Güncelle";
            btnOgrtGuncelle.BackColor = Color.FromArgb(25, 118, 210);
            btnOgrtGuncelle.ForeColor = Color.White;
            btnOgrtGuncelle.FlatStyle = FlatStyle.Flat;
            btnOgrtGuncelle.SetBounds(172, yo, 145, 34);
            btnOgrtGuncelle.Click += btnOgrtGuncelle_Click;
            yo += 42;

            btnOgrtSil.Text = "Seçiliyi Sil";
            btnOgrtSil.BackColor = Color.FromArgb(198, 40, 40);
            btnOgrtSil.ForeColor = Color.White;
            btnOgrtSil.FlatStyle = FlatStyle.Flat;
            btnOgrtSil.SetBounds(16, yo, 301, 34);
            btnOgrtSil.Click += btnOgrtSil_Click;

            grpOgretmenForm.Controls.AddRange(new Control[] { btnOgrtEkle, btnOgrtGuncelle, btnOgrtSil });

            // Ders Form Alanları
            int yd = 28;
            EkleAlan(grpDersForm, "Ders Kodu:", txtDersKodu, ref yd);
            EkleAlan(grpDersForm, "Ders Adı:", txtDersAdi, ref yd);
            EkleAlan(grpDersForm, "Bölüm:", cmbDersBolum, ref yd);
            EkleAlan(grpDersForm, "Öğretim Elemanı:", cmbDersOgretmen, ref yd);
            EkleAlan(grpDersForm, "Dönem:", cmbDersDonem, ref yd);

            numDersAkts.Minimum = 1;
            numDersAkts.Maximum = 30;
            numDersAkts.Value = 5;
            EkleAlan(grpDersForm, "AKTS:", numDersAkts, ref yd);

            numDersKontenjan.Minimum = 1;
            numDersKontenjan.Maximum = 300;
            numDersKontenjan.Value = 40;
            EkleAlan(grpDersForm, "Kontenjan:", numDersKontenjan, ref yd);

            btnDersEkle.Text = "Ders Ekle";
            btnDersEkle.BackColor = Color.FromArgb(46, 125, 50);
            btnDersEkle.ForeColor = Color.White;
            btnDersEkle.FlatStyle = FlatStyle.Flat;
            btnDersEkle.SetBounds(16, yd, 150, 34);
            btnDersEkle.Click += btnDersEkle_Click;

            btnDersSil.Text = "Seçili Dersi Sil";
            btnDersSil.BackColor = Color.FromArgb(198, 40, 40);
            btnDersSil.ForeColor = Color.White;
            btnDersSil.FlatStyle = FlatStyle.Flat;
            btnDersSil.SetBounds(176, yd, 150, 34);
            btnDersSil.Click += btnDersSil_Click;

            grpDersForm.Controls.AddRange(new Control[] { btnDersEkle, btnDersSil });

            // Öğrenci Ders Kaydı
            int yk = 28;
            EkleAlan(grpDersKayit, "Öğrenci:", cmbKayitOgrenci, ref yk);
            EkleAlan(grpDersKayit, "Ders:", cmbKayitDers, ref yk);

            btnDerseKaydet.Text = "Derse Kaydet (SP Çalıştır)";
            btnDerseKaydet.BackColor = Color.FromArgb(24, 34, 56);
            btnDerseKaydet.ForeColor = Color.White;
            btnDerseKaydet.FlatStyle = FlatStyle.Flat;
            btnDerseKaydet.SetBounds(16, yk + 4, 310, 36);
            btnDerseKaydet.Click += btnDerseKaydet_Click;
            grpDersKayit.Controls.Add(btnDerseKaydet);

            // Not Girişi
            int yn = 30;
            EkleAlan(grpNotGiris, "Öğrenci - Ders Kaydı:", cmbNotKayit, ref yn);
            EkleAlan(grpNotGiris, "Sınav:", cmbNotSinav, ref yn);

            numNotPuan.Minimum = 0;
            numNotPuan.Maximum = 100;
            numNotPuan.DecimalPlaces = 2;
            numNotPuan.Value = 85;
            EkleAlan(grpNotGiris, "Puan (0 - 100):", numNotPuan, ref yn);

            btnNotKaydet.Text = "Notu Kaydet (Harf Notu Otomatik)";
            btnNotKaydet.BackColor = Color.FromArgb(46, 125, 50);
            btnNotKaydet.ForeColor = Color.White;
            btnNotKaydet.FlatStyle = FlatStyle.Flat;
            btnNotKaydet.SetBounds(16, yn + 6, 320, 36);
            btnNotKaydet.Click += btnNotKaydet_Click;
            grpNotGiris.Controls.Add(btnNotKaydet);

            // Devamsızlık Girişi
            int ydv = 30;
            EkleAlan(grpDevamsizlik, "Öğrenci - Ders Kaydı:", cmbDevKayit, ref ydv);

            numDevSaat.Minimum = 1;
            numDevSaat.Maximum = 12;
            numDevSaat.Value = 2;
            EkleAlan(grpDevamsizlik, "Devamsızlık Saati:", numDevSaat, ref ydv);

            chkDevMazeret.Text = "Mazeretli / Raporlu";
            chkDevMazeret.Location = new Point(16, ydv);
            chkDevMazeret.AutoSize = true;
            grpDevamsizlik.Controls.Add(chkDevMazeret);
            ydv += 30;

            EkleAlan(grpDevamsizlik, "Açıklama:", txtDevAciklama, ref ydv);

            btnDevamsizlikEkle.Text = "Devamsızlık İşle";
            btnDevamsizlikEkle.BackColor = Color.FromArgb(230, 81, 0);
            btnDevamsizlikEkle.ForeColor = Color.White;
            btnDevamsizlikEkle.FlatStyle = FlatStyle.Flat;
            btnDevamsizlikEkle.SetBounds(16, ydv + 6, 320, 36);
            btnDevamsizlikEkle.Click += btnDevamsizlikEkle_Click;
            grpDevamsizlik.Controls.Add(btnDevamsizlikEkle);
        }

        private static void EkleAlan(Control parent, string etiket, Control kontrol, ref int y)
        {
            var lbl = new Label
            {
                Text = etiket,
                Location = new Point(16, y),
                AutoSize = true,
                Font = new Font("Segoe UI", 9F, FontStyle.Bold)
            };
            y += 20;

            if (kontrol is ComboBox cmb)
            {
                cmb.DropDownStyle = ComboBoxStyle.DropDownList;
            }

            kontrol.Location = new Point(16, y);
            kontrol.Width = parent.Width - 40;
            parent.Controls.Add(lbl);
            parent.Controls.Add(kontrol);
            y += 30;
        }

        private void Form1_Load(object? sender, EventArgs e)
        {
            TumVerileriYukle();
        }

        private void btnYenile_Click(object? sender, EventArgs e)
        {
            TumVerileriYukle();
        }

        private void TumVerileriYukle()
        {
            if (!DatabaseHelper.BaglantiTestEt(out string mesaj))
            {
                lblDurum.ForeColor = Color.OrangeRed;
                lblDurum.Text = mesaj;
                MessageBox.Show(
                    mesaj + "\n\nLütfen önce Database klasöründeki '00_TEK_TIKLA_TAM_KURULUM.sql' dosyasını SQL Server üzerinde çalıştırın.",
                    "Veritabanı Bağlantı Uyarısı",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }

            lblDurum.ForeColor = Color.LightGreen;
            lblDurum.Text = mesaj;

            try
            {
                // 1. Özet Kartlar ve Loglar
                var (ogrSayi, ogrtSayi, dersSayi, sinavSayi) = _akademikManager.OzetIstatistikGetir();
                OzetKartlariCiz(ogrSayi, ogrtSayi, dersSayi, sinavSayi);
                dgvSistemLoglari.DataSource = _akademikManager.SistemLoglariGetir();

                // 2. Lookup ComboBox'lar
                DataTable dtBolum = _dersManager.BolumleriGetir();
                BindCombo(cmbOgrBolum, dtBolum.Copy(), "Ad", "Id");
                BindCombo(cmbOgrtBolum, dtBolum.Copy(), "Ad", "Id");
                BindCombo(cmbDersBolum, dtBolum.Copy(), "Ad", "Id");

                DataTable dtDonem = _dersManager.DonemleriGetir();
                BindCombo(cmbDersDonem, dtDonem, "DonemAdi", "Id");

                // 3. Öğretmenler
                var ogretmenler = _ogretmenManager.TumunuGetir();
                dgvOgretmenler.DataSource = ogretmenler;
                BindCombo(cmbOgrDanisman, ogretmenler, "UnvanliAdSoyad", "Id");
                BindCombo(cmbDersOgretmen, ogretmenler, "UnvanliAdSoyad", "Id");

                // 4. Öğrenciler
                var ogrenciler = _ogrenciManager.TumunuGetir();
                dgvOgrenciler.DataSource = ogrenciler;
                BindCombo(cmbKayitOgrenci, ogrenciler, "TamAd", "Id");

                // 5. Dersler ve Ders Programı
                var dersler = _dersManager.TumunuGetir();
                dgvDersler.DataSource = dersler;
                BindCombo(cmbKayitDers, dersler, "DersAdi", "Id");
                dgvDersProgrami.DataSource = _dersManager.DersProgramiGetir();

                // 6. Akademik (Transkript, Devamsızlık, ComboBox'lar)
                dgvTranskript.DataSource = _akademikManager.TranskriptGetir();
                dgvDevamsizlik.DataSource = _akademikManager.DevamsizlikOzetGetir();

                DataTable dtKayitlar = _akademikManager.KayitListesiGetir();
                BindCombo(cmbNotKayit, dtKayitlar.Copy(), "Tanim", "Id");
                BindCombo(cmbDevKayit, dtKayitlar.Copy(), "Tanim", "Id");

                DataTable dtSinavlar = _akademikManager.SinavSecimListesiGetir();
                BindCombo(cmbNotSinav, dtSinavlar, "Tanim", "Id");
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Veriler yüklenirken hata oluştu: {ex.Message}", "Hata", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private static void BindCombo(ComboBox cmb, object dataSource, string displayMember, string valueMember)
        {
            cmb.DataSource = null;
            cmb.DisplayMember = displayMember;
            cmb.ValueMember = valueMember;
            cmb.DataSource = dataSource;
        }

        private void OzetKartlariCiz(int ogrenci, int ogretmen, int ders, int sinav)
        {
            pnlKartlar.Controls.Clear();
            pnlKartlar.Controls.Add(KartOlustur("Toplam Öğrenci", ogrenci.ToString(), Color.FromArgb(25, 118, 210)));
            pnlKartlar.Controls.Add(KartOlustur("Öğretim Elemanı", ogretmen.ToString(), Color.FromArgb(56, 142, 60)));
            pnlKartlar.Controls.Add(KartOlustur("Aktif Ders", ders.ToString(), Color.FromArgb(123, 31, 162)));
            pnlKartlar.Controls.Add(KartOlustur("Planlı Sınav", sinav.ToString(), Color.FromArgb(230, 81, 0)));
        }

        private static Panel KartOlustur(string baslik, string deger, Color renk)
        {
            var pnl = new Panel
            {
                Size = new Size(280, 96),
                BackColor = renk,
                Margin = new Padding(0, 0, 18, 0)
            };

            var lblBaslik = new Label
            {
                Text = baslik,
                ForeColor = Color.White,
                Font = new Font("Segoe UI", 10F, FontStyle.Bold),
                Location = new Point(16, 14),
                AutoSize = true
            };

            var lblDeger = new Label
            {
                Text = deger,
                ForeColor = Color.White,
                Font = new Font("Segoe UI", 22F, FontStyle.Bold),
                Location = new Point(14, 40),
                AutoSize = true
            };

            pnl.Controls.Add(lblBaslik);
            pnl.Controls.Add(lblDeger);
            return pnl;
        }

        // --- ÖĞRENCİ İŞLEMLERİ ---
        private void dgvOgrenciler_CellClick(object? sender, DataGridViewCellEventArgs e)
        {
            if (e.RowIndex < 0 || dgvOgrenciler.Rows[e.RowIndex].DataBoundItem is not Ogrenci secili) return;

            _seciliOgrenciId = secili.Id;
            txtOgrNo.Text = secili.OgrenciNo;
            txtOgrAd.Text = secili.Ad;
            txtOgrSoyad.Text = secili.Soyad;
            txtOgrTckn.Text = secili.TCKN;
            txtOgrTelefon.Text = secili.Telefon ?? string.Empty;
            cmbOgrBolum.SelectedValue = secili.BolumId;
            if (secili.DanismanId.HasValue) cmbOgrDanisman.SelectedValue = secili.DanismanId.Value;
            numOgrSinif.Value = secili.SinifDuzeyi;
            chkOgrAktif.Checked = secili.AktifMi;
        }

        private void btnOgrEkle_Click(object? sender, EventArgs e)
        {
            try
            {
                var yeni = new Ogrenci
                {
                    OgrenciNo = txtOgrNo.Text,
                    Ad = txtOgrAd.Text,
                    Soyad = txtOgrSoyad.Text,
                    TCKN = txtOgrTckn.Text,
                    Telefon = txtOgrTelefon.Text,
                    BolumId = Convert.ToInt32(cmbOgrBolum.SelectedValue),
                    DanismanId = cmbOgrDanisman.SelectedValue != null ? Convert.ToInt32(cmbOgrDanisman.SelectedValue) : null,
                    SinifDuzeyi = (byte)numOgrSinif.Value,
                    AktifMi = chkOgrAktif.Checked
                };

                _ogrenciManager.Ekle(yeni);
                OgrenciFormuTemizle();
                TumVerileriYukle();
                MessageBox.Show("Öğrenci başarıyla eklendi.", "Bilgi", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "Kayıt Hatası", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
        }

        private void btnOgrGuncelle_Click(object? sender, EventArgs e)
        {
            if (_seciliOgrenciId <= 0)
            {
                MessageBox.Show("Lütfen tablodan güncellenecek öğrenciyi seçin.", "Uyarı", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }

            try
            {
                var guncel = new Ogrenci
                {
                    Id = _seciliOgrenciId,
                    OgrenciNo = txtOgrNo.Text,
                    Ad = txtOgrAd.Text,
                    Soyad = txtOgrSoyad.Text,
                    TCKN = txtOgrTckn.Text,
                    Telefon = txtOgrTelefon.Text,
                    BolumId = Convert.ToInt32(cmbOgrBolum.SelectedValue),
                    DanismanId = cmbOgrDanisman.SelectedValue != null ? Convert.ToInt32(cmbOgrDanisman.SelectedValue) : null,
                    SinifDuzeyi = (byte)numOgrSinif.Value,
                    AktifMi = chkOgrAktif.Checked
                };

                _ogrenciManager.Guncelle(guncel);
                TumVerileriYukle();
                MessageBox.Show("Öğrenci bilgileri güncellendi.", "Bilgi", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "Güncelleme Hatası", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
        }

        private void btnOgrSil_Click(object? sender, EventArgs e)
        {
            if (_seciliOgrenciId <= 0) return;

            if (MessageBox.Show("Seçili öğrenci silinsin mi?", "Onay", MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes)
            {
                try
                {
                    _ogrenciManager.Sil(_seciliOgrenciId);
                    OgrenciFormuTemizle();
                    TumVerileriYukle();
                }
                catch (Exception ex)
                {
                    MessageBox.Show($"Silme başarısız (İlişkili ders/not kaydı olabilir): {ex.Message}", "Hata", MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
            }
        }

        private void OgrenciFormuTemizle()
        {
            _seciliOgrenciId = 0;
            txtOgrNo.Clear();
            txtOgrAd.Clear();
            txtOgrSoyad.Clear();
            txtOgrTckn.Clear();
            txtOgrTelefon.Clear();
            numOgrSinif.Value = 1;
            chkOgrAktif.Checked = true;
        }

        // --- ÖĞRETMEN İŞLEMLERİ ---
        private void dgvOgretmenler_CellClick(object? sender, DataGridViewCellEventArgs e)
        {
            if (e.RowIndex < 0 || dgvOgretmenler.Rows[e.RowIndex].DataBoundItem is not Ogretmen secili) return;

            _seciliOgretmenId = secili.Id;
            cmbOgrtUnvan.SelectedItem = secili.Unvan;
            txtOgrtAd.Text = secili.Ad;
            txtOgrtSoyad.Text = secili.Soyad;
            txtOgrtTckn.Text = secili.TCKN;
            txtOgrtTelefon.Text = secili.Telefon ?? string.Empty;
            txtOgrtBrans.Text = secili.Brans;
            cmbOgrtBolum.SelectedValue = secili.BolumId;
            numOgrtSaat.Value = secili.HaftalikDersSaati;
        }

        private void btnOgrtEkle_Click(object? sender, EventArgs e)
        {
            try
            {
                var yeni = new Ogretmen
                {
                    Unvan = cmbOgrtUnvan.Text,
                    Ad = txtOgrtAd.Text,
                    Soyad = txtOgrtSoyad.Text,
                    TCKN = txtOgrtTckn.Text,
                    Telefon = txtOgrtTelefon.Text,
                    Brans = txtOgrtBrans.Text,
                    BolumId = Convert.ToInt32(cmbOgrtBolum.SelectedValue),
                    HaftalikDersSaati = (int)numOgrtSaat.Value
                };

                _ogretmenManager.Ekle(yeni);
                TumVerileriYukle();
                MessageBox.Show("Öğretmen eklendi.", "Bilgi", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "Kayıt Hatası", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
        }

        private void btnOgrtGuncelle_Click(object? sender, EventArgs e)
        {
            if (_seciliOgretmenId <= 0) return;

            try
            {
                var guncel = new Ogretmen
                {
                    Id = _seciliOgretmenId,
                    Unvan = cmbOgrtUnvan.Text,
                    Ad = txtOgrtAd.Text,
                    Soyad = txtOgrtSoyad.Text,
                    TCKN = txtOgrtTckn.Text,
                    Telefon = txtOgrtTelefon.Text,
                    Brans = txtOgrtBrans.Text,
                    BolumId = Convert.ToInt32(cmbOgrtBolum.SelectedValue),
                    HaftalikDersSaati = (int)numOgrtSaat.Value
                };

                _ogretmenManager.Guncelle(guncel);
                TumVerileriYukle();
                MessageBox.Show("Öğretmen güncellendi.", "Bilgi", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "Güncelleme Hatası", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
        }

        private void btnOgrtSil_Click(object? sender, EventArgs e)
        {
            if (_seciliOgretmenId <= 0) return;

            if (MessageBox.Show("Seçili öğretmen silinsin mi?", "Onay", MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes)
            {
                try
                {
                    _ogretmenManager.Sil(_seciliOgretmenId);
                    _seciliOgretmenId = 0;
                    TumVerileriYukle();
                }
                catch (Exception ex)
                {
                    MessageBox.Show($"Silme başarısız: {ex.Message}", "Hata", MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
            }
        }

        // --- DERS VE DERS KAYDI İŞLEMLERİ ---
        private void btnDersEkle_Click(object? sender, EventArgs e)
        {
            try
            {
                var ders = new Ders
                {
                    DersKodu = txtDersKodu.Text,
                    DersAdi = txtDersAdi.Text,
                    BolumId = Convert.ToInt32(cmbDersBolum.SelectedValue),
                    OgretmenId = Convert.ToInt32(cmbDersOgretmen.SelectedValue),
                    DonemId = Convert.ToInt32(cmbDersDonem.SelectedValue),
                    Akts = (byte)numDersAkts.Value,
                    Kontenjan = (int)numDersKontenjan.Value,
                    HaftalikSaat = 4
                };

                _dersManager.Ekle(ders);
                txtDersKodu.Clear();
                txtDersAdi.Clear();
                TumVerileriYukle();
                MessageBox.Show("Ders tanımlandı.", "Bilgi", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "Ders Ekleme Hatası", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
        }

        private void btnDersSil_Click(object? sender, EventArgs e)
        {
            if (dgvDersler.CurrentRow?.DataBoundItem is not Ders secili) return;

            try
            {
                _dersManager.Sil(secili.Id);
                TumVerileriYukle();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Ders silinemedi: {ex.Message}", "Hata", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private void btnDerseKaydet_Click(object? sender, EventArgs e)
        {
            if (cmbKayitOgrenci.SelectedValue == null || cmbKayitDers.SelectedValue == null) return;

            try
            {
                int ogrenciId = Convert.ToInt32(cmbKayitOgrenci.SelectedValue);
                int dersId = Convert.ToInt32(cmbKayitDers.SelectedValue);

                _dersManager.OgrenciDerseKaydet(ogrenciId, dersId);
                TumVerileriYukle();
                MessageBox.Show("Öğrenci derse başarıyla kaydedildi (Kontenjan kontrolü ve loglama tamamlandı).", "Başarılı", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "Ders Kayıt Uyarısı", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
        }

        // --- NOT VE DEVAMSIZLIK İŞLEMLERİ ---
        private void btnNotKaydet_Click(object? sender, EventArgs e)
        {
            if (cmbNotKayit.SelectedValue == null || cmbNotSinav.SelectedValue == null) return;

            try
            {
                int kayitId = Convert.ToInt32(cmbNotKayit.SelectedValue);
                int sinavId = Convert.ToInt32(cmbNotSinav.SelectedValue);
                decimal puan = numNotPuan.Value;

                _akademikManager.NotKaydet(kayitId, sinavId, puan);
                TumVerileriYukle();
                MessageBox.Show("Not kaydedildi ve harf notu trigger tarafından otomatik hesaplandı.", "Başarılı", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "Not Kayıt Hatası", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
        }

        private void btnDevamsizlikEkle_Click(object? sender, EventArgs e)
        {
            if (cmbDevKayit.SelectedValue == null) return;

            try
            {
                int kayitId = Convert.ToInt32(cmbDevKayit.SelectedValue);
                byte saat = (byte)numDevSaat.Value;
                bool mazeretli = chkDevMazeret.Checked;

                _akademikManager.DevamsizlikEkle(kayitId, DateTime.Today, saat, mazeretli, txtDevAciklama.Text);
                txtDevAciklama.Clear();
                TumVerileriYukle();
                MessageBox.Show("Devamsızlık kaydı eklendi.", "Başarılı", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "Devamsızlık Hatası", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
        }
    }
}
