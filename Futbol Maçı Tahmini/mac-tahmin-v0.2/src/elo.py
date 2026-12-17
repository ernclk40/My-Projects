"""Gol farkına duyarlı Elo derecelendirme sistemi.

- Başlangıç puanı 1500, yeni (ligde ilk kez görülen / yükselen) takımlar
  mevcut puanların alt yüzdeliğinden başlar.
- Her sezon başında puanlar ortalamaya doğru çekilir (carry).
- Ev sahibi avantajı (hfa) beklenen skora eklenir.
- Gol farkı çarpanı: 1 farklı=1, 2 farklı=1.5, 3+ farklı=(11+fark)/8.
- k, hfa ve carry, yalnızca eğitim sezonlarındaki Brier skoru minimize
  edilerek ızgara arama ile seçilir (tune_elo).
"""
from dataclasses import dataclass, asdict
from itertools import product

import numpy as np
import pandas as pd


@dataclass
class EloParams:
    k: float = 20.0
    hfa: float = 60.0
    carry: float = 0.8
    new_team_pct: float = 20.0
    base: float = 1500.0


def expected(r_home: float, r_away: float, hfa: float) -> float:
    return 1.0 / (1.0 + 10 ** (-(r_home + hfa - r_away) / 400.0))


def mov_mult(gd: int) -> float:
    gd = abs(gd)
    if gd <= 1:
        return 1.0
    if gd == 2:
        return 1.5
    return (11.0 + gd) / 8.0


def run_elo(df: pd.DataFrame, p: EloParams):
    """Maç başına maç-öncesi Elo değerleri, son puanlar ve tarihçe döndürür."""
    ratings: dict[str, float] = {}
    pre_h = np.empty(len(df))
    pre_a = np.empty(len(df))
    history: list[tuple] = []  # (team, date, season, rating_after)
    for season, g in df.groupby("Season", sort=True):
        if ratings:
            for t in ratings:
                ratings[t] = p.carry * ratings[t] + (1 - p.carry) * p.base
        teams = set(g["HomeTeam"]) | set(g["AwayTeam"])
        start = np.percentile(list(ratings.values()), p.new_team_pct) if ratings else p.base
        for t in teams:
            ratings.setdefault(t, start)
        for idx, h, a, hg, ag, date in zip(g.index, g["HomeTeam"], g["AwayTeam"],
                                           g["FTHG"], g["FTAG"], g["Date"]):
            rh, ra = ratings[h], ratings[a]
            pre_h[idx], pre_a[idx] = rh, ra
            e = expected(rh, ra, p.hfa)
            s = 1.0 if hg > ag else (0.5 if hg == ag else 0.0)
            delta = p.k * mov_mult(hg - ag) * (s - e)
            ratings[h] = rh + delta
            ratings[a] = ra - delta
            history.append((h, date, season, ratings[h]))
            history.append((a, date, season, ratings[a]))
    hist = pd.DataFrame(history, columns=["team", "date", "season", "elo"])
    return pre_h, pre_a, ratings, hist


def brier_expected(df: pd.DataFrame, pre_h, pre_a, hfa, mask) -> float:
    e = 1.0 / (1.0 + 10 ** (-(pre_h + hfa - pre_a) / 400.0))
    s = np.where(df["FTHG"] > df["FTAG"], 1.0, np.where(df["FTHG"] == df["FTAG"], 0.5, 0.0))
    return float(np.mean((e[mask] - s[mask]) ** 2))


def tune_elo(df: pd.DataFrame, train_seasons) -> tuple[EloParams, float]:
    mask = df["Season"].isin(train_seasons).to_numpy()
    best, best_score = None, np.inf
    for k, hfa, carry in product([10, 15, 20, 25, 30, 40], [30, 50, 70, 90, 110],
                                 [0.6, 0.7, 0.8, 0.9]):
        p = EloParams(k=k, hfa=hfa, carry=carry)
        ph, pa, _, _ = run_elo(df, p)
        sc = brier_expected(df, ph, pa, hfa, mask)
        if sc < best_score:
            best, best_score = p, sc
    return best, best_score


def params_dict(p: EloParams) -> dict:
    return asdict(p)
