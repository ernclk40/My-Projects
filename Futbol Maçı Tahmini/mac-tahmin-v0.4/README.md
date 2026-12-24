# MatchPulse AI v0.4 – Süper Lig Maç Sonucu Tahmini

Marmara Üniversitesi · Veri Bilimi ve Uygulamalı Makine Öğrenmesi dersi projesi.

Son 10 sezonun (2017-18 → 2026-27) Süper Lig maçlarıyla Elo derecelendirmesi ve makine
öğrenmesi modelleri kurar, sonuçları bir web arayüzünde sunar.

İlk açılışta tek yerel hesabını oluştur. Parola özeti instance/account.json içinde saklanır. Sunucu yeniden başlayınca tekrar giriş gerekir. Hazır modelle çalışmak için bağımlılıkları kurup python app.py çalıştırman yeterli.

## Kurulum ve çalıştırma

```bash
pip install -r requirements.txt
python -m src.download --all   # veriyi football-data.co.uk'tan indir (data/raw)
python -m src.train            # Elo + özellikler + model eğitimi (models/)
python app.py                  # http://127.0.0.1:5002
```

Sitedeki **↻ Veriyi güncelle** düğmesi güncel sezonu yeniden indirir ve modeli yeniden eğitir.
Sekmelere doğrudan bağlantı verilebilir: `/#standings`, `/#elo`, `/#team`, `/#model`.

> Bazı Türk servis sağlayıcılarında `football-data.co.uk` alan adı DNS düzeyinde engelli bir
> IP'ye çözülüyor (SSL "self-signed certificate" hatası). `src/download.py` bu durumda adı
> Cloudflare DNS-over-HTTPS ile çözüp doğru sunucuya, sertifika doğrulaması açık olarak bağlanır.

## Web arayüzü

| Sekme | İçerik |
|---|---|
| Maç Tahmini | İstenen iki takımı seç → 1/X/2 olasılıkları, beklenen gol, 0–5 skor olasılık matrisi, en olası skorlar, alt/üst, karşılıklı gol, çifte şans, adil oranlar, 4 modelin karşılaştırması, Elo grafiği, her iki takımın son 5 maçı, özellik karşılaştırması, sezon istatistikleri, aralarındaki son 5 maç |
| Puan Durumu | Güncel sezon tablosu, son 5 form, Elo |
| Elo Sıralaması | Güncel Elo ve 30 günlük değişim |
| Takım Profili | Son 10 maç, sezon istatistikleri, 10 sezonluk Elo tarihçesi |
| Model Performansı | Test metrikleri, karışıklık matrisi, kalibrasyon, özellik önemi, yöntem |

## Yöntem

1. **Veri** – `T1_<sezon>.csv` (sonuç, şut, isabetli şut, bahis oranları). 2016-17 sezonu yalnızca
   Elo ısınması için kullanılır.
2. **Elo** (`src/elo.py`) – gol farkı çarpanlı Elo; K, ev avantajı ve sezonlar arası ortalamaya
   dönüş katsayısı yalnızca eğitim sezonlarında Brier skoru ile ızgara aramada seçilir.
3. **Özellikler** (`src/features.py`, 45 adet) – maç öncesi Elo'lar ve fark; son 5 maç puan / gol /
   şut / isabetli şut; kısa (yarı ömür 6) ve uzun (yarı ömür 20 maç) vadeli üssel ortalamalar;
   son 5 rakibin ortalama Elo'su; iç saha / deplasmana özel form; hücum × savunma etkileşimi.
   Hepsi yalnızca maçtan önceki bilgiyle hesaplanır (sızıntı yok).
4. **Modeller** (`src/models.py`)
   - Ev ve deplasman golleri için iki **Poisson GLM** + **Dixon-Coles** düşük skor düzeltmesi →
     skor matrisi → 1/X/2, alt/üst, karşılıklı gol.
   - Doğrudan 1/X/2 **sınıflandırıcı** (Lojistik Regresyon ve Gradient Boosting adayları).
   - **Topluluk**: ikisinin ağırlıklı ortalaması.
5. **Doğrulama** – zaman sıralı: eğitim 2017-24, doğrulama 2024-25 (hiperparametre ve topluluk
   ağırlığı seçimi), test 2025-26 + 2026-27.

### Test sonuçları (441 maç)

| Model | Doğruluk | Log loss | Brier | RPS |
|---|---|---|---|---|
| **MatchPulse Topluluk** | **%55,6** | 0,9644 | 0,5742 | 0,1929 |
| Lojistik Regresyon | %54,0 | 0,9639 | 0,5742 | 0,1924 |
| Poisson + Dixon-Coles | %54,4 | 0,9664 | 0,5753 | 0,1935 |
| Yalnızca Elo | %52,4 | 0,9767 | 0,5834 | 0,1973 |
| Sınıf frekansı (temel) | %43,5 | 1,0744 | 0,6502 | 0,2304 |
| *Bahis şirketi B365 (referans)* | *%55,1* | *0,9488* | *0,5633* | *0,1879* |

Bahis oranları modele girdi olarak verilmez; yalnızca ulaşılması zor bir üst referanstır.
Not: Uzun vadeli form özellikleri ilk sürümden sonra eklendi. Test metriklerini iyileştirdiler
(log loss 0,9674 → 0,9644), doğrulama log loss'unu ise çok az kötüleştirdiler (0,9489 → 0,9496).

## Dosya yapısı

```
app.py                 Flask uygulaması ve REST API
src/config.py          sezonlar, bölmeler, takım adları
src/download.py        veri indirme (DoH yedekli)
src/data.py            CSV'leri birleştirme / temizleme
src/elo.py             Elo sistemi ve parametre ayarı
src/features.py        maç öncesi özellikler
src/probability.py     skor matrisi, pazarlar, metrikler
src/models.py          model sınıfları
src/train.py           eğitim + değerlendirme hattı
src/service.py         uygulamanın tahmin/istatistik servisi
templates/, static/    arayüz (HTML/CSS/JS, harici kütüphane yok)
```

API: `/api/predict?home=Galatasaray&away=Fenerbahce`, `/api/teams`, `/api/team/<id>`,
`/api/standings`, `/api/elo`, `/api/metrics`, `POST /api/refresh`.

*Tahminler olasılıksaldır; bahis tavsiyesi değildir.*


## v0.3
Python 3.11 ile çalıştırıldı. Hazır veriden yalnızca ek modelleri eğitmek için python -m src.challengers komutunu kullan. Tam eğitim de bu adımı içerir.
CatBoost ve XGBoost bağımsız karşılaştırma modelleridir. İkili beraberlik modeli 2024-25 doğrulamasında makro F1 ile eşiğini seçer.
Tahminler instance/history.sqlite içinde tutulur. Maçtan en az bir takvim günü önce kaydet. Sezon ve ev/deplasman eşleşmesi başına tek kayıt kabul edilir.
Ana sayfa fixtures.csv içindeki ileri tarihli T1 satırlarını kullanır. Veri güncelleme bu dosyayı da yenilemeyi dener.

## v0.4

Windows üzerinde MatchPulse Baslat.bat dosyasını çift tıklayın. Uygulama http://127.0.0.1:5002 adresinde açılır. Maç yorumu tahmin ve form verilerinden üretilir. Grafiklerin üzerine gelerek ayrıntıları görebilirsiniz. Kulüp logolarının kaynakları static/logos/sources.txt dosyasındadır.
