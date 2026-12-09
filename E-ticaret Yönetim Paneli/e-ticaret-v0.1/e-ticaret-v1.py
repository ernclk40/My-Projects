import streamlit as st
import pandas as pd
from datetime import datetime

# Sayfa ayarları
st.set_page_config(
    page_title="AI E-Ticaret Yönetim Paneli",
    page_icon="🛍️",
    layout="wide"
)

# --- BAŞLANGIÇ VERİLERİ (Oturum Hafızası) ---
if "urunler" not in st.session_state:
    st.session_state.urunler = pd.DataFrame([
        {"ID": "URN-101", "Ürün Adı": "Kablosuz Oyuncu Kulaklığı", "Kategori": "Elektronik", "Fiyat (₺)": 1850, "Stok": 24, "Satış Adedi": 142},
        {"ID": "URN-102", "Ürün Adı": "Mekanik RGB Klavye", "Kategori": "Elektronik", "Fiyat (₺)": 2400, "Stok": 6, "Satış Adedi": 98},
        {"ID": "URN-103", "Ürün Adı": "Ergonomik Çalışma Koltuğu", "Kategori": "Ofis", "Fiyat (₺)": 6500, "Stok": 4, "Satış Adedi": 35},
        {"ID": "URN-104", "Ürün Adı": "Termos Çelik Kupa 500ml", "Kategori": "Aksesuar", "Fiyat (₺)": 450, "Stok": 58, "Satış Adedi": 210},
        {"ID": "URN-105", "Ürün Adı": "Laptop Soğutucu Stand", "Kategori": "Elektronik", "Fiyat (₺)": 780, "Stok": 9, "Satış Adedi": 115},
    ])

if "siparisler" not in st.session_state:
    st.session_state.siparisler = pd.DataFrame([
        {"Sipariş No": "#SIP-5041", "Müşteri": "Ahmet Yılmaz", "Ürün": "Kablosuz Oyuncu Kulaklığı", "Tutar (₺)": 1850, "Durum": "Teslim Edildi", "Tarih": "2026-12-07"},
        {"Sipariş No": "#SIP-5042", "Müşteri": "Zeynep Kaya", "Ürün": "Ergonomik Çalışma Koltuğu", "Tutar (₺)": 6500, "Durum": "Kargoda", "Tarih": "2026-12-08"},
        {"Sipariş No": "#SIP-5043", "Müşteri": "Mehmet Demir", "Ürün": "Mekanik RGB Klavye", "Tutar (₺)": 2400, "Durum": "Hazırlanıyor", "Tarih": "2026-12-09"},
        {"Sipariş No": "#SIP-5044", "Müşteri": "Elif Şahin", "Ürün": "Termos Çelik Kupa 500ml", "Tutar (₺)": 450, "Durum": "Hazırlanıyor", "Tarih": "2026-12-09"},
    ])

# --- SOL MENÜ ---
st.sidebar.title("🛍️ Yönetim Paneli")
st.sidebar.caption("Yapay Zeka Destekli E-Ticaret v0.1")
sayfa = st.sidebar.radio(
    "Menü",
    ["📊 Genel Bakış", "📦 Ürün & Stok Yönetimi", "🛒 Sipariş Takibi", "🤖 AI Karar Destek Asistanı"]
)

st.sidebar.divider()
st.sidebar.info("Prototip Sürüm: Veriler oturum boyunca canlı güncellenir.")

# --- 1. GENEL BAKIŞ ---
if sayfa == "📊 Genel Bakış":
    st.title("📊 Mağaza Genel Bakış")
    
    df_urun = st.session_state.urunler
    toplam_ciro = (df_urun["Fiyat (₺)"] * df_urun["Satış Adedi"]).sum()
    toplam_satis = df_urun["Satış Adedi"].sum()
    kritik_stok = len(df_urun[df_urun["Stok"] < 10])
    aktif_siparis = len(st.session_state.siparisler[st.session_state.siparisler["Durum"] != "Teslim Edildi"])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Toplam Ciro", f"₺{toplam_ciro:,.0f}", "+%14.2")
    col2.metric("Toplam Satılan Ürün", f"{toplam_satis} Adet", "+28 bugün")
    col3.metric("Aktif Siparişler", f"{aktif_siparis} Sipariş", "Kargo bekliyor")
    col4.metric("Kritik Stok Uyarısı", f"{kritik_stok} Ürün", "10 adedin altı", delta_color="inverse")

    st.divider()

    grafik_col1, grafik_col2 = st.columns(2)
    with grafik_col1:
        st.subheader("Haftalık Satış Trendi (₺)")
        gunluk_veri = pd.DataFrame({
            "Gün": ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"],
            "Ciro": [42000, 38500, 51000, 49200, 68000, 84500, 79000]
        }).set_index("Gün")
        st.area_chart(gunluk_veri)

    with grafik_col2:
        st.subheader("Ürün Bazlı Satış Adetleri")
        st.bar_chart(df_urun.set_index("Ürün Adı")["Satış Adedi"])

