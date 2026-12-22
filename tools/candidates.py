#!/usr/bin/env python3
"""The day's script-leg candidates: every FanDuel player prop on today's NBA / NFL / NHL games that the
send gate would let through on price, game log and injury list.

  price    -186 to -400 (rule 32 and rule 15)
  market   no NHL shots-on-goal over (rule 31)
  log      prop_hits: no SHORT / THIN / SMALL SAMPLE / AVG ABOVE LINE flag, log readable
  status   the player is not on the game's ESPN injury list (Out/Doubtful off, Questionable waits)
  roster   the player is on tonight's ESPN roster for one of the two teams (a traded or released player
           is dead before tip), and the leg is saved with his team
  goalie   NHL rule 21 (send_gate.goalie_flags): a game with a confirmed backup lists nothing; a game whose
           starters are not both confirmed lists its candidates marked "WAITS for goalies"
  nfl      a QB listed in the game (catches legs off on his own team, the rest wait) and game-day inactives
  blowout  NBA checklist item 4 (send_gate.blowout_flags): no over on a 10+ favourite, no under on a 10+ dog

Each game's candidates print best first, by room: the lower of the season and last-10 hit rates minus
the price's implied chance (the ranking Dec 7's ticket was built from by hand). Room is a sort order, not
a reason: the build still needs a matchup reason for every leg. Tested Dec 7 on 260 graded props at -186 to
-400 (the Dec 1-6 ticket legs and the board's priced lines, logs cut at the game date): room +0.10 or more
won 6/8 then 15/25 vs 5.3 / 17.6 priced, room 0 to 0.10 23/31 then 21/33 vs 20.7 / 20.8, room under 0
64/91 then 46/72 vs 61.4 / 44.6 -- a high room did NOT beat the price (README 2026-12-07).

A candidate is NOT a pick: each one still needs the build's checklist (matchup reason, same script,
goalie for NHL, blowout minutes). Dec 7 pre-work did this by hand for 251 props (107 passed, and two
"passes" were Curry and RJ Barrett, both Out); this makes it one command and adds the status check.

    python3 tools/candidates.py 2026-12-07 > work/slate_dec07/candidates.txt
    python3 tools/candidates.py 2026-12-07 --player "Ryan Flournoy"   # every line of his in the window, and why
    python3 tools/candidates.py 2026-12-09 --lines [--since earlier_lines.txt]   # spreads, totals, alternates, team totals; + moves
    python3 tools/candidates.py 2026-12-09 --ml --since work/slate_dec09/ml_candidates_2300.txt   # + moves since
    python3 tools/candidates.py 2026-12-08 --ml        # moneylines in the window, goalie state, NEAR EDGE
                                                                    # each one fails (a leg's price drifted out)
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import prop_hits as H  # noqa: E402
import send_gate as G  # noqa: E402
import ticket_rules as T  # noqa: E402

RATE = re.compile(r"season (\d+)/(\d+) .*?last 10 (\d+)/(\d+)")

LEAGUES = ("nba", "nfl", "nhl")


def _price(p):
    try:
        return int(str(p).replace("+", ""))
    except (TypeError, ValueError):
        return None


# Dec 14, user: "I never gave u limitation of any kind ... All I'm asking is wins" -- the -186..-400 window
# (rules 15/32) is retired; candidates list every price from -1000 to +200 and the case decides
WIN_LO, WIN_HI = -1000, 200
CUSHION_FLOOR = -1000   # --cushion: lines past rule 15's -400, for the user's call (Dec 8 build option 1)


def in_window(lg, prop, floor=None):
    """Price and market rules only (no network). floor: a shorter price limit than rule 15's -400
    (--cushion). NHL shots overs stay out at every price (rule 31): at -401..-1000 the ones that
    clear the cushion rule still ran short in both halves (69/78 vs 70.3, 75/90 vs 81.1; Dec 8 audit E)."""
    p = _price(prop.get("price"))
    if p is None or not ((floor or WIN_LO) <= p <= WIN_HI):
        return False
    under = str(prop.get("line")).lower().startswith("u")
    return not (lg == "nhl" and prop.get("market") == "Shots on Goal" and not under)


EDGE = 10    # Dec 7: Flournoy -188 drifted to -182 (rule 32), Barnes -390 to -430 (rule 15) -- both came off


def near_edge(price):
    """' (NEAR EDGE: within 10 cents of -186/-400, can drift out before the start)' or ''."""
    # Dec 14: the -186 / -400 limits are retired, so there is no edge to drift past
    return ""


def leg(game, lg, prop):
    line = str(prop.get("line"))
    under = line.lower().startswith("u")
    num = float(line.lstrip("Uu").rstrip("+"))
    return dict(lg=lg, id=str(game["id"]).split(":")[-1], kind="prop", player=prop.get("name"),
                market=prop.get("market"), line=num, line_text=line, price=str(prop.get("price")),
                label=f"{prop.get('name')}: {line} {prop.get('market')} {prop.get('price')}", under=under)


def room(text, price):
    """min(season, last 10) hit rate minus the price's implied chance, from a prop_hits report; None if unreadable."""
    m = RATE.search(text or "")
    if not m or price is None:
        return None
    h, n, h10, n10 = map(int, m.groups())
    if not n or not n10:
        return None
    return min(h / n, h10 / n10) - H.implied(price)


def heavy_note(price):
    """' (PAST -400 ...)' for a line shorter than rule 15's -400 (Dec 11 cushion_study --heavy)."""
    p = _price(price)
    return " (PAST -400: short of its price in both halves, not a ticket leg)" if p is not None and p < T.FILLER else ""


def rule_note(L):
    """' (FLAGGED: ...)' when ticket_rules would stop this prop on a ticket (Dec 16: small NBA assists unders, NBA
    main-line overs at -101..-139 -- both short of their price in both halves), so the draft does not pick a leg the
    build will flag. '' otherwise."""
    try:
        hits = [x.split(":")[0] for x in T.broken([dict(L, kind="prop")])
                if x.startswith(("small assists under", "main-line NBA over"))]
    except Exception:
        return ""
    return f" (FLAGGED: {', '.join(hits)} -- short of its price both halves, README 2026-12-16)" if hits else ""


def check(L, report=H.report, summary=G._summary):
    """'' when the leg passes roster, log, status and blowout, else the first reason it does not."""
    if L.get("roster") is not None and not L.get("team"):
        return "not on tonight's roster for either team"
    stat = (H.MARKET.get(L["lg"]) or {}).get(L["market"])
    if not stat:
        return "no game-log check for this market"
    try:
        r = report(L["lg"], L["player"], stat, L["line"], L["price"], L["under"])
    except Exception as e:
        return f"log check failed ({type(e).__name__})"
    L["room"] = room(r, L["price"])
    L["strict"] = "STRICT FLOOR" in r       # rule 39: rank these first (prop_hits tag)
    bad = H.flagged([r])
    if bad:
        return bad[0]
    st = G.status_flags([L], summary) + G.blowout_flags([L], summary) + G.nfl_flags([L], summary)
    # no roster team: listed with a note (below); send_gate stops it until the team is saved (Dec 8 audit A)
    st = [x for x in st if "blowout check not run" not in x]
    return st[0] if st else ""


def games(day):
    """FanDuel props per game, each game with "teams": {normalised player name: team abbreviation}
    from the two ESPN rosters ({} when they could not be read -- then no one is dropped for it)."""
    import both_sides
    import build_ticket as B
    import script_ticket
    import slate_sheet
    rows = [r for r in both_sides.not_started(slate_sheet.main(day)) if r["lg"] in LEAGUES]
    out = B._fd_props(rows)
    by_id = {f"{r['lg']}:{r.get('id')}": r for r in rows}
    for g in out:
        r = by_id.get(g["id"])
        try:
            g["teams"] = script_ticket.slate_teams([r]) if r else {}
        except Exception:
            g["teams"] = {}
    return out


