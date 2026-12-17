"""Skor matrisi ve olasılık yardımcıları (Dixon-Coles düzeltmeli Poisson)."""
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import poisson

from .config import MAX_GOALS


def dc_tau(x, y, lh, la, rho):
    """Dixon-Coles düşük skor düzeltme katsayısı (0-0, 1-0, 0-1, 1-1)."""
    t = np.ones(np.broadcast(x, y, lh).shape)
    t = np.where((x == 0) & (y == 0), 1 - lh * la * rho, t)
    t = np.where((x == 0) & (y == 1), 1 + lh * rho, t)
    t = np.where((x == 1) & (y == 0), 1 + la * rho, t)
    t = np.where((x == 1) & (y == 1), 1 - rho, t)
    return t


def fit_rho(lh, la, hg, ag) -> float:
    lh, la, hg, ag = map(np.asarray, (lh, la, hg, ag))

    def nll(rho):
        t = dc_tau(hg, ag, lh, la, rho)
        if np.any(t <= 0):
            return 1e9
        return -np.sum(np.log(t))

    return float(minimize_scalar(nll, bounds=(-0.25, 0.25), method="bounded").x)


def score_matrix(lh: float, la: float, rho: float, n: int = MAX_GOALS) -> np.ndarray:
    g = np.arange(n + 1)
    m = np.outer(poisson.pmf(g, lh), poisson.pmf(g, la))
    x, y = np.meshgrid(g, g, indexing="ij")
    m = m * dc_tau(x, y, lh, la, rho)
    m = np.clip(m, 0, None)
    return m / m.sum()


def outcome_from_matrix(m: np.ndarray) -> np.ndarray:
    return np.array([np.tril(m, -1).sum(), np.trace(m), np.triu(m, 1).sum()])


def outcome_batch(lh, la, rho) -> np.ndarray:
    return np.vstack([outcome_from_matrix(score_matrix(a, b, rho)) for a, b in zip(lh, la)])


def markets(m: np.ndarray) -> dict:
    n = m.shape[0]
    tot = np.add.outer(np.arange(n), np.arange(n))
    out = {f"over_{k}": float(m[tot > k].sum()) for k in (0.5, 1.5, 2.5, 3.5, 4.5)}
    out["btts"] = float(m[1:, 1:].sum())
    out["home_clean_sheet"] = float(m[:, 0].sum())
    out["away_clean_sheet"] = float(m[0, :].sum())
    return out


# ---- değerlendirme metrikleri -------------------------------------------
def rps(P: np.ndarray, y: np.ndarray) -> float:
    """Ranked Probability Score (sıralı 1-X-2 için standart futbol metriği)."""
    Y = np.eye(3)[y]
    cp, cy = np.cumsum(P, 1), np.cumsum(Y, 1)
    return float(np.mean(np.sum((cp - cy)[:, :2] ** 2, 1) / 2))


def evaluate(P: np.ndarray, y: np.ndarray) -> dict:
    P = np.clip(P, 1e-12, 1)
    P = P / P.sum(1, keepdims=True)
    Y = np.eye(3)[y]
    return {
        "accuracy": float(np.mean(P.argmax(1) == y)),
        "log_loss": float(-np.mean(np.log(P[np.arange(len(y)), y]))),
        "brier": float(np.mean(np.sum((P - Y) ** 2, 1))),
        "rps": rps(P, y),
        "n": int(len(y)),
    }
