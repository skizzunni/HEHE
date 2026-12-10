"""Straight-win soccer picks in high-draw leagues, walk-forward on the board's
own ledger: league draw rates fitted on one half of the dates, straight-win
picks scored on the other (both ways). Information only; no pick changes.

    python tools/draw_league_study.py [ledger.json] [cut=0.25]
    python tools/draw_league_study.py --dc [ledger.json]   # double-chance picks by stated band
    python tools/draw_league_study.py --dc-league [ledger.json]   # by league, halves
    python tools/draw_league_study.py --dc-side [ledger.json]     # home / away, halves
    python tools/draw_league_study.py --dc-nights [ledger.json]   # same-night clustering
    python tools/draw_league_study.py --uefa [ledger.json]        # European cups vs domestic, halves

2026-11-13: rejected (README) -- the sign flips between halves and the
flagged leagues barely overlap.
"""
import json
import sys


def _pay(p):
    try:
        a = float(str(p).replace("+", ""))
    except (TypeError, ValueError):
        return None
    return a / 100 if a > 0 else (100 / -a if a else None)


def _drawn(v):
    return len(set(v["scores"].values())) == 1


def games(L):
    soc = {v.get("league") for v in L.values() if isinstance(v, dict) and v.get("dc")}
    return [v for v in L.values() if isinstance(v, dict) and v.get("league") in soc
            and v.get("status") in ("won", "lost") and v.get("date")
            and isinstance(v.get("scores"), dict) and len(v["scores"]) == 2]


def high_draw(vs, cut, min_n=12):
    c = {}
    for v in vs:
        a = c.setdefault(v["league"], [0, 0])
        a[0] += _drawn(v)
        a[1] += 1
    return {k for k, (d, n) in c.items() if n >= min_n and d / n >= cut}


def score(vs):
    """[won, n, stated %, flat-$1 ROI %, draws] for straight-win picks."""
    s = [v for v in vs if not v.get("dc")]
    if not s:
        return None
    pr = [(_pay(v.get("price")), v["status"]) for v in s]
    pr = [(p, st) for p, st in pr if p]
    roi = 100 * sum(p if st == "won" else -1 for p, st in pr) / len(pr) if pr else None
    return [sum(v["status"] == "won" for v in s), len(s), sum(v.get("conf") or 0 for v in s) / len(s),
            roi, sum(_drawn(v) for v in s)]


