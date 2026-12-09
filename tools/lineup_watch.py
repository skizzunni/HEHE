#!/usr/bin/env python3
"""Watch a day's lineups until something the slip depends on changes.

User, Dec 4: "Try and confirm lineup earlier bc lineups will probably change
significantly. We shouldn't risk that. Send when lines r perfect." Every 10
minutes: NHL starting goalies (tools/nhl_goalies.py via pregame_brief) and the
ESPN injury list for every player on the day's script tickets plus any named
with --players. Prints one line and exits on the first of:

  GOALIE CHANGE      a different goalie named for a game (a status moving from
                     unconfirmed to likely/confirmed for the same goalie is not one)
  ON INJURY REPORT   a watched player listed (any status)
  BACKUP STARTS      every goalie confirmed, but a game has a backup in net (rule 21)
  ALL CONFIRMED      every goalie in the watched games confirmed and no watched player listed
  DEADLINE           the --until time passed with nothing to report

    python3 tools/lineup_watch.py 2026-12-04 --until 23:50 --players "Joel Embiid,Tyrese Maxey"
"""
import datetime as dt
import glob
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

STATUS = re.compile(r" \((Confirmed|Likely|Unconfirmed|Projected)[^)]*\)")
SPORT = {"nba": "basketball/nba", "nfl": "football/nfl", "ncaaf": "football/college-football",
         "ncaab": "basketball/mens-college-basketball"}


def slip(folder, extra=()):
    """(players, {(lg, id)}, nhl leg labels) from the folder's script tickets plus extra names."""
    players, games, teams = set(extra), set(), set()
    for p in sorted(glob.glob(os.path.join(folder, "ticket_script*.json"))):
        try:
            with open(p) as f:
                legs = json.load(f)
        except (OSError, ValueError):
            continue
        for L in legs:
            if L.get("player") or (L.get("kind") == "prop" and ":" in str(L.get("label"))):
                players.add(L.get("player") or str(L["label"]).split(":")[0].strip())
            if L.get("lg") in SPORT and L.get("id"):
                games.add((L["lg"], str(L["id"])))
            if L.get("lg") == "nhl":
                # a player leg ("Jason Robertson: 3+ Shots on Goal") names no team: add the
                # nickname of his team so his game's goalies are watched (Dec 5: Robertson's
                # and Hughes's games were missed and ALL CONFIRMED fired without them)
                from pregame_brief import NHL_ABBR
                nick = NHL_ABBR.get(str(L.get("team") or "").upper(), "")
                teams.add((str(L.get("label")) + " " + nick).strip())
    return players, games, teams


def nicknames(line):
    """Team nicknames from a goalie line's 'Away Team @ Home Team:' header (last word of each
    name: Islanders, Leafs, Jackets -- unique in the NHL, unlike cities: 'York' is two teams)."""
    head = line.split(":", 1)[0]
    return [t.split()[-1] for t in head.split(" @ ") if t.split()]


def goalie_lines(text, labels=None):
    """The goalie lines for games a leg label names by nickname (all games when labels is empty).
    Dec 4: matching any capitalised word of a label watched the Rangers' game for an Islanders
    leg ('York') and the Blues' for 'Louis'."""
    out = [l.strip() for l in str(text).splitlines() if " @ " in l]
    words = set(re.findall(r"[A-Za-z]+", " ".join(labels or ())))
    return sorted(l for l in out if not labels or any(n in words for n in nicknames(l)))


def names_only(lines):
    """A goalie line without its confirmation status or time: what must not change."""
    return [re.sub(r",? ?\d{1,2}:\d{2} [AP]M ET", "", STATUS.sub("", l)) for l in lines]


def verdict(base, now, listed):
    """'' (keep watching) or the line to print. base/now: goalie lines; listed: watched players on an injury list."""
    if listed:
        return "ON INJURY REPORT " + "; ".join(listed)
    if names_only(now) != names_only(base):
        return "GOALIE CHANGE was " + " | ".join(base) + " -> now " + " | ".join(now)
    if now and all(l.count("(Confirmed") == l.count(" vs ") + 1 for l in now):
        # rule 21 (Dec 5): a confirmed backup is not "all clear" -- Winnipeg's Daws was printed
        # under ALL CONFIRMED at 6:39 PM and the Over 6.5 built on Skinner stayed on the slip
        backups = [l for l in now if "not the usual starter" in l]
        if backups:
            return "BACKUP STARTS (rule 21: recheck every leg in these games) " + " | ".join(backups)
        return "ALL CONFIRMED " + " | ".join(now)
    return ""


def injuries(games, players, get=None):
    """'Name Status' for each watched player on an ESPN injury list of the watched games."""
    def fetch(url):
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    get = get or fetch
    out = set()
    for lg, gid in games:
        d = get(f"https://site.api.espn.com/apis/site/v2/sports/{SPORT[lg]}/summary?event={gid}")
        for t in d.get("injuries") or []:
            for i in t.get("injuries") or []:
                n = (i.get("athlete") or {}).get("displayName")
                if n in players:
                    out.add(f"{n} {i.get('status')}")
    return sorted(out)


def deadline(day, hhmm):
    """--until as a UTC datetime. An ET evening slate runs past midnight UTC, so a time
    before noon UTC is the next calendar day (Dec 4: '01:05' read as the morning of the
    slate's own date ended the watch at once)."""
    hh, mm = (int(x) for x in hhmm.split(":"))
    d = dt.date.fromisoformat(day) + dt.timedelta(days=1 if hh < 12 else 0)
    return dt.datetime.combine(d, dt.time(hh, mm), tzinfo=dt.timezone.utc)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    import pregame_brief as P
    day = __import__("build_ticket").resolve_day(argv[1])
    extra = [x.strip() for x in argv[argv.index("--players") + 1].split(",")] if "--players" in argv else []
    every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 600
    until = deadline(day, argv[argv.index("--until") + 1] if "--until" in argv else "23:50")
    folder = os.path.dirname(P.ticket_path(day))
    players, games, teams = slip(folder, extra)
    print(f"watching {len(players)} players in {len(games)} games, goalies for {len(teams) or 'every'} NHL legs", flush=True)
    base = None
    while dt.datetime.now(dt.timezone.utc) < until:
        try:
            now, listed = goalie_lines(P._goalies(day), teams), injuries(games, players)
        except Exception as e:                    # one dead feed: try again next round
            print(f"check failed ({type(e).__name__})", flush=True)
            time.sleep(every)
            continue
        base = now if base is None else base
        v = verdict(base, now, listed)
        if v:
            print(v, flush=True)
            return 0
        time.sleep(every)
    print("DEADLINE nothing changed: " + " | ".join(base or []), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
