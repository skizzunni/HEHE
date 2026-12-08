"""Does the Dec 8 cushion rule beat FanDuel's price? (user, Dec 8: "all picks and all calls")

The rule: a prop over is taken only when the line sits at or below the player's bad-night
number -- the 2nd-lowest of his last 10 games -- AND his full season clears it 90%+ of the time.
Test: every graded NBA / NHL prop in props.json, each player's ESPN game log cut at the prop's
date (no peeking), split at the median date. Won vs the market's own fair chance (p_fair, else
the implied price), z per half. Adopt only if ahead in both halves.

    python3 tools/cushion_study.py [--band]      # --band: only -186..-400, the ticket window
    python3 tools/cushion_study.py --prop-locks  # only the board's Prop Locks legs (Dec 8)
    python3 tools/cushion_study.py --nfl         # NFL overs, bad night = 2nd-lowest of the last 6 (Dec 8)
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "tools"))
import prop_hits  # noqa: E402

CACHE = os.path.join(HERE, ".cache", "gamelogs")


def american(p):
    try:
        return float(str(p).replace("+", ""))
    except (TypeError, ValueError):
        return None


def need(line):
    """'5+' -> 5 (value must reach it); '4.5' -> 5."""
    s = str(line).strip()
    if s.endswith("+"):
        return float(s[:-1])
    v = float(s)
    # a whole number stored as a float (ticket files keep "15+" as 15.0) is "at least", not "over"
    return v if v == int(v) else math.floor(v) + 1


def passes(prior, n_need, last=10, season_rate=0.90):
    """prior: values before the game, newest first. True when the 2nd-lowest of the last
    10 reaches the line and the season clears it season_rate of the time."""
    if len(prior) < last:
        return None                      # too few games to judge
    tail = sorted(prior[:last])
    hit = sum(v >= n_need for v in prior) / len(prior)
    return tail[1] >= n_need and hit >= season_rate


def log_for(lg, name, get):
    os.makedirs(CACHE, exist_ok=True)
    key = os.path.join(CACHE, f"{lg}_{name.replace(' ', '_').replace('/', '_')}.json")
    if os.path.exists(key):
        return json.load(open(key))
    pid = prop_hits.find(lg, name, get)
    log = None
    if pid:
        log = get(f"https://site.web.api.espn.com/apis/common/v3/sports/{prop_hits.SPORT[lg]}/athletes/{pid}/gamelog")
        time.sleep(0.15)
    json.dump(log, open(key, "w"))
    return log


def rows(props, band=False, locks_only=False, leagues=("nba", "nhl")):
    out = []
    for x in props.values():
        if locks_only and not x.get("prop_lock"):
            continue
        if str(x.get("line")).lower().startswith(("u", "no")):
            continue                     # the rule is for overs
        if x.get("league") not in leagues or x.get("status") not in ("won", "lost"):
            continue
        a = american(x.get("price"))
        if a is None or (band and not -400 <= a <= -186):
            continue
        if x.get("market") not in prop_hits.MARKET[x["league"]]:
            continue
        out.append(x)
    return out


def study(props, get=prop_hits._get, band=False, locks_only=False, leagues=("nba", "nhl"), last=10):
    rs = rows(props, band, locks_only, leagues)
    dates = sorted(x["date"] for x in rs)
    cut = dates[len(dates) // 2] if dates else ""
    tally = {}                           # (half, passes) -> [won, n, expected, var]
    for x in rs:
        lg, stat = x["league"], prop_hits.MARKET[x["league"]][x["market"]]
        try:
            log = log_for(lg, x["name"], get)
            vals = prop_hits.values(log, stat) if log else []
        except Exception:
            continue
        prior = [v for d, v in vals if d and d < x["date"]]
        try:
            ok = passes(prior, need(x["line"]), last=last)
        except ValueError:
            continue
        if ok is None:
            continue
        p = x.get("p_fair") or x.get("imp") or prop_hits.implied(x["price"])
        k = ("first" if x["date"] < cut else "second", ok)
        t = tally.setdefault(k, [0, 0, 0.0, 0.0])
        t[0] += x["status"] == "won"
        t[1] += 1
        t[2] += p
        t[3] += p * (1 - p)
    return cut, tally


def fmt(cut, tally):
    lines = [f"split at {cut}"]
    for ok in (True, False):
        bits = []
        for h in ("first", "second"):
            w, n, e, v = tally.get((h, ok), [0, 0, 0.0, 0.0])
            z = (w - e) / math.sqrt(v) if v else 0.0
            bits.append(f"{w}/{n} vs {e:.1f} (z {z:+.1f})")
        lines.append(("passes cushion: " if ok else "fails cushion:  ") + "  then  ".join(bits))
    return "\n".join(lines)


if __name__ == "__main__":
    props = json.load(open(os.path.join(HERE, "props.json")))
    if "--nfl" in sys.argv:
        print("== NFL overs, bad night from the last 6 games")
        print(fmt(*study(props, leagues=("nfl",), last=6)))
        sys.exit(0)
    if "--prop-locks" in sys.argv:
        print("== Prop Locks legs only")
        print(fmt(*study(props, locks_only=True)))
        sys.exit(0)
    for band in ((True,) if "--band" in sys.argv else (False, True)):
        print("== " + ("-186..-400 only" if band else "all prices"))
        print(fmt(*study(props, band=band)))
