"""Model tanımları (eğitim ve web uygulaması ortak kullanır)."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, PoissonRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .probability import fit_rho, outcome_batch

RNG = 42


def goal_model(alpha):
    return Pipeline([("imp", SimpleImputer()), ("sc", StandardScaler()),
                     ("m", PoissonRegressor(alpha=alpha, max_iter=2000))])


def lr_model(C):
    return Pipeline([("imp", SimpleImputer()), ("sc", StandardScaler()),
                     ("m", LogisticRegression(C=C, max_iter=3000))])


def hgb_model(lr, depth, iters, leaf):
    return Pipeline([("imp", SimpleImputer()),
                     ("m", HistGradientBoostingClassifier(
                         learning_rate=lr, max_depth=depth, max_iter=iters,
                         min_samples_leaf=leaf, l2_regularization=1.0, random_state=RNG))])


class MatchPulseModel:
    """Gol modeli + sınıflandırıcı + Elo temel modeli + topluluk."""

    def __init__(self, alpha, clf_spec, w):
        self.alpha, self.clf_spec, self.w = alpha, clf_spec, w

    def fit(self, X, df):
        self.gh = goal_model(self.alpha).fit(X, df["FTHG"])
        self.ga = goal_model(self.alpha).fit(X, df["FTAG"])
        self.rho = fit_rho(self.gh.predict(X), self.ga.predict(X), df["FTHG"], df["FTAG"])
        _, kw, maker, _ = self.clf_spec
        self.clf = maker(**kw).fit(X, df["Result"])
        self.elo_lr = LogisticRegression(max_iter=1000).fit(X[["elo_diff"]], df["Result"])
        return self

    def lambdas(self, X):
        return self.gh.predict(X), self.ga.predict(X)

    def predict_all(self, X) -> dict:
        lh, la = self.lambdas(X)
        p_pois = outcome_batch(lh, la, self.rho)
        p_clf = self.clf.predict_proba(X)
        return {"ensemble": self.w * p_pois + (1 - self.w) * p_clf,
                "poisson": p_pois, "classifier": p_clf,
                "elo": self.elo_lr.predict_proba(X[["elo_diff"]]),
                "lh": lh, "la": la}
