"""How UFC fights end, by what each fighter's earlier fights say (walk-forward).

    python3 tools/ufc_style_study.py

Every fight in ufc_history.json (local; fill methods first with
`python tools/ufc_history.py --fill`) is looked at with only the fights each
fighter had BEFORE it in the file, so nothing from the future leaks in. Each
row is a style question with its hit rate in the first and second half of the
dates, against the base rate of the same outcome over all fights in that half.

Limits, stated plainly: the history starts in 2022, so a fighter's earlier
career is not counted; and this file has no method or rounds prices, so a row
beating the base rate is NOT shown to beat the book -- the book prices styles
too. A row only matters if it holds in both halves and by a clear margin.
"""
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METHODS = ("KO/TKO", "Submission", "Decision")


def load(path=None):
    with open(path or os.path.join(ROOT, "ufc_history.json")) as f:
        return json.load(f)


def method(v):
    """KO/TKO / Submission / Decision, or None for no contest / DQ / unknown."""
    r = v.get("result")
    return r if r in METHODS else None


def walk(book):
    """[(fight, prior_a, prior_b)] in date order; prior_x is the list of that
    fighter's earlier fights as dicts {won, method}."""
    past = defaultdict(list)
    out = []
    for cid, v in sorted(book.items(), key=lambda kv: (kv[1].get("date") or "", kv[0])):
        a, b = v.get("a") or {}, v.get("b") or {}
        out.append((v, list(past[a.get("id")]), list(past[b.get("id")])))
        m = method(v)
        if m:
            for x in (a, b):
                past[x.get("id")].append({"won": bool(x.get("won")), "method": m})
    return out


def ko_losses(prior):
    return sum(1 for p in prior if not p["won"] and p["method"] == "KO/TKO")


def ko_wins(prior):
    return sum(1 for p in prior if p["won"] and p["method"] == "KO/TKO")


def sub_losses(prior):
    return sum(1 for p in prior if not p["won"] and p["method"] == "Submission")


def sub_wins(prior):
    return sum(1 for p in prior if p["won"] and p["method"] == "Submission")


def dec_share(prior):
    return sum(p["method"] == "Decision" for p in prior) / len(prior) if prior else None


def questions():
    """(label, test(fight, side, opp) -> bool|None, outcome(fight, side) -> bool).
    'side' is the fighter the question is about ('a'/'b'); test None skips."""
    def lost_by(m):
        return lambda v, s, P, Q: (not (v[s] or {}).get("won")) and method(v) == m

    def ended(m):
        return lambda v, s, P, Q: method(v) == m

    return [
        ("2+ earlier KO losses vs a fighter with 1+ KO win: gets KO'd",
         lambda P, Q: ko_losses(P) >= 2 and ko_wins(Q) >= 1, lost_by("KO/TKO")),
        ("KO'd in last fight vs a fighter with 1+ KO win: gets KO'd",
         lambda P, Q: bool(P) and not P[-1]["won"] and P[-1]["method"] == "KO/TKO" and ko_wins(Q) >= 1,
         lost_by("KO/TKO")),
        ("1+ earlier sub loss vs a fighter with 1+ sub win: gets submitted",
         lambda P, Q: sub_losses(P) >= 1 and sub_wins(Q) >= 1, lost_by("Submission")),
        ("each has 1+ KO loss and 1+ KO win: ends early (not a decision)",
         lambda P, Q: ko_losses(P) >= 1 and ko_wins(P) >= 1 and ko_losses(Q) >= 1 and ko_wins(Q) >= 1,
         lambda v, s, P, Q: method(v) in ("KO/TKO", "Submission")),
        ("3+ fights and never finished vs an opponent with 1+ KO win: gets KO'd",
         lambda P, Q: len(P) >= 3 and ko_losses(P) == 0 and sub_losses(P) == 0 and ko_wins(Q) >= 1,
         lost_by("KO/TKO")),
        ("both 3+ fights, both 70%+ decisions: goes to decision",
         lambda P, Q: len(P) >= 3 and len(Q) >= 3 and dec_share(P) >= 0.7 and dec_share(Q) >= 0.7,
         ended("Decision")),
        ("both 3+ fights, both 30%- decisions: ends early (not a decision)",
         lambda P, Q: len(P) >= 3 and len(Q) >= 3 and dec_share(P) <= 0.3 and dec_share(Q) <= 0.3,
         lambda v, s, P, Q: method(v) in ("KO/TKO", "Submission")),
    ]


BASE = {
    "gets KO'd": lambda v: method(v) == "KO/TKO",       # per fighter: half the fights' KOs
    "gets submitted": lambda v: method(v) == "Submission",
    "goes to decision": lambda v: method(v) == "Decision",
    "ends early": lambda v: method(v) in ("KO/TKO", "Submission"),
}


def base_rate(rows, label):
    key = next(k for k in BASE if k in label)
    fights = [v for v, _, _ in rows if method(v)]
    if not fights:
        return None
    r = sum(BASE[key](v) for v in fights) / len(fights)
    # a per-fighter question ('gets KO'd') happens to one of two fighters
    return r / 2 if key in ("gets KO'd", "gets submitted") else r


def study(book):
    rows = [r for r in walk(book) if method(r[0])]
    if not rows:
        return ["no fights with a method -- run tools/ufc_history.py --fill"]
    dates = sorted(r[0]["date"] for r in rows)
    mid = dates[len(dates) // 2]
    halves = ([r for r in rows if r[0]["date"] < mid], [r for r in rows if r[0]["date"] >= mid])
    out = [f"{len(rows)} fights with a method {dates[0]}..{dates[-1]}, split at {mid}"]
    for label, test, outcome in questions():
        cells, ahead = [], []
        for h in halves:
            hit = n = 0
            for v, pa, pb in h:
                for s, P, Q in (("a", pa, pb), ("b", pb, pa)):
                    if "both" in label and s == "b":
                        continue          # a fight-level question counts once
                    if test(P, Q):
                        n += 1
                        hit += bool(outcome(v, s, P, Q))
            br = base_rate(h, label)
            rate = hit / n if n else None
            cells.append(f"{hit}/{n} ({100 * rate:.0f}%) vs base {100 * br:.0f}%" if n else "0 fights")
            ahead.append(rate is not None and br is not None and rate > br)
        tag = "ABOVE BASE BOTH" if all(ahead) else ("BELOW BASE BOTH" if not any(ahead) else "SPLIT")
        out.append(f"{label}: {cells[0]} | {cells[1]} -> {tag}")
    return out


if __name__ == "__main__":
    print("\n".join(study(load())))
