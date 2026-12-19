#!/usr/bin/env python3
"""One pre-game brief for a day: our numbers, then the news, then the lines.

    python3 tools/pregame_brief.py              # today
    python3 tools/pregame_brief.py 2026-11-24
    python3 tools/pregame_brief.py 2026-11-24 --save work/slate_nov24   # also keep a timestamped copy

Saved copies are named brief_HHMM.txt (ET), so a day's checks can be compared
later: what was known at 1:45 PM against what was known at 6:40 PM.

Three sections, each from its own tool, each allowed to fail on its own (a
dead feed prints a one-line note, the rest still prints):
  1. tools/slate_sheet.py      -- price-blind number first, then the DraftKings line
  2. tools/nba_injury_report.py -- the league's official injury report, incl. teams not yet submitted
     tools/key_absences.py     -- only the teams missing one of their 6 most-used players lately
  3. tools/nhl_goalies.py      -- starting goalies, confirmed or not, flagged when not the usual starter
  4. tools/nfl_weather.py      -- kickoff weather for outdoor NFL games (information only)
     tools/other_side.py       -- the NFL 7.5-14 underdog card at the current line
  5. tools/recheck_ticket.py   -- the day's saved tickets (ticket.json and, when saved,
                                  ticket_safe.json) against the latest news and FanDuel prices
  6. tools/price_moves.py       -- script legs whose FanDuel price moved 20+ cents since saved
"""
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ET = ZoneInfo("America/New_York")


def _slate(day):
    import slate_sheet
    return "\n".join(slate_sheet.text(r) for r in slate_sheet.main(day)) or "No NBA, NHL or NFL games."


def _injuries(day):
    import nba_injury_report
    d = dt.date.fromisoformat(day)
    return nba_injury_report.report(day=d.strftime("%m/%d/%Y"))


def _key_absences(day):
    """tools/key_absences.py, teams with a key player out or in doubt only.
    2026-11-28: the morning check ran it by hand; the brief now carries it."""
    import key_absences
    lines = [x for x in key_absences.main(day) if "no key player out" not in x]
    return "\n".join(lines) or "No NBA team is missing one of its 6 most-used players."


def _goalies(day):
    import nhl_goalies
    return nhl_goalies.text(nhl_goalies.parse(nhl_goalies.fetch(day)), nhl_goalies.team_goalies())


NHL_ABBR = {"ANA": "Ducks", "BOS": "Bruins", "BUF": "Sabres", "CGY": "Flames", "CAR": "Hurricanes",
            "CHI": "Blackhawks", "COL": "Avalanche", "CBJ": "Blue Jackets", "DAL": "Stars", "DET": "Red Wings",
            "EDM": "Oilers", "FLA": "Panthers", "LA": "Kings", "MIN": "Wild", "MTL": "Canadiens", "NSH": "Predators",
            "NJ": "Devils", "NYI": "Islanders", "NYR": "Rangers", "OTT": "Senators", "PHI": "Flyers", "PIT": "Penguins",
            "SJ": "Sharks", "SEA": "Kraken", "STL": "Blues", "TB": "Lightning", "TOR": "Maple Leafs", "UTA": "Mammoth",
            "VAN": "Canucks", "VGK": "Golden Knights", "WSH": "Capitals", "WPG": "Jets"}


def own_backups(legs, goalie_text):
    """['<leg>: <team> starts a backup in its own net (...)'] for NHL legs whose OWN team's goalie
    line says "not the usual starter". Dec 5: Tkachuk 1+ point lost 2-4 with Schmid (backup) in
    Florida's net -- the leg was built on Florida controlling the game (LESSONS rule 11)."""
    out = []
    for L in legs:
        nick = NHL_ABBR.get(L.get("team")) if L.get("lg") == "nhl" else None
        if not nick:
            continue
        for line in goalie_text.splitlines():
            if ":" not in line or nick not in line.split(":")[0]:
                continue
            teams, goalies = line.split(":", 1)
            away, _, home = teams.partition(" @ ")
            sides = goalies.split(" vs ", 1)
            mine = sides[0] if nick in away else (sides[1] if len(sides) > 1 else "")
            if "not the usual starter" in mine:
                out.append(f"{L.get('label')}: {nick} start a backup in their own net ({mine.strip()})")
    return out


