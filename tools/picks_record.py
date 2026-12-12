#!/usr/bin/env python3
"""Every pick the user was sent, judged one by one: won/lost against what its price said.

    python3 tools/picks_record.py work/slate_dec06          # one slate (live: settled legs only)
    python3 tools/picks_record.py work/slate_dec0*          # several days

Dec 6, user: "view as individual picks ... the problem is your picks". A ticket can die with every
leg but one winning, so the scoreboard that answers "are the picks good" is per pick: how many
won, against how many their prices said should win (sum of implied chances). Each leg is counted once
per slate even when it rode on several tickets (or a rebuilt version).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_legs as L  # noqa: E402


def implied(price):
    try:
        a = float(str(price).replace("+", ""))
    except (TypeError, ValueError):
        return None
    return -a / (100 - a) if a < 0 else 100 / (100 + a)


def outcome(state):
    """'won' / 'lost' / None (still open or not tracked) from a live_legs state line."""
    if state.startswith(("WON", "HIT")):
        return "won"
    if state.startswith("LOST"):
        return "lost"
    return None


def final_keys(folder):
    """Leg keys on the newest version of each ticket (publish_scripts.current). A leg found only on a
    replaced version was pulled before betting time (Dec 6: CIN ML after Higgins, SGA at -430)."""
    import json
    import publish_scripts as PS
    keys = set()
    for name in PS.current(folder):
        try:
            with open(os.path.join(folder, name)) as f:
                keys |= {(x.get("label") or "").rsplit(" ", 1)[0] for x in json.load(f)}
        except (OSError, ValueError):
            pass
    return keys


def record(folder, get=L.fetch, pulled=False):
    """[(label, price, 'won'|'lost')] for every settled leg on the slate's final tickets; pulled=True
    gives the legs that were only on replaced versions instead."""
    out, cache = [], {}
    final = final_keys(folder)
    for leg in L.legs(folder):
        if (((leg.get("label") or "").rsplit(" ", 1)[0] in final) == pulled) and final:
            continue
        k = (leg["lg"], str(leg["id"]))
        try:
            cache.setdefault(k, get(*k))
            res = outcome(L.leg_state(leg, cache[k]))
        except Exception:
            res = None
        if res:
            out.append((leg.get("label"), leg.get("price"), res))
    return out


def summary(rows):
    """Dec 12 audit A: legs saved without a price (the Dec 10 floor legs) counted as 0 expected wins, so
    Dec 10 read '6 of 7 vs 1.4 expected -- ahead'. Only priced legs are judged against their prices; the
    unpriced ones are counted apart."""
    won = sum(r[2] == "won" for r in rows)
    n = len(rows)
    if not n:
        return "no settled picks yet"
    priced = [(r, implied(r[1])) for r in rows if implied(r[1]) is not None]
    head = f"{won} won, {n - won} lost of {n} settled"
    if not priced:
        return head + "; no prices saved, so nothing to judge them against"
    pw = sum(r[2] == "won" for r, _ in priced)
    exp = sum(c for _, c in priced)
    verdict = ("ahead of their prices" if pw > exp + 0.5 else "behind their prices" if pw < exp - 0.5
               else "level with their prices")
    if len(priced) == n:
        return f"{head}; the prices said about {exp:.1f} wins -- {verdict}"
    up = [r for r in rows if implied(r[1]) is None]
    return (f"{head}; the {len(priced)} with a price won {pw}, about {exp:.1f} expected -- {verdict}; "
            f"{len(up)} saved without a price ({sum(r[2] == 'won' for r in up)} won) not judged")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    allrows = []
    for folder in argv[1:]:
        rows = record(folder)
        allrows += rows
        print(f"{os.path.basename(folder.rstrip('/'))}: {summary(rows)}")
        for label, price, res in rows:
            if res == "lost":
                print(f"   lost: {label}")
        gone = record(folder, pulled=True)
        if gone:
            print(f"   pulled before betting (not in the record): "
                  + "; ".join(f"{lb} -- {res}" for lb, _, res in gone))
    if len(argv) > 2:
        print(f"all: {summary(allrows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
