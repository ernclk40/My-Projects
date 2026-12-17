"""Ham CSV'leri okuyup tek bir temiz maç tablosu üretir."""
import pandas as pd

from .config import ALL_SEASONS, RAW_DIR, TEAM_ALIASES

KEEP = ["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR", "HTHG", "HTAG",
        "HS", "AS", "HST", "AST", "HC", "AC", "HY", "AY", "HR", "AR",
        "B365H", "B365D", "B365A"]


def load_matches() -> pd.DataFrame:
    frames = []
    for s in ALL_SEASONS:
        f = RAW_DIR / f"T1_{s}.csv"
        if not f.exists():
            continue
        d = pd.read_csv(f, encoding="utf-8-sig")
        d = d.dropna(subset=["HomeTeam", "AwayTeam", "FTHG", "FTAG"])
        for c in KEEP:
            if c not in d.columns:
                d[c] = pd.NA
        d = d[KEEP].copy()
        d["Season"] = s
        frames.append(d)
    df = pd.concat(frames, ignore_index=True)
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, format="mixed")
    for c in ("HomeTeam", "AwayTeam"):
        df[c] = df[c].str.strip().replace(TEAM_ALIASES)
    num = [c for c in KEEP if c not in ("Date", "HomeTeam", "AwayTeam", "FTR")]
    df[num] = df[num].apply(pd.to_numeric, errors="coerce")
    df[["FTHG", "FTAG"]] = df[["FTHG", "FTAG"]].astype(int)
    df["Result"] = df["FTR"].map({"H": 0, "D": 1, "A": 2}).astype(int)
    df = df.sort_values(["Date", "HomeTeam"], kind="stable").reset_index(drop=True)
    df["match_id"] = df.index
    return df
