namespace OkulYonetimSistemi.Forms
{
    partial class Form1
    {
        private System.ComponentModel.IContainer? components = null;

        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
            }
            base.Dispose(disposing);
        }

        #region Windows Form Designer generated code

        private void InitializeComponent()
        {
            this.pnlHeader = new System.Windows.Forms.Panel();
            this.lblBaslik = new System.Windows.Forms.Label();
            this.lblDurum = new System.Windows.Forms.Label();
            this.btnYenile = new System.Windows.Forms.Button();
            this.tabMain = new System.Windows.Forms.TabControl();
            this.tabGenel = new System.Windows.Forms.TabPage();
            this.lblLogBaslik = new System.Windows.Forms.Label();
            this.dgvSistemLoglari = new System.Windows.Forms.DataGridView();
            this.pnlKartlar = new System.Windows.Forms.FlowLayoutPanel();
            this.tabOgrenciler = new System.Windows.Forms.TabPage();
            this.dgvOgrenciler = new System.Windows.Forms.DataGridView();
            this.grpOgrenciForm = new System.Windows.Forms.GroupBox();
            this.btnOgrTemizle = new System.Windows.Forms.Button();
            this.btnOgrSil = new System.Windows.Forms.Button();
            this.btnOgrGuncelle = new System.Windows.Forms.Button();
            this.btnOgrEkle = new System.Windows.Forms.Button();
            this.chkOgrAktif = new System.Windows.Forms.CheckBox();
            this.numOgrSinif = new System.Windows.Forms.NumericUpDown();
            this.cmbOgrDanisman = new System.Windows.Forms.ComboBox();
            this.cmbOgrBolum = new System.Windows.Forms.ComboBox();
            this.txtOgrTelefon = new System.Windows.Forms.TextBox();
            this.txtOgrTckn = new System.Windows.Forms.TextBox();
            this.txtOgrSoyad = new System.Windows.Forms.TextBox();
            this.txtOgrAd = new System.Windows.Forms.TextBox();
            this.txtOgrNo = new System.Windows.Forms.TextBox();
            this.tabOgretmenler = new System.Windows.Forms.TabPage();
            this.dgvOgretmenler = new System.Windows.Forms.DataGridView();
            this.grpOgretmenForm = new System.Windows.Forms.GroupBox();
            this.btnOgrtSil = new System.Windows.Forms.Button();
            this.btnOgrtGuncelle = new System.Windows.Forms.Button();
            this.btnOgrtEkle = new System.Windows.Forms.Button();
            this.numOgrtSaat = new System.Windows.Forms.NumericUpDown();
            this.cmbOgrtBolum = new System.Windows.Forms.ComboBox();
            this.txtOgrtBrans = new System.Windows.Forms.TextBox();
            this.txtOgrtTelefon = new System.Windows.Forms.TextBox();
            this.txtOgrtTckn = new System.Windows.Forms.TextBox();
            this.txtOgrtSoyad = new System.Windows.Forms.TextBox();
            this.txtOgrtAd = new System.Windows.Forms.TextBox();
            this.cmbOgrtUnvan = new System.Windows.Forms.ComboBox();
            this.tabDersler = new System.Windows.Forms.TabPage();
            this.dgvDersProgrami = new System.Windows.Forms.DataGridView();
            this.dgvDersler = new System.Windows.Forms.DataGridView();
            this.grpDersKayit = new System.Windows.Forms.GroupBox();
            this.btnDerseKaydet = new System.Windows.Forms.Button();
            this.cmbKayitDers = new System.Windows.Forms.ComboBox();
            this.cmbKayitOgrenci = new System.Windows.Forms.ComboBox();
            this.grpDersForm = new System.Windows.Forms.GroupBox();
            this.btnDersSil = new System.Windows.Forms.Button();
            this.btnDersEkle = new System.Windows.Forms.Button();
            this.cmbDersDonem = new System.Windows.Forms.ComboBox();
            this.cmbDersOgretmen = new System.Windows.Forms.ComboBox();
            this.cmbDersBolum = new System.Windows.Forms.ComboBox();
            this.numDersKontenjan = new System.Windows.Forms.NumericUpDown();
            this.numDersAkts = new System.Windows.Forms.NumericUpDown();
            this.txtDersAdi = new System.Windows.Forms.TextBox();
            this.txtDersKodu = new System.Windows.Forms.TextBox();
            this.tabAkademik = new System.Windows.Forms.TabPage();
            this.dgvDevamsizlik = new System.Windows.Forms.DataGridView();
            this.dgvTranskript = new System.Windows.Forms.DataGridView();
            this.grpDevamsizlik = new System.Windows.Forms.GroupBox();
            this.btnDevamsizlikEkle = new System.Windows.Forms.Button();
            this.txtDevAciklama = new System.Windows.Forms.TextBox();
            this.chkDevMazeret = new System.Windows.Forms.CheckBox();
            this.numDevSaat = new System.Windows.Forms.NumericUpDown();
            this.cmbDevKayit = new System.Windows.Forms.ComboBox();
            this.grpNotGiris = new System.Windows.Forms.GroupBox();
            this.btnNotKaydet = new System.Windows.Forms.Button();
            this.numNotPuan = new System.Windows.Forms.NumericUpDown();
            this.cmbNotSinav = new System.Windows.Forms.ComboBox();
            this.cmbNotKayit = new System.Windows.Forms.ComboBox();

            this.pnlHeader.SuspendLayout();
            this.tabMain.SuspendLayout();
            this.tabGenel.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.dgvSistemLoglari)).BeginInit();
            this.tabOgrenciler.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.dgvOgrenciler)).BeginInit();
            this.grpOgrenciForm.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.numOgrSinif)).BeginInit();
            this.tabOgretmenler.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.dgvOgretmenler)).BeginInit();
            this.grpOgretmenForm.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.numOgrtSaat)).BeginInit();
            this.tabDersler.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.dgvDersProgrami)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.dgvDersler)).BeginInit();
            this.grpDersKayit.SuspendLayout();
            this.grpDersForm.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.numDersKontenjan)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.numDersAkts)).BeginInit();
            this.tabAkademik.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.dgvDevamsizlik)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.dgvTranskript)).BeginInit();
            this.grpDevamsizlik.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.numDevSaat)).BeginInit();
            this.grpNotGiris.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.numNotPuan)).BeginInit();
            this.SuspendLayout();

            // pnlHeader
            this.pnlHeader.BackColor = System.Drawing.Color.FromArgb(24, 34, 56);
            this.pnlHeader.Controls.Add(this.btnYenile);
            this.pnlHeader.Controls.Add(this.lblDurum);
            this.pnlHeader.Controls.Add(this.lblBaslik);
            this.pnlHeader.Dock = System.Windows.Forms.DockStyle.Top;
            this.pnlHeader.Location = new System.Drawing.Point(0, 0);
            this.pnlHeader.Name = "pnlHeader";
            this.pnlHeader.Size = new System.Drawing.Size(1240, 62);
            this.pnlHeader.TabIndex = 0;

            // lblBaslik
            this.lblBaslik.AutoSize = true;
            this.lblBaslik.Font = new System.Drawing.Font("Segoe UI", 14F, System.Drawing.FontStyle.Bold);
            this.lblBaslik.ForeColor = System.Drawing.Color.White;
            this.lblBaslik.Location = new System.Drawing.Point(16, 16);
            this.lblBaslik.Name = "lblBaslik";
            this.lblBaslik.Size = new System.Drawing.Size(375, 25);
            this.lblBaslik.Text = "OKUL YÖNETİM SİSTEMİ (OkulYonetimDB)";

            // lblDurum
            this.lblDurum.AutoSize = true;
            this.lblDurum.Font = new System.Drawing.Font("Segoe UI", 9.5F);
            this.lblDurum.ForeColor = System.Drawing.Color.LightGreen;
            this.lblDurum.Location = new System.Drawing.Point(430, 21);
            this.lblDurum.Name = "lblDurum";
            this.lblDurum.Size = new System.Drawing.Size(160, 17);
            this.lblDurum.Text = "Veritabanı kontrol ediliyor...";

            // btnYenile
            this.btnYenile.Anchor = ((System.Windows.Forms.AnchorStyles)((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Right)));
            this.btnYenile.BackColor = System.Drawing.Color.FromArgb(46, 125, 50);
            this.btnYenile.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnYenile.Font = new System.Drawing.Font("Segoe UI", 9.5F, System.Drawing.FontStyle.Bold);
            this.btnYenile.ForeColor = System.Drawing.Color.White;
            this.btnYenile.Location = new System.Drawing.Point(1070, 14);
            this.btnYenile.Name = "btnYenile";
            this.btnYenile.Size = new System.Drawing.Size(150, 34);
            this.btnYenile.Text = "Tüm Verileri Yenile";
            this.btnYenile.UseVisualStyleBackColor = false;
            this.btnYenile.Click += new System.EventHandler(this.btnYenile_Click);

            // tabMain
            this.tabMain.Controls.Add(this.tabGenel);
            this.tabMain.Controls.Add(this.tabOgrenciler);
            this.tabMain.Controls.Add(this.tabOgretmenler);
            this.tabMain.Controls.Add(this.tabDersler);
            this.tabMain.Controls.Add(this.tabAkademik);
            this.tabMain.Dock = System.Windows.Forms.DockStyle.Fill;
            this.tabMain.Font = new System.Drawing.Font("Segoe UI", 10F);
            this.tabMain.Location = new System.Drawing.Point(0, 62);
            this.tabMain.Name = "tabMain";
            this.tabMain.SelectedIndex = 0;
            this.tabMain.Size = new System.Drawing.Size(1240, 688);
            this.tabMain.TabIndex = 1;

            // tabGenel
            this.tabGenel.BackColor = System.Drawing.Color.WhiteSmoke;
            this.tabGenel.Controls.Add(this.dgvSistemLoglari);
            this.tabGenel.Controls.Add(this.lblLogBaslik);
            this.tabGenel.Controls.Add(this.pnlKartlar);
            this.tabGenel.Location = new System.Drawing.Point(4, 26);
            this.tabGenel.Name = "tabGenel";
            this.tabGenel.Padding = new System.Windows.Forms.Padding(12);
            this.tabGenel.Size = new System.Drawing.Size(1232, 658);
            this.tabGenel.Text = "Genel Bakış & Canlı Sistem Logları";

            this.pnlKartlar.Dock = System.Windows.Forms.DockStyle.Top;
            this.pnlKartlar.Location = new System.Drawing.Point(12, 12);
            this.pnlKartlar.Name = "pnlKartlar";
            this.pnlKartlar.Size = new System.Drawing.Size(1208, 120);

            this.lblLogBaslik.Dock = System.Windows.Forms.DockStyle.Top;
            this.lblLogBaslik.Font = new System.Drawing.Font("Segoe UI", 11F, System.Drawing.FontStyle.Bold);
            this.lblLogBaslik.Location = new System.Drawing.Point(12, 132);
            this.lblLogBaslik.Name = "lblLogBaslik";
            this.lblLogBaslik.Size = new System.Drawing.Size(1208, 32);
            this.lblLogBaslik.Text = "Trigger Tarafından Otomatik Kaydedilen Sistem Denetim Logları (dbo.SistemLoglari)";

            this.dgvSistemLoglari.AllowUserToAddRows = false;
            this.dgvSistemLoglari.AutoSizeColumnsMode = System.Windows.Forms.DataGridViewAutoSizeColumnsMode.Fill;
            this.dgvSistemLoglari.Dock = System.Windows.Forms.DockStyle.Fill;
            this.dgvSistemLoglari.Location = new System.Drawing.Point(12, 164);
            this.dgvSistemLoglari.Name = "dgvSistemLoglari";
            this.dgvSistemLoglari.ReadOnly = true;
            this.dgvSistemLoglari.SelectionMode = System.Windows.Forms.DataGridViewSelectionMode.FullRowSelect;
            this.dgvSistemLoglari.Size = new System.Drawing.Size(1208, 482);

            // tabOgrenciler
            this.tabOgrenciler.BackColor = System.Drawing.Color.WhiteSmoke;
            this.tabOgrenciler.Controls.Add(this.dgvOgrenciler);
            this.tabOgrenciler.Controls.Add(this.grpOgrenciForm);
            this.tabOgrenciler.Location = new System.Drawing.Point(4, 26);
            this.tabOgrenciler.Name = "tabOgrenciler";
            this.tabOgrenciler.Padding = new System.Windows.Forms.Padding(10);
            this.tabOgrenciler.Size = new System.Drawing.Size(1232, 658);
            this.tabOgrenciler.Text = "Öğrenci Yönetimi";

            this.grpOgrenciForm.Dock = System.Windows.Forms.DockStyle.Left;
            this.grpOgrenciForm.Location = new System.Drawing.Point(10, 10);
            this.grpOgrenciForm.Name = "grpOgrenciForm";
            this.grpOgrenciForm.Size = new System.Drawing.Size(340, 638);
            this.grpOgrenciForm.Text = "Öğrenci Bilgileri";

            this.dgvOgrenciler.AllowUserToAddRows = false;
            this.dgvOgrenciler.AutoSizeColumnsMode = System.Windows.Forms.DataGridViewAutoSizeColumnsMode.Fill;
            this.dgvOgrenciler.Dock = System.Windows.Forms.DockStyle.Fill;
            this.dgvOgrenciler.Location = new System.Drawing.Point(350, 10);
            this.dgvOgrenciler.Name = "dgvOgrenciler";
            this.dgvOgrenciler.ReadOnly = true;
            this.dgvOgrenciler.SelectionMode = System.Windows.Forms.DataGridViewSelectionMode.FullRowSelect;
            this.dgvOgrenciler.Size = new System.Drawing.Size(872, 638);
            this.dgvOgrenciler.CellClick += new System.Windows.Forms.DataGridViewCellEventHandler(this.dgvOgrenciler_CellClick);

            // tabOgretmenler
            this.tabOgretmenler.BackColor = System.Drawing.Color.WhiteSmoke;
            this.tabOgretmenler.Controls.Add(this.dgvOgretmenler);
            this.tabOgretmenler.Controls.Add(this.grpOgretmenForm);
            this.tabOgretmenler.Location = new System.Drawing.Point(4, 26);
            this.tabOgretmenler.Name = "tabOgretmenler";
            this.tabOgretmenler.Padding = new System.Windows.Forms.Padding(10);
            this.tabOgretmenler.Size = new System.Drawing.Size(1232, 658);
            this.tabOgretmenler.Text = "Öğretmen Yönetimi";

            this.grpOgretmenForm.Dock = System.Windows.Forms.DockStyle.Left;
            this.grpOgretmenForm.Location = new System.Drawing.Point(10, 10);
            this.grpOgretmenForm.Name = "grpOgretmenForm";
            this.grpOgretmenForm.Size = new System.Drawing.Size(340, 638);
            this.grpOgretmenForm.Text = "Öğretmen Bilgileri";

            this.dgvOgretmenler.AllowUserToAddRows = false;
            this.dgvOgretmenler.AutoSizeColumnsMode = System.Windows.Forms.DataGridViewAutoSizeColumnsMode.Fill;
            this.dgvOgretmenler.Dock = System.Windows.Forms.DockStyle.Fill;
            this.dgvOgretmenler.Location = new System.Drawing.Point(350, 10);
            this.dgvOgretmenler.Name = "dgvOgretmenler";
            this.dgvOgretmenler.ReadOnly = true;
            this.dgvOgretmenler.SelectionMode = System.Windows.Forms.DataGridViewSelectionMode.FullRowSelect;
            this.dgvOgretmenler.Size = new System.Drawing.Size(872, 638);
            this.dgvOgretmenler.CellClick += new System.Windows.Forms.DataGridViewCellEventHandler(this.dgvOgretmenler_CellClick);

            // tabDersler
            this.tabDersler.BackColor = System.Drawing.Color.WhiteSmoke;
            this.tabDersler.Controls.Add(this.dgvDersProgrami);
            this.tabDersler.Controls.Add(this.dgvDersler);
            this.tabDersler.Controls.Add(this.grpDersKayit);
            this.tabDersler.Controls.Add(this.grpDersForm);
            this.tabDersler.Location = new System.Drawing.Point(4, 26);
            this.tabDersler.Name = "tabDersler";
            this.tabDersler.Padding = new System.Windows.Forms.Padding(10);
            this.tabDersler.Size = new System.Drawing.Size(1232, 658);
            this.tabDersler.Text = "Dersler & Ders Kaydı";

            this.grpDersForm.Location = new System.Drawing.Point(10, 10);
            this.grpDersForm.Name = "grpDersForm";
            this.grpDersForm.Size = new System.Drawing.Size(350, 420);
            this.grpDersForm.Text = "Yeni Ders Tanımla";

            this.grpDersKayit.Location = new System.Drawing.Point(10, 440);
            this.grpDersKayit.Name = "grpDersKayit";
            this.grpDersKayit.Size = new System.Drawing.Size(350, 205);
            this.grpDersKayit.Text = "Öğrenciyi Derse Kaydet (SP + Kontenjan Trigger)";

            this.dgvDersler.AllowUserToAddRows = false;
            this.dgvDersler.AutoSizeColumnsMode = System.Windows.Forms.DataGridViewAutoSizeColumnsMode.Fill;
            this.dgvDersler.Location = new System.Drawing.Point(370, 16);
            this.dgvDersler.Name = "dgvDersler";
            this.dgvDersler.ReadOnly = true;
            this.dgvDersler.SelectionMode = System.Windows.Forms.DataGridViewSelectionMode.FullRowSelect;
            this.dgvDersler.Size = new System.Drawing.Size(850, 320);

            this.dgvDersProgrami.AllowUserToAddRows = false;
            this.dgvDersProgrami.AutoSizeColumnsMode = System.Windows.Forms.DataGridViewAutoSizeColumnsMode.Fill;
            this.dgvDersProgrami.Location = new System.Drawing.Point(370, 350);
            this.dgvDersProgrami.Name = "dgvDersProgrami";
            this.dgvDersProgrami.ReadOnly = true;
            this.dgvDersProgrami.SelectionMode = System.Windows.Forms.DataGridViewSelectionMode.FullRowSelect;
            this.dgvDersProgrami.Size = new System.Drawing.Size(850, 295);

            // tabAkademik
            this.tabAkademik.BackColor = System.Drawing.Color.WhiteSmoke;
            this.tabAkademik.Controls.Add(this.dgvDevamsizlik);
            this.tabAkademik.Controls.Add(this.dgvTranskript);
            this.tabAkademik.Controls.Add(this.grpDevamsizlik);
            this.tabAkademik.Controls.Add(this.grpNotGiris);
            this.tabAkademik.Location = new System.Drawing.Point(4, 26);
            this.tabAkademik.Name = "tabAkademik";
            this.tabAkademik.Padding = new System.Windows.Forms.Padding(10);
            this.tabAkademik.Size = new System.Drawing.Size(1232, 658);
            this.tabAkademik.Text = "Notlar, Transkript & Devamsızlık";

            this.grpNotGiris.Location = new System.Drawing.Point(10, 10);
            this.grpNotGiris.Name = "grpNotGiris";
            this.grpNotGiris.Size = new System.Drawing.Size(360, 290);
            this.grpNotGiris.Text = "Not Girişi (Otomatik Harf Notu Trigger)";

            this.grpDevamsizlik.Location = new System.Drawing.Point(10, 315);
            this.grpDevamsizlik.Name = "grpDevamsizlik";
            this.grpDevamsizlik.Size = new System.Drawing.Size(360, 330);
            this.grpDevamsizlik.Text = "Devamsızlık Girişi";

            this.dgvTranskript.AllowUserToAddRows = false;
            this.dgvTranskript.AutoSizeColumnsMode = System.Windows.Forms.DataGridViewAutoSizeColumnsMode.Fill;
            this.dgvTranskript.Location = new System.Drawing.Point(380, 16);
            this.dgvTranskript.Name = "dgvTranskript";
            this.dgvTranskript.ReadOnly = true;
            this.dgvTranskript.SelectionMode = System.Windows.Forms.DataGridViewSelectionMode.FullRowSelect;
            this.dgvTranskript.Size = new System.Drawing.Size(840, 315);

            this.dgvDevamsizlik.AllowUserToAddRows = false;
            this.dgvDevamsizlik.AutoSizeColumnsMode = System.Windows.Forms.DataGridViewAutoSizeColumnsMode.Fill;
            this.dgvDevamsizlik.Location = new System.Drawing.Point(380, 345);
            this.dgvDevamsizlik.Name = "dgvDevamsizlik";
            this.dgvDevamsizlik.ReadOnly = true;
            this.dgvDevamsizlik.SelectionMode = System.Windows.Forms.DataGridViewSelectionMode.FullRowSelect;
            this.dgvDevamsizlik.Size = new System.Drawing.Size(840, 300);

            // Form1
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.ClientSize = new System.Drawing.Size(1240, 750);
            this.Controls.Add(this.tabMain);
            this.Controls.Add(this.pnlHeader);
            this.MinimumSize = new System.Drawing.Size(1100, 680);
            this.Name = "Form1";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "Okul Yönetim Sistemi - Katmanlı Mimari (.NET 8 + SQL Server)";
            this.Load += new System.EventHandler(this.Form1_Load);

            this.pnlHeader.ResumeLayout(false);
            this.pnlHeader.PerformLayout();
            this.tabMain.ResumeLayout(false);
            this.tabGenel.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.dgvSistemLoglari)).EndInit();
            this.tabOgrenciler.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.dgvOgrenciler)).EndInit();
            this.grpOgrenciForm.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.numOgrSinif)).EndInit();
            this.tabOgretmenler.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.dgvOgretmenler)).EndInit();
            this.grpOgretmenForm.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.numOgrtSaat)).EndInit();
            this.tabDersler.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.dgvDersProgrami)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.dgvDersler)).EndInit();
            this.grpDersKayit.ResumeLayout(false);
            this.grpDersForm.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.numDersKontenjan)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.numDersAkts)).EndInit();
            this.tabAkademik.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.dgvDevamsizlik)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.dgvTranskript)).EndInit();
            this.grpDevamsizlik.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.numDevSaat)).EndInit();
            this.grpNotGiris.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.numNotPuan)).EndInit();
            this.ResumeLayout(false);
        }

        #endregion

        private System.Windows.Forms.Panel pnlHeader;
        private System.Windows.Forms.Label lblBaslik;
        private System.Windows.Forms.Label lblDurum;
        private System.Windows.Forms.Button btnYenile;
        private System.Windows.Forms.TabControl tabMain;
        private System.Windows.Forms.TabPage tabGenel;
        private System.Windows.Forms.FlowLayoutPanel pnlKartlar;
        private System.Windows.Forms.Label lblLogBaslik;
        private System.Windows.Forms.DataGridView dgvSistemLoglari;
        private System.Windows.Forms.TabPage tabOgrenciler;
        private System.Windows.Forms.GroupBox grpOgrenciForm;
        private System.Windows.Forms.TextBox txtOgrNo;
        private System.Windows.Forms.TextBox txtOgrAd;
        private System.Windows.Forms.TextBox txtOgrSoyad;
        private System.Windows.Forms.TextBox txtOgrTckn;
        private System.Windows.Forms.TextBox txtOgrTelefon;
        private System.Windows.Forms.ComboBox cmbOgrBolum;
        private System.Windows.Forms.ComboBox cmbOgrDanisman;
        private System.Windows.Forms.NumericUpDown numOgrSinif;
        private System.Windows.Forms.CheckBox chkOgrAktif;
        private System.Windows.Forms.Button btnOgrEkle;
        private System.Windows.Forms.Button btnOgrGuncelle;
        private System.Windows.Forms.Button btnOgrSil;
        private System.Windows.Forms.Button btnOgrTemizle;
        private System.Windows.Forms.DataGridView dgvOgrenciler;
        private System.Windows.Forms.TabPage tabOgretmenler;
        private System.Windows.Forms.GroupBox grpOgretmenForm;
        private System.Windows.Forms.ComboBox cmbOgrtUnvan;
        private System.Windows.Forms.TextBox txtOgrtAd;
        private System.Windows.Forms.TextBox txtOgrtSoyad;
        private System.Windows.Forms.TextBox txtOgrtTckn;
        private System.Windows.Forms.TextBox txtOgrtTelefon;
        private System.Windows.Forms.TextBox txtOgrtBrans;
        private System.Windows.Forms.ComboBox cmbOgrtBolum;
        private System.Windows.Forms.NumericUpDown numOgrtSaat;
        private System.Windows.Forms.Button btnOgrtEkle;
        private System.Windows.Forms.Button btnOgrtGuncelle;
        private System.Windows.Forms.Button btnOgrtSil;
        private System.Windows.Forms.DataGridView dgvOgretmenler;
        private System.Windows.Forms.TabPage tabDersler;
        private System.Windows.Forms.GroupBox grpDersForm;
        private System.Windows.Forms.TextBox txtDersKodu;
        private System.Windows.Forms.TextBox txtDersAdi;
        private System.Windows.Forms.NumericUpDown numDersAkts;
        private System.Windows.Forms.NumericUpDown numDersKontenjan;
        private System.Windows.Forms.ComboBox cmbDersBolum;
        private System.Windows.Forms.ComboBox cmbDersOgretmen;
        private System.Windows.Forms.ComboBox cmbDersDonem;
        private System.Windows.Forms.Button btnDersEkle;
        private System.Windows.Forms.Button btnDersSil;
        private System.Windows.Forms.GroupBox grpDersKayit;
        private System.Windows.Forms.ComboBox cmbKayitOgrenci;
        private System.Windows.Forms.ComboBox cmbKayitDers;
        private System.Windows.Forms.Button btnDerseKaydet;
        private System.Windows.Forms.DataGridView dgvDersler;
        private System.Windows.Forms.DataGridView dgvDersProgrami;
        private System.Windows.Forms.TabPage tabAkademik;
        private System.Windows.Forms.GroupBox grpNotGiris;
        private System.Windows.Forms.ComboBox cmbNotKayit;
        private System.Windows.Forms.ComboBox cmbNotSinav;
        private System.Windows.Forms.NumericUpDown numNotPuan;
        private System.Windows.Forms.Button btnNotKaydet;
        private System.Windows.Forms.GroupBox grpDevamsizlik;
        private System.Windows.Forms.ComboBox cmbDevKayit;
        private System.Windows.Forms.NumericUpDown numDevSaat;
        private System.Windows.Forms.CheckBox chkDevMazeret;
        private System.Windows.Forms.TextBox txtDevAciklama;
        private System.Windows.Forms.Button btnDevamsizlikEkle;
        private System.Windows.Forms.DataGridView dgvTranskript;
        private System.Windows.Forms.DataGridView dgvDevamsizlik;
    }
}
