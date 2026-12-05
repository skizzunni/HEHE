#!/usr/bin/env python3
"""How often a player has cleared a prop line this season, from his ESPN game log.

Before a player prop goes on a script (LESSONS rules 10, 14, 17): the season
and last-10 hit rate at the exact line, plus the price's no-vig-free implied
chance, so a "1+ point -210" is checked against what the player actually does.
Works for any ESPN league with a game log (nhl, nba, nfl, college).

    python3 tools/prop_hits.py nhl "Quinn Hughes" points 1 -210
    python3 tools/prop_hits.py nba "Jayson Tatum" points 25.5 -102 --under
    python3 tools/prop_hits.py nhl "Jason Robertson" shotsTotal 3 -215

The stat is an ESPN game-log name (points, goals, assists, shotsTotal for NHL;
points, totalRebounds, assists, threePointFieldGoalsMade-... for NBA). A line
with .5 is "over the line"; a whole number N is "N or more" (FanDuel's 1+/3+).
"""
import json
import sys
import urllib.parse
import urllib.request

SPORT = {"nhl": "hockey/nhl", "nba": "basketball/nba", "nfl": "football/nfl",
         "ncaab": "basketball/mens-college-basketball", "ncaaf": "football/college-football"}
LEAGUE = {"nhl": "nhl", "nba": "nba", "nfl": "nfl", "ncaab": "mens-college-basketball",
          "ncaaf": "college-football"}


def _get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def find(lg, name, get=_get):
    q = urllib.parse.quote(name)
    d = get(f"https://site.web.api.espn.com/apis/common/v3/search?query={q}&limit=10&type=player")
    for x in d.get("items") or []:
        if x.get("league") == LEAGUE[lg] and x.get("displayName", "").lower() == name.lower():
            return x["id"]
    for x in d.get("items") or []:
        if x.get("league") == LEAGUE[lg]:
            return x["id"]
    return None


def values(log, stat):
    """[(date, value)] newest first for the regular season, from a gamelog payload."""
    names = log.get("names") or []
    if stat not in names:
        raise KeyError(f"{stat} not in {names}")
    i = names.index(stat)
    ev = log.get("events") or {}
    out = []
    for st in log.get("seasonTypes") or []:
        if "Regular" not in str(st.get("displayName")):
            continue
        for c in st.get("categories") or []:
            for e in c.get("events") or []:
                v = str((e.get("stats") or [None] * (i + 1))[i]).split("-")[0]
                try:
                    out.append(((ev.get(e["eventId"]) or {}).get("gameDate", "")[:10], float(v)))
                except ValueError:
                    pass
    return sorted(out, reverse=True)


def implied(price):
    p = float(str(price).replace("+", ""))
    return 100 / (p + 100) if p > 0 else -p / (-p + 100)


def hits(vals, line, under=False):
    """(hit, n) for vals against line: x.5 is over/under; whole N is N or more (under: N-1 or fewer)."""
    if float(line) == int(float(line)):
        ok = (lambda v: v < line) if under else (lambda v: v >= line)
    else:
        ok = (lambda v: v < line) if under else (lambda v: v > line)
    return sum(ok(v) for v in vals), len(vals)


def report(lg, name, stat, line, price=None, under=False, get=_get):
    pid = find(lg, name, get)
    if not pid:
        return f"{name}: not found in ESPN {lg}"
    vals = [v for _, v in values(get(f"https://site.web.api.espn.com/apis/common/v3/sports/{SPORT[lg]}/athletes/{pid}/gamelog"), stat)]
    if not vals:
        return f"{name}: no games this season"
    line = float(line)
    side = "under" if under else ("over" if line != int(line) else "at least")
    h, n = hits(vals, line, under)
    h10, n10 = hits(vals[:10], line, under)
    s = f"{name} {stat} {side} {line:g}: season {h}/{n} ({h / n:.0%}), last 10 {h10}/{n10} ({h10 / n10:.0%}), avg {sum(vals) / n:.1f}"
    if price is not None:
        s += f"; price {price} implies {implied(price):.0%}"
    return s


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) < 4:
        print(__doc__)
        return 2
    lg, name, stat, line = args[:4]
    print(report(lg, name, stat, line, args[4] if len(args) > 4 else None, "--under" in argv))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
