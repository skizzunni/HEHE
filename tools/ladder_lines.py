"""Per-player X+ ladders for one NBA game: for every active player on both rosters, the highest
'X+' step in points / rebounds / assists / threes that he cleared in N of his last 10 and the season rate.

    python3 tools/ladder_lines.py <espn_game_id> [--need 9]
    python3 tools/ladder_lines.py --slip <saved slip.json>     (NBA X+ legs vs their 10-of-10 step; NFL X+ legs vs nfl_ladder last-8 rule)

Dec 16: the user brought a 10-leg combo (Diabate 15+, Collins 15+, Allen 15+ ...) and asked for
replacements; the swap list was built by hand from raw game logs. Information only -- it picks nothing."""
import concurrent.futures as cf
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prop_hits as P  # noqa: E402

STEPS = {"PTS": (5, 10, 15, 20, 25, 30, 35, 40), "REB": (4, 6, 8, 10, 12, 14), "AST": (2, 4, 6, 8, 10, 12),
         "3PM": (1, 2, 3, 4, 5)}
STAT = {"PTS": "points", "REB": "totalRebounds", "AST": "assists",
        "3PM": "threePointFieldGoalsMade-threePointFieldGoalsAttempted"}


def best_step(vals, steps, need=9, last=10):
    """(step, hits in last, season hits, games) for the highest step cleared in `need` of the last `last`
    games, or None. vals are newest first."""
    recent = vals[:last]
    if len(recent) < last:
        return None
    best = None
    for s in steps:
        h = sum(v >= s for v in recent)
        if h >= need:
            best = (s, h, sum(v >= s for v in vals), len(vals))
    return best


def _out(gid, get):
    d = get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={gid}")
    hurt = {i["athlete"]["displayName"]: i.get("status") for t in d.get("injuries", []) for i in t.get("injuries", [])}
    teams = [(c["team"]["id"], c["team"]["abbreviation"]) for c in
             d["header"]["competitions"][0]["competitors"]]
    return teams, hurt


