#!/usr/bin/env python3
"""A player's line split by game script: how often it hit in SLOW games (both teams' points under a cut)
vs FAST games, from his ESPN game log.

Dec 11 night, the user's 9-leg SAS@BOS slip: the game went 84-94 (178 vs a 213.5 total) and every
points+assists over died while the floor legs and the under hit. LESSONS rule 45: the big-payout
same-game slip follows ONE game script -- this shows which legs survive that script.

    python3 tools/script_split.py nba "Jayson Tatum" "Pts + Ast" 32.5 213.5          # over 32.5
    python3 tools/script_split.py nba "De'Aaron Fox" "Threes Made" 1.5 213.5 --under
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prop_hits as P  # noqa: E402


def rows(log, stat):
    """[(game total, value)] for regular-season games, newest first."""
    names = log.get("names") or []
    parts = stat.split("+")
    idx = [names.index(x) for x in parts]
    ev = log.get("events") or {}
    out = []
    for st in log.get("seasonTypes") or []:
        if "Regular" not in str(st.get("displayName")):
            continue
        for c in st.get("categories") or []:
            for e in c.get("events") or []:
                g = ev.get(e.get("eventId")) or {}
                try:
                    tot = float(g["homeTeamScore"]) + float(g["awayTeamScore"])
                    s = e.get("stats") or []
                    val = sum(float(str(s[i]).split("-")[0]) for i in idx)
                except (KeyError, ValueError, IndexError, TypeError):
                    continue
                out.append((g.get("gameDate", ""), tot, val))
    return [(t, v) for _, t, v in sorted(out, reverse=True)]


def split(data, line, cut, under=False):
    """'slow (under 213.5): 3 of 4; fast: 10 of 12' for the side asked."""
    line, cut = float(line), float(cut)
    ok = (lambda v: v < line) if under else (lambda v: v > line)
    slow = [ok(v) for t, v in data if t < cut]
    fast = [ok(v) for t, v in data if t >= cut]
    f = lambda xs: f"{sum(xs)} of {len(xs)}" if xs else "no games"  # noqa: E731
    return f"slow (under {cut:g}): {f(slow)}; fast: {f(fast)}"


def main(argv, get=P._get):
    if len(argv) < 6:
        print(__doc__)
        return 2
    lg, name, market, line, cut = argv[1:6]
    pid = P.find(lg, name, get)
    if not pid:
        print(f"{name}: not found")
        return 1
    log = get(f"https://site.web.api.espn.com/apis/common/v3/sports/{P.SPORT[lg]}/athletes/{pid}/gamelog")
    stat = P.MARKET[lg].get(market, market)
    side = "under" if "--under" in argv else "over"
    print(f"{name} {side} {line} {market}: " + split(rows(log, stat), line, cut, side == "under"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
