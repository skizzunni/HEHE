"""Per-player X+ ladders for one NBA game: for every active player on both rosters, the highest
'X+' step in points / rebounds / assists / threes that he cleared in N of his last 10 and the season rate.

    python3 tools/ladder_lines.py <espn_game_id> [--need 9]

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


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    need = int(argv[argv.index("--need") + 1]) if "--need" in argv else 9
    for x in ladder(argv[1], need):
        print(x)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