def goalie_state(g, day, goalies):
    """(blocked, note) for an NHL game: blocked when a confirmed backup starts (rule 21)."""
    flags = goalies([dict(lg="nhl", id=str(g["id"]).split(":")[-1], label=g.get("match"))], day)
    if any("off the ticket" in f for f in flags):
        return True, "; ".join(f.split(" -- ", 1)[-1] for f in flags if "off the ticket" in f)
    if flags:
        return False, " (WAITS for goalies: " + "; ".join(f.split(" -- ", 1)[-1] for f in flags) + ")"
    return False, ""


HEAVY_HOME = -300    # rule 41: home college favourites at -300..-400 short of the price in both halves
SLOW_TOTAL = 147.5    # rule 37: college favourites in slower games fell short of the price in both halves

ESPN_SPORT = {"nba": "basketball/nba", "nhl": "hockey/nhl", "nfl": "football/nfl",
              "ncaab": "basketball/mens-college-basketball", "ncaaf": "football/college-football",
              "ncaaw": "basketball/womens-college-basketball"}


def espn_ids(lg, day, get=None):
    """{(away name, home name): ESPN event id} from the ESPN scoreboard (both display names)."""
    import prop_hits
    get = get or prop_hits._get
    d = get(f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_SPORT[lg]}/scoreboard?dates={day.replace('-', '')}"
            + ("&groups=50&limit=400" if lg in ("ncaab", "ncaaw") else "")) or {}
    out = {}
    for e in d.get("events") or []:
        c = {x.get("homeAway"): (x.get("team") or {}).get("displayName") for x in (e["competitions"][0].get("competitors") or [])}
        out[(c.get("away"), c.get("home"))] = str(e.get("id"))
    return out


def espn_teams(lg, day, get=None):
    """{(away name, home name): (ESPN event id, {display name: abbreviation})} from the scoreboard."""
    import prop_hits
    get = get or prop_hits._get
    d = get(f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_SPORT[lg]}/scoreboard?dates={day.replace('-', '')}"
            + ("&groups=50&limit=400" if lg in ("ncaab", "ncaaw") else "")) or {}
    out = {}
    for e in d.get("events") or []:
        cs = e["competitions"][0].get("competitors") or []
        c = {x.get("homeAway"): (x.get("team") or {}) for x in cs}
        out[((c.get("away") or {}).get("displayName"), (c.get("home") or {}).get("displayName"))] = (
            str(e.get("id")), {t.get("displayName"): t.get("abbreviation") for t in c.values()})
    return out


def venue_records(lg, day, get=None):
    """{(away name, home name): {"home": (team, total, home record), "away": (team, total, road record)}}
    from the ESPN scoreboard (records: total / home / road)."""
    import prop_hits
    get = get or prop_hits._get
    d = get(f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_SPORT[lg]}/scoreboard?dates={day.replace('-', '')}"
            + ("&groups=50&limit=400" if lg in ("ncaab", "ncaaw") else "")) or {}
    out = {}
    for e in d.get("events") or []:
        cs = e["competitions"][0].get("competitors") or []
        row = {}
        for x in cs:
            ha = x.get("homeAway")
            recs = {r.get("type"): r.get("summary") for r in x.get("records") or []}
            row[ha] = ((x.get("team") or {}).get("displayName"), recs.get("total"), recs.get("home" if ha == "home" else "road"))
        if "home" in row and "away" in row:
            out[(row["away"][0], row["home"][0])] = row
    return out


def _wl(rec):
    try:
        w, l = (int(x) for x in str(rec).split("-")[:2])
        return w, l
    except (TypeError, ValueError):
        return None


def venue_note(row, team, fav=True):
    """' (VENUE: ORL home 1-6; CHI road 4-6 -- WEAK AT HOME: the favourite is under .500 here)'.
    Dec 10 build redo: Magic -355 was drafted while Orlando was 1-6 at home (10-4 on the road) --
    the checklist's home/road split was skipped by hand; now it is on every moneyline."""
    if not row:
        return ""
    me = "home" if row["home"][0] == team or (row["home"][0] or "").startswith(team) else "away"
    op = "away" if me == "home" else "home"
    bit = (f" (VENUE: {row[me][0]} {'home' if me == 'home' else 'road'} {row[me][2]}; "
           f"{row[op][0]} {'home' if op == 'home' else 'road'} {row[op][2]}")
    wl = _wl(row[me][2])
    if fav and wl and sum(wl) >= 4 and wl[0] < wl[1]:   # Dec 14: the WEAK rule is about favourites only
        bit += f" -- WEAK {'AT HOME' if me == 'home' else 'ON THE ROAD'}: the favourite is under .500 here"
    return bit + ")"


ML_RE = re.compile(r"^(?:OFF: )?(.+?) ML ([+-]\d+)")


def passed_list(found, day, teams_fn=espn_teams):
    """The --ml candidates as a grade_picks list (work/slate_X/passed_picks.json), so the
    daily review can grade the moneylines the build left off. 2026-12-09: no ticket; BYU
    -215 was passed and lost 95-82 at home -- the passes were not being graded at all."""
    out, cache = [], {}
    for lg, game, x in found:
        m = ML_RE.match(x)
        if not m:
            continue
        team, price = m.group(1), int(m.group(2))
        if lg not in cache:
            try:
                cache[lg] = teams_fn(lg, day)
            except Exception:
                cache[lg] = {}
        away, _, home = game.partition(" @ ")
        hit = cache[lg].get((away, home))
        if not hit:     # college slates say "BYU", ESPN says "BYU Cougars"
            hit = next((v for (a, h), v in cache[lg].items() if a and h and a.startswith(away + " ")
                        and h.startswith(home + " ")), None)
        gid, abbr = hit or (None, {})
        code = abbr.get(team) or next((c for n, c in abbr.items() if n and n.startswith(team + " ")), None)
        if gid and code:
            out.append(dict(label=f"{team} ML {price} [pass]", id=gid, lg=lg, kind="ml", team=code, price=price))
    return out


def recent_players(lg, team_id, get=None, n=3):
    """[set of names who played] for each of the team's last n finished games, newest first."""
    import prop_hits
    get = get or prop_hits._get
    base = f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_SPORT[lg]}"
    sched = get(f"{base}/teams/{team_id}/schedule") or {}
    done = [e for e in sched.get("events") or []
            if ((e.get("competitions") or [{}])[0].get("status") or {}).get("type", {}).get("completed")]
    out = []
    for e in reversed(done[-n:]):
        box = (get(f"{base}/summary?event={e['id']}") or {}).get("boxscore") or {}
        names = set()
        for t in box.get("players") or []:
            if str((t.get("team") or {}).get("id")) != str(team_id):
                continue
            for st in t.get("statistics") or []:
                for a in st.get("athletes") or []:
                    if a.get("stats") and not a.get("didNotPlay"):
                        names.add((a.get("athlete") or {}).get("displayName"))
        out.append(names)
    return out


def absence_age(outs, played):
    """'OLD (missed the last 3, already in the price): A, B; NEW: C' for one team's Out names, given
    recent_players() for that team. Dec 10: PHI -194 was sent on "Detroit without Cunningham and Duren",
    both already out for DET's last games (DET beat MEM without them); DET won 110-93."""
    if not played:
        return ""
    old, new = [], []
    for nm in outs:
        missed = 0
        for g in played:
            if nm in g:
                break
            missed += 1
        (old if missed == len(played) else new).append(nm if missed == len(played) or not missed
                                                         else f"{nm} (missed last {missed})")
    parts = []
    if old:
        parts.append(f"OLD (missed the last {len(played)}, already in the price): " + ", ".join(old))
    if new:
        parts.append("NEW: " + ", ".join(new))
    return "; ".join(parts)


_QBS = None


def nfl_qbs(fetch=None):
    """Names of NFL quarterbacks ESPN's league injury feed lists, cached for the run."""
    global _QBS
    if fetch is None and _QBS is not None:
        return _QBS
    try:
        if fetch is None:
            import urllib.request
            with urllib.request.urlopen("https://site.api.espn.com/apis/site/v2/sports/football/nfl/injuries",
                                        timeout=20) as r:
                doc = json.load(r)
        else:
            doc = fetch()
        got = {(i.get("athlete") or {}).get("displayName") for t in (doc or {}).get("injuries") or []
               for i in t.get("injuries") or []
               if (((i.get("athlete") or {}).get("position") or {}).get("abbreviation")) == "QB"}
    except Exception:
        got = set()
    got.discard(None)
    if fetch is None:
        _QBS = got
    return got


