"""Season hit count for a team-total or game-total line against its price.

Dec 11 midday: the NHL team totals on the slate (CAR 4+ goals -196, DET 3+ -196, LA 3+ -230) were counted by
hand from ESPN schedules -- CAR 18 of 30 (60% vs 66% priced), LA 15 of 28. One command now:

  python3 tools/team_total_hits.py nhl car over 3.5 -196          # Carolina's own goals
  python3 tools/team_total_hits.py nhl sj allowed-over 2.5 -230   # goals San Jose allows
  python3 tools/team_total_hits.py nba sa game-under 226.5 -390   # both teams' points
  python3 tools/team_total_hits.py nhl sj cover 1.5 -230          # puck line / spread: SJ +1.5

Dec 11 night: San Jose +1.5 (-230) was checked by hand -- the Sharks had lost by 2+ in 7 of their last 10;
candidates --lines now prints that count next to every NBA/NHL spread and puck line.

SHORT when the season or last-10 rate is under the price (the same test prop_hits uses).
"""
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prop_hits import implied  # noqa: E402

SPORT = {"nhl": "hockey/nhl", "nba": "basketball/nba", "nfl": "football/nfl",
         # Dec 11: the late ticket's Mercer +27.5 was counted by hand; college lines get the same count
         "ncaaf": "football/college-football", "ncaab": "basketball/mens-college-basketball"}
SIDES = ("over", "under", "allowed-over", "allowed-under", "game-over", "game-under", "cover")


def _get(u):
    with urllib.request.urlopen(u, timeout=30) as r:
        return json.load(r)


_SCORES = {}


def scores(lg, team, get=_get):
    """[(team score, opponent score)] for the team's finished games this season, oldest first.
    Dec 14 hourly: candidates --lines asked for the same team's schedule once per line -- 759 ESPN pulls
    for about 60 teams (114 of the run's 123 s); one pull per team per run now (live fetches only)."""
    key = (lg, str(team).lower())
    if get is _get and key in _SCORES:
        return list(_SCORES[key])
    out = _scores(lg, team, get)
    if get is _get and out:
        _SCORES[key] = list(out)
    return out


def _scores(lg, team, get):
    sc = get(f"https://site.api.espn.com/apis/site/v2/sports/{SPORT[lg]}/teams/{team}/schedule")
    out = []
    for e in sc.get("events") or []:
        c = (e.get("competitions") or [{}])[0]
        if not ((c.get("status") or {}).get("type") or {}).get("completed"):
            continue
        me = [x for x in c.get("competitors") or [] if str((x.get("team") or {}).get("abbreviation", "")).lower() == team.lower()]
        op = [x for x in c.get("competitors") or [] if x not in me]
        if me and op:
            out.append((float(me[0]["score"]["value"]), float(op[0]["score"]["value"])))
    return out


def abbr(lg, name, get=_get, memo={}):
    """ESPN abbreviation for a team display name ('Carolina Hurricanes' -> 'CAR'), None when not found."""
    if lg not in memo:
        d = get(f"https://site.api.espn.com/apis/site/v2/sports/{SPORT[lg]}/teams?limit=1000")
        teams = [t.get("team") or {} for lg_ in (d.get("sports") or []) for L in lg_.get("leagues") or []
                 for t in L.get("teams") or []]
        # FanDuel names a college team by school ("Prairie View", "Mercer"): the ESPN location counts too
        memo[lg] = {str(t.get("location", "")).lower(): t.get("abbreviation") for t in teams if t.get("location")}
        memo[lg].update({str(t.get("displayName", "")).lower(): t.get("abbreviation") for t in teams})
    key = str(name).lower()
    if key in memo[lg]:
        return memo[lg][key]
    # "Prairie View" (FanDuel) vs "Prairie View A&M" (ESPN): one ESPN name that starts with it, word-wise
    hit = {v for k, v in memo[lg].items() if k.startswith(key + " ")}
    return hit.pop() if len(hit) == 1 else None


def line_note(lg, game, text, get=_get):
    """' (season 18 of 30, last 10 6 of 10 -- SHORT)' for a candidates --lines text such as
    'Carolina Hurricanes Alt Total Goals: Over 3.5 -196' (that team's own total) or
    'Alternate Total Points: Under 219.5 -188' / 'Under 214.5 -110' (the game total, from each team's games).
    '' for anything else or when a schedule can't be read."""
    import re
    if lg not in ("nba", "nhl", "ncaab", "ncaaf"):
        return ""
    m = re.match(r"\s*(?:(.+?) Alt Total \w+: |Alternate Total \w+: )?(Over|Under) ([\d.]+) ([+-]\d+)", text)
    if not m:
        # a spread / puck line: 'San Jose Sharks +1.5 -230', 'Alternate Puck Line: San Jose Sharks +1.5 -235'
        c = re.match(r"\s*(?:Alternate (?:Puck Line|Spread): )?(.+?) \(?([+-][\d.]+)\)? ([+-]\d+)\s*$", text)
        if not c:
            return ""
        try:
            a = abbr(lg, c.group(1), get)
            return f" ({report(scores(lg, a, get), 'cover', c.group(2), c.group(3)).split(': ', 1)[1]})" if a else ""
        except Exception:
            return ""
    team, side, line, price = m.groups()
    try:
        if team:
            a = abbr(lg, team, get)
            return f" ({report(scores(lg, a, get), side.lower(), line, price).split(': ', 1)[1]})" if a else ""
        parts, short = [], False
        for nm in game.split(" @ "):
            a = abbr(lg, nm, get)
            r = report(scores(lg, a, get), "game-" + side.lower(), line, price) if a else ""
            if ": " in r:
                parts.append(f"{a} games " + r.split(": ", 1)[1].split("; price")[0])
                short = short or " -- SHORT" in r
        return f" ({'; '.join(parts)}{' -- SHORT' if short else ''})" if parts else ""
    except Exception:
        return ""


def value(row, side):
    mine, theirs = row
    return {"over": mine, "under": mine, "allowed-over": theirs, "allowed-under": theirs}.get(side, mine + theirs)


def report(rows, side, line, price=None):
    line = float(line)
    under = side.endswith("under")
    if side == "cover":       # the team with the points: won, or lost by less than the line
        hit = [r[0] - r[1] + line > 0 for r in rows]
    else:
        hit = [(value(r, side) < line) if under else (value(r, side) > line) for r in rows]
    if not hit:
        return "no finished games"
    h, n = sum(hit), len(hit)
    h10, n10 = sum(hit[-10:]), len(hit[-10:])
    s = f"{side} {line:+g}" if side == "cover" else f"{side} {line:g}"
    s += f": season {h} of {n} ({h / n:.0%}), last 10 {h10} of {n10}"
    if price is not None:
        p = implied(price)
        s += f"; price {price} implies {p:.0%}"
        if h / n < p or h10 / n10 < p:
            s += " -- SHORT: season or last 10 under the price"
    return s


def main(argv, get=_get):
    if len(argv) < 5 or argv[1] not in SPORT or argv[3] not in SIDES:
        print(__doc__)
        return 2
    lg, team, side, line = argv[1:5]
    print(f"{team.upper()} " + report(scores(lg, team, get), side, line, argv[5] if len(argv) > 5 else None))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
