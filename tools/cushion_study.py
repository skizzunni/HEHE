"""Does the Dec 8 cushion rule beat FanDuel's price? (user, Dec 8: "all picks and all calls")

The rule: a prop over is taken only when the line sits at or below the player's bad-night
number -- the 2nd-lowest of his last 10 games -- AND his full season clears it 90%+ of the time.
Test: every graded NBA / NHL prop in props.json, each player's ESPN game log cut at the prop's
date (no peeking), split at the median date. Won vs the market's own fair chance (p_fair, else
the implied price), z per half. Adopt only if ahead in both halves.

    python3 tools/cushion_study.py [--band]      # --band: only -186..-400, the ticket window
    python3 tools/cushion_study.py --prop-locks  # only the board's Prop Locks legs (Dec 8)
    python3 tools/cushion_study.py --tickets     # the script tickets' own sent prop overs (Dec 9 audit A)
    python3 tools/cushion_study.py --heavy       # -401..-1200 legs, cushion and STRICT cuts (Dec 11)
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


def rows(props, band=False, locks_only=False, leagues=("nba", "nhl"), heavy=False):
    out = []
    for x in props.values():
        if locks_only and not x.get("prop_lock"):
            continue
        if str(x.get("line")).lower().startswith(("u", "no")):
            continue                     # the rule is for overs
        if x.get("league") not in leagues or x.get("status") not in ("won", "lost"):
            continue
        a = american(x.get("price"))
        if a is None or (band and not -400 <= a <= -186) or (heavy and not -1200 <= a < -400):
            continue
        if x.get("market") not in prop_hits.MARKET[x["league"]]:
            continue
        out.append(x)
    return out


def strict(prior, n_need, last=10):
    """Rule 39's stricter cut (prop_hits STRICT FLOOR): the LOWEST of the last 10 reaches the line
    and the season clears it 95%+."""
    if len(prior) < last:
        return None
    return min(prior[:last]) >= n_need and sum(v >= n_need for v in prior) / len(prior) >= 0.95


def study(props, get=prop_hits._get, band=False, locks_only=False, leagues=("nba", "nhl"), last=10,
          heavy=False, strict_cut=False):
    rs = rows(props, band, locks_only, leagues, heavy)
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
            ok = strict(prior, need(x["line"]), last) if strict_cut else passes(prior, need(x["line"]), last=last)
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


def ticket_check(legs, get=prop_hits._get, grade=None):
    """{passes: [won, n]} for the script tickets' own NBA / NHL prop overs at -186..-400 (Dec 9 audit A: on
    26 sent legs the rule's passes went 4/7 and its fails 13/19 -- re-checked here as tickets settle).
    legs: ticket legs with "date" (the slate day) and "result" ("won" / "lost")."""
    import re as _re
    out = {}
    for L in legs:
        if L.get("lg") not in ("nba", "nhl") or L.get("kind") != "prop" or L.get("result") not in ("won", "lost"):
            continue
        if prop_hits.is_under(L):
            continue
        a = american(L.get("price"))
        stat = (prop_hits.MARKET.get(L["lg"]) or {}).get(L.get("market"))
        if a is None or not -400 <= a <= -186 or not stat or not L.get("date"):
            continue
        try:
            log = log_for(L["lg"], L.get("player") or L.get("name"), get)
            vals = prop_hits.values(log, stat) if log else []
            ok = passes([v for d, v in vals if d and d < L["date"]], need(L["line"]))
        except Exception:
            continue
        if ok is None:
            continue
        t = out.setdefault(ok, [0, 0])
        t[0] += L["result"] == "won"
        t[1] += 1
    return out


def ticket_legs(root):
    """Every settled leg on work/slate_*/ticket_script*.json with its slate date and result (live_legs)."""
    import glob
    import re as _re
    import live_legs as LL
    seen, legs = set(), []
    for p in sorted(glob.glob(os.path.join(root, "work", "slate_*", "ticket_script*.json"))):
        m = _re.search(r"slate_dec(\d\d)", p)
        try:
            rows_ = json.load(open(p))
        except (OSError, ValueError):
            continue
        for L in rows_ if isinstance(rows_, list) else []:
            if not isinstance(L, dict) or L.get("lg") not in ("nba", "nhl") or L.get("kind") != "prop":
                continue
            k = LL.leg_key(L)
            if k in seen or not m:
                continue
            seen.add(k)
            try:
                st = str(LL.leg_state(L, LL.fetch(L["lg"], str(L["id"]).split(":")[-1])))
            except Exception:
                continue
            res = "won" if st.startswith(("HIT", "WON")) else "lost" if st.startswith(("MISS", "LOST")) else None
            legs.append(dict(L, date=f"2026-12-{m.group(1)}", result=res))
    return legs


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


def ladder_replay(book, get=prop_hits._get, log_fn=None):
    """The Ladder's best-chance ticket on every saved Locks card, as ranked and with NBA / NHL prop legs
    that FAIL cushion (logs cut at each card's date) left out, by date halves (ladder.skip_halves).
    Returns (counts {True/False/None: n}, halves). 2026-12-10 hourly: of 94 saved prop legs only 20 could
    be judged (17 fail, 3 pass; the rest NFL / MLB / WNBA or under 10 games); as ranked 11/21 then 5/22,
    without the failing props 11/21 then 5/23 -- no difference, no change."""
    import ladder
    log_fn = log_fn or log_for
    first = {}
    for d in sorted(book.get("days") or {}):
        ks = book["days"][d]
        for k in (ks.get("legs") if isinstance(ks, dict) else ks) or []:
            first.setdefault(k, d)
    marks = {}
    for k, L in (book.get("legs") or {}).items():
        lg = str(L.get("league") or "").lower()
        stat = (prop_hits.MARKET.get(lg) or {}).get(L.get("market"))
        ok = None
        if L.get("kind") == "prop" and lg in ("nba", "nhl") and stat and L.get("name"):
            try:
                log = log_fn(lg, L["name"], get)
                vals = prop_hits.values(log, stat) if log else []
                day = L.get("date") or first.get(k) or ""
                ok = passes([v for dd, v in vals if dd and dd < day], need(L["line"]))
            except (KeyError, ValueError, TypeError):
                ok = None
        if L.get("kind") == "prop":
            marks[k] = ok
    counts = {x: list(marks.values()).count(x) for x in (True, False, None)}
    ids = {id(L): k for k, L in (book.get("legs") or {}).items()}

    def key(L):
        k = L.get("key") or ids.get(id(L))
        return "no cushion" if marks.get(k) is False else ladder.leg_type(L)
    return counts, ladder.skip_halves(book, ("no cushion",), key)


if __name__ == "__main__":
    props = json.load(open(os.path.join(HERE, "props.json")))
    if "--tickets" in sys.argv:
        t = ticket_check(ticket_legs(HERE))
        for ok in (True, False):
            w, n = t.get(ok, [0, 0])
            print(("passes cushion: " if ok else "fails cushion:  ") + f"{w}/{n} of the script tickets' own prop overs at -186..-400")
        sys.exit(0)
    if "--nfl" in sys.argv:
        print("== NFL overs, bad night from the last 6 games")
        print(fmt(*study(props, leagues=("nfl",), last=6)))
        sys.exit(0)
    if "--ladder" in sys.argv:
        sys.path.insert(0, os.path.dirname(HERE))
        print(json.dumps(ladder_replay(json.load(open(os.path.join(HERE, "locks.json"))))))
        sys.exit(0)
    if "--prop-locks" in sys.argv:
        print("== Prop Locks legs only")
        print(fmt(*study(props, locks_only=True)))
        sys.exit(0)
    if "--heavy" in sys.argv:
        # Dec 11: the only clean floors on a one-game NBA night sat at -670..-1000, past rule 15's -400
        for sc in (False, True):
            print("== -401..-1200, " + ("STRICT cut (lowest of last 10, season 95%+)" if sc else "cushion cut"))
            print(fmt(*study(props, heavy=True, strict_cut=sc)))
        sys.exit(0)
    for band in ((True,) if "--band" in sys.argv else (False, True)):
        print("== " + ("-186..-400 only" if band else "all prices"))
        print(fmt(*study(props, band=band)))