OUT_STATUS = ("Out", "Doubtful", "Injured Reserve", "Suspension", "Physically Unable to Perform")


NHL_NEW_DAYS = 4


def own_new_note(team, inj, backup=False):
    """' (OWN NEW OUTS: ...)' when an NHL favourite has 2+ NEW absences of its own. Dec 15 post-mortem: NJ -250
    (without D Pesce and Glass, both NEW) was outshot 31-21 at home by NYR's backup and lost 2-3 -- the opponent's
    goalie was the case, NJ's own blue line decided it. Information, not a block: the case must say how the
    favourite still controls shots."""
    import ticket_rules as TR
    keys = TR._team_word(team)
    mine = [x.split(" (")[0].split(" ", 1)[1] for x in re.findall(r"[A-Z]{2,4} [^,;()]+ \(since [^)]*NEW\)", str(inj))
            if TR._team_word(x.split(" ", 1)[0]) & keys]
    # rule 55 (Dec 17 post-mortem): WSH -172 faced DET's backup Postava, was newly without Boone Jenner (one NEW
    # absence) and lost 1-4 -- when the case is the opponent's backup, one NEW absence of its own is tagged too
    return (f" (OWN NEW OUTS: {', '.join(mine)} -- say how it still controls shots; Dec 15 NJ lost 2-3 outshot 31-21"
            + ("; Dec 17 WSH lost 1-4 to a backup without Jenner -- rule 55" if backup else "") + ")"
            if len(mine) >= (1 if backup else 2) else "")


def nhl_since(date, now):
    """' (since 12-12, NEW)' for an NHL player on ESPN's list: NHL has no box-score absence check, and on Dec 15
    MIN's Kaprizov (IR since Dec 12) read as just another name on the list beside TOR's season-long outs."""
    import datetime as _dt
    try:
        d = _dt.datetime.fromisoformat(str(date).replace("Z", "+00:00"))
    except ValueError:
        return ""
    new = (now - d).days < NHL_NEW_DAYS
    return f" (since {d:%m-%d}{', NEW' if new else ''})"


def out_list(gid, summary=None, lg="nba", league=None, recent=None, qb_fetch=None):
    """'Out: ATL Dort, McCollum; DTD: MEM Jerome' from the ESPN game summary (Dec 8: the build read it by hand).
    NFL too (audit C Dec 10: Vikings @ Patriots had no injury list -- the summary was always asked for as NBA),
    with the outdoor weather line when ESPN posts one. league: the league-wide injury report
    (injuries.fetch: {team display name: [[player, status]]}) -- Dec 10 hourly: the game summary left
    Anthony Edwards off Minnesota's list while the league report had him Out; players only there are added."""
    summary = summary or G._summary
    try:
        s = summary(lg, gid) or {}
    except Exception:
        return "injury list not read"
    outs, dtd, seen, qbs, qb_q = [], [], set(), [], []
    import datetime as _dt
    now = _dt.datetime.now(_dt.timezone.utc)
    for t in s.get("injuries") or []:
        ab = (t.get("team") or {}).get("abbreviation", "?")
        for i in t.get("injuries") or []:
            a_ = i.get("athlete") or {}
            nm, st = a_.get("displayName", "?"), str(i.get("status") or "")
            seen.add(nm)
            # Dec 13 audit C: ESPN's NFL list says "Injured Reserve" -- those players were printed as
            # Questionable/DTD beside the real game-time decisions
            gone = st in OUT_STATUS
            (outs if gone else dtd).append(f"{ab} {nm}" + (nhl_since(i.get("date"), now) if lg == "nhl" and gone else ""))
            if gone and lg == "nfl" and ((a_.get("position") or {}).get("abbreviation") == "QB"):
                qbs.append(f"{ab} {nm}")
            elif lg == "nfl" and ((a_.get("position") or {}).get("abbreviation") == "QB"):
                qb_q.append(f"{ab} {nm} ({st})")
    comps = (((s.get("header") or {}).get("competitions") or [{}])[0] or {}).get("competitors") or []
    qb_names = nfl_qbs(qb_fetch) if lg == "nfl" and league else set()
    for c in comps:
        tm = c.get("team") or {}
        for nm, st in (league or {}).get(tm.get("displayName"), []):
            if nm and nm not in seen:
                seen.add(nm)
                gone = st in OUT_STATUS
                (outs if gone else dtd).append(f"{tm.get('abbreviation', '?')} {nm}")
                # Dec 13 hourly: NO's Tyler Shough (QB, Out) came only from the league report, which carries
                # no position -- the league feed's positions name him
                if gone and nm in qb_names:
                    qbs.append(f"{tm.get('abbreviation', '?')} {nm}")
                elif nm in qb_names:
                    qb_q.append(f"{tm.get('abbreviation', '?')} {nm} ({st})")
    age = []
    if recent:                                    # Dec 10: is each absence news, or already priced?
        for c in comps:
            tm = c.get("team") or {}
            mine = [o.split(" ", 1)[1] for o in outs if o.split(" ", 1)[0] == tm.get("abbreviation")]
            if not mine or not tm.get("id"):
                continue
            try:
                a = absence_age(mine, recent(lg, tm["id"]))
            except Exception:
                a = ""
            if a:
                age.append(f"{tm.get('abbreviation')} {a}")
    w = (s.get("gameInfo") or {}).get("weather") or {}
    wx = (f"; weather {w['temperature']}F, gust {w.get('gust', '?')}, precip {w.get('precipitation', '?')}%"
          if lg == "nfl" and w.get("temperature") is not None else "")
    # Dec 13 audit C: NO's Tyler Shough (QB) sat in a list of 10 names -- a quarterback out is the first thing to read
    qb = ("; QB OUT: " + ", ".join(qbs)) if qbs else ""
    # Dec 21 hourly: NE's Maye was OUT and his backup DeVito Questionable -- rule 59 needs the starter named, and a
    # questionable backup means a third QB may start
    if qbs:
        same = [q for q in qb_q if q.split(" ", 1)[0] in {x.split(" ", 1)[0] for x in qbs}]
        qb += ((" -- backup QB also listed: " + ", ".join(same) + "; confirm who starts (rule 59)") if same
               else " -- name the starter (rule 59)")
    # Dec 14 PHI @ ORL (night slip, lost 101-133): the case read Orlando's NEW absence (Franz Wagner) and not
    # Philadelphia's own missing wing -- when BOTH teams lost a regular, neither absence is a reason on its own
    both = (" -- BOTH NEW: each team has a new absence tonight; neither side's absence is a reason alone"
            if len(age) == 2 and all("NEW:" in a for a in age) else "")
    return ("Out: " + (", ".join(outs) or "none") + ("; Questionable/DTD: " + ", ".join(dtd) if dtd else "") + qb + wx
            + ("; absences: " + " | ".join(age) + both if age else ""))


def _match_game(ids, away, home):
    """ESPN id for a FanDuel college game: FanDuel says "Wofford", ESPN "Wofford Terriers" (fanduel.same_team);
    a neutral-site game may list the teams either way round."""
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import fanduel as F
    away, home = (x.replace(" (W)", "").strip() for x in (away, home))     # FanDuel's women's tag; ESPN has none
    away, home = COLLEGE_ALIAS.get(away, away), COLLEGE_ALIAS.get(home, home)
    for (ea, eh), gid in ids.items():
        if not ea or not eh:
            continue
        if (F.same_team(away, ea) and F.same_team(home, eh)) or (F.same_team(away, eh) and F.same_team(home, ea)):
            return gid
    return None


# FanDuel school name -> ESPN's, where the two share no prefix (Dec 9: 8 of 37 college games did not match)
COLLEGE_ALIAS = {"Los Angeles Clippers": "LA Clippers",       # pro too (audit C Dec 10); applied by _match_game
                 "Sam Houston State": "Sam Houston", "UMKC": "Kansas City", "American": "American University",
                 "GW Revolutionaries": "George Washington", "Citadel": "The Citadel",
                 "SIU-Edwardsville": "SIU Edwardsville", "UMass": "Massachusetts",
                 "SE Missouri St": "Southeast Missouri State", "CSU Northridge": "Cal State Northridge",
                 # Dec 13 audit: two games had no injury/absence check ("no ESPN game found")
                 "Appalachian State": "App State", "New Orleans": "LSU New Orleans",
                 # Dec 15 hourly: Sam Houston State @ Nebraska Omaha read "no ESPN game found" (ESPN: Omaha Mavericks)
                 "Nebraska Omaha": "Omaha"}


