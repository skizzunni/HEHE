#!/usr/bin/env python3
"""DraftKings open and close moneylines for one ESPN game, from ESPN's core odds API.

The site summary's pickcenter keeps only the closing line; the core API keeps open, close
and current for each side. Used for line-move studies (README 2026-12-09: college
favourites that drifted 3+ points from open went 17/23 then 21/36 -- flipped, no rule).

    python3 tools/open_close.py mens-college-basketball 401906848
"""
import json
import sys
import urllib.request

SPORT = {"nba": "basketball/leagues/nba", "nhl": "hockey/leagues/nhl", "nfl": "football/leagues/nfl",
         "ncaab": "basketball/leagues/mens-college-basketball", "ncaaw": "basketball/leagues/womens-college-basketball",
         "ncaaf": "football/leagues/college-football"}
URL = "https://sports.core.api.espn.com/v2/sports/{}/events/{}/competitions/{}/odds"


def _get(u):
    with urllib.request.urlopen(u, timeout=30) as r:
        return json.load(r)


def _am(v):
    try:
        return int(str(v).replace("+", ""))
    except (TypeError, ValueError):
        return None


def open_close(lg, gid, get=_get, provider="100"):
    """{'home': (open, close), 'away': (open, close)} American moneylines from one provider
    (100 = DraftKings); a side is (None, None) when the feed has no number for it."""
    path = SPORT.get(lg, lg if "/" in lg else f"basketball/leagues/{lg}")
    j = get(URL.format(path, gid, gid)) or {}
    it = [i for i in j.get("items") or [] if str((i.get("provider") or {}).get("id")) == provider]
    out = {}
    for side in ("home", "away"):
        t = (it[0].get(f"{side}TeamOdds") if it else None) or {}
        out[side] = tuple(_am(((t.get(k) or {}).get("moneyLine") or {}).get("american")) for k in ("open", "close"))
    return out


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    lg = {"mens-college-basketball": "ncaab", "womens-college-basketball": "ncaaw"}.get(sys.argv[1], sys.argv[1])
    print(open_close(lg, sys.argv[2]))
