#!/usr/bin/env python3
"""FanDuel moneyline, spread and total for every NBA / NHL / NFL / college game
on a date, each with its add-to-slip ref ("marketId:selectionId").

2026-12-04: the handicapped script's moneyline and total legs need FanDuel's
price and ref (the Scripts tab's "Add on FanDuel" button, and the Gambly checker
matches the exact selection). This prints them in one place, so a leg is never
built from a stale or hand-typed price.

    python3 tools/slate_prices.py 2026-12-04          # games starting that ET evening
    python3 tools/slate_prices.py 2026-12-04 --json
"""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))


def _et_day(start):
    """ET calendar date of a FanDuel openDate ('2026-12-05T00:10:00.000Z' -> 2026-12-04)."""
    try:
        t = dt.datetime.fromisoformat(str(start).replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    # ET is UTC-5 in winter, UTC-4 in summer; a 4-hour shift never moves an
    # evening game across midnight differently from 5, except 00:00-01:00 UTC
    off = 4 if 3 <= t.month <= 10 else 5
    return (t - dt.timedelta(hours=off)).date().isoformat()


def rows(day, book=None, leagues=("nba", "nhl", "nfl", "ncaaf", "ncaab")):
    """[{lg, game, start, ml:{team:[price, ref]}, spread:{team:[line, price, ref]}, total:{over/under:[line, price, ref]}}]."""
    import fanduel as F
    book = F.load() if book is None else book
    out = []
    for lg in leagues:
        for g in book.get(lg) or []:
            if _et_day(g.get("start")) != day:
                continue
            px = g.get("px") or {}
            game = f'{g["away"]} @ {g["home"]}'
            out.append(dict(
                # FanDuel files women's college games under college basketball ("Kentucky (W)"); ESPN grades
                # them on its own women's feed, so the leg must carry ncaab's women's league (Dec 9 audit B)
                lg="ncaaw" if lg == "ncaab" and "(W)" in game else lg, game=game, start=g.get("start"),
                ml={k: [px.get(r), r] for k, r in (g.get("ml") or {}).items()},
                spread={k: [v[0], px.get(v[1]), v[1]] for k, v in (g.get("spread") or {}).items()},
                total={k: [v[0], px.get(v[1]), v[1]] for k, v in (g.get("total") or {}).items()}))
    return sorted(out, key=lambda r: (str(r["start"]), r["game"]))


def main(argv):
    day = argv[1] if len(argv) > 1 and not argv[1].startswith("-") else dt.date.today().isoformat()
    rs = rows(day)
    if "--json" in argv:
        print(json.dumps(rs, indent=1))
        return rs
    for r in rs:
        print(f'{r["lg"].upper()} {r["game"]} ({r["start"]})')
        for k, (p, ref) in r["ml"].items():
            print(f"  ML {k} {p}  fd={ref}")
        for k, (line, p, ref) in r["spread"].items():
            print(f"  spread {k} {line:+g} {p}  fd={ref}" if isinstance(line, (int, float)) else f"  spread {k} {line} {p}  fd={ref}")
        for k, (line, p, ref) in r["total"].items():
            print(f"  {k} {line} {p}  fd={ref}")
    if not rs:
        print(f"no FanDuel games found for {day}")
    return rs


if __name__ == "__main__":
    main(sys.argv)
