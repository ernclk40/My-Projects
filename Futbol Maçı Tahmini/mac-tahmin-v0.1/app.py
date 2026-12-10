import math
import os
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="MatchPulse AI | Futbol Maçı Tahmin Sistemi v1.0",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ÖZEL MODERN SPOR ANALİTİĞİ CSS TASARIMI
st.markdown(
    """
    <style>
    .match-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 24px 28px;
        margin-bottom: 18px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.25);
        color: #f8fafc;
    }
    .team-title {
        font-size: 1.65rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin-bottom: 4px;
    }
    .elo-badge {
        display: inline-block;
        background: rgba(56, 189, 248, 0.15);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.35);
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 10px;
    }
    .form-pill {
        display: inline-block;
        width: 26px;
        height: 26px;
        line-height: 26px;
        text-align: center;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.8rem;
        margin-right: 4px;
        color: #ffffff;
    }
    .pill-G { background-color: #10b981; }
    .pill-B { background-color: #f59e0b; }
    .pill-M { background-color: #ef4444; }
    .vs-box {
        text-align: center;
        padding-top: 10px;
    }
    .vs-text {
        font-size: 1.4rem;
        font-weight: 900;
        color: #94a3b8;
        letter-spacing: 0.12em;
    }
    .verdict-chip {
        display: inline-block;
        margin-top: 8px;
        padding: 6px 14px;
        border-radius: 999px;
        background: rgba(16, 185, 129, 0.18);
        border: 1px solid rgba(16, 185, 129, 0.45);
        color: #34d399;
        font-weight: 700;
        font-size: 0.9rem;
    }
    .kpi-card {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 14px 16px;
        text-align: center;
        color: #f8fafc;
    }
    .kpi-label {
        font-size: 0.82rem;
        color: #94a3b8;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 1.45rem;
        font-weight: 800;
        color: #f8fafc;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if not os.path.exists("model_paketi.pkl") or not os.path.exists("data/super_lig_kapsamli.csv"):
    st.error("Model paketi bulunamadı. Önce terminalde `python model_egit.py` komutunu çalıştırın.")
    st.stop()


@st.cache_resource
def paketi_yukle():
    return joblib.load("model_paketi.pkl")


@st.cache_data
def veriyi_yukle():
    return pd.read_csv("data/super_lig_kapsamli.csv")


def form_rozet_html(harfler):
    return "".join([f'<span class="form-pill pill-{h}">{h}</span>' for h in harfler])


def poisson_olasik(lmbda, k):
    return (math.exp(-lmbda) * (lmbda ** k)) / math.factorial(k)


def skor_matrisi_hesapla(ev_beklenen, dep_beklenen, max_gol=4):
    matris = np.zeros((max_gol + 1, max_gol + 1))
    for i in range(max_gol + 1):
        for j in range(max_gol + 1):
            matris[i, j] = poisson_olasik(ev_beklenen, i) * poisson_olasik(dep_beklenen, j)
    return matris


paket = paketi_yukle()
df_maclar = veriyi_yukle()
profiller = paket["guncel_profiller"]
h2h_ozet = paket["h2h_ozet"]
takimlar = sorted(list(profiller.keys()))

# YAN MENÜ (SIDEBAR)
with st.sidebar:
    st.markdown("## ⚽ MatchPulse AI `v1.0`")
    st.caption("Veri Bilimi & Uygulamalı Makine Öğrenmesi Prototipi")
    st.markdown("---")

    secilen_model_adi = st.selectbox(
        "Aktif Tahmin Algoritması",
        list(paket["modeller"].keys()),
        index=list(paket["modeller"].keys()).index(paket["en_iyi_model_adi"]),
    )
    aktif_model = paket["modeller"][secilen_model_adi]
    aktif_perf = paket["performans"][secilen_model_adi]

    c_sb1, c_sb2 = st.columns(2)
    c_sb1.metric("Doğruluk", f"%{aktif_perf['accuracy']}")
    c_sb2.metric("F1 Skoru", f"%{aktif_perf['f1_score']}")

    st.info(
        f"**Veri Seti Hacmi:** {paket['toplam_mac']:,} Maç (6 Sezon)\n\n"
        f"**Özellik Sayısı:** {len(paket['ozellik_sutunlari'])} Dinamik Metrik\n\n"
        f"**Eğitim / Test:** {paket['egitim_boyutu']} / {paket['test_boyutu']} Maç"
    )

    st.markdown("### 📅 Haftalık Geliştirme Planı")
    st.markdown(
        "- **v1.0 (Şu An):** 6 sezonluk veri, Dinamik Elo, 16 özellik, 4 ML modeli ve olasılık simülatörü.\n"
        "- **v2.0 (Hafta 2):** Gerçek TFF/FBref CSV aktarımı, hiperparametre optimizasyonu (Optuna) ve SHAP analizi.\n"
        "- **v3.0 (Hafta 3):** Haftalık fikstür toplu tahmin ve PDF/Excel rapor çıktısı."
    )

# ÜST BAŞLIK
st.title("⚽ Futbol Maçı Sonucu ve Skor Tahmin Platformu")
st.markdown("6 sezonluk maç verisi, **Dinamik Elo Güç Derecelendirmesi** ve **Topluluk Öğrenmesi (Ensemble ML)** tabanlı karar destek prototipi.")

tab1, tab2, tab3, tab4 = st.tabs([
    "🎯 Maç Analiz & Tahmin Stüdyosu",
    "📈 Lig & Takım Analitiği (EDA)",
    "🧠 Model Laboratuvarı (ML)",
    "🗂️ Veri Sözlüğü & Mimari",
])

# ==================== SEKME 1: MAÇ ANALİZ & TAHMİN STÜDYOSU ====================
with tab1:
    s1, s2 = st.columns(2)
    with s1:
        ev_takim = st.selectbox("🏠 Ev Sahibi Takım", takimlar, index=takimlar.index("Galatasaray"))
    with s2:
        dep_takim = st.selectbox("✈️ Deplasman Takımı", takimlar, index=takimlar.index("Fenerbahçe"))

    if ev_takim == dep_takim:
        st.warning("Analiz yapabilmek için iki farklı takım seçmelisiniz.")
    else:
        ev_p = profiller[ev_takim]
        dep_p = profiller[dep_takim]

        # Canlı Senaryo (What-If) Simülatörü
        with st.expander("🎛️ Canlı Senaryo Simülatörü (What-If Analizi — Sunum Modu)", expanded=False):
            st.caption("Takımların güncel form veya kadro durumuna göre anlık etki simülasyonu yapın:")
            w1, w2 = st.columns(2)
            with w1:
                ev_form_etki = st.slider(f"{ev_takim} Form / Kadro Etkisi (Puan/Maç)", -0.80, 0.80, 0.0, 0.05)
            with w2:
                dep_form_etki = st.slider(f"{dep_takim} Form / Kadro Etkisi (Puan/Maç)", -0.80, 0.80, 0.0, 0.05)

        ev_son5_puan_adj = float(np.clip(ev_p["son5_puan"] + ev_form_etki, 0.0, 3.0))
        dep_son5_puan_adj = float(np.clip(dep_p["son5_puan"] + dep_form_etki, 0.0, 3.0))
        h2h_val = h2h_ozet.get(f"{ev_takim}|{dep_takim}", 1.35)

        girdi_df = pd.DataFrame([{
            "ev_elo": ev_p["elo"],
            "dep_elo": dep_p["elo"],
            "elo_farki": round(ev_p["elo"] - dep_p["elo"], 2),
            "ev_son5_puan": round(ev_son5_puan_adj, 3),
            "dep_son5_puan": round(dep_son5_puan_adj, 3),
            "form_farki": round(ev_son5_puan_adj - dep_son5_puan_adj, 3),
            "ev_ic_saha_puan": ev_p["ic_saha_puan"],
            "dep_dis_saha_puan": dep_p["dis_saha_puan"],
            "ev_son5_atilan": ev_p["son5_atilan"],
            "ev_son5_yenilen": ev_p["son5_yenilen"],
            "dep_son5_atilan": dep_p["son5_atilan"],
            "dep_son5_yenilen": dep_p["son5_yenilen"],
            "ev_son5_xg": ev_p["son5_xg"],
            "dep_son5_xg": dep_p["son5_xg"],
            "xg_farki": round(ev_p["son5_xg"] - dep_p["son5_xg"], 3),
            "h2h_ev_puan_ort": h2h_val,
        }])

        probas = dict(zip(aktif_model.classes_, aktif_model.predict_proba(girdi_df)[0]))
        p1 = round(probas.get(1, 0.0) * 100, 1)
        px_val = round(probas.get(0, 0.0) * 100, 1)
        p2 = round(probas.get(2, 0.0) * 100, 1)

        en_olasi_etiket, en_olasi_oran = max(
            [(f"{ev_takim} Kazanır (1)", p1), ("Beraberlik (X)", px_val), (f"{dep_takim} Kazanır (2)", p2)],
            key=lambda x: x[1],
        )

        # POISSON BEKLENEN GOL & SKOR MATRİSİ HESAPLAMASI
        ev_beklenen_gol = max(0.35, ((ev_p["son5_atilan"] + ev_p["son5_xg"]) / 2 + dep_p["son5_yenilen"]) / 2 + 0.18 + ev_form_etki * 0.35)
        dep_beklenen_gol = max(0.30, ((dep_p["son5_atilan"] + dep_p["son5_xg"]) / 2 + ev_p["son5_yenilen"]) / 2 + dep_form_etki * 0.35)
        skor_matrisi = skor_matrisi_hesapla(ev_beklenen_gol, dep_beklenen_gol, max_gol=4)

        en_olasi_idx = np.unravel_index(np.argmax(skor_matrisi), skor_matrisi.shape)
        tahmini_skor = f"{en_olasi_idx[0]} - {en_olasi_idx[1]}"
        ust_25_olasilik = round((1.0 - sum(skor_matrisi[i, j] for i in range(5) for j in range(5) if i + j <= 2)) * 100, 1)
        kg_var_olasilik = round((sum(skor_matrisi[i, j] for i in range(1, 5) for j in range(1, 5))) * 100, 1)

        # MAÇ KARTI (SCOREBOARD BANNER)
        st.markdown(
            f"""
            <div class="match-banner">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:16px;">
                    <div style="flex:1; min-width:220px;">
                        <div class="team-title">🏠 {ev_takim}</div>
                        <div class="elo-badge">Elo Gücü: {ev_p['elo']}</div>
                        <div>Son 5 Maç: {form_rozet_html(ev_p['form_rozetleri'])}</div>
                    </div>
                    <div class="vs-box" style="flex:1; min-width:220px;">
                        <div class="vs-text">VS</div>
                        <div style="font-size:0.85rem; color:#94a3b8; margin-top:4px;">Algoritma: {secilen_model_adi}</div>
                        <div class="verdict-chip">🎯 {en_olasi_etiket} (%{en_olasi_oran})</div>
                    </div>
                    <div style="flex:1; min-width:220px; text-align:right;">
                        <div class="team-title">{dep_takim} ✈️</div>
                        <div class="elo-badge">Elo Gücü: {dep_p['elo']}</div>
                        <div>Son 5 Maç: {form_rozet_html(dep_p['form_rozetleri'])}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 1-X-2 OLASILIK DAĞILIMI BAR GRAFİĞİ
        fig_bar = go.Figure()
        fig_bar.add_trace(go.Bar(y=["1-X-2"], x=[p1], name=f"{ev_takim} (1)", orientation="h", marker_color="#2563eb", text=f"{ev_takim}: %{p1}", textposition="inside"))
        fig_bar.add_trace(go.Bar(y=["1-X-2"], x=[px_val], name="Beraberlik (X)", orientation="h", marker_color="#64748b", text=f"Beraberlik: %{px_val}", textposition="inside"))
        fig_bar.add_trace(go.Bar(y=["1-X-2"], x=[p2], name=f"{dep_takim} (2)", orientation="h", marker_color="#dc2626", text=f"{dep_takim}: %{p2}", textposition="inside"))
        fig_bar.update_layout(
            barmode="stack",
            height=115,
            margin=dict(l=0, r=0, t=5, b=5),
            xaxis=dict(range=[0, 100], showticklabels=False, showgrid=False),
            yaxis=dict(showticklabels=False),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_bar, use_container_width=True)

        # ALT KPI KARTLARI (BEKLENEN GOL, EN OLASI SKOR, 2.5 ÜST, KG VAR)
        k1, k2, k3, k4 = st.columns(4)
        k1.markdown(f'<div class="kpi-card"><div class="kpi-label">En Olası Skor</div><div class="kpi-value">{tahmini_skor}</div></div>', unsafe_allow_html=True)
        k2.markdown(f'<div class="kpi-card"><div class="kpi-label">Beklenen Gol (xG)</div><div class="kpi-value">{ev_beklenen_gol:.2f} - {dep_beklenen_gol:.2f}</div></div>', unsafe_allow_html=True)
        k3.markdown(f'<div class="kpi-card"><div class="kpi-label">2.5 Gol Üstü İhtimali</div><div class="kpi-value">%{ust_25_olasilik}</div></div>', unsafe_allow_html=True)
        k4.markdown(f'<div class="kpi-card"><div class="kpi-label">Karşılıklı Gol (KG Var)</div><div class="kpi-value">%{kg_var_olasilik}</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # RADAR GRAFİĞİ + SKOR OLASILIK MATRİSİ
        col_radar, col_skor = st.columns(2)
        with col_radar:
            kategoriler = ["Elo Gücü", "Son 5 Maç Formu", "İç/Dış Saha Formu", "Gol Üretimi", "xG Kalitesi"]
            ev_degerler = [
                min(100, max(10, (ev_p["elo"] - 1300) / 4.5)),
                (ev_son5_puan_adj / 3.0) * 100,
                (ev_p["ic_saha_puan"] / 3.0) * 100,
                min(100, (ev_p["son5_atilan"] / 3.0) * 100),
                min(100, (ev_p["son5_xg"] / 2.8) * 100),
            ]
            dep_degerler = [
                min(100, max(10, (dep_p["elo"] - 1300) / 4.5)),
                (dep_son5_puan_adj / 3.0) * 100,
                (dep_p["dis_saha_puan"] / 3.0) * 100,
                min(100, (dep_p["son5_atilan"] / 3.0) * 100),
                min(100, (dep_p["son5_xg"] / 2.8) * 100),
            ]

            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(r=ev_degerler + [ev_degerler[0]], theta=kategoriler + [kategoriler[0]], fill="toself", name=ev_takim, line_color="#2563eb"))
            fig_radar.add_trace(go.Scatterpolar(r=dep_degerler + [dep_degerler[0]], theta=kategoriler + [kategoriler[0]], fill="toself", name=dep_takim, line_color="#dc2626"))
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                title="Takım Güç Profili Karşılaştırması (0-100 Normalize)",
                height=390,
            )
            st.plotly_chart(fig_radar, use_container_width=True)

        with col_skor:
            fig_heatmap = px.imshow(
                np.round(skor_matrisi * 100, 1),
                x=[f"{dep_takim[:10]} {j}" for j in range(5)],
                y=[f"{ev_takim[:10]} {i}" for i in range(5)],
                text_auto=True,
                color_continuous_scale="Blues",
                labels=dict(x="Deplasman Golü", y="Ev Sahibi Golü", color="Olasılık (%)"),
                title="Kesin Skor Olasılık Matrisi (Poisson Dağılımı %)",
            )
            fig_heatmap.update_layout(height=390)
            st.plotly_chart(fig_heatmap, use_container_width=True)

