# 🛍️ Yapay Zeka Destekli E-Ticaret Yönetim Paneli (Prototip v0.1)

Bu proje, **Yapay Zeka ile Programlama** dersi kapsamında geliştirilen web tabanlı bir e-ticaret yönetim ve karar destek sistemi prototipidir. Uygulama, klasik stok ve sipariş takibi süreçlerini veri görselleştirme ve yapay zeka destekli içgörülerle birleştirmeyi hedefler.

---

## 🎯 Projenin Amacı
E-ticaret işletmelerinin günlük operasyonlarını (ürün ekleme, stok takibi, sipariş durumu güncelleme) tek bir web arayüzünden yönetmesini sağlamak ve mağaza verilerini analiz ederek işletme sahibine otomatik stratejik öneriler sunmaktır.

> **Not:** Bu sürüm (`v0.1`), projenin temel arayüz akışını ve modüllerini göstermek amacıyla hazırlanmış başlangıç prototipidir. Veriler şu an için oturum hafızasında (`st.session_state`) tutulmaktadır; sayfa yenilendiğinde başlangıç verilerine döner.

---

## 🚀 Özellikler ve Modüller

Uygulama sol menü üzerinden erişilebilen 4 ana modülden oluşmaktadır:

1. **📊 Genel Bakış (Dashboard):**
   * Toplam ciro, satılan ürün adedi, aktif sipariş sayısı ve kritik stok uyarıları gibi temel performans göstergelerini (KPI) anlık hesaplar.
   * Haftalık satış trendini ve ürün bazlı satış dağılımını etkileşimli grafiklerle sunar.
2. **📦 Ürün & Stok Yönetimi:**
   * Yeni ürün ekleme formu ile kataloğa canlı olarak ürün eklenmesini sağlar.
   * Eklenen ürünler anında diğer sayfalardaki hesaplamalara ve grafiklere yansır.
3. **🛒 Sipariş Takibi:**
   * Mevcut siparişleri durumlarına (*Hazırlanıyor, Kargoda, Teslim Edildi*) göre filtreler.
   * Siparişlerin teslimat durumlarını canlı olarak güncellemeye olanak tanır.
4. **🤖 AI Karar Destek Asistanı:**
   * Stok seviyesi kritik eşiğin (10 adet) altına düşen ürünleri otomatik tespit edip tedarik uyarısı verir.
   * En çok satan ürünleri analiz ederek kampanya önerileri oluşturur.
   * Kullanıcının stok, indirim ve ciro hakkındaki sorularını mağaza verilerine göre yanıtlar.

---

## 🛠️ Kullanılan Teknolojiler
* **Python 3.x**
* **Streamlit:** Hızlı ve etkileşimli web arayüzü oluşturmak için.
* **Pandas:** Ürün ve sipariş tablolarının veri manipülasyonu ve analizi için.

---

## ⚙️ Kurulum ve Çalıştırma

Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki adımları izleyin:

1. **Gerekli kütüphaneyi yükleyin:**
   ```bash
   pip install streamlit
   ```

2. **Uygulamayı başlatın:**
   Terminalde proje dosyasının bulunduğu dizine gelin ve şu komutu çalıştırın:
   ```bash
   streamlit run e-ticaret-v1.py
   ```

3. Komut çalıştıktan sonra uygulama varsayılan web tarayıcınızda (`http://localhost:8501`) otomatik olarak açılacaktır.

---

## 🗺️ Gelecek Geliştirme Planı (Yol Haritası)
Prototip onayının ardından projeye eklenecek bir sonraki aşama özellikleri:
* [ ] **Kalıcı Veritabanı:** Geçici oturum hafızası yerine **SQLite** veya **PostgreSQL** entegrasyonu.
* [ ] **Gerçek LLM Entegrasyonu:** AI Asistanı modülüne **Gemini API** bağlanarak doğal dilde gelişmiş mağaza analizi.
* [ ] **Tahmine Dayalı Analitik:** Geçmiş satış verilerini kullanarak makine öğrenmesi ile gelecek ayın talep ve stok tahmini.
* [ ] **Kullanıcı Yetkilendirme:** Yönetici (Admin) ve depo personeli için giriş ekranı ve rol bazlı erişim.