def missing_regulars(lg, team_id, get=None, n=5, min_avg=20.0):
    """['Sisk (missed last 2; 27 min before)'] for one college team: players who averaged min_avg+ minutes in
    the earlier of its last n finished games and sat out the most recent one(s). Dec 9: ESPN's college injury
    list is empty, and Wofford's Sisk missing 2 games was found only by reading box scores by hand."""
    import prop_hits
    get = get or prop_hits._get
    base = f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_SPORT[lg]}"
    sched = get(f"{base}/teams/{team_id}/schedule") or {}
    done = [e for e in sched.get("events") or []
            if ((e.get("competitions") or [{}])[0].get("status") or {}).get("type", {}).get("completed")]
    games = []                                        # oldest first: {name: minutes} per game
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max(1, min(n, 5))) as ex:   # Dec 9: one box score at a time took most of a --ml run
        boxes = list(ex.map(lambda e: (get(f"{base}/summary?event={e['id']}") or {}).get("boxscore") or {}, done[-n:]))
    for box in boxes:
        mins = {}
        for t in box.get("players") or []:
            if str((t.get("team") or {}).get("id")) != str(team_id):
                continue
            st = (t.get("statistics") or [{}])[0]
            keys = st.get("keys") or []
            for a in st.get("athletes") or []:
                name = (a.get("athlete") or {}).get("displayName")
                d = dict(zip(keys, a.get("stats") or []))
                try:
                    m = float(d.get("minutes") or 0)
                except ValueError:
                    m = 0.0
                if name and not a.get("didNotPlay") and m > 0:
                    mins[name] = m
        games.append(mins)
    if len(games) < 3:
        return []
    out = []
    names = {x for g in games for x in g}
    for name in sorted(names):
        missed = 0
        for g in reversed(games):
            if name in g:
                break
            missed += 1
        if not missed or missed > 2:              # still playing, or long gone (not news)
            continue
        before = [g[name] for g in games[:len(games) - missed] if name in g]
        if len(before) >= 2 and sum(before) / len(before) >= min_avg:
            out.append(f"{name} (missed last {missed}; {sum(before) / len(before):.0f} min before)")
    return out


def college_absences(lg, gid, get=None):
    """'Wofford: Sisk (missed last 2; 27 min before)' for both teams of one college game, '' when none."""
    import prop_hits
    get = get or prop_hits._get
    summ = get(f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_SPORT[lg]}/summary?event={gid}") or {}
    teams = [c.get("team") or {} for c in ((summ.get("header") or {}).get("competitions") or [{}])[0].get("competitors") or []]

    def one(t):
        try:
            return missing_regulars(lg, t.get("id"), get)
        except Exception:
            return ["absence check not run (box scores unreadable)"]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex:
        found = list(ex.map(one, teams))
    return "; ".join(f"{t.get('displayName') or t.get('id')}: " + ", ".join(m) for t, m in zip(teams, found) if m)


def nba_last_night(day, get=None):
    """{team displayName: True} for NBA teams that played the ET day before `day` (ESPN scoreboard)."""
    import datetime as dt
    import prop_hits
    get = get or prop_hits._get
    d = dt.date.today() if day in (None, "today") else dt.date.fromisoformat(str(day))
    prev = (d - dt.timedelta(days=1)).strftime("%Y%m%d")
    board = get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={prev}") or {}
    return {c["team"]["displayName"]: True for e in board.get("events") or []
            for c in (e.get("competitions") or [{}])[0].get("competitors") or [] if c.get("team")}


def nba_b2b_note(team, opp, last):
    """' (BACK-TO-BACK: ...)' for NBA teams that played last night. Dec 21 midday: SA and MIL both played Dec 20 and
    the list said nothing; when both did, it is shared and favours neither side (rule 62)."""
    import fanduel as F_
    hit = [t for t in (team, opp) if any(F_.same_team(k, t) for k in (last or {}))]
    if not hit:
        return ""
    if len(hit) == 2:
        return f" (BACK-TO-BACK: both {team} and {opp} played last night -- shared, not a reason (rule 62))"
    return f" (BACK-TO-BACK: {hit[0]} played last night)"


def b2b_note(team, opp, last):
    """' (BACK-TO-BACK: X played last night, goalie Y started)' for NHL teams in last ({team: goalie}).
    Dec 11 audit C: Calgary and the Islanders both played Dec 10 and nothing on the list said so."""
    import fanduel as F_
    bits = []
    for t in (team, opp):
        g = next((v for k, v in (last or {}).items() if F_.same_team(k, t)), None)
        if g:
            bits.append(f"{t} played last night ({g} started)")
    return f" (BACK-TO-BACK: {'; '.join(bits)})" if bits else ""


def rule48_tag(lg, p, home=None):
    """' (RULE 48: ...)' when a moneyline falls in a group that made money at its own price in both date halves
    of 4,074 settled board picks (README 2026-12-13), '' otherwise. NBA and college basketball favourites did not."""
    if p is None:
        return ""
    if lg == "nhl" and -399 <= p <= -186:
        # Dec 13 hourly split by side: home 13/17 +1.8u then 33/41 +5.9u (both halves); road 5/10 -2.7u then
        # 14/17 +3.1u (one half) -- the home side carries the group
        if home is False:
            return " (RULE 48 group, but NHL ROAD favourites split: 8/14 -2.2u then 12/15 +1.9u (Dec 21) -- needs a game reason)"
        # Dec 21 re-check (README): 49/64 +6.0u then 48/64 +4.2u
        return " (RULE 48: NHL favourites at -186..-399 made money both halves, 49/64 +6.0u then 48/64 +4.2u; home 19/23 +4.0u then 36/49 +2.3u (Dec 21))"
    if lg == "nfl" and -249 <= p <= -186:
        # 2026-12-21 hourly re-check (ledger, 40 settled, split Nov 8): 15/20 vs 13.7 +1.85u then 12/20 vs 13.6
        # -2.51u -- no longer ahead in both halves, so it left the rule-48 groups (README 2026-12-21)
        return (" (no longer a rule-48 group: NFL favourites -186..-249 went 15/20 +1.9u then 12/20 -2.5u"
                " -- needs a game reason)")
    if lg == "ncaaf" and -149 <= p <= -100:
        # Dec 21 hourly split by side (rows with a side): home 9/11 +5.2u then 17/25 +5.3u (both halves); road 3/6
        # -0.6u then 20/31 +4.1u (one half) -- the home side carries the group, as with NHL
        if home is False:
            return (" (RULE 48 group, but college football ROAD favourites here split: 3/6 -0.6u then 20/31 +4.1u"
                    " -- needs a game reason)")
        return " (RULE 48: college football favourites at this price made money both halves, 33/56 +2.8u then 37/56 +9.5u (Dec 21))"
    if lg == "nfl" and -399 <= p <= -250:
        # Dec 13 hourly (ledger.json, split Oct 31): 3/4 -0.1u then 12/16 -0.1u -- level, and too few to call a group
        return " (NFL -250..-399: not a rule-48 group -- 15/20 board picks, level with the price; needs a game reason)"
    if lg == "nba" and home and -399 <= p <= -200:
        # README 2026-12-21: NBA home favourites -200..-399 20/32 vs 23.3 then 20/31 vs 22.8 -- short both halves
        return (" (not a rule-48 group: NBA HOME favourites -200..-399 ran short both halves, 20/32 vs 23.3 then"
                " 20/31 vs 22.8 -- needs tonight's game case)")
    if lg == "nba" and home is False and -399 <= p <= -101:
        # Dec 22 hourly (ledger.json, median-date halves per band): NBA ROAD favourites made money in both halves,
        # -101..-185 54/86 +6.5u (+5.1u, +1.4u) and -186..-399 46/61 +3.0u (+2.0u, +0.9u); home -186..-399 46/74
        # -9.9u and home -101..-185 47/82 -1.5u ran short in both
        return (" (RULE 48 road group: NBA ROAD favourites -101..-399 made money both halves, 100/147 +9.5u"
                " (Dec 22); rule 49 still allows one NBA leg)")
    if lg == "ncaab" and -399 <= p <= -200:
        # Dec 22 audit B: board college-basketball favourites at -200..-399 lost money in both date halves on
        # both sides -- home 9/18 -5.5u (5/9 -2.2u, 4/9 -3.4u), road 12/19 -2.6u (6/9 -0.7u, 6/10 -1.9u)
        return (" (not a rule-48 group: college basketball favourites -200..-399 ran short both halves on both sides,"
                " home 9/18 -5.5u, road 12/19 -2.6u (Dec 22) -- keep off tickets without a strong game reason)")
    if lg in ("nba", "ncaab"):
        return " (not a rule-48 group: these favourites did not beat their price -- needs a game reason)"
    # 2026-12-16 audit C: PHI -154 / Fresno State -192 carried no band tag at all, so a short favourite read like a
    # grouped one. README 2026-12-14 (ledger.json, median-date halves): -101..-185 flips or runs short in each league
    if lg == "nhl" and -185 <= p <= -101 and home is not None:
        # 2026-12-21 hourly (README): split by side the band is two groups (ledger, 405 favourites, split Nov 14)
        if home is False:
            return (" (RULE 48 road group: NHL ROAD favourites -101..-185 made money both halves, 41/67 +3.7u then"
                    " 33/52 +4.7u)")
        return (" (not a rule-48 group: NHL HOME favourites -101..-185 ran short both halves, 46/82 vs 47.7 then"
                " 53/98 vs 57.5 -- needs a game reason)")
    if -185 <= p <= -101 and lg in SHORT_FAV:
        return f" (not a rule-48 group: {lg.upper()} favourites -101..-185 {SHORT_FAV[lg]} -- needs a game reason)"
    if lg == "ncaaf" and -399 <= p <= -150:
        return " (not a rule-48 group: college football favourites past -149 have no band behind them -- needs a game reason)"
    return ""