# ==================== SEKME 2: KEŞİFSEL VERİ ANALİZİ (EDA) ====================
with tab2:
    st.subheader("6 Sezonluk Dinamik Elo Güç Değişimi")
    secili_elo_takimlar = st.multiselect(
        "Elo Grafiğinde Gösterilecek Takımlar",
        takimlar,
        default=["Galatasaray", "Fenerbahçe", "Beşiktaş", "Trabzonspor", "Başakşehir"],
    )

    if secili_elo_takimlar:
        elo_df = df_maclar[df_maclar["Ev_Sahibi"].isin(secili_elo_takimlar)].copy()
        fig_elo = px.line(
            elo_df,
            x="Tarih",
            y="Ev_Elo_Oncesi",
            color="Ev_Sahibi",
            title="Takımların Yıllara Göre Elo Puanı Gelişimi (2020–2026)",
            labels={"Ev_Elo_Oncesi": "Elo Puanı", "Ev_Sahibi": "Takım"},
        )
        st.plotly_chart(fig_elo, use_container_width=True)

    c_eda1, c_eda2 = st.columns(2)
    with c_eda1:
        ev_xg_ort = df_maclar.groupby("Ev_Sahibi")["Ev_xG"].mean()
        ev_gol_ort = df_maclar.groupby("Ev_Sahibi")["Ev_Gol"].mean()
        xg_kiyas = pd.DataFrame({
            "Takım": ev_xg_ort.index,
            "Ortalama xG": ev_xg_ort.values,
            "Gerçekleşen Gol": ev_gol_ort.values,
        })
        fig_scatter = px.scatter(
            xg_kiyas,
            x="Ortalama xG",
            y="Gerçekleşen Gol",
            text="Takım",
            title="İç Saha Gol Beklentisi (xG) vs Gerçekleşen Gol",
            color="Gerçekleşen Gol",
            color_continuous_scale="Viridis",
        )
        fig_scatter.update_traces(textposition="top center")
        st.plotly_chart(fig_scatter, use_container_width=True)

    with c_eda2:
        sezon_ozet = df_maclar.groupby("Sezon").agg(
            Toplam_Gol=("Ev_Gol", lambda x: x.sum() + df_maclar.loc[x.index, "Dep_Gol"].sum()),
            Mac_Sayisi=("Sonuc", "count"),
        ).reset_index()
        sezon_ozet["Maç Başı Gol"] = (sezon_ozet["Toplam_Gol"] / sezon_ozet["Mac_Sayisi"]).round(2)

        fig_sezon = px.bar(
            sezon_ozet,
            x="Sezon",
            y="Maç Başı Gol",
            text="Maç Başı Gol",
            title="Sezonlara Göre Maç Başına Ortalama Gol Trendi",
            color="Maç Başı Gol",
            color_continuous_scale="Teal",
        )
        st.plotly_chart(fig_sezon, use_container_width=True)

    st.subheader("Ham Veri Seti Gezgini (2.280 Maç)")
    sezon_filtre = st.selectbox("Sezona Göre Filtrele", ["Tümü"] + sorted(df_maclar["Sezon"].unique().tolist()))
    gosterilecek_df = df_maclar if sezon_filtre == "Tümü" else df_maclar[df_maclar["Sezon"] == sezon_filtre]
    st.dataframe(gosterilecek_df.tail(25), use_container_width=True)

