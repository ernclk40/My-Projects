# Stockly

Stockly, küçük mağazaların ürün, stok ve siparişlerini tek ekrandan takip edebildiği Türkçe ve İngilizce bir yerel yönetim panelidir.

[![Stockly genel bakış](demo/preview.jpg)](demo/stockly.mp4)

[▶ Ekran kaydını izle veya indir (MP4)](demo/stockly.mp4)

## Neler yapabilirsiniz?

- Ürün ekleyin, fiyatı ve stoğu düzenleyin, ürün görseli yükleyin.
- Yeni sipariş oluşturun ve kargo durumunu güncelleyin. Yeni siparişlerde stok otomatik düşer, iptal işlemi stoğu geri yükler.
- İptal edilen siparişleri hariç tutan haftalık ciro grafiğini inceleyin. İlk görünüm son siparişin haftasını gösterir.
- Yerel asistandan stok, sipariş ve satış özeti alın. İsterseniz Gemini ile serbest metin soruları sorun.
- Açık ve koyu tema arasında geçiş yapın.

## Kurulum

Python 3.11 ile test edilmiştir. Proje klasöründe aşağıdaki komutları çalıştırın.

~~~sh
python -m pip install -r requirements.txt
python app.py
~~~

Tarayıcıda [Stockly’yi açın](http://127.0.0.1:8503/). Sunucuyu durdurmak için Ctrl+C kullanın.

İlk açılışta SQLite veritabanı beş örnek ürün ve dört örnek siparişle oluşturulur. Başlangıç siparişleri geçmiş kayıtları temsil eder ve stok hareketlerine bağlı değildir. Ürün satış adetleri örnek geçmiş satışları da içerir.

## İsteğe bağlı Gemini bağlantısı

Yerel analiz için API anahtarı gerekmez. Gemini 3.5 Flash-Lite için GEMINI_API_KEY ortam değişkenini tanımlayın veya app.py yanında gemini.key adlı bir dosyada yalnızca anahtarı saklayın. Sayfayı yenileyin.

Gemini etkin olduğunda serbest metin soruları, ürün adları, fiyatlar, stok ve satış adetleri, haftalık ciro ve sipariş sayıları Google’a gönderilir. Hazır sorular yerelde yanıtlanır. Videoda yalnızca yerel analiz kullanılmıştır.

## Test ve kullanım kapsamı

~~~sh
python test_orders.py
~~~

Testler geçici bir veritabanı ve örnek Gemini yanıtı kullanır. Uygulama Python, SQLite, Pillow, HTML, CSS ve JavaScript ile geliştirilmiştir. Sunucu yalnızca yerel erişim için tasarlanmıştır. Kullanıcı kimlik doğrulaması yoktur. API anahtarlarını ve gerçek mağaza veritabanını paylaşmayın.