# --- 2. ÜRÜN & STOK YÖNETİMİ ---
elif sayfa == "📦 Ürün & Stok Yönetimi":
    st.title("📦 Ürün ve Stok Yönetimi")

    with st.expander("➕ Yeni Ürün Ekle", expanded=True):
        with st.form("yeni_urun_formu", clear_on_submit=True):
            c1, c2, c3, c4 = st.columns(4)
            ad = c1.text_input("Ürün Adı", placeholder="Örn: Kablosuz Mouse")
            kategori = c2.selectbox("Kategori", ["Elektronik", "Ofis", "Aksesuar", "Giyim"])
            fiyat = c3.number_input("Fiyat (₺)", min_value=1, value=500)
            stok = c4.number_input("Başlangıç Stoğu", min_value=0, value=20)
            
            if st.form_submit_button("Ürünü Sisteme Ekle"):
                if ad.strip():
                    yeni_id = f"URN-{101 + len(st.session_state.urunler)}"
                    yeni_satir = pd.DataFrame([{
                        "ID": yeni_id, "Ürün Adı": ad, "Kategori": kategori,
                        "Fiyat (₺)": fiyat, "Stok": stok, "Satış Adedi": 0
                    }])
                    st.session_state.urunler = pd.concat([st.session_state.urunler, yeni_satir], ignore_index=True)
                    st.success(f"'{ad}' başarıyla eklendi!")
                else:
                    st.warning("Lütfen bir ürün adı girin.")

    st.subheader("Mevcut Ürün Kataloğu")
    st.dataframe(st.session_state.urunler, use_container_width=True, hide_index=True)

# --- 3. SİPARİŞ TAKİBİ ---
elif sayfa == "🛒 Sipariş Takibi":
    st.title("🛒 Sipariş Yönetimi")
    
    durum_filtre = st.selectbox("Duruma Göre Filtrele", ["Tümü", "Hazırlanıyor", "Kargoda", "Teslim Edildi"])
    df_sip = st.session_state.siparisler
    
    if durum_filtre != "Tümü":
        df_sip = df_sip[df_sip["Durum"] == durum_filtre]
        
    st.dataframe(df_sip, use_container_width=True, hide_index=True)

    st.subheader("Sipariş Durumu Güncelle")
    col_s1, col_s2, col_s3 = st.columns([2, 2, 1])
    secilen_sip = col_s1.selectbox("Sipariş Seç", st.session_state.siparisler["Sipariş No"])
    yeni_durum = col_s2.selectbox("Yeni Durum", ["Hazırlanıyor", "Kargoda", "Teslim Edildi", "İptal Edildi"])
    if col_s3.button("Güncelle", use_container_width=True):
        idx = st.session_state.siparisler[st.session_state.siparisler["Sipariş No"] == secilen_sip].index
        st.session_state.siparisler.loc[idx, "Durum"] = yeni_durum
        st.success(f"{secilen_sip} durumu '{yeni_durum}' olarak güncellendi.")
        st.rerun()

# --- 4. AI KARAR DESTEK ASİSTANI ---
elif sayfa == "🤖 AI Karar Destek Asistanı":
    st.title("🤖 AI Mağaza Analiz ve Karar Destek Asistanı")
    st.caption("Bu modül mağaza verilerini analiz ederek otomatik stok ve kampanya önerileri üretir.")

    df_urun = st.session_state.urunler
    kritik = df_urun[df_urun["Stok"] < 10]
    en_cok_satan = df_urun.loc[df_urun["Satış Adedi"].idxmax()]

    st.subheader("⚡ Otomatik AI İçgörüleri")
    if not kritik.empty:
        urun_listesi = ", ".join(kritik["Ürün Adı"].tolist())
        st.error(f"**Acil Tedarik Uyarısı:** {urun_listesi} ürünlerinde stok 10 adedin altına düştü. Satış hızına göre 4 gün içinde tükenebilir.")
    
    st.success(f"**Yıldız Ürün Önerisi:** En çok satan ürün **{en_cok_satan['Ürün Adı']}** ({en_cok_satan['Satış Adedi']} satış). Bu ürünün yanına tamamlayıcı ürün kampanyası önerilir.")

    st.divider()
    st.subheader("💬 Mağaza Asistanına Soru Sor")
    # İleride buraya gerçek LLM API (ör. Gemini API) entegre edilecek
    soru = st.text_input("Örn: Hangi ürüne indirim yapmalıyım? veya Stok durumu nasıl?")
    if st.button("Analiz Et") and soru:
        soru_kucuk = soru.lower()
        if "stok" in soru_kucuk or "tedarik" in soru_kucuk:
            st.write(f"🤖 **AI Yanıtı:** Şu an toplam {len(df_urun)} aktif ürün var. Kritik seviyede ({len(kritik)} ürün) olanlar için tedarik siparişi oluşturulmalı.")
        elif "indirim" in soru_kucuk or "kampanya" in soru_kucuk:
            en_az_satan = df_urun.loc[df_urun["Satış Adedi"].idxmin()]
            st.write(f"🤖 **AI Yanıtı:** Satış adedi en düşük olan **{en_az_satan['Ürün Adı']}** ({en_az_satan['Satış Adedi']} adet) için %15 sepet indirimi tanımlayarak stok devir hızını artırabilirsiniz.")
        else:
            st.write(f"🤖 **AI Yanıtı:** Mağazanızın güncel toplam cirosu **₺{(df_urun['Fiyat (₺)'] * df_urun['Satış Adedi']).sum():,.0f}**. Elektronik kategorisi cironun ana lokomotifi durumunda.")