"""MatchPulse AI - model eğitimi ve değerlendirme.

Aşamalar
1. Elo parametreleri yalnızca eğitim sezonlarında ızgara arama ile ayarlanır.
2. Maç-öncesi özellikler üretilir (Elo + form + şut + rakip gücü).
3. Modeller:
   a) Gol modeli  : İki Poisson GLM (ev golü, deplasman golü) + Dixon-Coles
                    düzeltmesi -> skor matrisi -> 1/X/2, Alt/Üst, KG.
   b) Sınıflandırıcı: Çok sınıflı Lojistik Regresyon veya Gradient Boosting
                    (doğrulama sezonuna göre seçilir) -> doğrudan 1/X/2.
   c) Topluluk     : a ve b'nin ağırlıklı ortalaması (ağırlık doğrulamada seçilir).
4. Zaman-sıralı doğrulama: eğitim 2017-24, doğrulama 2024-25, test 2025-27.
   Karşılaştırma: sınıf frekansı, yalnızca-Elo modeli ve bahis şirketi oranları.
5. Seçilen ayarlarla tüm veriye yeniden eğitilip models/ klasörüne kaydedilir.

Çalıştırma:  python -m src.train
"""
import json
import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance

from .config import (MODEL_DIR, PROC_DIR, SEASONS, TEST_SEASONS, TRAIN_SEASONS,
                     VALID_SEASONS, season_label)
from .data import load_matches
from .elo import params_dict, run_elo, tune_elo
from .features import FEATURES, add_rolling_state, build_match_features, to_long
from .models import RNG, MatchPulseModel, goal_model, hgb_model, lr_model
from .probability import evaluate, fit_rho, outcome_batch

warnings.filterwarnings("ignore", category=UserWarning)


CLF_GRID = ([("Lojistik Regresyon", dict(C=c), lr_model, {"C": c}) for c in (0.01, 0.03, 0.1, 0.3, 1.0)]
            + [("Gradient Boosting", dict(lr=lr, depth=d, iters=it, leaf=lf), hgb_model,
                {"learning_rate": lr, "max_depth": d, "max_iter": it, "min_samples_leaf": lf})
               for lr, d, it, lf in [(0.03, 2, 200, 40), (0.03, 3, 200, 60), (0.05, 2, 120, 80)]])
ALPHAS = (0.001, 0.01, 0.05, 0.1, 0.5, 1.0)


# ---------------------------------------------------------------- yardımcılar
def bookmaker_probs(df):
    inv = 1.0 / df[["B365H", "B365D", "B365A"]].to_numpy(dtype=float)
    return inv / inv.sum(1, keepdims=True)


def calibration(P, y, bins=10):
    Y = np.eye(3)[y]
    p, o = P.ravel(), Y.ravel()
    edges = np.linspace(0, 1, bins + 1)
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (p >= lo) & (p < hi if hi < 1 else p <= hi)
        if m.sum():
            out.append({"bin": f"{lo:.1f}-{hi:.1f}", "pred": float(p[m].mean()),
                        "obs": float(o[m].mean()), "n": int(m.sum())})
    return out


def select_hyperparams(X, df, tr, va):
    # 1) Poisson alpha
    best_alpha, best = None, np.inf
    for a in ALPHAS:
        gh, ga = goal_model(a).fit(X[tr], df.FTHG[tr]), goal_model(a).fit(X[tr], df.FTAG[tr])
        rho = fit_rho(gh.predict(X[tr]), ga.predict(X[tr]), df.FTHG[tr], df.FTAG[tr])
        P = outcome_batch(gh.predict(X[va]), ga.predict(X[va]), rho)
        ll = evaluate(P, df.Result[va].to_numpy())["log_loss"]
        print(f"   Poisson alpha={a:<6} val logloss={ll:.4f}")
        if ll < best:
            best_alpha, best, P_pois = a, ll, P
    # 2) sınıflandırıcı
    best_spec, best = None, np.inf
    for spec in CLF_GRID:
        name, kw, maker, _ = spec
        P = maker(**kw).fit(X[tr], df.Result[tr]).predict_proba(X[va])
        ll = evaluate(P, df.Result[va].to_numpy())["log_loss"]
        print(f"   {name:<20} {kw} val logloss={ll:.4f}")
        if ll < best:
            best_spec, best, P_clf = spec, ll, P
    # 3) topluluk ağırlığı
    yv = df.Result[va].to_numpy()
    ws = np.linspace(0, 1, 21)
    lls = [evaluate(w * P_pois + (1 - w) * P_clf, yv)["log_loss"] for w in ws]
    w = float(ws[int(np.argmin(lls))])
    print(f"   topluluk ağırlığı (Poisson) w={w:.2f}  val logloss={min(lls):.4f}")
    return best_alpha, best_spec, w