def _own_backup(day):
    import glob
    import json
    import nhl_goalies
    legs, seen = [], set()
    for p in sorted(glob.glob(os.path.join(os.path.dirname(ticket_path(day)), "ticket_script*.json"))):
        try:
            with open(p) as f:
                for L in json.load(f):
                    if L.get("label") not in seen:
                        seen.add(L.get("label"))
                        legs.append(L)
        except (OSError, ValueError):
            continue
    text = nhl_goalies.text(nhl_goalies.parse(nhl_goalies.fetch(day)), nhl_goalies.team_goalies())
    return "\n".join(own_backups(legs, text)) or "No NHL script leg has a backup in its own team's net."


def ticket_path(day, root=None):
    """work/slate_<mon><dd>/ticket.json for `day` (ISO), e.g. work/slate_nov24/ticket.json."""
    root = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    d = dt.date.fromisoformat(day)
    return os.path.join(root, "work", f"slate_{d:%b%d}".lower(), "ticket.json")


def script_files(folder):
    """The sent script tickets to re-check: the newest version of each (publish_scripts.current), slip C
    included. Dec 19 hourly: a fixed name list re-checked ticket_script.json -- a draft -- while the Dec 18
    ticket sent was ticket_script_v3 and slip B sgp_long_v14 was never re-checked here at all."""
    names = ("ticket_script.json", "ticket_script_big.json", "ticket_script_pra.json", "ticket_script_core.json",
             "ticket_script_all.json")
    try:
        import publish_scripts
        names = publish_scripts.current(folder)
    except Exception:
        pass
    return [os.path.join(folder, n) for n in names]


def _ticket(day):
    """The saved ticket re-checked (tools/recheck_ticket.py): injury report,
    NHL lines, FanDuel prices. 2026-11-24: the afternoon and evening routines
    run this brief; the re-check was a separate step they did not name."""
    path = ticket_path(day)
    safe = os.path.join(os.path.dirname(path), "ticket_safe.json")
    # 2026-12-01: the script tickets (tools/script_ticket.py) get the same re-check -- a late scratch
    # on a 7-leg one-game ticket sinks it as surely as on the long ones
    script = script_files(os.path.dirname(path))
    found = [p for p in [safe, path] + script if os.path.exists(p)]
    if not found:
        return f"no saved ticket ({os.path.relpath(path)})"
    import recheck_ticket
    # --final: KEEP / CAUTION / DROP by game, drops recorded for the grader,
    # the morning 2x and stand-in at current prices, a fresh stand-in from
    # games not yet started (2026-11-25: the brief showed only raw flags).
    # 2026-11-26: the safest ticket became the main one; both are re-checked.
    parts = [(f"[{os.path.basename(p)}]\n" if len(found) > 1 else "") + recheck_ticket.main(p, day, final=True)
             for p in found]
    tags = tag_counts(found)
    if tags:
        parts.append(tags)
    both = shared_players(found)
    if both:
        parts.append(shared_text(both))
    return "\n\n".join(parts)


def shared_text(both):
    """'On both tickets, 32 players (one bad game sinks both -- ...): ...'.
    2026-11-27: the list ran to 32 names with no count; Stamkos, Raymond and
    Marner (all on it) each lost a leg on both tickets at once."""
    return (f"On both tickets, {len(both)} player{'s' if len(both) != 1 else ''} (one bad game sinks both -- "
            "2026-11-26: Loveland, 1 target, lost on each): " + ", ".join(both))


def shared_players(paths):
    """Players with a leg on every one of the saved tickets."""
    import json
    sets = []
    for p in paths:
        try:
            sets.append({L.get("player") for L in json.load(open(p)) if L.get("player")})
        except (OSError, ValueError):
            return []
    return sorted(set.intersection(*sets)) if len(sets) > 1 else []


from forward_check import NOTE as _TAG  # one definition of a ticket note, shared with forward_check --notes


