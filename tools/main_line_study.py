"""Graded FanDuel main lines (data/both_sides.json) by market and side, split at the median date:
won / taken vs the price's implied wins and the flat-stake units, each half.

    python3 tools/main_line_study.py nba            # by market and side
    python3 tools/main_line_study.py nba --bands    # by side and price band

Reproduces the README 2026-12-16 rows (NBA main-line overs at -101..-139 short both halves; every NBA market and side
at or short of its price; NFL main lines flip between halves). A row is adopted only when it is ahead, or short, in
BOTH halves.
"""
import json
import os
import sys

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "both_sides.json")
BANDS = (("plus", lambda p: p >= 100), ("-101..-139", lambda p: -139 <= p <= -101),
         ("-140..-199", lambda p: -199 <= p <= -140), ("-200 or shorter", lambda p: p <= -200))


def _pay(r):
    p = float(r["price"])
    return ((100 / -p) if p < 0 else p / 100) if r["status"] == "won" else -1.0


def _cell(s):
    return f"{sum(r['status'] == 'won' for r in s)}/{len(s)} vs {sum(r['imp'] for r in s):.1f} ({sum(_pay(r) for r in s):+.1f}u)"


def study(rows, league, bands=False):
    rows = sorted((r for r in rows if r.get("league") == league and r.get("status") in ("won", "lost")),
                  key=lambda r: r.get("date", ""))
    if not rows:
        return [f"{league}: no graded main lines"]
    mid = rows[len(rows) // 2]["date"]
    halves = ([r for r in rows if r["date"] < mid], [r for r in rows if r["date"] >= mid])
    out = [f"{league}: {len(rows)} graded lines, {rows[0]['date']} to {rows[-1]['date']}, split {mid}"]
    keys = BANDS if bands else [(m, None) for m in sorted({r["market"] for r in rows})]
    for side in ("over", "under"):
        for name, f in keys:
            pick = (lambda r: f(float(r["price"]))) if bands else (lambda r, m=name: r["market"] == m)
            cells = [_cell([r for r in h if r["side"] == side and pick(r)]) for h in halves]
            out.append(f"  {name:24} {side:5} " + " | ".join(cells))
    return out


if __name__ == "__main__":
    lg = next((a for a in sys.argv[1:] if not a.startswith("--")), "nba")
    print("\n".join(study(list(json.load(open(PATH)).values()), lg, "--bands" in sys.argv)))
