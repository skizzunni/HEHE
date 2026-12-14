"""Who gets the ball inside the 5 -- an NFL team's goal-line usage this season.

    python3 tools/goal_line.py KC            # every completed regular-season game
    python3 tools/goal_line.py BUF --last 6  # only the last 6 games
    python3 tools/goal_line.py PIT JAX       # both teams of one game
    python3 tools/goal_line.py --ticket work/slate_dec13/ticket_td8.json   # every anytime-TD leg

Reads each completed game's ESPN play-by-play (summary drives) and counts, for
plays the team ran from the opponent's 5-yard line or closer: carries, targets
and touchdowns by player, and how the team's touchdowns from there split
between runs and passes. Added after the Dec 13 anytime-TD post-mortem: Walker
(KC) and Irving (TB) were picked on season TD rates while their teams threw
their short touchdowns -- a back's anytime-TD case needs his share of the
goal-line work, not only his TD rate. Read only.
"""
import json
import os
import re
import sys
import time
import urllib.request
from collections import defaultdict

SCHED = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams/{}/schedule"
SUMMARY = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={}"
RUSH = {"Rush", "Rushing Touchdown"}
PASS = {"Pass Reception", "Pass Incompletion", "Passing Touchdown", "Interception Return Touchdown",
        "Pass Interception Return"}
NAME = r"([A-Z][a-zA-Z]{0,3}\.\s?[A-Z][A-Za-z'\-]+(?:\s(?:Jr|Sr|II|III|IV)\b\.?)?)"


def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)


CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "espn_cache", "nfl_summary")


def summary(gid, fetch=None, cache=CACHE):
    """A completed game's ESPN summary, cached on disk: a final game's
    play-by-play never changes, so a second team or ticket run reads it from
    data/espn_cache (gitignored) instead of the network. Games not final are
    never cached."""
    path = os.path.join(cache, f"{gid}.json") if cache else None
    if path and os.path.exists(path):
        try:
            with open(path) as fh:
                return json.load(fh)
        except (OSError, ValueError):
            pass
    d = (fetch or get)(SUMMARY.format(gid))
    comp = ((d.get("header") or {}).get("competitions") or [{}])[0]
    if path and ((comp.get("status") or {}).get("type") or {}).get("completed"):
        try:
            os.makedirs(cache, exist_ok=True)
            with open(path, "w") as fh:
                json.dump({"header": d.get("header"), "drives": d.get("drives")}, fh)
        except OSError:
            pass
    return d


def _clean(text):
    """Drop formation notes and 'reported in as eligible' sentences."""
    t = re.sub(r"\([^)]*\)", " ", text or "")
    t = re.sub(r"(?:[A-Z][a-zA-Z]{0,3}\.\s?)?[^.]*reported in as eligible\.", " ", t)
    return " ".join(t.split())


def rusher(text):
    m = re.match(NAME + r"\s+(?:up the middle|left|right|scrambles|kneels|to |for )", _clean(text))
    return m.group(1).replace(". ", ".") if m else None


def target(text):
    m = re.search(r"pass (?:\w+ ){0,3}?to " + NAME, _clean(text))
    return m.group(1).replace(". ", ".") if m else None


def plays_inside(summary, team, inside=5):
    """[(kind 'rush'|'pass', player, touchdown)] for the team's plays from the
    opponent's `inside` yard line or closer (penalties and timeouts skipped)."""
    out = []
    for dr in ((summary.get("drives") or {}).get("previous") or []):
        if ((dr.get("team") or {}).get("abbreviation") or "").upper() != team.upper():
            continue
        for p in dr.get("plays") or []:
            y = (p.get("start") or {}).get("yardsToEndzone")
            kind = (p.get("type") or {}).get("text")
            if y is None or not 1 <= y <= inside:
                continue
            td = "Touchdown" in (kind or "")
            if kind in RUSH:
                out.append(("rush", rusher(p.get("text")), td))
            elif kind in PASS:
                out.append(("pass", target(p.get("text")), td and kind == "Passing Touchdown"))
    return out


def tally(rows):
    """{player: [carries, targets, tds]} and the team's (rush tds, pass tds, plays)."""
    by = defaultdict(lambda: [0, 0, 0])
    rtd = ptd = 0
    for kind, who, td in rows:
        if who:
            by[who][0 if kind == "rush" else 1] += 1
            by[who][2] += td
        if td:
            rtd += kind == "rush"
            ptd += kind == "pass"
    return dict(by), (rtd, ptd, len(rows))


