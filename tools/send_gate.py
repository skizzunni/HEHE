#!/usr/bin/env python3
"""One gate before a ticket is sent: every coded check on the tickets that would go out, one exit code.

Dec 6, user: "Don't tell me bullshit every last minute and then be like, oh, I shouldn't have
picked it ... If I shouldn't have picked it, you shouldn't have added it." The checks lived in
separate tools, and ticket_rules.py read every ticket in the folder, so its output on Dec 6 named
8 broken tickets -- most of them old, replaced versions -- and the one that mattered was easy to
miss. This runs on the CURRENT tickets only (publish_scripts.current), or the files given:

  rules     ticket_rules.broken: 12, 13, 15, 23, 28, 31, 32 and the same/opposite-script checks
  logs      prop_hits: SHORT / THIN / SMALL SAMPLE / AVG ABOVE LINE / log not readable
  why       a moneyline needs a matchup reason, not just a record (daily build check (f)): its
            "why" must name something about the game -- run game, turnovers, third downs, the
            goalie, rest, a player out -- and a "why" that is only records and numbers fails

    python3 tools/send_gate.py work/slate_dec07                 # every current ticket
    python3 tools/send_gate.py work/slate_dec07/ticket_script_v2.json
Exit 0 only when nothing is flagged. Prices and injuries are recheck_ticket.py's job (run it too).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prop_hits  # noqa: E402
import publish_scripts  # noqa: E402
import ticket_rules  # noqa: E402

MATCHUP = re.compile(
    r"run game|rush|turnover|giveaway|takeaway|third down|3rd down|red zone|sack|pressure|"
    r"goalie|goaltend|save %|sv%|backup|starter|\brest|back-to-back|b2b|travel|last night|road trip|straight road|giving up|allow|"
    r"\bout\b|injur|doubtful|questionable|without|missing|return|"
    r"pace|defen|offen|rebound|turnovers|shoot|3pt|three|paint|size|"
    r"power play|penalty kill|\bpp\b|\bpk\b|xg|expected goals|corsi|shots against|"
    r"weather|wind|\bqb\b|quarterback|offensive line|o-line|matchup", re.I)


def why_flags(legs):
    """Moneyline legs whose 'why' gives no matchup reason (check (f))."""
    out = []
    for L in legs:
        if L.get("kind") != "ml":
            continue
        why = str(L.get("why") or "").strip()
        if not why:
            out.append(f"why: {L.get('label')} has no reason written -- a moneyline needs a matchup reason")
        elif not MATCHUP.search(why):
            out.append(f"why: {L.get('label')} -- \"{why}\" is a record, not a matchup reason (check (f))")
    return out


def targets(args):
    files = []
    for a in args:
        if os.path.isdir(a):
            files += [os.path.join(a, n) for n in publish_scripts.current(a)
                      if os.path.exists(os.path.join(a, n))]
        else:
            files.append(a)
    return files


def gate(path, logs=prop_hits.ticket):
    """[flag lines] for one ticket file."""
    with open(path) as f:
        legs = json.load(f)
    out = list(ticket_rules.broken(legs))
    out += [f"log: {x}" for x in prop_hits.flagged(logs(path))]
    out += why_flags(legs)
    return out


def main(argv, logs=prop_hits.ticket):
    files = targets(argv[1:])
    if not files:
        print(__doc__)
        return 2
    bad = 0
    for p in files:
        flags = gate(p, logs)
        name = os.path.basename(p)
        if flags:
            bad += 1
            for x in flags:
                print(f"{name}: {x}")
        else:
            print(f"{name}: clears every coded check")
    print(f"{bad} ticket(s) flagged -- fix them before anything is sent" if bad
          else f"all {len(files)} ticket(s) clear -- now recheck_ticket.py for prices and injuries")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
