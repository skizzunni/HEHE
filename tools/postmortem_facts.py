#!/usr/bin/env python3
"""The box-score facts a post-mortem needs, for every LOST leg on a slate's script tickets.

    python3 tools/postmortem_facts.py work/slate_dec06

For each lost leg: the final by period, the player's full box line (every column ESPN lists for
him), and each team's game totals. The hourly pass writes "What happened / What broke" from this
instead of hand-built ESPN queries per leg (Dec 6: four post-mortems, four one-off scripts).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_legs as L  # noqa: E402


def score_line(summ):
    """'NYG 23 (10-6-0-7) - SF 33 (6-14-3-10), Final' from an ESPN summary."""
    comp = ((summ.get("header") or {}).get("competitions") or [{}])[0]
    sides = []
    for c in comp.get("competitors") or []:
        per = "-".join(str(x.get("displayValue")) for x in c.get("linescores") or [])
        sides.append(f"{(c.get('team') or {}).get('abbreviation')} {c.get('score')}" + (f" ({per})" if per else ""))
    status = (((comp.get("status") or {}).get("type") or {}).get("shortDetail")) or "?"
    return " - ".join(sides) + f", {status}"


def player_lines(summ, name):
    """['passing: C/ATT 19/33, YDS 238, ...'] -- every box-score group that lists the player."""
    out = []
    for t in (summ.get("boxscore") or {}).get("players") or []:
        for s in t.get("statistics") or []:
            labels = s.get("labels") or s.get("keys") or []
            for a in s.get("athletes") or []:
                if L._same((a.get("athlete") or {}).get("displayName"), name):
                    st = a.get("stats") or []
                    cells = ", ".join(f"{k} {v}" for k, v in zip(labels, st)) or "did not play"
                    out.append(f"{s.get('name') or s.get('text') or 'stats'}: {cells}")
    return out


def team_lines(summ):
    """['TEN: Total Yards 391, Turnovers 0, ...'] from the boxscore team totals."""
    out = []
    for t in (summ.get("boxscore") or {}).get("teams") or []:
        cells = ", ".join(f"{x.get('label')} {x.get('displayValue')}" for x in t.get("statistics") or [])
        if cells:
            out.append(f"{(t.get('team') or {}).get('abbreviation')}: {cells}")
    return out


def facts(folder, get=L.fetch):
    out, cache = [], {}
    for leg in L.legs(folder):
        k = (leg["lg"], str(leg["id"]))
        try:
            cache.setdefault(k, get(*k))
            state = L.leg_state(leg, cache[k])
        except Exception as e:                     # one dead feed: say so, keep going
            out.append(f"{leg.get('label')}: feed failed ({type(e).__name__})")
            continue
        if not state.startswith("LOST"):
            continue
        s = cache[k]
        out.append(f"== {leg.get('label')}: {state}")
        out.append(f"   final: {score_line(s)}")
        for x in player_lines(s, leg.get("player")) if leg.get("player") else []:
            out.append(f"   {leg.get('player')} {x}")
        for x in team_lines(s):
            out.append(f"   {x}")
    return out or ["no lost legs on this slate's tickets"]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    print("\n".join(facts(sys.argv[1])))