def tag_counts(paths):
    """'ticket_safe.json: 53 legs, flagged: 12 early kickoff, ...' per ticket.
    2026-11-30: the caution tags (heavy NBA 60/69, heavy NHL shots, early
    kickoff, ...) sat on single legs; the brief gave no count of how many
    flagged legs each ticket carries before the games start."""
    import json
    from collections import Counter
    out = []
    for p in paths:
        try:
            legs = json.load(open(p))
        except (OSError, ValueError):
            continue
        if not legs:
            continue
        c = Counter(m.group(1) for L in legs for m in _TAG.finditer(L.get("label", "")))
        body = ", ".join(f"{n} {t}" for t, n in sorted(c.items(), key=lambda x: (-x[1], x[0]))) or "none"
        out.append(f"{os.path.basename(p)}: {len(legs)} leg{'' if len(legs) == 1 else 's'}, flagged: {body}")
    return "\n".join(out)


def _other(day):
    """The other-side card (tools/other_side.py): NFL dogs getting 7.5-14, with
    the line as it stands now -- a moved line changes whether it qualifies."""
    import other_side
    import slate_sheet
    rows = slate_sheet.main(day)
    return other_side.text(other_side.dogs(rows), other_side.forward_from_slates(), rows)


def _weather(day):
    import nfl_weather
    import slate_sheet
    return "\n".join(nfl_weather.lines(slate_sheet.main(day))) or "No NFL games."


def _script_moves(day):
    """Script legs whose FanDuel price moved 20+ cents since saved (tools/price_moves.py),
    by each leg's own selection. 2026-12-04: the pregame run tells the user of these and
    rebuilds the Gambly links, which snapshot FanDuel when built."""
    import fd_props
    import price_moves
    folder = os.path.dirname(ticket_path(day))
    lines = price_moves.report(folder, price_moves.now_prices(props=fd_props.for_game), least=price_moves.WARN)
    return "\n".join(lines) or f"No script leg moved {price_moves.WARN}+ cents."


def _ticket_rules(day):
    """The coded LESSONS rules (12, 13, 15, 23, 28, same script) on the day's sendable script tickets (tools/ticket_rules.py).
    Dec 4: PHI -118 went out on the script and lost; the check would have flagged it."""
    import ticket_rules
    res = ticket_rules.check(os.path.dirname(ticket_path(day)))
    return "\n".join(f"{n}: {x}" for n, b in res.items() for x in b) or "Every script ticket passes the coded rules (12, 13, 15, 23, 28, same script)."


def _prop_form(day):
    """Every prop leg on the day's script tickets vs the player's game log (tools/prop_hits.py),
    SHORT when his last 10 clear the line less often than the price implies (LESSONS rule 17)."""
    import glob
    import prop_hits
    seen, out = set(), []
    import ticket_rules
    folder = os.path.dirname(ticket_path(day))
    # Dec 6: was ticket_script* only; window and combined tickets are checked like any hand-built ticket
    for p in sorted(glob.glob(os.path.join(folder, "ticket_*.json"))):
        name = os.path.basename(p)
        if name.startswith("ticket_user") or name in ticket_rules.NOT_SENT_BY_HAND:
            continue
        for line in prop_hits.ticket(p):
            if line not in seen:
                seen.add(line)
                out.append(line)
    bad = prop_hits.flagged(out)
    if bad:                                       # flagged legs first: they are the ones to act on
        out = [f"{len(bad)} prop leg(s) flagged -- swap or drop before sending:"] + bad + ["", "Cleared:"] + [
            x for x in out if x not in bad]
    return "\n".join(out) or "No NBA/NHL/NFL player props on the script tickets."