def study(L, cut=0.25, min_n=12):
    g = games(L)
    days = sorted({v["date"] for v in g})
    if len(days) < 2:
        return None
    mid = days[len(days) // 2]
    H = {"A": [v for v in g if v["date"] < mid], "B": [v for v in g if v["date"] >= mid]}
    out = {"mid": mid}
    for fit, test in (("A", "B"), ("B", "A")):
        hi = high_draw(H[fit], cut, min_n)
        out[test] = dict(leagues=sorted(hi), high=score([v for v in H[test] if v["league"] in hi]),
                         other=score([v for v in H[test] if v["league"] not in hi]))
    return out


BANDS = ((0, 75), (75, 80), (80, 101))


def dc_bands(L, bands=BANDS):
    """Double-chance ("X or draw") picks by stated-chance band and date half:
    {band: {"A"/"B": [won, n, stated %, flat-$1 ROI %, z]}}. 2026-12-09: the 80%+
    band ran short in both halves (on watch, README)."""
    vs = [v for v in L.values() if isinstance(v, dict) and v.get("dc")
          and v.get("status") in ("won", "lost") and v.get("date")]
    days = sorted({v["date"] for v in vs})
    if len(days) < 2:
        return None
    mid = days[len(days) // 2]
    out = {"mid": mid}
    for lo, hi in bands:
        row = {}
        for h in ("A", "B"):
            ss = [v for v in vs if lo <= (v.get("conf") or 0) < hi and (v["date"] < mid) == (h == "A")]
            if not ss:
                row[h] = None
                continue
            w = sum(v["status"] == "won" for v in ss)
            st = sum(v.get("conf") or 0 for v in ss) / len(ss)
            pr = [(_pay(v.get("price")), v["status"]) for v in ss]
            pr = [(p, x) for p, x in pr if p]
            roi = 100 * sum(p if x == "won" else -1 for p, x in pr) / len(pr) if pr else None
            q = st / 100
            sd = (q * (1 - q) / len(ss)) ** 0.5 if 0 < q < 1 else None
            z = round((w / len(ss) - q) / sd, 1) if sd else None
            row[h] = [w, len(ss), round(st, 1), None if roi is None else round(roi, 1), z]
        out[f"{lo}-{hi}"] = row
    return out


def dc_leagues(L, min_n=10):
    """Double-chance picks by league and date half: {league: {"A"/"B": [won, n, stated %]}},
    leagues with min_n+ settled picks in both halves only. 2026-12-09: none short in
    both halves (README) -- efl1 79% then 72% vs 74% stated."""
    vs = [v for v in L.values() if isinstance(v, dict) and v.get("dc")
          and v.get("status") in ("won", "lost") and v.get("date")]
    days = sorted({v["date"] for v in vs})
    if len(days) < 2:
        return None
    mid = days[len(days) // 2]
    c = {}
    for v in vs:
        a = c.setdefault(v.get("league"), {"A": [0, 0, 0.0], "B": [0, 0, 0.0]})["B" if v["date"] >= mid else "A"]
        a[0] += v["status"] == "won"
        a[1] += 1
        a[2] += v.get("conf") or 0
    out = {"mid": mid}
    for lg, h in sorted(c.items(), key=lambda x: str(x[0])):
        if min(h["A"][1], h["B"][1]) >= min_n:
            out[lg] = {k: [w, n, round(t / n, 1)] for k, (w, n, t) in h.items()}
    return out


def dc_sides(L, cut=75):
    """Double-chance picks by our side (home / away), stated band (under / at-or-over cut)
    and date half: {"home <75": {"A": [won, n, stated %, z], "B": ...}, ...}. 2026-12-09:
    away under 75% short in both halves but small (z -0.5 / -0.7; README)."""
    vs = [v for v in L.values() if isinstance(v, dict) and v.get("dc") and v.get("myside") in ("home", "away")
          and v.get("status") in ("won", "lost") and v.get("date")]
    days = sorted({v["date"] for v in vs})
    if len(days) < 2:
        return None
    mid = days[len(days) // 2]
    out = {"mid": mid}
    for side in ("home", "away"):
        for name, ok in ((f"<{cut}", lambda c: c < cut), (f">={cut}", lambda c: c >= cut)):
            row = {}
            for h in ("A", "B"):
                ss = [v for v in vs if v["myside"] == side and ok(v.get("conf") or 0) and (v["date"] < mid) == (h == "A")]
                if not ss:
                    row[h] = None
                    continue
                w = sum(v["status"] == "won" for v in ss)
                q = sum(v.get("conf") or 0 for v in ss) / len(ss) / 100
                sd = (q * (1 - q) / len(ss)) ** 0.5 if 0 < q < 1 else None
                row[h] = [w, len(ss), round(100 * q, 1), round((w / len(ss) - q) / sd, 1) if sd else None]
            out[f"{side} {name}"] = row
    return out


def dc_nights(L, min_k=3):
    """Do double-chance losses cluster on one league's night? Groups of min_k+ picks
    sharing a date and league, by date half: {"A"/"B": [groups, dispersion, all-won,
    all-won expected]}. Dispersion = sum((lost - expected)^2) / sum(p(1-p)): 1 means
    the picks behave as independent, over 1 means losses come together. 2026-12-09:
    0.77 / 0.75, no clustering (README)."""
    vs = [v for v in L.values() if isinstance(v, dict) and v.get("dc")
          and v.get("status") in ("won", "lost") and v.get("date")]
    days = sorted({v["date"] for v in vs})
    if len(days) < 2:
        return None
    mid = days[len(days) // 2]
    out = {"mid": mid}
    for h in ("A", "B"):
        g = {}
        for v in vs:
            if (v["date"] < mid) == (h == "A"):
                g.setdefault((v["date"], v.get("league")), []).append(v)
        n = num = den = 0.0
        won = exp = 0.0
        for s in g.values():
            if len(s) < min_k:
                continue
            p = [(v.get("conf") or 0) / 100 for v in s]
            lost = sum(v["status"] == "lost" for v in s)
            e = sum(1 - q for q in p)
            num += (lost - e) ** 2
            den += sum(q * (1 - q) for q in p)
            won += lost == 0
            pr = 1.0
            for q in p:
                pr *= q
            exp += pr
            n += 1
        out[h] = [int(n), round(num / den, 2) if den else None, int(won), round(exp, 1)]
    return out


UEFA = ("ucl", "uel", "uecl")


def uefa(L):
    """European club cups (Champions, Europa, Conference League) against domestic soccer,
    straight win and "or draw", by date half (one split for all):
    {"uefa dc": {"A": [won, n, stated %, z], "B": ...}, ...}. 2026-12-10 hourly, after 8 UEL/UECL
    losses in one night: no change (README)."""
    keyed = [(str(v.get("league") or k.split(":")[0]), v) for k, v in L.items()
             if isinstance(v, dict) and v.get("dc") in (True, False) and v.get("status") in ("won", "lost")
             and v.get("date") and v.get("conf") and not v.get("record_excluded")]
    days = sorted({v["date"] for _, v in keyed})
    if len(days) < 2:
        return None
    mid = days[len(days) // 2]
    out = {"mid": mid}
    for name, ok in (("uefa dc", lambda g, v: g in UEFA and v["dc"]), ("uefa win", lambda g, v: g in UEFA and not v["dc"]),
                     ("domestic dc", lambda g, v: g not in UEFA and v["dc"]),
                     ("domestic win", lambda g, v: g not in UEFA and not v["dc"])):
        row = {}
        for h in ("A", "B"):
            ss = [v for g, v in keyed if ok(g, v) and (v["date"] < mid) == (h == "A")]
            if not ss:
                row[h] = None
                continue
            w = sum(v["status"] == "won" for v in ss)
            q = sum(v["conf"] for v in ss) / len(ss) / 100
            sd = (q * (1 - q) / len(ss)) ** 0.5 if 0 < q < 1 else None
            row[h] = [w, len(ss), round(100 * q, 1), round((w / len(ss) - q) / sd, 1) if sd else None]
        out[name] = row
    return out


if __name__ == "__main__":
    if "--uefa" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--uefa"]
        print(json.dumps(uefa(json.load(open(args[0] if args else "ledger.json"))), indent=1))
        sys.exit(0)
    if "--dc-nights" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--dc-nights"]
        print(json.dumps(dc_nights(json.load(open(args[0] if args else "ledger.json"))), indent=1))
        sys.exit(0)
    if "--dc-side" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--dc-side"]
        print(json.dumps(dc_sides(json.load(open(args[0] if args else "ledger.json"))), indent=1))
        sys.exit(0)
    if "--dc-league" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--dc-league"]
        print(json.dumps(dc_leagues(json.load(open(args[0] if args else "ledger.json"))), indent=1))
        sys.exit(0)
    if "--dc" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--dc"]
        print(json.dumps(dc_bands(json.load(open(args[0] if args else "ledger.json"))), indent=1))
        sys.exit(0)
    L = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "ledger.json"))
    print(json.dumps(study(L, float(sys.argv[2]) if len(sys.argv) > 2 else 0.25), indent=1))
