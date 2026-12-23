"""Web uygulamasının kullandığı tahmin ve istatistik servisi."""
import json

import joblib
import numpy as np
import pandas as pd

from .config import CURRENT_SEASON, DISPLAY_NAMES, MODEL_DIR, PROC_DIR, season_label
from .features import FEATURES, STATE_COLS, STATE_LABELS, assemble, team_state
from .probability import markets, outcome_from_matrix, score_matrix
from . import challengers as extra
from . import models  # noqa: F401  (joblib MatchPulseModel sınıfını buradan yükler)


def disp(t: str) -> str:
    return DISPLAY_NAMES.get(t, t)


class MatchPulseService:
    def __init__(self):
        art = joblib.load(MODEL_DIR / "matchpulse.joblib")
        self.model = art["model"]
        self.elo_params = art["elo_params"]
        self.df = pd.read_pickle(PROC_DIR / "matches.pkl")
        self.long = pd.read_pickle(PROC_DIR / "long.pkl")
        self.hist = pd.read_pickle(PROC_DIR / "elo_history.pkl")
        self.ratings = pd.read_pickle(PROC_DIR / "ratings.pkl")
        self.metrics = json.loads((MODEL_DIR / "metrics.json").read_text(encoding="utf-8"))
        self.extra = joblib.load(extra.FILE)
        self.metrics["test"].update(self.extra["scores"])
        self.metrics["draw"] = self.extra["stats"]
        cur = self.df[self.df.Season == self.df.Season.max()]
        self.current_season = cur.Season.iloc[0]
        self.current_teams = sorted(set(cur.HomeTeam) | set(cur.AwayTeam))
        self.all_teams = sorted(set(self.df.HomeTeam) | set(self.df.AwayTeam))

    # ---------------------------------------------------------------- takımlar
    def teams(self):
        cur = set(self.current_teams)
        last_season = self.long.groupby("team").Season.max()
        out = [{"id": t, "name": disp(t), "elo": round(float(self.ratings[t]), 1),
                "current": t in cur, "last_season": season_label(last_season[t])}
               for t in self.all_teams]
        return sorted(out, key=lambda r: (not r["current"], r["name"]))

    def elo_table(self):
        rows = [{"id": t, "name": disp(t), "elo": round(float(self.ratings[t]), 1)}
                for t in self.current_teams]
        rows.sort(key=lambda r: -r["elo"])
        # 30 gün önceki değerle değişim
        cutoff = self.hist.date.max() - pd.Timedelta(days=30)
        for r in rows:
            h = self.hist[(self.hist.team == r["id"]) & (self.hist.date <= cutoff)]
            r["change30"] = round(r["elo"] - float(h.elo.iloc[-1]), 1) if len(h) else None
        return rows

    def standings(self, season=None):
        s = season or self.current_season
        lg = self.long[self.long.Season == s]
        g = lg.groupby("team")
        t = pd.DataFrame({
            "O": g.size(), "G": g.apply(lambda x: (x.res == "G").sum()),
            "B": g.apply(lambda x: (x.res == "B").sum()), "M": g.apply(lambda x: (x.res == "M").sum()),
            "AG": g.gf.sum(), "YG": g.ga.sum(), "P": g.pts.sum()})
        t["AV"] = t.AG - t.YG
        t = t.sort_values(["P", "AV", "AG"], ascending=False)
        rows = []
        for i, (team, r) in enumerate(t.iterrows(), 1):
            form = lg[lg.team == team].sort_values("Date").res.tail(5).tolist()
            rows.append({"pos": i, "id": team, "name": disp(team), **{k: int(v) for k, v in r.items()},
                         "form": form, "elo": round(float(self.ratings[team]), 1)})
        return {"season": season_label(s), "rows": rows}

    # ---------------------------------------------------------------- maçlar
    def _match_row(self, r):
        return {"date": r.Date.strftime("%d.%m.%Y"), "season": season_label(r.Season),
                "venue": r.venue, "opp": disp(r.opp), "opp_id": r.opp,
                "gf": int(r.gf), "ga": int(r.ga), "res": r.res,
                "sf": None if pd.isna(r.sf) else int(r.sf),
                "stf": None if pd.isna(r.stf) else int(r.stf),
                "elo": round(float(r.elo), 1), "opp_elo": round(float(r.opp_elo), 1)}

    def last_matches(self, team, n=5):
        t = self.long[self.long.team == team].sort_values(["Date", "match_id"]).tail(n)
        return [self._match_row(r) for r in t.itertuples()][::-1]

    def h2h(self, home, away, n=5):
        d = self.df[((self.df.HomeTeam == home) & (self.df.AwayTeam == away))
                    | ((self.df.HomeTeam == away) & (self.df.AwayTeam == home))]
        d = d.sort_values("Date").tail(n)[::-1]
        return [{"date": r.Date.strftime("%d.%m.%Y"), "home": disp(r.HomeTeam),
                 "away": disp(r.AwayTeam), "hg": int(r.FTHG), "ag": int(r.FTAG),
                 "home_id": r.HomeTeam} for r in d.itertuples()]

    def h2h_summary(self, a, b):
        d = self.df[((self.df.HomeTeam == a) & (self.df.AwayTeam == b))
                    | ((self.df.HomeTeam == b) & (self.df.AwayTeam == a))]
        wa = ((d.HomeTeam == a) & (d.FTHG > d.FTAG)).sum() + ((d.AwayTeam == a) & (d.FTAG > d.FTHG)).sum()
        wb = ((d.HomeTeam == b) & (d.FTHG > d.FTAG)).sum() + ((d.AwayTeam == b) & (d.FTAG > d.FTHG)).sum()
        return {"played": int(len(d)), "a_wins": int(wa), "draws": int((d.FTHG == d.FTAG).sum()),
                "b_wins": int(wb)}

    def elo_history(self, team, seasons=4):
        h = self.hist[self.hist.team == team]
        keep = sorted(h.season.unique())[-seasons:]
        h = h[h.season.isin(keep)]
        return [{"date": d.strftime("%Y-%m-%d"), "elo": round(float(e), 1)}
                for d, e in zip(h.date, h.elo)]

    def season_stats(self, team):
        t = self.long[(self.long.team == team) & (self.long.Season == self.current_season)]
        if not len(t):
            t = self.long[self.long.team == team]
            t = t[t.Season == t.Season.max()]
        n = len(t)
        return {"season": season_label(t.Season.iloc[0]), "played": n,
                "w": int((t.res == "G").sum()), "d": int((t.res == "B").sum()),
                "l": int((t.res == "M").sum()), "gf": int(t.gf.sum()), "ga": int(t.ga.sum()),
                "ppg": round(float(t.pts.mean()), 2),
                "home_ppg": round(float(t[t.venue == "H"].pts.mean()), 2) if (t.venue == "H").any() else None,
                "away_ppg": round(float(t[t.venue == "A"].pts.mean()), 2) if (t.venue == "A").any() else None,
                "clean_sheets": int((t.ga == 0).sum()),
                "btts_rate": round(float(((t.gf > 0) & (t.ga > 0)).mean()), 3),
                "over25_rate": round(float(((t.gf + t.ga) > 2).mean()), 3),
                "shots_pg": round(float(t.sf.mean()), 1) if t.sf.notna().any() else None,
                "sot_pg": round(float(t.stf.mean()), 1) if t.stf.notna().any() else None}

    # ---------------------------------------------------------------- tahmin
    def predict(self, home: str, away: str) -> dict:
        if home not in self.all_teams or away not in self.all_teams:
            raise KeyError("Bilinmeyen takım")
        if home == away:
            raise ValueError("Ev sahibi ve deplasman aynı olamaz")
        hs, as_ = team_state(self.long, home, "H"), team_state(self.long, away, "A")
        eh, ea = float(self.ratings[home]), float(self.ratings[away])
        X = pd.DataFrame([assemble(eh, ea, hs, as_)])[FEATURES]
        m = self.model
        lh, la = m.lambdas(X)
        lh, la = float(lh[0]), float(la[0])
        M = score_matrix(lh, la, m.rho)
        p_pois = outcome_from_matrix(M)
        p_clf = m.clf.predict_proba(X)[0]
        p_ens = m.w * p_pois + (1 - m.w) * p_clf
        draw = float(self.extra["draw"].predict_proba(extra.draw_features(X))[0,1])
        p_elo = m.elo_lr.predict_proba(X[["elo_diff"]])[0]
        hfa = self.elo_params["hfa"]
        elo_exp = 1 / (1 + 10 ** (-(eh + hfa - ea) / 400))

        n = M.shape[0]
        top = sorted(((float(M[i, j]), i, j) for i in range(n) for j in range(n)), reverse=True)[:6]
        mk = markets(M)
        P = lambda a: [round(float(x), 4) for x in a]  # noqa: E731
        comp = [{"key": c, "label": STATE_LABELS[c],
                 "home": None if np.isnan(hs[c]) else round(hs[c], 2),
                 "away": None if np.isnan(as_[c]) else round(as_[c], 2),
                 "lower_better": c in ("ga5", "sa5", "sta5", "ga_ewm", "sta_ewm", "vga5")}
                for c in STATE_COLS]
        return {
            "home": {"id": home, "name": disp(home), "elo": round(eh, 1),
                     "last5": self.last_matches(home), "season": self.season_stats(home),
                     "elo_history": self.elo_history(home)},
            "away": {"id": away, "name": disp(away), "elo": round(ea, 1),
                     "last5": self.last_matches(away), "season": self.season_stats(away),
                     "elo_history": self.elo_history(away)},
            "probs": {"ensemble": P(p_ens), "poisson": P(p_pois), "classifier": P(p_clf),
                      "elo": P(p_elo), **{k: P(v.predict_proba(X)[0]) for k,v in self.extra["models"].items()}},
            "why": extra.explain(m, X, self.extra["median"]),
            "draw": {"p":draw, **self.extra["stats"]},
            "fair_odds": [round(1 / max(p, 1e-6), 2) for p in p_ens],
            "xg": {"home": round(lh, 2), "away": round(la, 2)},
            "elo_expected": round(float(elo_exp), 4),
            "matrix": [[round(float(v), 5) for v in row] for row in M[:6, :6]],
            "matrix_other": round(float(1 - M[:6, :6].sum()), 5),
            "top_scores": [{"score": f"{i}-{j}", "p": round(p, 4)} for p, i, j in top],
            "markets": {k: round(v, 4) for k, v in mk.items()},
            "double_chance": {"1X": round(float(p_ens[0] + p_ens[1]), 4),
                              "12": round(float(p_ens[0] + p_ens[2]), 4),
                              "X2": round(float(p_ens[1] + p_ens[2]), 4)},
            "comparison": comp,
            "h2h": self.h2h(home, away), "h2h_summary": self.h2h_summary(home, away),
            "model": {"w_poisson": m.w, "rho": round(m.rho, 4),
                      "classifier": self.metrics["hyper"]["classifier"]},
        }

    def team_detail(self, team):
        return {"id": team, "name": disp(team), "elo": round(float(self.ratings[team]), 1),
                "last10": self.last_matches(team, 10), "season": self.season_stats(team),
                "elo_history": self.elo_history(team, seasons=10)}

    def info(self):
        d = self.df
        return {"current_season": season_label(self.current_season),
                "last_match_date": d.Date.max().strftime("%d.%m.%Y"),
                "matches": int(len(d)), "teams": len(self.all_teams)}

