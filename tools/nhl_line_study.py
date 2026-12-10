#!/usr/bin/env python3
"""Re-run the Dec 4 NHL checks behind LESSONS.md rules 1, 2 and 5 on this season's games.

Each game: ESPN summary (starting goalies, DraftKings moneyline and total), cached in
work/.nhl_summary/. Splits are by date halves; "fair" is the no-vig chance from the
two-way price. A split goes in LESSONS only if it is ahead or behind in both halves.

  rule 5  favourite starting its backup goalie (not the team's most-used goalie so far,
          after 5 games) vs its price
  rule 2  favourites of -200 or more vs their price
  rule 1  both teams under in 3+ of their last 5: does the next game go under?

    python3 tools/nhl_line_study.py                    # season start .. yesterday
    python3 tools/nhl_line_study.py --since 2026-10-07 --until 2026-12-04
"""
import collections
import datetime as dt
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "work", ".nhl_summary")
URL = "https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/summary?event={}"


def implied(ml):
    ml = float(ml)
    return 100 / (ml + 100) if ml > 0 else -ml / (-ml + 100)


def no_vig(a, b):
    """Fair chance of side a from two American prices."""
    pa, pb = implied(a), implied(b)
    return pa / (pa + pb)


def starter(players, team):
    for t in players or []:
        if (t.get("team") or {}).get("abbreviation") == team:
            for s in t.get("statistics") or []:
                if s.get("name") == "goalies" and s.get("athletes"):
                    return s["athletes"][0]["athlete"]["displayName"]
    return None


def rows(games, summary):
    """One row per game with a price: fav chance, fav won, backups, streaks, total result.
    games: [{id, date, home, away, hs, as_}] in date order; summary(id) -> {pickcenter, players}."""
    starts = collections.defaultdict(collections.Counter)
    totals = collections.defaultdict(list)
    out = []
    for g in games:
        s = summary(g["id"]) or {}
        pc = (s.get("pickcenter") or [{}])[0]
        st = {t: starter(s.get("players"), t) for t in (g["home"], g["away"])}
        backup = {}
        for t, name in st.items():
            c = starts[t]
            backup[t] = bool(name and c and sum(c.values()) >= 5 and name != c.most_common(1)[0][0])
        hw = g["hs"] > g["as_"]
        tot, ou = g["hs"] + g["as_"], pc.get("overUnder")
        res = None if not ou or tot == ou else ("u" if tot < ou else "o")
        try:
            hml, aml = pc["homeTeamOdds"]["moneyLine"], pc["awayTeamOdds"]["moneyLine"]
            ph = no_vig(hml, aml)
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            hml = None
        if hml is not None and all(st.values()):
            home_fav = ph >= 0.5
            fav, dog = (g["home"], g["away"]) if home_fav else (g["away"], g["home"])
            try:
                pu = no_vig(pc["underOdds"], pc["overOdds"])
            except (KeyError, TypeError, ValueError, ZeroDivisionError):
                pu = None
            out.append(dict(date=g["date"], pf=ph if home_fav else 1 - ph, fw=hw == home_fav,
                            ml=float(hml if home_fav else aml), fb=backup[fav], db=backup[dog], res=res, pu=pu,
                            uh=totals[g["home"]][-5:].count("u") if len(totals[g["home"]]) >= 5 else None,
                            ua=totals[g["away"]][-5:].count("u") if len(totals[g["away"]]) >= 5 else None))
        for t, name in st.items():
            if name:
                starts[t][name] += 1
        if res:
            totals[g["home"]].append(res)
            totals[g["away"]].append(res)
    return out


def split(rs, keep, won, fair):
    """[(half, n, won rate, fair rate, z)] for the rows kept, by date halves."""
    dates = sorted({r["date"] for r in rs})
    if not dates:
        return []
    mid = dates[len(dates) // 2]
    res = []
    for half, f in (("first", lambda r: r["date"] < mid), ("second", lambda r: r["date"] >= mid)):
        R = [r for r in rs if keep(r) and f(r) and fair(r) is not None and won(r) is not None]
        if R:
            w, e = sum(won(r) for r in R), sum(fair(r) for r in R)
            v = sum(fair(r) * (1 - fair(r)) for r in R) or 1e-9
            res.append((half, len(R), w / len(R), e / len(R), (w - e) / v ** 0.5))
    return res


STUDIES = (
    ("rule 5: favourite starts its backup", lambda r: r["fb"] and not r["db"], lambda r: r["fw"], lambda r: r["pf"]),
    ("rule 5: both regular starters", lambda r: not r["fb"] and not r["db"], lambda r: r["fw"], lambda r: r["pf"]),
    ("rule 2: favourite -200 or more", lambda r: r["ml"] <= -200, lambda r: r["fw"], lambda r: r["pf"]),
    ("rule 1: both 3+ of last 5 under -> under", lambda r: (r["uh"] or 0) >= 3 and (r["ua"] or 0) >= 3 and r["res"],
     lambda r: r["res"] == "u", lambda r: r["pu"]),
    # 2026-12-09: the Ladder's Under 7.5 died at 8 goals (NJ 6-1 up on Detroit's backup Tarasov)
    ("under: either side starts its backup", lambda r: (r["fb"] or r["db"]) and r["res"],
     lambda r: r["res"] == "u", lambda r: r["pu"]),
    ("under: both regular starters", lambda r: not r["fb"] and not r["db"] and r["res"],
     lambda r: r["res"] == "u", lambda r: r["pu"]),
)


def fetch_summary(gid):
    p = os.path.join(CACHE, f"{gid}.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    try:
        with urllib.request.urlopen(URL.format(gid), timeout=30) as r:
            d = json.load(r)
    except Exception:
        return None
    keep = dict(pickcenter=d.get("pickcenter"), players=(d.get("boxscore") or {}).get("players"))
    os.makedirs(CACHE, exist_ok=True)
    with open(p, "w") as f:
        json.dump(keep, f)
    return keep


def main(argv):
    since = argv[argv.index("--since") + 1] if "--since" in argv else "2026-10-07"
    until = argv[argv.index("--until") + 1] if "--until" in argv else dt.date.today().isoformat()
    with open(os.path.join(ROOT, "data", "blind_nhl_games.json")) as f:
        games = sorted((g for g in json.load(f) if since <= g["date"] < until), key=lambda g: (g["date"], g["id"]))
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(fetch_summary, [g["id"] for g in games]))
    rs = rows(games, fetch_summary)
    print(f"{len(rs)} priced games, {since} to {until} (DraftKings via ESPN)")
    for name, keep, won, fair in STUDIES:
        for half, n, w, e, z in split(rs, keep, won, fair):
            print(f"  {name:42s} {half:6s} n={n:3d}  {w:.1%} vs {e:.1%} fair  z {z:+.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
