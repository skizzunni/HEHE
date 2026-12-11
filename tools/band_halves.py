#!/usr/bin/env python3
"""Board picks by league and stated band, each band split at its own median date.

    python3 tools/band_halves.py [ledger.json] [nhl nba ...]

Dec 11 audit B: after a bad night, check whether the band that lost is short over time (both halves)
before calling it a pattern -- the Dec 10 "close favourites keep losing" read was wrong (README).
"""
import json
import sys

BANDS = ((50, 55), (55, 60), (60, 65), (65, 70), (70, 80), (80, 101))


def halves(book, league, bands=BANDS, min_n=20):
    """{(lo, hi): {"split": date, "A": [won, n, stated %], "B": [...], "short_both": bool}}."""
    out = {}
    for lo, hi in bands:
        rows = sorted((v for k, v in book.items() if isinstance(v, dict) and str(k).split(":")[0] == league
                       and v.get("status") in ("won", "lost") and v.get("conf") and v.get("date")
                       and lo <= float(v["conf"]) < hi and not v.get("record_excluded")), key=lambda v: v["date"])
        if len(rows) < min_n:
            continue
        h = len(rows) // 2
        row = {"split": rows[h]["date"]}
        for name, part in (("A", rows[:h]), ("B", rows[h:])):
            w = sum(v["status"] == "won" for v in part)
            row[name] = [w, len(part), round(sum(float(v["conf"]) for v in part) / len(part), 1)]
        row["short_both"] = all(100 * row[x][0] / row[x][1] < row[x][2] for x in ("A", "B"))
        out[(lo, hi)] = row
    return out


def lines(book, leagues):
    out = []
    for lg in leagues:
        for (lo, hi), r in halves(book, lg).items():
            a, b = r["A"], r["B"]
            out.append(f"{lg} {lo}-{min(hi, 100)}%: {a[0]}/{a[1]} then {b[0]}/{b[1]} "
                       f"({100 * a[0] / a[1]:.0f}% / {100 * b[0] / b[1]:.0f}% vs {a[2]:g}% / {b[2]:g}%)"
                       + (" -- SHORT BOTH HALVES" if r["short_both"] else ""))
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    path = args[0] if args and args[0].endswith(".json") else "ledger.json"
    leagues = [a for a in args if not a.endswith(".json")] or ["nhl", "nba", "ncaab", "nfl", "ncaaf"]
    print("\n".join(lines(json.load(open(path)), leagues)))