# ==================== SEKME 3: MODEL LABORATUVARI ====================
with tab3:
    st.subheader("4 Algoritmanın Kronolojik Test Seti Performansı")
    perf_satirlar = []
    for m_adi, m_metrik in paket["performans"].items():
        perf_satirlar.append({
            "Algoritma": m_adi,
            "Doğruluk (Accuracy %)": m_metrik["accuracy"],
            "Ağırlıklı F1 Skoru (%)": m_metrik["f1_score"],
            "Log-Loss (Düşük = Daha İyi)": m_metrik["log_loss"],
        })
    perf_df = pd.DataFrame(perf_satirlar)
    st.dataframe(perf_df, use_container_width=True)

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        cm = paket["performans"][secilen_model_adi]["confusion_matrix"]
        etiketler = ["Ev Sahibi (1)", "Beraberlik (X)", "Deplasman (2)"]
        fig_cm = px.imshow(
            cm,
            x=etiketler,
            y=etiketler,
            text_auto=True,
            color_continuous_scale="Blues",
            labels=dict(x="Model Tahmini", y="Gerçek Sonuç", color="Maç"),
            title=f"Karmaşıklık Matrisi — {secilen_model_adi}",
        )
        st.plotly_chart(fig_cm, use_container_width=True)

    with col_m2:
        onem_df = pd.DataFrame({
            "Özellik": list(paket["ozellik_onemleri"].keys()),
            "Önem Payı (%)": list(paket["ozellik_onemleri"].values()),
        }).sort_values("Önem Payı (%)", ascending=True)

        fig_fi = px.bar(
            onem_df,
            x="Önem Payı (%)",
            y="Özellik",
            orientation="h",
            title="Özellik Önem Düzeyleri (Feature Importance %)",
            color="Önem Payı (%)",
            color_continuous_scale="Blues",
        )
        st.plotly_chart(fig_fi, use_container_width=True)