SHORT_FAV = {"nhl": "went 84/154 vs 88.9 then 107/178 vs 103.9 (flips)",
             "nfl": "went 17/32 vs 18.7 then 21/36 vs 21.8 (short both)"}


def backup_note(team, opp, flags, fav):
    """' (FACES BACKUP ...)' when the favourite's opponent is projected or confirmed to start a goalie who is not
    its usual starter. README 2026-12-14 (ESPN box scores, 478 games Oct 7 - Dec 13, starters counted walk-forward,
    split Nov 25): favourites facing a backup won 26/38 then 27/37 vs 22.2 / 21.9 no-vig (+5.8u / +7.7u) -- ahead
    in both halves; underdogs facing one flipped (12/23 then 4/26). Information, not a block: still small."""
    if not fav:
        return ""
    hit = any(str(f).split(" -- ", 1)[-1].startswith(f"{opp} goalie") and
              ("not the usual starter" in str(f) or "NOT among" in str(f)) for f in flags or [])
    return (" (FACES BACKUP: favourites facing a backup goalie won 53 of 75 vs 44.1 no-vig, ahead in both halves)"
            if hit else "")


def nba_even_home_note(lg, is_home, p):
    """Dec 18 hourly (README 06:55 row, on watch): NBA board home sides at -125..+110 won 9/20 then 6/17 vs 10.8 /
    9.2 -- short both halves -- while road sides went 6/7 then 8/13. Information, not a block."""
    if lg == "nba" and is_home and p is not None and -125 <= p <= 110:
        return " (NBA NEAR-EVEN HOME: 15/37 vs 20.0 on the board, short both halves -- needs a case beyond home court)"
    return ""


