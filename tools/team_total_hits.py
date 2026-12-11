"""Season hit count for a team-total or game-total line against its price.

Dec 11 midday: the NHL team totals on the slate (CAR 4+ goals -196, DET 3+ -196, LA 3+ -230) were counted by
hand from ESPN schedules -- CAR 18 of 30 (60% vs 66% priced), LA 15 of 28. One command now:

  python3 tools/team_total_hits.py nhl car over 3.5 -196          # Carolina's own goals
  python3 tools/team_total_hits.py nhl sj allowed-over 2.5 -230   # goals San Jose allows
  python3 tools/team_total_hits.py nba sa game-under 226.5 -390   # both teams' points

SHORT when the season or last-10 rate is under the price (the same test prop_hits uses).
"""
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prop_hits import implied  # noqa: E402

SPORT = {"nhl": "hockey/nhl", "nba": "basketball/nba", "nfl": "football/nfl"}
SIDES = ("over", "under", "allowed-over", "allowed-under", "game-over", "game-under")


def _get(u):
    with urllib.request.urlopen(u, timeout=30) as r:
        return json.load(r)


def scores(lg, team, get=_get):
    """[(team score, opponent score)] for the team's finished games this season, oldest first."""
    sc = get(f"https://site.api.espn.com/apis/site/v2/sports/{SPORT[lg]}/teams/{team}/schedule")
    out = []
    for e in sc.get("events") or []:
        c = (e.get("competitions") or [{}])[0]
        if not ((c.get("status") or {}).get("type") or {}).get("completed"):
            continue
        me = [x for x in c.get("competitors") or [] if str((x.get("team") or {}).get("abbreviation", "")).lower() == team.lower()]
        op = [x for x in c.get("competitors") or [] if x not in me]
        if me and op:
            out.append((float(me[0]["score"]["value"]), float(op[0]["score"]["value"])))
    return out


def value(row, side):
    mine, theirs = row
    return {"over": mine, "under": mine, "allowed-over": theirs, "allowed-under": theirs}.get(side, mine + theirs)


def report(rows, side, line, price=None):
    line = float(line)
    under = side.endswith("under")
    hit = [(value(r, side) < line) if under else (value(r, side) > line) for r in rows]
    if not hit:
        return "no finished games"
    h, n = sum(hit), len(hit)
    h10, n10 = sum(hit[-10:]), len(hit[-10:])
    s = f"{side} {line:g}: season {h} of {n} ({h / n:.0%}), last 10 {h10} of {n10}"
    if price is not None:
        p = implied(price)
        s += f"; price {price} implies {p:.0%}"
        if h / n < p or h10 / n10 < p:
            s += " -- SHORT: season or last 10 under the price"
    return s


def main(argv, get=_get):
    if len(argv) < 5 or argv[1] not in SPORT or argv[3] not in SIDES:
        print(__doc__)
        return 2
    lg, team, side, line = argv[1:5]
    print(f"{team.upper()} " + report(scores(lg, team, get), side, line, argv[5] if len(argv) > 5 else None))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
