"""Maç-öncesi özellik mühendisliği.

Her maç için yalnızca o maçtan ÖNCE bilinen bilgiler kullanılır (veri sızıntısı
yok). Aynı formüller, uygulamada "bir sonraki maç" için takım durumunu
hesaplamakta da kullanılır (team_state), böylece eğitim ve tahmin tutarlıdır.
"""
import numpy as np
import pandas as pd

ROLL = 5       # son N maç
HALFLIFE = 6   # üssel ağırlıklı ortalamanın yarı ömrü (maç)
LONG_HALFLIFE = 20  # uzun vadeli (yaklaşık bir sezonluk) form

BASE_STATS = ["pts", "gf", "ga", "sf", "sa", "stf", "sta"]
EWM_STATS = ["gf", "ga", "stf", "sta", "pts"]
LONG_STATS = ["pts", "gf", "ga", "stf", "sta"]

STATE_COLS = ([f"{s}5" for s in BASE_STATS] + [f"{s}_ewm" for s in EWM_STATS]
              + [f"{s}_lt" for s in LONG_STATS] + ["sos5", "vgf5", "vga5"])

STATE_LABELS = {
    "pts5": "Puan ort. (son 5)", "gf5": "Atılan gol (son 5)", "ga5": "Yenen gol (son 5)",
    "sf5": "Şut (son 5)", "sa5": "Rakip şutu (son 5)", "stf5": "İsabetli şut (son 5)",
    "sta5": "Rakip isabetli şut (son 5)", "gf_ewm": "Atılan gol (ağırlıklı)",
    "ga_ewm": "Yenen gol (ağırlıklı)", "stf_ewm": "İsabetli şut (ağırlıklı)",
    "sta_ewm": "Rakip isabetli şut (ağırlıklı)", "pts_ewm": "Puan (ağırlıklı)",
    "pts_lt": "Puan ort. (uzun vade)", "gf_lt": "Atılan gol (uzun vade)", "ga_lt": "Yenen gol (uzun vade)",
    "stf_lt": "İsabetli şut (uzun vade)", "sta_lt": "Rakip isabetli şut (uzun vade)", "sos5": "Rakip gücü ort. Elo (son 5)",
    "vgf5": "İç saha/deplasman gol (son 5)", "vga5": "İç saha/deplasman yenen (son 5)",
}

FEATURES = (["elo_h", "elo_a", "elo_diff"]
            + [f"h_{c}" for c in STATE_COLS] + [f"a_{c}" for c in STATE_COLS]
            + ["att_h_vs_def_a", "att_a_vs_def_h"])


def to_long(df: pd.DataFrame) -> pd.DataFrame:
    """Her maçı iki satıra (ev sahibi bakışı, deplasman bakışı) çevirir."""
    common = ["match_id", "Date", "Season"]
    h = pd.DataFrame({
        **{c: df[c] for c in common}, "team": df["HomeTeam"], "opp": df["AwayTeam"],
        "venue": "H", "gf": df["FTHG"], "ga": df["FTAG"], "sf": df["HS"], "sa": df["AS"],
        "stf": df["HST"], "sta": df["AST"], "elo": df["elo_h"], "opp_elo": df["elo_a"]})
    a = pd.DataFrame({
        **{c: df[c] for c in common}, "team": df["AwayTeam"], "opp": df["HomeTeam"],
        "venue": "A", "gf": df["FTAG"], "ga": df["FTHG"], "sf": df["AS"], "sa": df["HS"],
        "stf": df["AST"], "sta": df["HST"], "elo": df["elo_a"], "opp_elo": df["elo_h"]})
    long = pd.concat([h, a], ignore_index=True)
    long["pts"] = np.where(long.gf > long.ga, 3, np.where(long.gf == long.ga, 1, 0))
    long["res"] = np.where(long.gf > long.ga, "G", np.where(long.gf == long.ga, "B", "M"))
    return long.sort_values(["team", "Date", "match_id"]).reset_index(drop=True)


def add_rolling_state(long: pd.DataFrame) -> pd.DataFrame:
    """Her satıra, o maçtan önceki takım durumunu (shift(1)) ekler."""
    g = long.groupby("team", sort=False)
    for s in BASE_STATS:
        long[f"{s}5"] = g[s].transform(lambda x: x.shift(1).rolling(ROLL, min_periods=1).mean())
    for s in EWM_STATS:
        long[f"{s}_ewm"] = g[s].transform(lambda x: x.shift(1).ewm(halflife=HALFLIFE).mean())
    for s in LONG_STATS:
        long[f"{s}_lt"] = g[s].transform(lambda x: x.shift(1).ewm(halflife=LONG_HALFLIFE).mean())
    long["sos5"] = g["opp_elo"].transform(lambda x: x.shift(1).rolling(ROLL, min_periods=1).mean())
    gv = long.groupby(["team", "venue"], sort=False)
    long["vgf5"] = gv["gf"].transform(lambda x: x.shift(1).rolling(ROLL, min_periods=1).mean())
    long["vga5"] = gv["ga"].transform(lambda x: x.shift(1).rolling(ROLL, min_periods=1).mean())
    return long


def team_state(long: pd.DataFrame, team: str, venue: str) -> dict:
    """Takımın TÜM oynanmış maçlarından sonraki durumu (bir sonraki maç için)."""
    t = long[long.team == team].sort_values(["Date", "match_id"])
    st = {}
    for s in BASE_STATS:
        st[f"{s}5"] = t[s].tail(ROLL).mean()
    for s in EWM_STATS:
        st[f"{s}_ewm"] = t[s].ewm(halflife=HALFLIFE).mean().iloc[-1] if len(t) else np.nan
    for s in LONG_STATS:
        st[f"{s}_lt"] = t[s].ewm(halflife=LONG_HALFLIFE).mean().iloc[-1] if len(t) else np.nan
    st["sos5"] = t["opp_elo"].tail(ROLL).mean()
    tv = t[t.venue == venue]
    st["vgf5"] = tv["gf"].tail(ROLL).mean()
    st["vga5"] = tv["ga"].tail(ROLL).mean()
    return {k: (float(v) if pd.notna(v) else np.nan) for k, v in st.items()}


def assemble(elo_h, elo_a, hs: dict, as_: dict) -> dict:
    row = {"elo_h": elo_h, "elo_a": elo_a, "elo_diff": elo_h - elo_a}
    for c in STATE_COLS:
        row[f"h_{c}"] = hs[c]
        row[f"a_{c}"] = as_[c]
    row["att_h_vs_def_a"] = hs["gf_ewm"] + as_["ga_ewm"]
    row["att_a_vs_def_h"] = as_["gf_ewm"] + hs["ga_ewm"]
    return row


def build_match_features(df: pd.DataFrame, long: pd.DataFrame) -> pd.DataFrame:
    hs = long[long.venue == "H"].set_index("match_id")[STATE_COLS]
    as_ = long[long.venue == "A"].set_index("match_id")[STATE_COLS]
    hs = hs.loc[df["match_id"]].to_dict("records")
    as_ = as_.loc[df["match_id"]].to_dict("records")
    rows = [assemble(eh, ea, h, a) for eh, ea, h, a in zip(df["elo_h"], df["elo_a"], hs, as_)]
    X = pd.DataFrame(rows, index=df.index)[FEATURES]
    return X
