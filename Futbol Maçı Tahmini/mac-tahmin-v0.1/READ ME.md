# ⚽ Futbol Maçı Sonucu ve Skor Tahmin Sistemi (v0.1)

**Veri Bilimi ve Uygulamalı Makine Öğrenmesi** dersi kapsamında geliştirilen bu proje; geçmiş lig istatistiklerini, dinamik güç derecelendirmelerini ve makine öğrenmesi algoritmalarını kullanarak futbol maçlarının sonuçlarını (**1 - X - 2**) ve skor olasılıklarını tahmin eden etkileşimli bir karar destek prototipidir.

---

## 🎯 Proje Amacı ve Kapsamı
Bu ilk sürümde (**v0.1**), uçtan uca çalışan bir veri bilimi hattı (veri üretimi $\rightarrow$ özellik mühendisliği $\rightarrow$ model eğitimi ve kıyaslama $\rightarrow$ web arayüzü) oluşturulmuştur:
* **Veri Hacmi:** 6 sezonu (2020–2026) kapsayan **2.280 maçlık** sentetik lig veri seti (gol, xG, şut, isabetli şut, topla oynama, korner ve kart istatistikleri).
* **Tahmin Çıktıları:** Maç sonucu olasılıkları (`Ev Sahibi`, `Beraberlik`, `Deplasman`), Poisson dağılımı tabanlı **0-0 / 4-4 Kesin Skor Matrisi**, **2.5 Gol Üstü** ve **Karşılıklı Gol (KG Var)** ihtimalleri.

---

## ⚙️ Özellik Mühendisliği (Feature Engineering)
Veri sızıntısını (**Data Leakage**) önlemek amacıyla maçlar kronolojik olarak sıralanmış ve her karşılaşma için yalnızca o maçtan önceki veriler kullanılarak **16 dinamik özellik** üretilmiştir:
* **Dinamik Elo Güç Puanı:** Her maç sonucuna ve gol farkına göre güncellenen takım güç katsayıları ve Elo farkı.
* **Kısa Vadeli Form:** Takımların son 5 maçtaki puan, atılan gol ve yenilen gol ortalamaları.
* **İç / Dış Saha Bağlamı:** Ev sahibinin yalnızca iç saha, deplasman ekibinin ise yalnızca dış saha performans ortalamaları.
* **İleri Analitik (xG):** Son 5 maçtaki beklenen gol (Expected Goals) ortalamaları ve xG farkı.
* **İkili Rekabet (H2H):** İki takım arasındaki geçmiş karşılaşmaların puan ortalaması.

---

## 🧠 Kullanılan Makine Öğrenmesi Modelleri
Veri seti zaman sırasına göre **%80 Eğitim — %20 Test** olarak ayrılmış ve 4 farklı sınıflandırma modeli karşılaştırılmıştır:
1. **Logistic Regression** (StandardScaler pipeline ile)
2. **Random Forest Classifier**
3. **Gradient Boosting Classifier**
4. **Ensemble (Soft Voting Classifier)** — Üç modelin olasılık tahminlerini ağırlıklı olarak birleştiren topluluk modeli.

---

## 🖥️ Web Arayüzü Modülleri (`app.py`)
Streamlit ve Plotly kullanılarak geliştirilen web arayüzü **4 ana sekmeden** oluşur:
1. **Maç Analiz & Tahmin Stüdyosu:** Takım seçimi, 1-X-2 olasılık barı, takım güç kıyaslama Radar grafiği, skor olasılık ısı haritası (Heatmap) ve canlı **What-If (Senaryo) Simülatörü**.
2. **Lig & Takım Analitiği (EDA):** 6 sezonluk Elo puanı değişim grafikleri, xG vs. gerçekleşen gol dağılımı ve sezonluk gol trendleri.
3. **Model Laboratuvarı:** Algoritmaların Accuracy, F1-Score ve Log-Loss karşılaştırma tablosu, Karmaşıklık Matrisi (Confusion Matrix) ve Özellik Önem Düzeyleri (Feature Importance).
4. **Veri Sözlüğü & Mimari:** Modelde kullanılan 16 özelliğin açıklamaları ve metodoloji özeti.

---

## 📁 Klasör Yapısı

```text
mac-tahmin-v0.1/
├── data/
│   └── super_lig_kapsamli.csv   # 6 sezonluk (2.280 maç) veri seti
├── model-egit.py                # Veri hazırlama, özellik çıkarımı ve model eğitimi
├── model_paketi.pkl             # Eğitilmiş modeller ve takım profilleri
├── app.py                       # Streamlit web arayüzü
├── requirements.txt             # Gerekli Python kütüphaneleri
└── README.md                    # Proje dokümantasyonu
```

---

## 🚀 Kurulum ve Çalıştırma

1. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
2. Veri setini oluşturun ve modelleri eğitin:
   ```bash
   python model-egit.py
   ```
3. Web arayüzünü başlatın:
   ```bash
   streamlit run app.py
   ```

---

## 📅 Haftalık Geliştirme Planı
* **v0.1 (Mevcut):** 6 sezonluk veri seti, Dinamik Elo, 16 özellik, 4 ML modeli ve etkileşimli tahmin arayüzü.
* **v0.2 (Planlanan):** Gerçek sezon lig CSV verilerinin entegrasyonu, hiperparametre optimizasyonu ve XGBoost/LightGBM eklenmesi.
* **v0.3 (Planlanan):** Haftalık fikstür toplu tahmin modülü ve dışa aktarılabilir analiz raporu.