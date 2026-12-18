#!/usr/bin/env python3
"""NFL X+ steps a player cleared in every one of his last 8 games and 90%+ of the season -- the football
version of ladder_lines / mega_combo (rule 53), for slip B and slip C props.

    python3 tools/nfl_ladder.py <ESPN NFL game id> [--last 8]
    nfl_ladder.leg(gid, team, player, stat, step) -> a saved-ticket leg for slip B / C

Dec 17 (user: "Put the NFL props on the long slip too"): SF @ LAC props were found with a one-off script;
this keeps it. Walk-forward (README 2026-12-18 13:55, 408 legs, split Nov 27): these steps cleared 172/200 (86%)
then 173/208 (83%) -- under the NBA version's 92% and under the -800..-1800 prices slip B paid (89-95% implied).
A 100%-season version (86% / 85%) and one step lower (90% / 84%) did not hold 90% either: NFL step legs are the
weakest kind on a slip -- use few, and never as the leg that "can't miss".
Injured (Out / Doubtful / Questionable) players are listed with their status so they can be left off."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prop_hits as P  # noqa: E402

STEPS = {"receptions": (2, 3, 4, 5, 6, 7), "receivingYards": (15, 25, 40, 50, 60, 75),
         "rushingYards": (25, 40, 50, 60, 75, 90), "passingYards": (150, 175, 200, 225, 250, 275)}
POS = ("QB", "RB", "WR", "TE")


def best(vals, steps, last=8, season=0.9):
    """(step, season hits, games, average) for the highest step cleared in all of the last `last` games and
    `season` of the season, or None. vals newest first."""
    if len(vals) < last:
        return None
    out = None
    for s in steps:
        hs = sum(v >= s for v in vals)
        if all(v >= s for v in vals[:last]) and hs / len(vals) >= season:
            out = (s, hs, len(vals), sum(vals) / len(vals))
    return out


def game(gid, last=8, get=P._get):
    d = get(f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={gid}")
    hurt = {i["athlete"]["displayName"]: str(i.get("status")) for t in d.get("injuries", [])
            for i in t.get("injuries", [])}
    rows = []
    for c in d["header"]["competitions"][0]["competitors"]:
        tid, ab = c["team"]["id"], c["team"]["abbreviation"]
        r = get(f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams/{tid}/roster")
        for a in [a for g in r.get("athletes", []) for a in g.get("items", [])
                  if (a.get("position") or {}).get("abbreviation") in POS]:
            try:
                log = get(f"https://site.web.api.espn.com/apis/common/v3/sports/football/nfl/athletes/{a['id']}/gamelog")
            except Exception:
                continue
            got = []
            for st, steps in STEPS.items():
                try:
                    v = [x for _, x in P.values(log, st)]
                except KeyError:
                    continue
                b = best(v, steps, last)
                if b:
                    got.append(f"{st} {b[0]}+ (last {last} all, season {b[1]}/{b[2]}, avg {b[3]:.0f})")
            if got:
                tag = f" [{hurt[a['displayName']]}]" if a["displayName"] in hurt else ""
                rows.append(f"{ab} {a['displayName']}{tag}: " + "; ".join(got))
    return rows


MARKET = {"receptions": "Receptions", "receivingYards": "Receiving Yards", "rushingYards": "Rushing Yards",
          "passingYards": "Passing Yards"}


def leg(gid, team, player, stat, step):
    """A slip leg in the saved-ticket shape (grade_picks / gambly_link / send_gate read it) -- Dec 17 slip B was
    typed by hand from the printed steps. The price is filled from the book before a link is built."""
    mk = MARKET[stat]
    return {"lg": "nfl", "id": str(gid), "kind": "prop", "player": player, "team": team, "market": mk,
            "line": step - 0.5, "side": "over", "line_text": f"{step}+", "label": f"{player}: {step}+ {mk}"}


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    last = int(argv[argv.index("--last") + 1]) if "--last" in argv else 8
    for x in game(argv[1], last):
        print(x)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