def _nfl_qbs(day):
    """Every NFL leg on the day's hand-built tickets whose game has a QB Out / Doubtful /
    Questionable (recheck_ticket.nfl_qb_flags; checklist item 13)."""
    import glob
    import urllib.request
    import recheck_ticket
    import ticket_rules
    folder = os.path.dirname(ticket_path(day))
    legs, seen = [], set()
    for p in sorted(glob.glob(os.path.join(folder, "ticket_*.json"))):
        name = os.path.basename(p)
        if name.startswith("ticket_user") or name in ticket_rules.NOT_SENT_BY_HAND:
            continue
        for L in json.load(open(p)):
            if L.get("label") not in seen:
                seen.add(L.get("label"))
                legs.append(L)

    def summary(gid):
        with urllib.request.urlopen(
                f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={gid}", timeout=30) as r:
            return json.load(r)
    out = recheck_ticket.nfl_qb_flags(legs, summary)
    return "\n".join(f"{lab}: {note}" for lab, note in out) or "No QB on the injury report in any NFL game on the tickets."


def rested(games_today, games_yesterday):
    """['NSH (road) on the 2nd night of a back-to-back vs a rested STL', ...] from (away, home)
    pairs. Checklist item 12 (Dec 6 audit): an NHL road team on a back-to-back vs a rested home
    team gets no ML or spread; for the NBA it is information only (priced in)."""
    played = {t for g in games_yesterday for t in g}
    out = []
    for away, home in games_today:
        for team, opp, side in ((away, home, "road"), (home, away, "home")):
            if team in played:
                rest = "a rested " + opp if opp not in played else opp + ", also on a back-to-back"
                out.append(f"{team} ({side}) on the 2nd night of a back-to-back vs {rest}")
    return out


def _back_to_backs(day):
    import urllib.request
    d = dt.date.fromisoformat(day)
    out = []
    for lg, path in (("NBA", "basketball/nba"), ("NHL", "hockey/nhl")):
        pairs = []
        for dd in (d, d - dt.timedelta(days=1)):
            url = f"https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={dd:%Y%m%d}"
            with urllib.request.urlopen(url, timeout=30) as r:
                ev = json.load(r).get("events") or []
            pairs.append([tuple(c["team"]["abbreviation"] for c in sorted(
                e["competitions"][0]["competitors"], key=lambda c: c.get("homeAway") != "away")) for e in ev])
        out += [f"{lg} {x}" for x in rested(pairs[0], pairs[1])]
    return "\n".join(out) or "No NBA or NHL team on a back-to-back."


SECTIONS = (("Our number first, then the line", _slate),
            ("Back-to-backs (checklist item 12: NHL road team -> no ML/spread)", _back_to_backs),
            ("Official NBA injury report", _injuries),
            ("NBA key players out or in doubt", _key_absences),
            ("NHL starting goalies", _goalies),
            ("NFL kickoff weather", _weather),
            ("Other side (NFL underdogs getting 7.5-14)", _other),
            ("Your saved ticket, re-checked", _ticket),
            ("Script legs' price moves", _script_moves),
            ("Script tickets vs LESSONS rules", _ticket_rules),
            ("NFL quarterbacks on the injury report (checklist item 13)", _nfl_qbs),
            ("Script props vs the player's game log", _prop_form),
            ("NHL legs with a backup in their own net (rule 11)", _own_backup))


def _run(fn, day):
    try:
        return fn(day)
    except Exception as e:                        # one dead feed must not sink the brief
        return f"unavailable ({type(e).__name__})"


def brief(day, sections=SECTIONS, workers=6):
    """Sections run side by side, printed in order. Audit D Dec 10: one after another the
    brief took ~225 s on the Dec 8 slate (five sections at 34-50 s, all waiting on feeds)
    and a 200 s timeout cut it off."""
    from concurrent.futures import ThreadPoolExecutor
    out = [f"Pre-game brief, {day} (as of {dt.datetime.now(ET):%I:%M %p} ET)"]
    with ThreadPoolExecutor(max(1, workers)) as ex:
        futs = [(title, ex.submit(_run, fn, day)) for title, fn in sections]
        for title, f in futs:
            out += ["", f"## {title}", f.result()]
    return "\n".join(out)


def shorten(text):
    """The brief with long NFL notes cut to their name, line by line. 2026-11-29:
    on tickets saved before the notes became short tags, a DROP's reason
    (Gesicki: line pulled at FanDuel) sat past 300 characters of note text."""
    import grade_picks
    return "\n".join(grade_picks.short_notes(x) for x in text.split("\n"))


def save(text, folder, now=None):
    """Write text to folder/brief_HHMM.txt (ET) and return the path."""
    now = now or dt.datetime.now(ET)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"brief_{now:%H%M}.txt")
    with open(path, "w") as f:
        f.write(text + "\n")
    return path


if __name__ == "__main__":
    args = sys.argv[1:]
    folder = None
    if "--save" in args:
        i = args.index("--save")
        folder = args[i + 1] if i + 1 < len(args) else "."
        del args[i:i + 2]
    out = shorten(brief(__import__("build_ticket").resolve_day(args[0] if args else None)))
    print(out)
    if folder:
        print(f"\nsaved: {save(out, folder)}")
