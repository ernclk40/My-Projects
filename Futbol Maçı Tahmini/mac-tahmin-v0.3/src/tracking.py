import csv
import json
import sqlite3
from datetime import date, datetime
from pathlib import Path
from contextlib import closing
from .config import RAW_DIR, TEAM_ALIASES
from .service import disp


def fixtures(service):
    path = RAW_DIR / "fixtures.csv"
    rows = []
    if path.exists():
        with path.open(encoding="utf-8-sig", errors="replace") as f:
            for r in csv.DictReader(f):
                if r.get("Div") != "T1":
                    continue
                try:
                    day = datetime.strptime(r["Date"], "%d/%m/%Y").date()
                    h, a = [TEAM_ALIASES.get(r[k], r[k]) for k in ("HomeTeam", "AwayTeam")]
                except (ValueError, KeyError, TypeError):
                    continue
                if day > date.today() and {h,a} <= set(service.current_teams):
                    rows.append(dict(day=day.isoformat(), h=h, a=a, home=disp(h), away=disp(a)))
    return sorted(rows, key=lambda r:r["day"])[:10]


def ledger(folder, service, pair=None):
    with closing(sqlite3.connect(Path(folder)/"history.sqlite")) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS picks(
            id INTEGER PRIMARY KEY, created TEXT, season TEXT, h TEXT, a TEXT,
            probs TEXT, choice INTEGER, score TEXT, actual INTEGER,
            UNIQUE(season,h,a))""")
        for r in db.execute("SELECT * FROM picks WHERE actual IS NULL").fetchall():
            df = service.df
            games = df[(df.Season==r["season"]) & (df.HomeTeam==r["h"]) & (df.AwayTeam==r["a"])
                       & (df.Date > r["created"][:10])]
            if len(games):
                g = games.iloc[0]
                db.execute("UPDATE picks SET score=?,actual=? WHERE id=?",
                           (f"{g.FTHG}-{g.FTAG}", int(g.Result), r["id"]))
        if pair:
            h,a = pair
            if h not in service.current_teams or a not in service.current_teams or h==a:
                raise ValueError("Bu sezon oynayan iki farklı takım seç.")
            df = service.df
            if ((df.Season==service.current_season)&(df.HomeTeam==h)&(df.AwayTeam==a)).any():
                raise ValueError("Bu eşleşme bu sezon zaten oynandı.")
            pred = service.predict(h,a)
            try:
                db.execute("INSERT INTO picks(created,season,h,a,probs,choice) VALUES (?,?,?,?,?,?)",
                    (datetime.now().isoformat(timespec="minutes"),service.current_season,h,a,
                     json.dumps({**pred["probs"],"draw":pred["draw"]}),pred["why"]["outcome"]))
            except sqlite3.IntegrityError:
                raise ValueError("Bu maç zaten takipte.") from None
        return [dict(**dict(r),home=disp(r["h"]),away=disp(r["a"]),models=json.loads(r["probs"]))
                for r in db.execute("SELECT * FROM picks ORDER BY id DESC")]
