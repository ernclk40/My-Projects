"""Additional estimators and local sensitivity of the production ensemble."""
import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from .config import MODEL_DIR, PROC_DIR, TRAIN_SEASONS, VALID_SEASONS, TEST_SEASONS
from .features import build_match_features
from .probability import evaluate

FILE = MODEL_DIR / "challengers.joblib"


def draw_features(x):
    return np.column_stack([x.elo_diff.abs().fillna(0)/200,
                            x.filter(regex="^(h|a)_g[fa]_ewm$").mean(axis=1).fillna(1.3),
                            (x.h_pts5-x.a_pts5).abs().fillna(0)])


def train():
    df = pd.read_pickle(PROC_DIR / "matches.pkl")
    x = build_match_features(df, pd.read_pickle(PROC_DIR / "long.pkl")).astype(float)
    tr, va, te = [df.Season.isin(s) for s in (TRAIN_SEASONS, VALID_SEASONS, TEST_SEASONS)]
    y = df.Result.astype(int)
    models = {
        "CatBoost": CatBoostClassifier(iterations=130, depth=4, learning_rate=.045,
                    random_seed=42, verbose=False, allow_writing_files=False, thread_count=3),
        "XGBoost": XGBClassifier(n_estimators=110, max_depth=3, learning_rate=.04,
                    min_child_weight=12, random_state=42, n_jobs=3)}
    scores = {}
    for key, model in models.items():
        model.fit(x[tr | va], y[tr | va])
        scores[key] = evaluate(model.predict_proba(x[te]), y[te].to_numpy())
        model.fit(x, y)
    z = draw_features(x)
    draw = LogisticRegression()
    target = y.eq(1).to_numpy()
    draw.fit(z[tr], target[tr])
    p = draw.predict_proba(z[va])[:, 1]
    threshold = max(np.arange(.15, .401, .005), key=lambda t: f1_score(target[va], p >= t, average="macro"))
    draw.fit(z[tr | va], target[tr | va])
    p = draw.predict_proba(z[te])[:, 1]
    signal = p >= threshold
    stats = dict(threshold=float(threshold), flagged=int(signal.sum()), actual=int(target[te].sum()),
                 hits=int((signal & target[te]).sum()), n=len(p), brier=float(np.mean((p-target[te])**2)))
    draw.fit(z, target)
    print(scores, stats)
    joblib.dump(dict(models=models, scores=scores, draw=draw, stats=stats, median=x.median()), FILE)


def explain(model, x, median):
    groups = {"Elo gücü": "elo", "Son 5 maç": r"_[a-z]+5$", "Yakın dönem formu": "_ewm$",
              "Uzun dönem formu": "_lt$", "Hücum ve savunma eşleşmesi": "^att_"}
    # Keep venue and opponent strength separate from other rolling statistics.
    groups["Son 5 maç"] = r"_(pts|gf|ga|sf|sa|stf|sta)5$"
    groups["Saha ve rakip geçmişi"] = r"_(vgf|vga|sos)5$"
    batch = pd.concat([x]*(len(groups)+1), ignore_index=True)
    for i, pattern in enumerate(groups.values(), 1):
        cols = x.filter(regex=pattern).columns
        batch.loc[i, cols] = median[cols].values
    p = model.predict_all(batch)["ensemble"]
    k = int(p[0].argmax())
    return dict(outcome=k, changes=sorted([dict(label=name, delta=float(p[0,k]-v[k]))
           for name, v in zip(groups, p[1:])], key=lambda r: -abs(r["delta"])))


if __name__ == "__main__":
    train()
