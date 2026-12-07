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


def record(folder, get=L.fetch):
    """[(label, price, 'won'|'lost')] for every settled leg on the slate's script tickets."""
    out, cache = [], {}
    for leg in L.legs(folder):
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
    won = sum(r[2] == "won" for r in rows)
    chances = [implied(r[1]) for r in rows]
    exp = sum(c for c in chances if c is not None)
    n = len(rows)
    if not n:
        return "no settled picks yet"
    verdict = ("ahead of their prices" if won > exp + 0.5 else "behind their prices" if won < exp - 0.5
               else "level with their prices")
    return f"{won} won, {n - won} lost of {n} settled; the prices said about {exp:.1f} wins -- {verdict}"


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
    if len(argv) > 2:
        print(f"all: {summary(allrows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