def ladder(gid, need=9, get=P._get):
    teams, hurt = _out(gid, get)
    people = []
    for tid, ab in teams:
        r = get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{tid}/roster")
        people += [(ab, a["id"], a["displayName"]) for a in r.get("athletes", [])]

    def one(p):
        ab, pid, name = p
        try:
            log = get(f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{pid}/gamelog")
            rows = []
            for k, st in STAT.items():
                b = best_step([v for _, v in P.values(log, st)], STEPS[k], need)
                if b:
                    rows.append(f"{k} {b[0]}+ ({b[1]}/10, season {b[2]}/{b[3]})")
            return ab, name, rows
        except Exception:
            return ab, name, []
    with cf.ThreadPoolExecutor(12) as ex:
        res = list(ex.map(one, people))
    out = []
    for ab, name, rows in res:
        if not rows:
            continue
        tag = f" [{hurt[name]}]" if name in hurt else ""
        out.append(f"{ab} {name}{tag}: " + "; ".join(rows))
    return out


SLIP_MARKET = {"Points": "PTS", "Rebounds": "REB", "Assists": "AST", "Threes Made": "3PM",
               "Pts + Reb + Ast": "PRA", "Pts + Reb": "PR", "Pts + Ast": "PA", "Reb + Ast": "RA"}
# Combo markets are read only for --slip legs (the full ladder keeps its four single stats). Dec 18: the
# slip check skipped Brunson 25+ P+R+A and Anunoby 15+ P+R+A without a word; send_gate had both 9 of 10.
COMBO_STAT = {"PRA": "points+totalRebounds+assists", "PR": "points+totalRebounds", "PA": "points+assists",
              "RA": "totalRebounds+assists"}
COMBO_STEPS = {"PRA": (10, 15, 20, 25, 30, 35, 40, 45), "PR": (10, 15, 20, 25, 30, 35, 40),
               "PA": (10, 15, 20, 25, 30, 35, 40), "RA": (5, 10, 15, 20)}


def step_line(label, want, vals):
    """One line for a leg 'want+' given newest-first values: OK when the last 10 all cleared it, else the
    10-of-10 step to drop to (or 'no 10-of-10 step'). Dec 17: the user's Flagg 20+ was 9 of 10, 15+ was 10 of
    10, and the check said the count without naming 15+ first; he scored 19 (README 2026-12-17: 9-of-10
    steps 85% vs 92%)."""
    recent = vals[:10]
    if len(recent) < 10:
        return f"{label}: only {len(recent)} games -- no 10-of-10 read"
    h = sum(v >= want for v in recent)
    if h == 10:
        return f"{label}: OK, 10 of last 10"
    return f"{label}: {h} of last 10 -- BELOW 10-OF-10"


NFL_MARKET = {"Receptions": "receptions", "Receiving Yards": "receivingYards", "Rushing Yards": "rushingYards",
              "Passing Yards": "passingYards"}


def _nfl_leg(L, get):
    """NFL X+ over on a slip vs nfl_ladder's rule (all of the last 8 games, 90%+ of the season); None when the
    leg is not an NFL X+ over. Dec 18 hourly: the slip check read NBA legs only while slip B carries NFL props."""
    import nfl_ladder as N
    st = NFL_MARKET.get(L.get("market"))
    if L.get("kind") != "prop" or not st or P.is_under(L) or L.get("line") is None:
        return None
    want = int(float(L["line"]) + 0.5)
    try:
        pid = P.find("nfl", L["player"], get)
        log = get(f"https://site.web.api.espn.com/apis/common/v3/sports/football/nfl/athletes/{pid}/gamelog")
        vals = [v for _, v in P.values(log, st)]
    except Exception as e:
        return f"{L.get('label')}: check failed ({type(e).__name__})"
    if len(vals) < 8:
        return f"{L.get('label')}: only {len(vals)} games -- no last-8 read"
    if N.best(vals, (want,)):
        return f"{L.get('label')}: OK, last 8 all and {sum(v >= want for v in vals)}/{len(vals)} season"
    b = N.best(vals, [x for x in N.STEPS[st] if x < want])
    h = sum(v >= want for v in vals[:8])
    return (f"{L.get('label')}: {h} of last 8 -- BELOW the NFL step rule; "
            + (f"drop to {b[0]}+ (last 8 all, season {b[1]}/{b[2]})" if b else "no step clears -- take it off"))


def slip_steps(path, get=P._get):
    """step_line for every NBA X+ over on a saved slip, with the 10-of-10 step named when the leg is below it."""
    import json
    with open(path) as f:
        legs = P.legs_of(json.load(f))
    out = []
    for L in legs:
        if L.get("lg") == "nfl":
            line = _nfl_leg(L, get)
            if line:
                out.append(line)
            continue
        k = SLIP_MARKET.get(L.get("market"))
        if L.get("lg") != "nba" or L.get("kind") != "prop" or not k or P.is_under(L) or L.get("line") is None:
            # Dec 19: a prop leg this check cannot read (NHL, an under, a market it has no steps for) is
            # named, so a combo never reads "all OK" while a leg went unread
            if L.get("kind") == "prop":
                out.append(f"{L.get('label') or L.get('player')}: NOT CHECKED here -- read it with send_gate")
            continue
        want = int(float(L["line"]) + 0.5)
        try:
            pid = P.find("nba", L["player"], get)
            log = get(f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{pid}/gamelog")
            vals = [v for _, v in P.values(log, STAT.get(k) or COMBO_STAT[k])]
        except Exception as e:
            out.append(f"{L.get('label')}: check failed ({type(e).__name__})")
            continue
        line = step_line(L.get("label"), want, vals)
        if "BELOW" in line:
            b = best_step(vals, [s for s in (STEPS.get(k) or COMBO_STEPS[k]) if s < want] or [0], need=10)
            line += f"; drop to {b[0]}+ (10/10, season {b[2]}/{b[3]})" if b and b[0] else "; no 10-of-10 step -- take it off"
        out.append(line)
    return out


def main(argv):
    if "--slip" in argv:
        lines = slip_steps(argv[argv.index("--slip") + 1])
        for x in lines:
            print(x)
        if not lines:                          # Dec 19 audit D: an all-moneyline slip printed nothing at all
            print("no player-prop legs on this slip -- nothing for the ladder to check")
        # exit 0 only when every prop leg was read and cleared (an unread leg is not a pass)
        return 1 if any("BELOW" in x or "failed" in x or "NOT CHECKED" in x for x in lines) else 0
    if len(argv) < 2:
        print(__doc__)
        return 2
    need = int(argv[argv.index("--need") + 1]) if "--need" in argv else 9
    for x in ladder(argv[1], need):
        print(x)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
