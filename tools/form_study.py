"""Do board NHL/NBA picks against a COLD opponent (lost 6+ of its last 8 before the game) beat their price?

Dec 11: the Dec 12 build's leading leg (Panthers ML at Detroit, DET lost 6 of 8) leans on form; rule 42 says a
record or streak alone is not a reason. This tests it on the board record: graded moneyline picks (no draw
leagues), opponent form from ESPN schedules cut before the game date, won vs the market's own chance for our
side (p_market_away / 1 - it), split at the median date.

    python3 tools/form_study.py [nhl|nba]
"""
import json
import math
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPORT = {"nhl": "hockey/nhl", "nba": "basketball/nba"}


def _get(u):
    with urllib.request.urlopen(u, timeout=30) as r:
        return json.load(r)


def results(lg, abbr, get=_get):
    """[(ET-ish date 'YYYY-MM-DD' (UTC minus 5h), won bool)] for a team's finished games."""
    import datetime as dt
    sc = get(f"https://site.api.espn.com/apis/site/v2/sports/{SPORT[lg]}/teams/{abbr.lower()}/schedule")
    out = []
    for e in sc.get("events") or []:
        c = (e.get("competitions") or [{}])[0]
        if not ((c.get("status") or {}).get("type") or {}).get("completed"):
            continue
        me = [x for x in c.get("competitors") or [] if str((x.get("team") or {}).get("abbreviation", "")).lower() == abbr.lower()]
        if not me:
            continue
        d = dt.datetime.fromisoformat(e["date"].replace("Z", "+00:00")) - dt.timedelta(hours=5)
        out.append((d.date().isoformat(), bool(me[0].get("winner"))))
    return sorted(out)


def losses_before(res, day, n=8):
    """Losses in the team's last n games before day; None with fewer than n games."""
    prior = [w for d, w in res if d < day][-n:]
    return None if len(prior) < n else sum(not w for w in prior)


def study(rows, res_of, cold=6):
    """rows: [(date, opponent abbr, won bool, p_market for our side)]. {(half, cold?): [won, n, exp, var]}."""
    dates = sorted(r[0] for r in rows)
    cut = dates[len(dates) // 2] if dates else ""
    t = {}
    for day, opp, won, p in rows:
        L = losses_before(res_of(opp), day)
        if L is None:
            continue
        k = ("first" if day < cut else "second", L >= cold)
        a = t.setdefault(k, [0, 0, 0.0, 0.0])
        a[0] += won
        a[1] += 1
        a[2] += p
        a[3] += p * (1 - p)
    return cut, t


def ledger_rows(book, lg):
    out = []
    for e in book.values():
        if e.get("league") != lg or e.get("status") not in ("won", "lost") or e.get("dc"):
            continue
        pa = e.get("p_market_away")
        m = str(e.get("matchup") or "").split(" @ ")
        if pa is None or len(m) != 2 or e.get("myside") not in ("away", "home"):
            continue
        opp = m[1] if e["myside"] == "away" else m[0]
        p = pa if e["myside"] == "away" else 1 - pa
        out.append(((e.get("played") or e.get("date") or "")[:10], opp, e["status"] == "won", p))
    return out


def fmt(cut, t):
    lines = [f"split at {cut}"]
    for c in (True, False):
        bits = []
        for h in ("first", "second"):
            w, n, x, v = t.get((h, c), [0, 0, 0.0, 0.0])
            bits.append(f"{w}/{n} vs {x:.1f} (z {(w - x) / math.sqrt(v) if v else 0:+.1f})")
        lines.append(("opponent lost 6+ of 8: " if c else "everyone else:         ") + "  then  ".join(bits))
    return "\n".join(lines)


def main(argv):
    lg = argv[1] if len(argv) > 1 else "nhl"
    book = json.load(open(os.path.join(HERE, "ledger.json")))
    memo = {}

    def res_of(a):
        if a not in memo:
            try:
                memo[a] = results(lg, a)
            except Exception:
                memo[a] = []
        return memo[a]
    print(f"{lg}: " + fmt(*study(ledger_rows(book, lg), res_of)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