def ml_candidates(day, rows_fn=None, ids_fn=espn_ids, goalies=None, injuries=None, absences=None, venues=None,
                  last_night=None, peers=None):
    """Moneylines inside -186..-400 (rules 15/32), each with NEAR EDGE and, for NHL, the goalie state.
    Dec 8: the build picked moneylines by hand from slate_prices; every check now runs on the list."""
    import slate_prices
    rows_fn = rows_fn or slate_prices.rows
    out, ids = [], {}
    for r in rows_fn(day):
        away, home = r["game"].split(" @ ")
        for team, (price, _ref) in r["ml"].items():
            p = _price(price)
            # Dec 14: the JUST OUT note (-401..-450) went with the retired -400 limit
            if p is None or not (WIN_LO <= p <= WIN_HI):
                continue
            # Dec 14 audit D: since the list runs to +200 the favourite-only tags (rule 48, WEAK AT HOME, NBA/NHL
            # home fav, ROAD FAV) were printed on underdogs -- Flyers +112 read 'WEAK AT HOME: the favourite ...'
            others = [_price(q) for t_o, (q, _r) in r["ml"].items() if t_o != team]
            # a pick'em (Charleston -110 / Belmont -110 at 7 AM Dec 14) has no favourite: neither side gets the tags
            fav = p < 0 and all(o is None or p < o for o in others)
            note = near_edge(price) + (rule48_tag(r["lg"], p, home=(team == home)) if fav else "")
            if venues and r["lg"] in ESPN_SPORT:
                vk = "v:" + r["lg"]
                if vk not in ids:
                    try:
                        ids[vk] = venues(r["lg"], day)
                    except Exception:
                        ids[vk] = {}
                row_ = ids[vk].get((away, home))
                if row_ is None:                           # FanDuel / ESPN name forms differ (college, Clippers)
                    import fanduel as F_
                    row_ = next((v for (a_, h_), v in ids[vk].items()
                                 if a_ and h_ and F_.same_team(a_, away) and F_.same_team(h_, home)), None)
                if row_:
                    t_ = row_["home"][0] if team == home else row_["away"][0]
                    note += venue_note(row_, t_, fav=fav)
            if r["lg"] == "nhl" and last_night:
                if "last" not in ids:
                    try:
                        ids["last"] = last_night(day)
                    except Exception:
                        ids["last"] = {}
                note += b2b_note(team, away if team == home else home, ids["last"])
            if r["lg"] == "nba":
                if "nba_last" not in ids:
                    try:
                        ids["nba_last"] = nba_last_night(day)
                    except Exception:
                        ids["nba_last"] = {}
                note += nba_b2b_note(team, away if team == home else home, ids["nba_last"])
            if r["lg"] == "nhl" and goalies:
                if "nhl" not in ids:
                    try:
                        ids["nhl"] = ids_fn("nhl", day)
                    except Exception:
                        ids["nhl"] = {}
                gid = ids["nhl"].get((away, home)) or _match_game(ids["nhl"], away, home)
                if not gid:
                    note += " (goalie check not run: no ESPN game found)"
                else:
                    flags = goalies([dict(lg="nhl", id=gid, label=f"{team} ML")], day)
                    opp_ = away if team == home else home
                    offs = [f.split(" -- ", 1)[-1] for f in flags if "off the ticket" in f]
                    if offs and fav and all(o.startswith(f"{opp_} starts") for o in offs):
                        # Dec 15: rule 21 takes a leg off when the starter is not the one its reason names; a
                        # favourite facing the opponent's CONFIRMED backup is the FACES BACKUP case, not a block
                        note += (" (FACES CONFIRMED BACKUP: " + "; ".join(o.split(":")[0] for o in offs)
                                 + " -- name him in the why; favourites facing a backup won 53 of 75 vs 44.1)")
                        flags = [f for f in flags if "off the ticket" not in f]
                    if any("off the ticket" in f for f in flags):
                        # Dec 8: PIT left the list in silence when its backup was confirmed -- say so
                        out.append((r["lg"], r["game"], f"OFF: {team} ML {price} -- " + "; ".join(
                            f.split(" -- ", 1)[-1] for f in flags if "off the ticket" in f)))
                        continue
                    if flags:
                        note += " (WAITS for goalies: " + "; ".join(f.split(" -- ", 1)[-1] for f in flags) + ")"
                    note += backup_note(team, away if team == home else home, flags, fav)
            if r["lg"] in ("nba", "nfl", "nhl") and injuries:
                lg_ = r["lg"]
                if lg_ not in ids:
                    try:
                        ids[lg_] = ids_fn(lg_, day)
                    except Exception:
                        ids[lg_] = {}
                # audit C Dec 10: FanDuel "Los Angeles Clippers", ESPN "LA Clippers" -- the injury list went unread
                gid = ids[lg_].get((away, home)) or _match_game(ids[lg_], away, home)
                if not gid:
                    note += " (injury list not read: no ESPN game found)"
                else:
                    try:
                        inj_ = injuries(gid, lg_)
                        note += f" ({inj_})"
                        if lg_ == "nhl" and fav:
                            note += own_new_note(team, inj_, backup="BACKUP" in note)
                    except TypeError:               # an older one-argument injuries function (NBA only)
                        note += f" ({injuries(gid)})" if lg_ == "nba" else ""
            # Dec 12 audit B (ledger.json, 65-80% board moneylines, date halves): NBA home favourites 39/60 vs 43.0
            # (short both halves); NHL home favourites 45/56 vs 39.4 (ahead both halves) -- tag both for the build
            if r["lg"] == "nba" and team == home and fav:
                note += " (NBA HOME FAV: 39/60 vs 43.0 at this price -- needs a case beyond home court)"
            elif r["lg"] == "nhl" and team == home and fav:
                note += " (NHL home fav: 45/56 vs 39.4 at this price, ahead in both halves)"
            note += nba_even_home_note(r["lg"], team == home, p)
            # rule 37 (Dec 9 hourly): college favourites at -186..-400 in games posted under 147.5 won 55/81 then
            # 55/85 vs 72% priced (z -0.93 / -1.59); 147.5+ level with the price -- Strong case only
            tot = ((r.get("total") or {}).get("over") or [None])[0]
            if r["lg"] == "ncaab" and "(W)" not in r["game"] and tot is not None and float(tot) < SLOW_TOTAL:   # men's data only
                note += f" (SLOW GAME: total {float(tot):g} under {SLOW_TOTAL:g} -- rule 37, Strong case only)"
            # rule 41 (Dec 9 hourly): home college favourites at -300..-400 won 25/41 then 31/43 (61% / 72% vs ~77.6%
            # priced) while -186..-299 home favourites ran ahead in both halves -- Strong case only (men's data only)
            try:
                heavy = int(str(price).replace("+", "")) <= HEAVY_HOME
            except ValueError:
                heavy = False
            if r["lg"] == "ncaab" and "(W)" not in r["game"] and heavy and " @ " in r["game"] \
                    and r["game"].split(" @ ")[1].strip() == team:
                note += " (HEAVY HOME: -300 or shorter at home -- rule 41, Strong case only; not a neutral site? check)"
            # README 2026-12-09 (rule 41 study): road favourites at -186..-299 won 13/21 then 13/20 (62% / 65% vs
            # ~70% priced) -- short in both halves on 41, on watch. Dec 9: Michigan -240 lost at Rutgers.
            if r["lg"] == "ncaab" and "(W)" not in r["game"] and not heavy and fav and " @ " in r["game"] \
                    and r["game"].split(" @ ")[0].strip() == team:
                note += " (ROAD FAV: road college favourites at -186..-299 won 26 of 41 -- on watch; needs a plain case)"
            gid = None
            if r["lg"] in ("ncaab", "ncaaw") and absences:
                if r["lg"] not in ids:
                    try:
                        ids[r["lg"]] = ids_fn(r["lg"], day)
                    except Exception:
                        ids[r["lg"]] = {}
                gid = ids[r["lg"]].get((away, home)) or _match_game(ids[r["lg"]], away, home)
                if not gid:
                    note += " (absence check not run: no ESPN game found)"
                else:
                    a = absences(r["lg"], gid)
                    note += f" (recent absences -- {a})" if a else " (no regular missing from the last games)"
            # Dec 11: Wichita -275 and Mercer +27.5 lost on cases built against weaker opponents --
            # a college favourite shows its record vs opponents of tonight's level (tools/peer_results.py)
            if r["lg"] in ("ncaab", "ncaaf") and peers:
                opp = home if team.strip() == away.strip() else away
                # Dec 15 hourly: 'North Carolina' ties Tar Heels / A&T / Central in the ratings and read "peers: not
                # found" -- when the ESPN game matched, its full names settle which school this is
                full = next((k for k, v in (ids.get(r["lg"]) or {}).items() if v == gid), None) if gid else None
                me_n, op_n = team.strip(), opp.replace('(W)', '').strip()
                if full:
                    me_n, op_n = (full[0], full[1]) if team.strip() == away.strip() else (full[1], full[0])
                try:
                    note += f" (peers: {peers(r['lg'], me_n, op_n)})"
                except Exception:
                    pass
            out.append((r["lg"], r["game"], f"{team} ML {price}{note}"))
    return out


def peer_note(memo={}):
    """peers(lg, team, opponent) for ml_candidates, ESPN ratings read once per league."""
    import peer_results as PR

    def peers(lg, team, opp):
        if lg not in memo:
            memo[lg] = PR.ratings(lg)
        R = memo[lg]
        t, o = PR.find(R, team), PR.find(R, opp)
        if not t or not o:
            return PR.record_peers(lg, team, opp)
        return PR.peers(R, PR.results(lg, t), R[o][1])
    return peers


_HIST = None


def _hist_rows():
    global _HIST
    if _HIST is None:
        try:
            with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data",
                                   "nfl_lines_history.json")) as f:
                _HIST = json.load(f)["rows"]
        except (OSError, ValueError, KeyError):
            _HIST = []
    return _HIST


def nfl_hist(kind, team, side, line, price, main, main_total, rows=None):
    """' (HIST: 2021-23 a/b x% | 2024-26 c/d y% vs z% implied)' for an NFL alt spread or alt game total: how often
    games with the same closing spread (+-1) or total (+-2) cleared this line, by half (README 2026-12-13: FanDuel
    prices these about right; a line ahead in BOTH halves is worth a look, one short in both is not a leg)."""
    rows = _hist_rows() if rows is None else rows
    try:
        line, p = float(line), _price(price)
    except (TypeError, ValueError):
        return ""
    if not rows or p is None:
        return ""
    imp = -p / (-p + 100) if p < 0 else 100 / (p + 100)
    if kind == "spread" and main.get(team) is not None:
        m = float(main[team])
        fav = m < 0
        sel = lambda r: abs(r[1] - abs(m)) <= 1.0
        hit = lambda r: (r[2] if fav else -r[2]) > -line
    elif kind == "total" and main_total is not None and side in ("over", "under"):
        d = line - float(main_total)
        sel = lambda r: r[3] is not None and abs(r[3] - float(main_total)) <= 2.0
        hit = lambda r: (r[4] > r[3] + d) if side == "over" else (r[4] < r[3] + d)
    else:
        return ""
    parts, rates = [], []
    for name, seasons in (("2021-23", (2021, 2022, 2023)), ("2024-26", (2024, 2025, 2026))):
        g = [r for r in rows if r[0] in seasons and sel(r)]
        if len(g) < 10:
            return ""
        w = sum(hit(r) for r in g)
        rates.append(w / len(g))
        parts.append(f"{name} {w}/{len(g)} {w / len(g):.0%}")
    tag = " AHEAD BOTH" if min(rates) > imp else " SHORT BOTH" if max(rates) < imp else ""
    return f" (HIST: {' | '.join(parts)} vs {imp:.0%} implied{tag})"


def buy_down(lg, kind, team, line, main):
    """' (BUY-DOWN ...)' for an NFL alternate spread that takes 3+ points off a favourite of 6.5+, else ''.
    README 2026-12-13 (1,300 NFL games, 2021-23 vs 2024-26): -16.5 bought to -10.5 (-235, 70%) covered 62% / 63%,
    -9.5 to -3.5 (-330, 77%) 70% / 64%, -8.5 to -4.5 (-250, 71%) 61% / 58% -- short of the price both halves."""
    m = main.get(team)
    if lg != "nfl" or kind != "spread" or m is None or line is None:
        return ""
    try:
        m, line = float(m), float(line)
    except (TypeError, ValueError):
        return ""
    if m <= -6.5 and line - m >= 3:
        return (f" (BUY-DOWN: {m:+g} bought to {line:+g} -- big-favourite buy-downs covered under their price in "
                f"both halves, README 2026-12-13; needs a game reason)")
    return ""