# ---------------------------------------------------------------- ana akış
def main():
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    print("1) Veri yükleniyor...")
    df = load_matches()
    print(f"   {len(df)} maç, {df.Date.min().date()} -> {df.Date.max().date()}")

    print("2) Elo parametreleri ayarlanıyor (yalnızca eğitim sezonları)...")
    elo_p, elo_brier = tune_elo(df, TRAIN_SEASONS)
    print(f"   en iyi: {params_dict(elo_p)}  Brier={elo_brier:.4f}")
    pre_h, pre_a, ratings, hist = run_elo(df, elo_p)
    df["elo_h"], df["elo_a"] = pre_h, pre_a

    print("3) Özellikler üretiliyor...")
    long = add_rolling_state(to_long(df))
    X = build_match_features(df, long)

    tr = df.Season.isin(TRAIN_SEASONS).to_numpy()
    va = df.Season.isin(VALID_SEASONS).to_numpy()
    te = df.Season.isin(TEST_SEASONS).to_numpy()
    trva = tr | va
    print(f"   eğitim={tr.sum()}  doğrulama={va.sum()}  test={te.sum()}  özellik={len(FEATURES)}")

    print("4) Hiperparametre seçimi (doğrulama: 2024-25)...")
    alpha, spec, w = select_hyperparams(X, df, tr, va)

    print("5) Test değerlendirmesi (eğitim+doğrulama ile eğitilip 2025-27 üzerinde)...")
    m = MatchPulseModel(alpha, spec, w).fit(X[trva], df[trva])
    out = m.predict_all(X[te])
    yt = df.Result[te].to_numpy()
    freq = np.bincount(df.Result[trva], minlength=3) / trva.sum()
    results = {
        "MatchPulse Topluluk": evaluate(out["ensemble"], yt),
        "Poisson + Dixon-Coles": evaluate(out["poisson"], yt),
        f"{spec[0]}": evaluate(out["classifier"], yt),
        "Yalnızca Elo": evaluate(out["elo"], yt),
        "Sınıf frekansı (temel)": evaluate(np.tile(freq, (te.sum(), 1)), yt),
    }
    bm = bookmaker_probs(df[te])
    ok = ~np.isnan(bm).any(1)
    results["Bahis şirketi (B365, referans)"] = evaluate(bm[ok], yt[ok])
    for k, v in results.items():
        print(f"   {k:<32} acc={v['accuracy']:.3f}  logloss={v['log_loss']:.4f}  "
              f"brier={v['brier']:.4f}  rps={v['rps']:.4f}")

    # gol tahmini hatası
    lh, la = out["lh"], out["la"]
    goal_mae = float(np.mean(np.abs(np.r_[lh - df.FTHG[te], la - df.FTAG[te]])))
    conf = pd.crosstab(pd.Series(yt, name="gercek"),
                       pd.Series(out["ensemble"].argmax(1), name="tahmin")
                       ).reindex(index=[0, 1, 2], columns=[0, 1, 2], fill_value=0)

    print("6) Özellik önemi (permütasyon, test seti)...")
    pi = permutation_importance(m.clf, X[te], yt, scoring="neg_log_loss",
                                n_repeats=5, random_state=RNG)
    imp = sorted(zip(FEATURES, pi.importances_mean), key=lambda t: -t[1])[:12]

    print("7) Tüm veriyle son model eğitiliyor ve kaydediliyor...")
    final = MatchPulseModel(alpha, spec, w).fit(X, df)
    joblib.dump({"model": final, "elo_params": params_dict(elo_p), "features": FEATURES},
                MODEL_DIR / "matchpulse.joblib")
    df.to_pickle(PROC_DIR / "matches.pkl")
    long.to_pickle(PROC_DIR / "long.pkl")
    hist.to_pickle(PROC_DIR / "elo_history.pkl")
    pd.Series(ratings).to_pickle(PROC_DIR / "ratings.pkl")

    metrics = {
        "data": {"matches": int(len(df)), "seasons": [season_label(s) for s in SEASONS],
                 "first_date": str(df.Date.min().date()), "last_date": str(df.Date.max().date()),
                 "n_features": len(FEATURES), "train": int(tr.sum()), "valid": int(va.sum()), "test": int(te.sum()),
                 "split": {"train": [season_label(s) for s in TRAIN_SEASONS],
                           "valid": [season_label(s) for s in VALID_SEASONS],
                           "test": [season_label(s) for s in TEST_SEASONS]}},
        "elo": {**params_dict(elo_p), "train_brier": elo_brier},
        "hyper": {"poisson_alpha": alpha, "classifier": spec[0], "classifier_params": spec[3],
                  "ensemble_w_poisson": w, "dixon_coles_rho": final.rho},
        "test": results, "goal_mae": goal_mae,
        "confusion": conf.to_numpy().tolist(),
        "calibration": calibration(out["ensemble"], yt),
        "importance": [{"feature": f, "value": float(v)} for f, v in imp],
        "class_freq_test": (np.bincount(yt, minlength=3) / len(yt)).tolist(),
    }
    (MODEL_DIR / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2),
                                            encoding="utf-8")
    from .challengers import train
    train()
    print("Tamamlandı. -> models/matchpulse.joblib, models/metrics.json")


if __name__ == "__main__":
    main()