# ==================== SEKME 4: VERİ SÖZLÜĞÜ & MİMARİ ====================
with tab4:
    st.subheader("Modelde Kullanılan 16 Özellik (Feature Engineering) Sözlüğü")
    sozluk_df = pd.DataFrame([
        {"Özellik Adı": "ev_elo / dep_elo / elo_farki", "Kategori": "Güç Derecelendirmesi", "Açıklama": "Maç öncesinde her iki takımın dinamik Elo puanı ve aralarındaki güç farkı."},
        {"Özellik Adı": "ev_son5_puan / dep_son5_puan / form_farki", "Kategori": "Kısa Vadeli Form", "Açıklama": "Takımların son 5 lig maçında topladıkları ortalama puan ve form farkı."},
        {"Özellik Adı": "ev_ic_saha_puan / dep_dis_saha_puan", "Kategori": "Saha Bağlamı", "Açıklama": "Ev sahibinin yalnızca iç sahadaki, deplasman ekibinin ise yalnızca dış sahadaki son 5 maç puan ortalaması."},
        {"Özellik Adı": "ev_son5_atilan / ev_son5_yenilen", "Kategori": "Hücum & Savunma", "Açıklama": "Ev sahibinin son 5 maçtaki maç başı gol atma ve yeme ortalamaları."},
        {"Özellik Adı": "dep_son5_atilan / dep_son5_yenilen", "Kategori": "Hücum & Savunma", "Açıklama": "Deplasman takımının son 5 maçtaki maç başı gol atma ve yeme ortalamaları."},
        {"Özellik Adı": "ev_son5_xg / dep_son5_xg / xg_farki", "Kategori": "İleri Analitik (xG)", "Açıklama": "Son 5 maçta üretilen beklenen gol (Expected Goals) ortalamaları ve farkı."},
        {"Özellik Adı": "h2h_ev_puan_ort", "Kategori": "İkili Rekabet (H2H)", "Açıklama": "İki takım arasındaki son karşılaşmalarda ev sahibi takımın puan ortalaması."},
    ])
    st.table(sozluk_df)

    st.info(
        "**Metodoloji Notu (Data Leakage Önlemi):** Veri seti kronolojik olarak sıralanmış; her maçın tahmininde "
        "yalnızca o maç tarihinden önce oynanmış karşılaşmaların istatistikleri kullanılmıştır. Eğitim ve test ayrımı "
        "rastgele değil, geçmişten geleceğe (%80 Eğitim — %20 Test) zaman serisi kuralına göre yapılmıştır."
    )