JUST_OUT = -450


def line_candidates(day, rows_fn=None, book_fn=None, alts_fn=None, note_fn=None):
    """Every non-moneyline game line inside -186..-400 (Dec 9, user: "think about all lines"): the main
    spread and total, alternate spreads and totals, and team totals, from FanDuel. Rule 34 (no NBA
    game-total over) is applied; each line is a candidate, not a pick. Alternates are posted on game
    day, so a night-before run says how many alternates each game has (0 = not posted yet)."""
    import slate_prices
    import fanduel as F
    rows_fn = rows_fn or slate_prices.rows
    book = (book_fn or F.load)()
    alts_fn = alts_fn or F.load_alts
    by_game = {}
    for lg in ("nba", "nhl", "nfl", "ncaaf", "ncaab"):
        for g in book.get(lg) or []:
            by_game[(lg, f'{g["away"]} @ {g["home"]}')] = g
    out = []
    for r in rows_fn(day, book):
        lg, game = r["lg"], r["game"]
        found = []
        for team, (line, price, _ref) in (r.get("spread") or {}).items():
            found.append((price, f"{team} {line:+g} {price}", False, False))
        for side, (line, price, _ref) in (r.get("total") or {}).items():
            found.append((price, f"{side.title()} {line:g} {price}", side == "over", side == "under"))
        g = by_game.get(("ncaab" if lg == "ncaaw" else lg, game)) or {}
        try:
            alts = alts_fn(g) if g else []
        except Exception:
            alts = []
        main = {t: v[0] for t, v in (r.get("spread") or {}).items()}
        mtot = ((r.get("total") or {}).get("over") or [None])[0]
        for kind, _team, side, _line, _ref, price, where in alts:
            found.append((price, f"{where} {price}" + buy_down(lg, kind, _team, _line, main)
                          + (nfl_hist(kind, _team, side, _line, price, main, mtot) if lg == "nfl" else ""),
                          kind == "total" and side == "over", kind == "total" and side == "under"))
        keep = []
        for price, text, game_over, game_under in found:
            p = _price(price)
            if p is None or not (WIN_LO <= p <= WIN_HI):
                continue
            if lg == "nba" and game_over:
                continue                                         # rule 34: no NBA game-total over
            keep.append((p, text + near_edge(price) + nba_under_tag(lg, game_under)))
        keep.sort(key=lambda x: -x[0])
        if note_fn:
            # Dec 11: the totals' season counts were done by hand at midday (CAR 4+ goals 18 of 30 at -196)
            keep = [(p, t + note_fn(lg, game, t)) for p, t in keep]
        out.append((lg, game, len(alts), [t for _, t in keep]))
    return out


def nba_under_tag(lg, game_under):
    """Dec 22 audit B (locks.json, every saved Locks leg, median-date halves): NBA game-total UNDERS made money
    in both halves, 36/43 +2.2u then 36/44 +1.3u (72/87 +3.5u) -- the mirror of rule 34 (NBA game overs
    69/101 -14.3u, short both). A tag on the candidate, not a pick."""
    if lg == "nba" and game_under:
        return " (Locks: NBA game unders made money both halves, 72/87 +3.5u (Dec 22))"
    return ""


_ML_LINE = re.compile(r"^## (.+?) \((\w+)\): (?:OFF: )?(.+?) ML ([+-]\d+)")


def earlier_prices(text):
    """{game: (team, price)} from an earlier --ml run's saved output (Dec 9 audit C: line moves since open)."""
    out = {}
    for ln in text.splitlines():
        m = _ML_LINE.match(ln)
        if m:
            out[m.group(1)] = (m.group(3), m.group(4))
    return out


def earlier_sides(text):
    """{(game, team): price} from an earlier --ml run. Dec 18 audit C: earlier_prices keeps one side per game,
    and since both sides are listed (Dec 14) the first-listed side's moves were never shown (GSW +100 -> -108)."""
    out = {}
    for ln in text.splitlines():
        m = _ML_LINE.match(ln)
        if m:
            out[(m.group(1), m.group(3))] = m.group(4)
    return out


def _cents(p):
    """American price on one line where +100 and -100 meet (Dec 18: BYU -102 -> +100 read '202 cents')."""
    return p if p < 0 else p - 200


_LINE = re.compile(r"^(.+?) ([+-]\d{3,4})(?: \(|$)")


def earlier_lines(text):
    """{(game, line text): price} from an earlier --lines run (Dec 12: the slip's game total fell 215.5 -> 213.5
    between the 7:30 build and 2 PM with nothing saying so)."""
    out, game = {}, None
    for ln in text.splitlines():
        if ln.startswith("## "):
            game = ln[3:].split(" (")[0]
            continue
        m = _LINE.match(ln.strip())
        if game and m:
            out[(game, m.group(1))] = m.group(2)
    return out


def line_moved(game, x, before):
    """' (was -205 at the earlier run)' for a line whose price moved; ' (NEW since the earlier run)' for a line
    that was not there; '' otherwise."""
    m = _LINE.match(x)
    if not before or not m:
        return ""
    was = before.get((game, m.group(1)))
    if was is None:
        return " (NEW since the earlier run)" if any(g == game for g, _ in before) else ""
    return "" if was == m.group(2) else f" (was {was} at the earlier run)"


ESPN_SPORT = {"nba": "basketball/nba", "nhl": "hockey/nhl", "nfl": "football/nfl",
              "ncaaf": "football/college-football", "ncaab": "basketball/mens-college-basketball"}


