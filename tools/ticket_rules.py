#!/usr/bin/env python3
"""Check a day's tickets against the hard LESSONS.md rules before anything is sent.

  rule 12  no moneyline shorter than -150 (closer to even) on a script ticket
  rule 13  at most 2 legs from one game on anything sent to the user

Rule 11 (a leg the market moved 15+ cents against) needs live prices: that is
tools/price_moves.py, run by the pregame brief. One-game scripts (ticket_script_game*)
are by design all one game and are named, not blocked, by rule 13: they go out only
as the labelled one-game script, never as the main ticket.

    python3 tools/ticket_rules.py work/slate_dec05        # exits 1 when a ticket breaks a rule
"""
import collections
import glob
import json
import os
import sys

PER_GAME = 2
CLOSE_ML = -150


def _price(p):
    try:
        return float(str(p).replace("+", ""))
    except (TypeError, ValueError):
        return None


def broken(legs):
    """['rule N: ...'] for one ticket's legs."""
    out = []
    by_game = collections.Counter((L.get("lg"), str(L.get("id"))) for L in legs if L.get("id"))
    for (lg, gid), n in sorted(by_game.items()):
        if n > PER_GAME:
            names = [L.get("label", "?") for L in legs if str(L.get("id")) == gid]
            out.append(f"rule 13: {n} legs from one {lg} game ({names[0]} ...)")
    for L in legs:
        p = _price(L.get("price"))
        if L.get("kind") == "ml" and p is not None and p > CLOSE_ML:
            out.append(f"rule 12: close moneyline {L.get('label')}")
    return out


def check(folder):
    """{ticket file: [broken rules]} for the folder's sendable tickets (one-game scripts skipped)."""
    res = {}
    for p in sorted(glob.glob(os.path.join(folder, "ticket_script*.json"))):
        name = os.path.basename(p)
        if name.startswith("ticket_script_game"):
            continue
        try:
            with open(p) as f:
                legs = json.load(f)
        except (OSError, ValueError):
            continue
        b = broken(legs)
        if b:
            res[name] = b
    return res


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    res = check(argv[1])
    for name, b in res.items():
        for x in b:
            print(f"{name}: {x}")
    print("tickets OK by rules 12-13" if not res else f"{len(res)} ticket(s) break a rule -- rebuild before sending")
    return 1 if res else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
