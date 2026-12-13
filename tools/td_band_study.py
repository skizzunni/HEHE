"""Anytime-TD hit rate by FanDuel price band, split into two date halves.

    python3 tools/td_band_study.py

Reads data/td_history.json (graded NFL anytime-TD lines; read only, the
file is the bot's) and prints, for each implied-chance band, wins / lines
against the expected wins at the price and the flat-stake return, for the
first and second half of the graded dates. A band only counts as steady
when both halves point the same way.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANDS = [(0.60, 1.01), (0.55, 0.60), (0.50, 0.55), (0.45, 0.50), (0.40, 0.45)]


def payout(price):
    """Profit per 1 staked on a win at American odds."""
    p = int(str(price).replace("+", ""))
    return 100 / abs(p) if p < 0 else p / 100


def graded(book):
    """Graded entries with an implied chance, oldest first."""
    rows = [e for e in book.values()
            if e.get("status") in ("won", "lost") and e.get("imp")]
    return sorted(rows, key=lambda e: e["date"])


def split_date(rows):
    """The middle graded date: earlier dates are half 1."""
    ds = sorted({e["date"] for e in rows})
    return ds[len(ds) // 2] if ds else None


def band_stats(rows, lo, hi):
    """(wins, n, expected wins, return %) for implied chance in [lo, hi)."""
    s = [e for e in rows if lo <= e["imp"] < hi]
    if not s:
        return 0, 0, 0.0, 0.0
    w = sum(e["status"] == "won" for e in s)
    exp = sum(e["imp"] for e in s)
    ret = sum(payout(e["price"]) if e["status"] == "won" else -1 for e in s)
    return w, len(s), exp, 100 * ret / len(s)


def verdict(a, b):
    """'AHEAD BOTH' / 'SHORT BOTH' / 'SPLIT' from two band_stats tuples."""
    if not a[1] or not b[1]:
        return "SPLIT"
    up = [x[0] > x[2] for x in (a, b)]
    if all(up):
        return "AHEAD BOTH"
    if not any(up):
        return "SHORT BOTH"
    return "SPLIT"


def report(book):
    rows = graded(book)
    mid = split_date(rows)
    if not mid:
        return ["no graded lines"]
    h1 = [e for e in rows if e["date"] < mid]
    h2 = [e for e in rows if e["date"] >= mid]
    out = [f"{len(rows)} graded lines {rows[0]['date']}..{rows[-1]['date']}, "
           f"split at {mid}"]
    for lo, hi in BANDS:
        a, b = band_stats(h1, lo, hi), band_stats(h2, lo, hi)
        fmt = lambda x: f"{x[0]}/{x[1]} vs {x[2]:.1f} ({x[3]:+.1f}%)"
        out.append(f"implied {lo:.2f}-{min(hi, 1):.2f}: {fmt(a)} | {fmt(b)}"
                   f" -> {verdict(a, b)}")
    return out


if __name__ == "__main__":
    with open(os.path.join(ROOT, "data", "td_history.json")) as f:
        print("\n".join(report(json.load(f))))
