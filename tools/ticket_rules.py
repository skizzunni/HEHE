#!/usr/bin/env python3
"""Check a day's tickets against the hard LESSONS.md rules before anything is sent.

  rule 12  no moneyline shorter than -150 (closer to even) on a script ticket
  rule 13  at most 2 legs from one game on anything sent to the user
  rule 15  no filler: a leg priced shorter than -400 is not a pick (user, Dec 5:
           "not pick like curry gna hit 1 3 pointer ... I'm talking ab normal fking picks")

Rule 11 (a leg the market moved 15+ cents against) needs live prices: that is
tools/price_moves.py, run by the pregame brief. One-game scripts (ticket_script_game*)
are by design all one game and are named, not blocked, by rule 13: they go out only
as the labelled one-game script, never as the main ticket.

UFC tickets on data/ufc.json (cards with a fight still to come) get rule 12 too: no
"to win" leg closer than -150.

    python3 tools/ticket_rules.py work/slate_dec05        # exits 1 when a ticket breaks a rule
"""
import collections
import glob
import json
import os
import sys

PER_GAME = 2
CLOSE_ML = -150
FILLER = -400     # rule 15: no "Curry 1+ three" legs -- shorter than this is filler, not a pick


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
        if p is not None and p < FILLER:
            out.append(f"rule 15: filler leg shorter than {FILLER} {L.get('label')}")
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


def ufc_broken(card, placed=()):
    """['rule 12: ...'] for a UFC card's linked tickets (data/ufc.json card's link_legs):
    a "to win" leg closer than -150. User, Dec 5: "if u can't pick winners pick smth else"
    -- a close fight gets the distance/finish leg, not the winner."""
    out = []
    for label, t in sorted((card.get("link_legs") or {}).items()):
        if label in placed:                       # already bet by the user: nothing left to rebuild
            continue
        for L in t.get("legs") or []:
            p = _price(L.get("price"))
            if " to win" in str(L.get("text")) and p is not None and p > CLOSE_ML:
                out.append(f"rule 12: {label}: close winner {L.get('text')} {L.get('price')}")
    return out


def ufc_check(path, picks_path=None):
    """{card name: [broken]} for every card in data/ufc.json with a pre-fight bout. Tickets the
    user already placed (data/ufc_picks.json "_placed") are skipped: the check gates what is sent."""
    try:
        with open(path) as f:
            cards = json.load(f).get("cards") or []
    except (OSError, ValueError):
        return {}
    try:
        with open(picks_path or os.path.join(os.path.dirname(path), "ufc_picks.json")) as f:
            picks = json.load(f)
    except (OSError, ValueError):
        picks = {}
    res = {}
    for c in cards:
        if any(b.get("state") == "pre" for b in c.get("bouts") or []):
            b = ufc_broken(c, (picks.get(str(c.get("id"))) or {}).get("_placed") or ())
            if b:
                res[c.get("name", "?")] = b
    return res


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    res = check(argv[1])
    res.update(ufc_check(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "ufc.json")))
    for name, b in res.items():
        for x in b:
            print(f"{name}: {x}")
    print("tickets OK by rules 12-13" if not res else f"{len(res)} ticket(s) break a rule -- rebuild before sending")
    return 1 if res else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