def early_note(starts_utc, cut_hour=16, cut_min=30):
    """' (STARTS 1:00 PM ET -- before the 4:30 PM ET cut: not for ticket A)' for an ISO UTC start before the cut,
    else ''. Dec 18: the midday draft put OTT ML on ticket A; CHI@OTT started at 1 PM and the 3:35 build found
    it in the 3rd period."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    if not starts_utc:
        return ""
    t = dt.datetime.fromisoformat(starts_utc.replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    if (t.hour, t.minute) >= (cut_hour, cut_min):
        return ""
    return f" (STARTS {t.strftime('%I:%M %p').lstrip('0')} ET -- before the 4:30 PM ET cut: not for ticket A; early ticket only, ticket_script_early.json)"


def game_starts(day, leagues, get=None):
    """{'Away Name @ Home Name': ISO start} from the ESPN scoreboards for day (YYYYMMDD); {} on any failure."""
    get = get or H._get
    out = {}
    for lg in leagues:
        try:
            d = get(f"https://site.api.espn.com/apis/site/v2/sports/{ESPN_SPORT[lg]}/scoreboard?dates={day}")
        except Exception:
            continue
        for e in (d or {}).get("events") or []:
            out[str(e.get("name") or "").replace(" at ", " @ ")] = e.get("date")
    return out


def start_for(game, starts):
    """The ESPN start for 'Away @ Home', exact name first, then by name prefix: the odds feed writes college
    teams short ('Iowa @ Tennessee') and ESPN long ('Iowa Hawkeyes @ Tennessee Volunteers'). Dec 19 hourly:
    the early-start tag missed every college game on the exact-name lookup."""
    if game in starts:
        return starts[game]
    try:
        a, h = [x.strip().lower() for x in game.split(" @ ")]
    except ValueError:
        return None
    hits = [v for k, v in starts.items() if " @ " in k and
            all(f.lower() == t or f.lower().startswith(t + " ") for f, t in zip(k.split(" @ "), (a, h)))]
    return hits[0] if len(hits) == 1 else None


def moved(x, was):
    """' (was -210 at the earlier run, 10 cents shorter)' for a candidate whose price moved; '' when not."""
    m = re.match(r"(?:OFF: )?(.+?) ML ([+-]\d+)", x)
    if not m or not was or was[0] != m.group(1) or was[1] == m.group(2):
        return ""
    a, b = int(was[1]), int(m.group(2))
    return f" (was {was[1]} at the earlier run, {abs(_cents(b) - _cents(a))} cents {'shorter -- money came in' if b < a else 'longer -- drifted'})"


def zero_note(passed, seen, posted):
    """Dec 15 hourly: all 11 NHL games read '0 candidate(s)' with no reason -- no props posted yet, none in the
    price window, or all failed the checks read the same. Say which (run --player for each failure)."""
    if passed:
        return ""
    if not posted:
        return " -- FanDuel has posted no props for this game yet"
    if not seen:
        return f" -- {posted} props posted, none from {WIN_LO} to {WIN_HI:+d} that rule 31 allows (NHL shots overs stay out)"
    return f" -- {seen} props in the window, all failed the roster / log / injury checks (--player shows why)"


def no_alt_note(n_alt, day, today=None):
    """Dec 15 hourly: on game day 38 games read 'alternates not posted yet, run again on game day' -- most were
    college games FanDuel posts no alternates for. Say which it is."""
    if n_alt:
        return ""
    import build_ticket as B
    if day == (today or B.resolve_day(None)):
        return " -- FanDuel has no alternates on this game today (main lines only)"
    return " -- alternates not posted yet, run again on game day"


def main(argv, games_fn=games, report=H.report, summary=G._summary, goalies=None):
    import build_ticket as B
    # Dec 10 audit C: "candidates.py --ml" (no day) crashed -- the day is optional, flags may come first
    day = B.resolve_day(argv[1] if len(argv) > 1 and not str(argv[1]).startswith("--") else None)
    goalies = goalies or (lambda legs, d: G.goalie_flags(legs, d, summary))
    who = argv[argv.index("--player") + 1].lower() if "--player" in argv else None
    floor = CUSHION_FLOOR if "--cushion" in argv else None
    if floor:
        print(f"--cushion: lines from {CUSHION_FLOOR} to {T.MID}, past rule 15's {T.FILLER} -- NOT ticket legs: "
              "floor legs at -401..-1200 ran short of their price in both halves, the strict cut too "
              "(178/213, 84% vs ~90% priced; README 2026-12-11 cushion_study --heavy)")
    if "--lines" in argv:
        import team_total_hits
        found = line_candidates(day, note_fn=team_total_hits.line_note)
        print("Spreads, totals, alternates and team totals from -1000 to +200 (rules 15/32 retired Dec 14; rule 34 "
              "drops NBA game-total overs). Each still needs a matchup reason -- candidates, not picks")
        before = earlier_lines(open(argv[argv.index("--since") + 1]).read()) if "--since" in argv else {}
        for lg, game, n_alt, xs in found:
            print(f"## {game} ({lg}): {len(xs)} line(s); {n_alt} alternate line(s) posted" + no_alt_note(n_alt, day))
            for x in xs:
                print(f"   {x}{line_moved(game, x, before)}")
        print(f"{sum(len(x) for *_, x in found)} line(s) in the window")
        return 0
    if "--ml" in argv:
        league_ = {}

        def _league(lg_):                          # the league-wide report, read once per league
            if lg_ not in league_:
                try:
                    import injuries as INJ_
                    league_[lg_] = INJ_.fetch({lg_: INJ_.PATHS[lg_]}).get(lg_) or {}
                except Exception:
                    league_[lg_] = {}
            return league_[lg_]
        found = ml_candidates(day, goalies=goalies, venues=venue_records, last_night=G.last_night_starters,
                              injuries=lambda gid, lg="nba": out_list(gid, summary, lg,
                                                                      _league(lg) if lg in ("nba", "nhl", "nfl") else None,
                                                                      recent_players if lg in ("nba", "nfl") else None),
                              absences=college_absences, peers=peer_note())
        print("Moneylines from -1000 to +200 (rules 15/32 retired Dec 14). Each still needs a matchup reason "
              "(ticket_rules / send_gate) -- candidates, not picks")
        before = earlier_sides(open(argv[argv.index("--since") + 1]).read()) if "--since" in argv else {}
        starts = game_starts(str(day).replace("-", ""), sorted({lg for lg, _, _ in found if lg in ESPN_SPORT}))
        now_sides = set()
        for lg, game, x in found:
            t = re.match(r"(?:OFF: |JUST OUT: )?(.+?) ML ", x)
            team = t.group(1) if t else None
            now_sides.add((game, team))
            print(f"## {game} ({lg}): {x}{moved(x, (team, before[(game, team)]) if (game, team) in before else None)}"
                  f"{early_note(start_for(game, starts))}")
        for g, team in sorted(set(before) - now_sides):
            print(f"## {g}: LEFT THE WINDOW since the earlier run (was {team} ML {before[(g, team)]})")
        print(f"{sum(not x.startswith(('OFF:', 'JUST OUT:')) for _, _, x in found)} moneyline(s) in the window")
        if "--passed" in argv:          # the build's passes, for the daily review to grade
            out_ = argv[argv.index("--passed") + 1]
            P = passed_list(found, day)
            with open(out_, "w") as f:
                json.dump(P, f, indent=1)
            print(f"wrote {len(P)} passed moneyline(s) to {out_}")
        return 0
    n = ok = 0
    # Dec 7 study (README): room did not beat the price on 260 props -- say so on every run
    print("Ranked by room (lower of season / last-10 hit rate minus the price): a sort order, NOT a reason to "
          "take a leg -- it did not beat the price on 260 graded props (README 2026-12-07)")
    print("Every candidate below also clears the Dec 8 cushion rule (line at or below his bad night, the "
          "2nd-lowest of his last 10, and a 90%+ season) -- without it, -186..-400 props won 462/647, short "
          "of their price in both halves (README). Run --player for the ones that fail and why.")
    for g in games_fn(day):
        lg = str(g["id"]).split(":")[0]
        note = ""
        if lg == "nhl" and any(in_window(lg, p, floor) for p in g.get("props") or []):
            blocked, note = goalie_state(g, day, goalies)
            if blocked:
                print(f"## {g.get('match')} ({lg}): 0 candidate(s) -- {note}")
                continue
        passed, seen, todo = [], 0, []
        for p in g.get("props") or []:
            if who and str(p.get("name") or "").lower() != who:
                continue
            if not in_window(lg, p, floor):
                if who:
                    print(f"   out of window: {p.get('name')}: {p.get('line')} {p.get('market')} {p.get('price')}")
                continue
            n += 1
            seen += 1
            L = leg(g, lg, p)
            if g.get("teams"):
                import props_ledger as PL
                L["roster"] = True
                team = g["teams"].get(PL.norm_name(L["player"]))
                if team:
                    L["team"] = team
            todo.append(L)
        # Dec 16 hourly: one game log at a time, the 10:55 props run reached 3 of 11 NBA games in 500 s -- the
        # checks are independent network reads, so they run side by side; results keep the listed order
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(min(8, max(1, len(todo)))) as ex:
            whys = list(ex.map(lambda L: check(L, report, summary), todo))
        for L, why in zip(todo, whys):
            if not why:
                nt = " (team unknown: blowout check not run -- save team before send)" \
                    if lg == "nba" and not L.get("team") else ""
                passed.append((L.get("room"), ("STRICT " if L.get("strict") else "") + L["label"] + heavy_note(L["price"])
                               + rule_note(dict(L, lg=lg)) + near_edge(L["price"])
                               + G.near_blowout(L, summary) + nt + note, bool(L.get("strict"))))
            elif who:
                print(f"   fails: {L['label']} -- {why}")
        # Dec 11: STRICT FLOOR legs first (rule 39: the build takes the best 3-6), then by room
        passed.sort(key=lambda x: (not x[2], -999 if x[0] is None else -x[0]))
        ok += len(passed)
        print(f"## {g.get('match')} ({lg}): {len(passed)} candidate(s)" + zero_note(len(passed), seen, len(g.get("props") or [])))
        for r, x, _ in passed:
            print(f"   {'  ?  ' if r is None else f'{r:+.2f}'} {x}")
    print(f"{ok} of {n} props from {floor or WIN_LO} to {WIN_HI:+d} clear the roster, log, injury and blowout checks -- candidates, not picks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
