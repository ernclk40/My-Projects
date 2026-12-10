import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import (
    GradientBoostingClassifier,
    RandomForestClassifier,
    VotingClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


# 1. 6 SEZONLUK KAPSAMLI LİG VERİ SETİ OLUŞTURMA (2.280 MAÇ)
def veri_seti_olustur(dosya_yolu="data/super_lig_kapsamli.csv"):
    os.makedirs("data", exist_ok=True)
    np.random.seed(42)

    takim_profilleri = {
        "Galatasaray": {"hucum": 2.15, "savunma": 0.82, "baski": 61},
        "Fenerbahçe": {"hucum": 2.12, "savunma": 0.86, "baski": 60},
        "Beşiktaş": {"hucum": 1.80, "savunma": 1.02, "baski": 57},
        "Trabzonspor": {"hucum": 1.72, "savunma": 1.08, "baski": 55},
        "Başakşehir": {"hucum": 1.58, "savunma": 1.10, "baski": 54},
        "Samsunspor": {"hucum": 1.46, "savunma": 1.18, "baski": 50},
        "Göztepe": {"hucum": 1.44, "savunma": 1.18, "baski": 49},
        "Eyüpspor": {"hucum": 1.42, "savunma": 1.22, "baski": 51},
        "Kasımpaşa": {"hucum": 1.45, "savunma": 1.42, "baski": 49},
        "Çaykur Rizespor": {"hucum": 1.32, "savunma": 1.32, "baski": 48},
        "Alanyaspor": {"hucum": 1.30, "savunma": 1.34, "baski": 52},
        "Antalyaspor": {"hucum": 1.26, "savunma": 1.32, "baski": 48},
        "Konyaspor": {"hucum": 1.24, "savunma": 1.28, "baski": 47},
        "Sivasspor": {"hucum": 1.22, "savunma": 1.38, "baski": 46},
        "Gaziantep FK": {"hucum": 1.20, "savunma": 1.40, "baski": 46},
        "Kayserispor": {"hucum": 1.18, "savunma": 1.44, "baski": 46},
        "Ankaragücü": {"hucum": 1.15, "savunma": 1.46, "baski": 45},
        "Hatayspor": {"hucum": 1.14, "savunma": 1.50, "baski": 45},
        "Adana Demirspor": {"hucum": 1.12, "savunma": 1.56, "baski": 47},
        "Pendikspor": {"hucum": 1.06, "savunma": 1.62, "baski": 44},
    }

    takimlar = list(takim_profilleri.keys())
    sezonlar = ["2020-2021", "2021-2022", "2022-2023", "2023-2024", "2024-2025", "2025-2026"]
    maclar = []

    for s_idx, sezon in enumerate(sezonlar):
        sezon_baslangic = pd.to_datetime(f"{2020 + s_idx}-08-14")

        # Sezonluk form dalgalanması (takım güçleri yıllara göre doğal değişir)
        sezon_gucu = {}
        for t, p in takim_profilleri.items():
            sezon_gucu[t] = {
                "hucum": max(0.85, p["hucum"] + np.random.normal(0, 0.12)),
                "savunma": max(0.65, p["savunma"] + np.random.normal(0, 0.10)),
                "baski": p["baski"] + np.random.normal(0, 2.5),
            }

        # Round-Robin fikstür oluşturma (38 Hafta x 10 Maç = 380 Maç)
        rotasyon = takimlar.copy()
        np.random.shuffle(rotasyon)
        n = len(rotasyon)
        ilk_yari = []

        for hafta in range(n - 1):
            hafta_maclari = []
            for i in range(n // 2):
                t1 = rotasyon[i]
                t2 = rotasyon[n - 1 - i]
                if hafta % 2 == 0:
                    hafta_maclari.append((t1, t2))
                else:
                    hafta_maclari.append((t2, t1))
            ilk_yari.append(hafta_maclari)
            rotasyon = [rotasyon[0]] + [rotasyon[-1]] + rotasyon[1:-1]

        tum_haftalar = ilk_yari + [[(dep, ev) for ev, dep in h] for h in ilk_yari]

        for h_idx, hafta_maclari in enumerate(tum_haftalar):
            hafta_tarihi = sezon_baslangic + pd.Timedelta(days=h_idx * 7)
            for m_idx, (ev, dep) in enumerate(hafta_maclari):
                gun_kaymasi = m_idx % 4  # Cuma - Pazartesi arası dağılım
                mac_tarihi = hafta_tarihi + pd.Timedelta(days=gun_kaymasi)

                ev_p = sezon_gucu[ev]
                dep_p = sezon_gucu[dep]

                # Beklenen Gol (xG) hesaplama (Ev sahibi avantajı +0.26)
                ev_xg = round(float(np.clip((ev_p["hucum"] * dep_p["savunma"]) / 1.32 + 0.26 + np.random.normal(0, 0.18), 0.25, 4.2)), 2)
                dep_xg = round(float(np.clip((dep_p["hucum"] * ev_p["savunma"]) / 1.42 + np.random.normal(0, 0.18), 0.20, 3.8)), 2)

                ev_gol = int(np.random.poisson(ev_xg))
                dep_gol = int(np.random.poisson(dep_xg))

                # Maç içi detaylı istatistikler
                ev_sut = max(ev_gol + 1, int(np.random.poisson(ev_xg * 7.2 + 3)))
                dep_sut = max(dep_gol + 1, int(np.random.poisson(dep_xg * 6.8 + 2.5)))
                ev_isabet = min(ev_sut, max(ev_gol, int(round(ev_sut * np.random.uniform(0.32, 0.48)))))
                dep_isabet = min(dep_sut, max(dep_gol, int(round(dep_sut * np.random.uniform(0.30, 0.46)))))

                raw_poss = 52 + (ev_p["baski"] - dep_p["baski"]) * 0.65 + np.random.normal(0, 4)
                ev_topla_oynama = int(np.clip(round(raw_poss), 30, 72))
                dep_topla_oynama = 100 - ev_topla_oynama

                ev_korner = max(1, int(np.random.poisson(ev_sut * 0.36)))
                dep_korner = max(1, int(np.random.poisson(dep_sut * 0.34)))
                ev_sari = int(np.random.poisson(2.1))
                dep_sari = int(np.random.poisson(2.4))

                if ev_gol > dep_gol:
                    sonuc = 1
                elif ev_gol == dep_gol:
                    sonuc = 0
                else:
                    sonuc = 2

                maclar.append({
                    "Tarih": mac_tarihi,
                    "Sezon": sezon,
                    "Hafta": h_idx + 1,
                    "Ev_Sahibi": ev,
                    "Deplasman": dep,
                    "Ev_Gol": ev_gol,
                    "Dep_Gol": dep_gol,
                    "Ev_xG": ev_xg,
                    "Dep_xG": dep_xg,
                    "Ev_Sut": ev_sut,
                    "Dep_Sut": dep_sut,
                    "Ev_Isabetli_Sut": ev_isabet,
                    "Dep_Isabetli_Sut": dep_isabet,
                    "Ev_Topla_Oynama": ev_topla_oynama,
                    "Dep_Topla_Oynama": dep_topla_oynama,
                    "Ev_Korner": ev_korner,
                    "Dep_Korner": dep_korner,
                    "Ev_Sari_Kart": ev_sari,
                    "Dep_Sari_Kart": dep_sari,
                    "Sonuc": sonuc,
                })

    df = pd.DataFrame(maclar).sort_values(["Tarih", "Hafta"]).reset_index(drop=True)
    df.to_csv(dosya_yolu, index=False, encoding="utf-8-sig")
    return df


# 2. DİNAMİK ELO + 16 ÖZELLİKLİ FEATURE ENGINEERING
def ozellik_muhendisligi(df):
    takimlar = sorted(df["Ev_Sahibi"].unique())
    elo_puanlari = {t: 1500.0 for t in takimlar}
    genel_gecmis = {t: [] for t in takimlar}
    ic_saha_gecmis = {t: [] for t in takimlar}
    dis_saha_gecmis = {t: [] for t in takimlar}
    h2h_gecmis = {}

    ev_elo_listesi = []
    dep_elo_listesi = []
    ozellik_satirlari = []

    for _, row in df.iterrows():
        ev = row["Ev_Sahibi"]
        dep = row["Deplasman"]

        ev_elo = elo_puanlari[ev]
        dep_elo = elo_puanlari[dep]
        ev_elo_listesi.append(round(ev_elo, 1))
        dep_elo_listesi.append(round(dep_elo, 1))

        # Sadece geçmiş veriler kullanılarak özellik çıkarılır (Data Leakage = 0)
        if (
            len(genel_gecmis[ev]) >= 5
            and len(genel_gecmis[dep]) >= 5
            and len(ic_saha_gecmis[ev]) >= 3
            and len(dis_saha_gecmis[dep]) >= 3
        ):
            ev5 = genel_gecmis[ev][-5:]
            dep5 = genel_gecmis[dep][-5:]
            ev_ic5 = ic_saha_gecmis[ev][-5:]
            dep_dis5 = dis_saha_gecmis[dep][-5:]

            ev_puan = np.mean([m["puan"] for m in ev5])
            dep_puan = np.mean([m["puan"] for m in dep5])
            ev_atilan = np.mean([m["atilan"] for m in ev5])
            ev_yenilen = np.mean([m["yenilen"] for m in ev5])
            dep_atilan = np.mean([m["atilan"] for m in dep5])
            dep_yenilen = np.mean([m["yenilen"] for m in dep5])
            ev_xg_ort = np.mean([m["xg"] for m in ev5])
            dep_xg_ort = np.mean([m["xg"] for m in dep5])
            ev_ic_puan = np.mean([m["puan"] for m in ev_ic5])
            dep_dis_puan = np.mean([m["puan"] for m in dep_dis5])

            h2h_kayit = h2h_gecmis.get((ev, dep), [])
            h2h_ev_ort = np.mean(h2h_kayit[-4:]) if len(h2h_kayit) > 0 else 1.35

            ozellik_satirlari.append({
                "Tarih": row["Tarih"],
                "Sezon": row["Sezon"],
                "Ev_Sahibi": ev,
                "Deplasman": dep,
                "ev_elo": round(ev_elo, 2),
                "dep_elo": round(dep_elo, 2),
                "elo_farki": round(ev_elo - dep_elo, 2),
                "ev_son5_puan": round(ev_puan, 3),
                "dep_son5_puan": round(dep_puan, 3),
                "form_farki": round(ev_puan - dep_puan, 3),
                "ev_ic_saha_puan": round(ev_ic_puan, 3),
                "dep_dis_saha_puan": round(dep_dis_puan, 3),
                "ev_son5_atilan": round(ev_atilan, 3),
                "ev_son5_yenilen": round(ev_yenilen, 3),
                "dep_son5_atilan": round(dep_atilan, 3),
                "dep_son5_yenilen": round(dep_yenilen, 3),
                "ev_son5_xg": round(ev_xg_ort, 3),
                "dep_son5_xg": round(dep_xg_ort, 3),
                "xg_farki": round(ev_xg_ort - dep_xg_ort, 3),
                "h2h_ev_puan_ort": round(h2h_ev_ort, 3),
                "Sonuc": row["Sonuc"],
            })

        # Maç sonrası istatistik ve Elo güncellemesi
        sonuc = row["Sonuc"]
        ev_puan_mac = 3 if sonuc == 1 else (1 if sonuc == 0 else 0)
        dep_puan_mac = 3 if sonuc == 2 else (1 if sonuc == 0 else 0)
        ev_harf = "G" if sonuc == 1 else ("B" if sonuc == 0 else "M")
        dep_harf = "G" if sonuc == 2 else ("B" if sonuc == 0 else "M")

        genel_gecmis[ev].append({
            "puan": ev_puan_mac,
            "atilan": row["Ev_Gol"],
            "yenilen": row["Dep_Gol"],
            "xg": row["Ev_xG"],
            "isabet": row["Ev_Isabetli_Sut"],
            "harf": ev_harf,
        })
        genel_gecmis[dep].append({
            "puan": dep_puan_mac,
            "atilan": row["Dep_Gol"],
            "yenilen": row["Ev_Gol"],
            "xg": row["Dep_xG"],
            "isabet": row["Dep_Isabetli_Sut"],
            "harf": dep_harf,
        })

        ic_saha_gecmis[ev].append({"puan": ev_puan_mac, "atilan": row["Ev_Gol"], "yenilen": row["Dep_Gol"]})
        dis_saha_gecmis[dep].append({"puan": dep_puan_mac, "atilan": row["Dep_Gol"], "yenilen": row["Ev_Gol"]})
        h2h_gecmis.setdefault((ev, dep), []).append(ev_puan_mac)

        # Elo Puanı Güncellemesi (Ev sahibi +65 Elo avantajı ile)
        beklenen_ev = 1.0 / (1.0 + 10.0 ** ((dep_elo - (ev_elo + 65.0)) / 400.0))
        gercek_ev = 1.0 if sonuc == 1 else (0.5 if sonuc == 0 else 0.0)
        gol_farki_katsayi = 1.0 + 0.15 * abs(row["Ev_Gol"] - row["Dep_Gol"])
        k_faktor = 22.0 * gol_farki_katsayi

        elo_puanlari[ev] = ev_elo + k_faktor * (gercek_ev - beklenen_ev)
        elo_puanlari[dep] = dep_elo + k_faktor * ((1.0 - gercek_ev) - (1.0 - beklenen_ev))

    df["Ev_Elo_Oncesi"] = ev_elo_listesi
    df["Dep_Elo_Oncesi"] = dep_elo_listesi
    df.to_csv("data/super_lig_kapsamli.csv", index=False, encoding="utf-8-sig")

    # Web arayüzünde canlı tahmin için takımların güncel profil özeti
    guncel_profiller = {}
    for t in takimlar:
        son5 = genel_gecmis[t][-5:]
        ic5 = ic_saha_gecmis[t][-5:]
        dis5 = dis_saha_gecmis[t][-5:]
        guncel_profiller[t] = {
            "elo": round(float(elo_puanlari[t]), 1),
            "son5_puan": round(float(np.mean([m["puan"] for m in son5])), 2),
            "son5_atilan": round(float(np.mean([m["atilan"] for m in son5])), 2),
            "son5_yenilen": round(float(np.mean([m["yenilen"] for m in son5])), 2),
            "son5_xg": round(float(np.mean([m["xg"] for m in son5])), 2),
            "son5_isabet": round(float(np.mean([m["isabet"] for m in son5])), 2),
            "ic_saha_puan": round(float(np.mean([m["puan"] for m in ic5])), 2),
            "dis_saha_puan": round(float(np.mean([m["puan"] for m in dis5])), 2),
            "form_rozetleri": [m["harf"] for m in son5],
        }

    h2h_ozet = {f"{k[0]}|{k[1]}": round(float(np.mean(v[-4:])), 2) for k, v in h2h_gecmis.items()}
    return pd.DataFrame(ozellik_satirlari), guncel_profiller, h2h_ozet


# 3. 4 FARKLI MODELİN EĞİTİMİ VE KARŞILAŞTIRMASI
def modelleri_egit():
    df_ham = veri_seti_olustur()
    df_ozellik, guncel_profiller, h2h_ozet = ozellik_muhendisligi(df_ham)

    ozellik_sutunlari = [
        "ev_elo",
        "dep_elo",
        "elo_farki",
        "ev_son5_puan",
        "dep_son5_puan",
        "form_farki",
        "ev_ic_saha_puan",
        "dep_dis_saha_puan",
        "ev_son5_atilan",
        "ev_son5_yenilen",
        "dep_son5_atilan",
        "dep_son5_yenilen",
        "ev_son5_xg",
        "dep_son5_xg",
        "xg_farki",
        "h2h_ev_puan_ort",
    ]

    X = df_ozellik[ozellik_sutunlari]
    y = df_ozellik["Sonuc"]

    # Kronolojik %80 Eğitim - %20 Test Ayrımı
    bolme = int(len(df_ozellik) * 0.80)
    X_train, X_test = X.iloc[:bolme], X.iloc[bolme:]
    y_train, y_test = y.iloc[:bolme], y.iloc[bolme:]

    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, C=0.5, random_state=42))
    rf = RandomForestClassifier(n_estimators=220, max_depth=7, min_samples_leaf=5, random_state=42)
    gb = GradientBoostingClassifier(n_estimators=140, learning_rate=0.04, max_depth=3, random_state=42)
    ensemble = VotingClassifier(
        estimators=[("lr", lr), ("rf", rf), ("gb", gb)],
        voting="soft",
        weights=[2, 1, 1],
    )

    modeller = {
        "Logistic Regression": lr,
        "Random Forest": rf,
        "Gradient Boosting": gb,
        "Ensemble (Soft Voting)": ensemble,
    }

    sonuclar = {}
    egitilmis_modeller = {}
    en_iyi_isim = ""
    en_yuksek_acc = -1.0

    for isim, model in modeller.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_proba = model.predict_proba(X_test)

        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average="weighted")
        ll = log_loss(y_test, y_proba)
        cm = confusion_matrix(y_test, y_pred, labels=[1, 0, 2])
        rapor = classification_report(
            y_test,
            y_pred,
            labels=[1, 0, 2],
            target_names=["Ev Sahibi (1)", "Beraberlik (X)", "Deplasman (2)"],
            output_dict=True,
            zero_division=0,
        )

        sonuclar[isim] = {
            "accuracy": round(acc * 100, 2),
            "f1_score": round(f1 * 100, 2),
            "log_loss": round(ll, 4),
            "confusion_matrix": cm.tolist(),
            "rapor": rapor,
        }
        egitilmis_modeller[isim] = model

        if acc > en_yuksek_acc:
            en_yuksek_acc = acc
            en_iyi_isim = isim

    rf_egitilmis = egitilmis_modeller["Random Forest"]
    ozellik_onemleri = dict(
        zip(ozellik_sutunlari, np.round(rf_egitilmis.feature_importances_ * 100, 2))
    )

    paket = {
        "modeller": egitilmis_modeller,
        "en_iyi_model_adi": en_iyi_isim,
        "ozellik_sutunlari": ozellik_sutunlari,
        "guncel_profiller": guncel_profiller,
        "h2h_ozet": h2h_ozet,
        "performans": sonuclar,
        "ozellik_onemleri": ozellik_onemleri,
        "toplam_mac": len(df_ham),
        "egitim_boyutu": len(X_train),
        "test_boyutu": len(X_test),
    }

    joblib.dump(paket, "model_paketi.pkl")
    print(f"Toplam {len(df_ham)} maçlık veri seti ve 16 özellik hazırlandı.")
    for isim, m in sonuclar.items():
        print(f"{isim:24s} | Accuracy: %{m['accuracy']} | F1: %{m['f1_score']} | LogLoss: {m['log_loss']}")
    print(f"Varsayılan En İyi Model: {en_iyi_isim}")


if __name__ == "__main__":
    modelleri_egit()