def game_ids(team, sched=None):
    d = sched if sched is not None else get(SCHED.format(team.lower()))
    out = []
    for e in d.get("events") or []:
        c = (e.get("competitions") or [{}])[0]
        if ((c.get("status") or {}).get("type") or {}).get("completed"):
            out.append((e.get("date") or "", e.get("id")))
    return [g for _, g in sorted(out)]


def report(team, last=None, fetch=None):
    fetch = fetch or summary
    ids = game_ids(team)
    if last:
        ids = ids[-last:]
    rows = []
    for gid in ids:
        try:
            rows += plays_inside(fetch(gid), team)
        except Exception:
            continue
    by, (rtd, ptd, n) = tally(rows)
    lines = [f"{team.upper()} inside the 5, {len(ids)} games: {n} plays, TDs {rtd} rushing / {ptd} passing"]
    for who, (c, t, td) in sorted(by.items(), key=lambda kv: -(kv[1][0] + kv[1][1])):
        share = 100 * (c + t) / n if n else 0
        lines.append(f"  {who}: {c} carries, {t} targets, {td} TD -- {share:.0f}% of the plays")
    return lines


def short(name):
    """'Kenneth Walker III' -> 'K.Walker' (the play-by-play spelling)."""
    parts = [p for p in re.sub(r"\b(Jr|Sr|II|III|IV)\b\.?", "", name or "").replace(".", " ").split() if p]
    return f"{parts[0][0]}.{parts[-1]}" if len(parts) >= 2 else (name or "")


def teams_of(gid, fetch=None):
    d = (fetch or summary)(gid)
    comp = ((d.get("header") or {}).get("competitions") or [{}])[0]
    return [((c.get("team") or {}).get("abbreviation") or "") for c in comp.get("competitors") or []]


def leg_line(player, team_rows):
    """One line for an anytime-TD leg from {team: report rows' tally}."""
    key = short(player)
    for team, (by, (rtd, ptd, n)) in team_rows.items():
        hit = next((v for k, v in by.items() if k.lower() == key.lower()), None)
        if hit:
            c, t, td = hit
            share = 100 * (c + t) / n if n else 0
            return (f"{player} ({team}): {c} carries + {t} targets inside the 5 of {n} team plays ({share:.0f}%), {td} TD; "
                    f"{team} TDs from there {rtd} rushing / {ptd} passing")
    teams = "/".join(team_rows) or "?"
    return f"{player}: no plays inside the 5 found for {teams} -- not a goal-line player this season"


def ticket(path, fetch_team=None, fetch_teams=None):
    """Goal-line line for every anytime-TD leg of a ticket file."""
    with open(path) as fh:
        legs = json.load(fh)
    legs = legs.get("legs", legs) if isinstance(legs, dict) else legs
    cache, out = {}, []
    for L in legs:
        text = (str(L.get("market")) + " " + str(L.get("label"))).lower()
        if not ("touchdown" in text or "anytime td" in text) or not L.get("player"):
            continue
        rows = {}
        for tm in (fetch_teams or teams_of)(L.get("id")):
            if tm not in cache:
                cache[tm] = (fetch_team or _team_tally)(tm)
            rows[tm] = cache[tm]
        out.append(leg_line(L["player"], rows))
    return out or ["no anytime-TD legs in " + path]


def _team_tally(team):
    rows = []
    for gid in game_ids(team):
        try:
            rows += plays_inside(summary(gid), team)
        except Exception:
            continue
    return tally(rows)


def main(argv, report_fn=None, ticket_fn=None):
    """CLI. Dec 14 hourly: 'goal_line.py PIT JAX' printed PIT only and dropped JAX without a word -- every team
    named gets its report."""
    if "--ticket" in argv:
        return (ticket_fn or ticket)(argv[argv.index("--ticket") + 1])
    last = int(argv[argv.index("--last") + 1]) if "--last" in argv else None
    args = [a for a in argv[1:] if not a.startswith("--") and a != str(last)]
    out = []
    for i, team in enumerate(args):
        out += ([""] if i else []) + (report_fn or report)(team, last)
    return out


if __name__ == "__main__":
    print("\n".join(main(sys.argv)))
