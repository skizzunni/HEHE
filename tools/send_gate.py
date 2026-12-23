#!/usr/bin/env python3
"""One gate before a ticket is sent: every coded check on the tickets that would go out, one exit code.

Dec 6, user: "Don't tell me bullshit every last minute and then be like, oh, I shouldn't have
picked it ... If I shouldn't have picked it, you shouldn't have added it." The checks lived in
separate tools, and ticket_rules.py read every ticket in the folder, so its output on Dec 6 named
8 broken tickets -- most of them old, replaced versions -- and the one that mattered was easy to
miss. This runs on the CURRENT tickets only (publish_scripts.current), or the files given:

  rules     ticket_rules.broken: 12, 13, 15, 23, 28, 31, 32 and the same/opposite-script checks
  logs      prop_hits: SHORT / THIN / NO CUSHION / SMALL SAMPLE / AVG ABOVE LINE / log not readable
  status    ESPN's injury list for the game (summary "injuries"): a player leg whose player is Out or
            Doubtful comes off; Questionable / Day-To-Day waits -- it can't go on a ticket sent once,
            final (Dec 7 pre-work: FanDuel still listed Curry and RJ Barrett props with both Out,
            and every other check passed them)
  goalie    rule 21 / build check (g): every NHL leg needs both starters Confirmed on DailyFaceoff
            (otherwise it waits for a later ticket), and comes off when either team starts a goalie who
            is not its usual starter -- the lineup watcher knew this, the send step did not
  blowout   build checklist item 4 (NBA): no player over on a team favoured by 10+ and no player under on a
            10+ underdog -- the starters sit the fourth quarter of a rout (spread from ESPN's pickcenter)
  nfl       recheck_ticket's QB check (a QB Out/Doubtful/Questionable in the game: catches legs off on his
            own team, everything else waits) and game-day inactives (rule 11), now at the send step too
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
    r"weather|wind|\bqb\b|quarterback|offensive line|o-line|matchup|"
    # Dec 22: the college peer record the gate itself asks for (peer_results.py) is a matchup reason
    r"vs (?:opponents|teams) rated", re.I)


def _own_team_total(L, tm):
    """True for a team-total leg (team_under / team_over) on team tm."""
    if L.get("kind") not in ("team_under", "team_over") or not tm:
        return False
    import nhl_goalies as NG
    lab = str(L.get("label") or "").lower()
    return tm.lower() in lab or bool(L.get("team") and str(L.get("team")).lower() in NG.slug(tm))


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
    # Dec 17 audit E (Dec 16 slip B post-mortem): Miami ML -122 rested on Memphis's absences, all OLD (out for
    # weeks, in the price) -- a moneyline built on absences names a NEW one, rest, or a goalie / starter change
    for L in legs:
        if L.get("kind") != "ml" or L.get("lg") not in ("nba", "nhl"):
            continue
        why = str(L.get("why") or "")
        if re.search(r"\bwithout\b|\bis out\b|\bare out\b", why, re.I) and not re.search(
                r"\bnew\b|back-to-back|last night|\brest|backup|goalie|confirmed|\bstarts\b", why, re.I):
            out.append(f"why: {L.get('label')} -- rests on absences with none marked NEW (old ones are in the "
                       "price): name a NEW absence, rest or a goalie / starter change")
    # Dec 12 audit E (Dec 11 post-mortems: Wichita -275 and Mercer +27.5 both lost on cases built against weaker
    # opponents): a college moneyline or spread names its record vs opponents of tonight's level --
    # tools/peer_results.py (candidates --ml prints it as "peers: ...")
    for L in legs:
        if L.get("lg") in ("ncaab", "ncaaf") and L.get("kind") in ("ml", "spread"):
            why = str(L.get("why") or "")
            if not re.search(r"peer|vs opponents|against opponents", why, re.I):
                out.append(f"why: {L.get('label')} -- a college leg needs its record vs opponents of tonight's "
                           f"level (tools/peer_results.py), not its season numbers")
    return out


OFF = ("out", "doubtful", "suspended", "inactive")
WAIT = ("questionable", "day-to-day", "game-time decision")


_SUMMARIES = {}


def _summary(lg, gid):
    """ESPN's game summary, read once per run. Dec 21 hourly: the side, QB, back-to-back and home-favourite notes
    each fetched the same game again (3-4 requests per leg on a 9-leg slip)."""
    if (lg, gid) not in _SUMMARIES:
        import live_legs
        _SUMMARIES[(lg, gid)] = live_legs.fetch(lg, gid)
    return _SUMMARIES[(lg, gid)]


def _league_report(lg, memo={}):
    """ESPN's league-wide injury report for lg ({team: [[player, status]]}), read once per run."""
    if lg not in memo:
        try:
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            import injuries
            memo[lg] = injuries.fetch({lg: injuries.PATHS[lg]}).get(lg) or {} if lg in injuries.PATHS else {}
        except Exception:
            memo[lg] = {}
        if lg == "nba":
            try:
                import nba_injury_report
                memo[lg] = dict(memo[lg], **official_rows(nba_injury_report.parse(nba_injury_report.latest()[1])))
            except Exception:
                pass
    return memo[lg]


def official_rows(parsed):
    """{"NBA official: team": [[First Last, status]]} from nba_injury_report.parse.
    Dec 11 audit C: ESPN had five Spurs on its list for SA@BOS; the league's 7:15 AM report also had
    Jayden Quaintance Out -- a player on the official report only was never checked."""
    out = {}
    for r in (parsed or {}).get("rows") or []:
        nm = str(r.get("player") or "")
        if "," in nm:
            last, first = nm.split(",", 1)
            nm = f"{first.strip()} {last.strip()}"
        if nm and r.get("status"):
            out.setdefault(f"NBA official: {r.get('team')}", []).append([nm, r["status"]])
    return out


def game_teams(summary):
    """{team display names} of the game in an ESPN summary (header competitors)."""
    out = set()
    for c in ((summary or {}).get("header") or {}).get("competitions") or []:
        for t in c.get("competitors") or []:
            nm = (t.get("team") or {}).get("displayName")
            if nm:
                out.add(nm)
    return out


def questionable_case_flags(legs, summary=_summary, league_fn=None):
    """Team legs whose written case names a player who is still Questionable / Day-To-Day.
    Dec 10: LAL -245's why read "Markkanen Questionable after missing their last 3"; he played 29 minutes,
    scored 24, and Utah won 120-119. A case that leans on a player being out waits for his final status."""
    import live_legs
    if league_fn is None and summary is _summary:
        league_fn = _league_report
    out, cache = [], {}
    for L in legs:
        if L.get("player") or L.get("kind") == "prop" or not L.get("why") or not L.get("id") or not L.get("lg"):
            continue
        k = (L["lg"], str(L["id"]).split(":")[-1])
        try:
            if k not in cache:
                cache[k] = summary(*k) or {}
        except Exception:
            cache[k] = {}
        why = str(L["why"]).lower()
        # Dec 11 hourly: also the league lists (ESPN's and, for the NBA, the official report) -- a player
        # missing from the game summary's list was never matched against the case
        rows = [((i.get("athlete") or {}).get("displayName", ""), i.get("status"))
                for t in cache[k].get("injuries") or [] for i in t.get("injuries") or []]
        teams = game_teams(cache[k])
        if league_fn and teams:
            # only the two teams in this game: a league list matched on a last name alone would flag a
            # "Johnson" on any roster
            rows += [(nm, st) for team, rs in (league_fn(L["lg"]) or {}).items()
                     if team.split(": ")[-1] in teams for nm, st in rs]
        seen = set()
        for nm, status in rows:
            st = str(status or "").lower()
            last = live_legs._key(nm).split(" ")[-1] if nm else ""
            if nm in seen or st not in WAIT or len(last) <= 2 or not re.search(rf"\b{re.escape(last)}\b", why):
                continue
            seen.add(nm)
            out.append(f"questionable: {L.get('label')} -- the case names {nm}, still {status}: "
                       "wait for his final status (Dec 10 LAL: Markkanen played, Utah won)")
    return out


def status_flags(legs, summary=_summary, league_fn=None):
    """Player legs whose player is on the game's injury list (Out/Doubtful = off, Questionable = wait).
    Dec 10 hourly: the game summary left Anthony Edwards off while ESPN's league-wide report had him
    Out -- a player not on the summary list is looked up there too (league_fn(lg); the real report
    only when the real summary is used, so tests stay offline)."""
    import live_legs
    if league_fn is None and summary is _summary:
        league_fn = _league_report
    out, cache = [], {}

    def flag(L, name, status):
        st = str(status or "").lower()
        if st in OFF:
            out.append(f"status: {L.get('label')} -- {name} is {status}: off the ticket")
        elif st in WAIT:
            out.append(f"status: {L.get('label')} -- {name} is {status}: not on a ticket sent "
                       "now; a later ticket once his status is final")
    for L in legs:
        name = L.get("player")
        if not name or not L.get("id") or not L.get("lg"):
            continue
        k = (L["lg"], str(L["id"]).split(":")[-1])
        try:
            if k not in cache:
                cache[k] = summary(*k)
        except Exception as e:                    # a dead feed is a flag, not a pass
            out.append(f"status: {L.get('label')} -- injury list not readable ({type(e).__name__}); check by hand")
            cache[k] = {}
            continue
        found = False
        for t in cache[k].get("injuries") or []:
            for i in t.get("injuries") or []:
                if not live_legs._same((i.get("athlete") or {}).get("displayName", ""), name):
                    continue
                found = True
                flag(L, name, i.get("status"))
        if not found and league_fn:
            for rows in (league_fn(L["lg"]) or {}).values():
                for nm, st in rows:
                    if nm and live_legs._same(nm, name):
                        flag(L, name, st)
    return list(dict.fromkeys(out))   # ESPN's league list and the official NBA report can both name him


def _goalie_rows(day):
    import nhl_goalies
    return nhl_goalies.parse(nhl_goalies.fetch(day))


_ROSTER_CACHE = {}
ROSTER_TTL = 600   # seconds


def _rosters():
    """Dec 14 hourly: candidates --ml called this once per NHL moneyline -- 33 NHL requests each, 330 for
    a 5-game night (68 of the run's 117 s). The season's starts / save % do not move inside a run: keep one
    copy for 10 minutes; an empty answer (NHL unreachable) is not kept."""
    import time
    import nhl_goalies
    hit = _ROSTER_CACHE.get("r")
    if hit and time.time() - hit[0] < ROSTER_TTL:
        return hit[1]
    got = nhl_goalies.team_goalies()
    if got:
        _ROSTER_CACHE["r"] = (time.time(), got)
    return got


def _teams(summary):
    comp = ((summary.get("header") or {}).get("competitions") or [{}])[0]
    return [(c.get("team") or {}).get("displayName") for c in comp.get("competitors") or []]


def last_night_starters(day, get=None):
    """{team display name: the goalie who started for it the night before `day`} from ESPN box scores
    (the first goalie listed for each team)."""
    import datetime as dt
    import prop_hits
    get = get or prop_hits._get
    prev = (dt.date.fromisoformat(day) - dt.timedelta(days=1)).strftime("%Y%m%d")
    out = {}
    for e in (get(f"https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/scoreboard?dates={prev}") or {}).get("events") or []:
        try:
            box = get(f"https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/summary?event={e['id']}") or {}
        except Exception:
            continue
        for t in (box.get("boxscore") or {}).get("players") or []:
            for st in t.get("statistics") or []:
                if str(st.get("name") or "").lower().startswith("goal") and st.get("athletes"):
                    out[(t.get("team") or {}).get("displayName")] = st["athletes"][0]["athlete"]["displayName"]
    return out


def _roster_for(rosters, team):
    """The team's goalie list, matched on the accent-free slug. Dec 14 hourly: the NHL's stats name the
    Canadiens 'Montréal Canadiens' and DailyFaceoff 'Montreal Canadiens' -- the plain lookup missed, so a
    Montreal backup could never be flagged (rule 21)."""
    import nhl_goalies as NG
    if team in rosters:
        return rosters[team]
    s = NG.slug(team)
    return next((v for k, v in rosters.items() if NG.slug(k) == s), None)


def goalie_flags(legs, day, summary=_summary, rows_fn=_goalie_rows, rosters_fn=_rosters, flag_fn=None,
                 last_fn=None, injured_fn=None):
    """Rule 21 on every NHL leg: both starters Confirmed and neither a backup. Dec 10: also the goalie
    who started last night (last_fn(day) -> {team: goalie}): Markstrom started at BOS on Dec 9 and was
    confirmed again for Dec 10 while PIT's Silovs was fresh -- a team leg whose own goalie is on a
    back-to-back comes off; the other side's tired goalie is a note. The real box scores are read only
    when the real summary is used, so tests stay offline."""
    import nhl_goalies as NG
    nhl = [L for L in legs if L.get("lg") == "nhl" and L.get("id")]
    if not nhl:
        return []
    if last_fn is None and summary is _summary:
        last_fn = last_night_starters
    try:
        last = last_fn(day) if last_fn else {}
    except Exception:
        last = {}
    try:
        rows, rosters = rows_fn(day), rosters_fn()
    except Exception as e:
        return [f"goalie: starters not readable ({type(e).__name__}) -- every NHL leg waits for a by-hand check"]
    flag_fn = flag_fn or NG.flag
    if injured_fn is None and summary is _summary:
        import recheck_ticket
        injured_fn = recheck_ticket.espn_nhl_injured
    try:
        hurt = (injured_fn() if injured_fn else None) or set()
    except Exception:
        hurt = set()
    out, seen = [], {}
    for L in nhl:
        gid = str(L["id"]).split(":")[-1]
        if gid not in seen:
            try:
                teams = _teams(summary("nhl", gid))
            except Exception:
                teams = []
            notes = []
            row = next((r for r in rows if {NG.slug(r.get("away")), NG.slug(r.get("home"))}
                        == {NG.slug(t) for t in teams if t}), None) if teams else None
            if not row:
                notes.append(("", "no DailyFaceoff starters for this game: waits for a by-hand goalie check"))
            else:
                for side in ("away", "home"):
                    g, st = row.get(side + "_goalie"), row.get(side + "_status") or "Unconfirmed"
                    try:
                        f = (flag_fn(g, _roster_for(rosters, row.get(side)), out=hurt) if hurt
                             else flag_fn(g, _roster_for(rosters, row.get(side)))) if g else ""
                    except Exception:
                        f = ""
                    backup = "not the usual starter" in f or "NOT among" in f
                    tm = row.get(side) or ""
                    if g and last.get(tm) and NG.slug(last[tm]) == NG.slug(g):
                        ours = tm.lower() in str(L.get("label") or "").lower() or (
                            L.get("team") and str(L.get("team")).lower() in NG.slug(tm))
                        notes.append((tm, f"{tm} goalie {g} also started last night (back-to-back in net)"
                                      + (": rule 21, off the ticket" if ours else " -- the other side's goalie is tired")))
                    if st != "Confirmed" and g and not backup and _other_side_result_leg(L, tm):
                        # Dec 16 build: PHI ML waited on NYR's Garand ('Likely', their usual starter) and the link
                        # needed --force. For a win/margin leg on the OTHER team, the only change left is a
                        # backup in his place -- and facing a backup is the case (53/75 vs 44.1, both halves)
                        notes.append((tm, f"{row.get(side)} goalie {g} is {st}, the usual starter: "
                                          "rule 21 holds (a late swap could only bring a backup)"))
                        continue
                    if st != "Confirmed":
                        # Dec 7 audit D: Lankinen (VAN) was projected and not the usual starter, and the gate
                        # said only "waits" -- the build should know the leg is likely to come off
                        notes.append((tm, f"{row.get(side)} goalie {g or '?'} is {st}: waits for the confirmed starter"
                                      + (f" -- PROJECTED BACKUP{f}: rule 21 takes it off if confirmed" if backup else ""),
                                      g if backup else None))
                        continue
                    if backup:
                        notes.append((tm, f"{row.get(side)} starts {g}{f}: rule 21, off the ticket", g))
            seen[gid] = notes
        # Dec 13 build: "Columbus Blue Jackets team total Under 3.5" waited on Columbus's own goalie -- a team's
        # goals depend on the OTHER net, so a team-total leg reads only the opponent's goalie
        out += [f"goalie: {L.get('label')} -- {_named_backup(L, tm, *rest)}" for tm, *rest in seen[gid]
                if not _own_team_total(L, tm)]
    return out


def _other_side_result_leg(L, tm):
    """True for a moneyline / puck-line leg on the team that is NOT tm (a team total or prop is left alone:
    an under is hurt by a backup in the other net)."""
    import nhl_goalies as NG
    if str(L.get("kind") or "").lower() not in ("ml", "spread", "puckline", "puck_line"):
        return False
    ours = str(tm).lower() in str(L.get("label") or "").lower() or (
        L.get("team") and str(L.get("team")).lower() in NG.slug(tm))
    return not ours


def _named_backup(L, tm, note, goalie=None):
    """Rule 21's text: a leg comes off when the confirmed starter is NOT the one its reason names. Dec 15 midday:
    NJ -240 vs NYR's confirmed backup Korpisalo read 'off the ticket' though facing a backup is the case
    (favourites facing one won 53/75 vs 44.1, both halves; README 2026-12-14). A leg on the OTHER team whose
    why names the confirmed backup keeps a note instead; his own team's legs and unnamed ones still come off."""
    # Dec 16 midday: COL ML vs NYI's PROJECTED backup Varlamov read 'rule 21 takes it off if confirmed' -- the
    # waiting note follows the same text rule as the confirmed one
    if not goalie or ("off the ticket" not in note and "takes it off if confirmed" not in note):
        return note
    import nhl_goalies as NG
    last = str(goalie).split()[-1].lower()
    ours = str(tm).lower() in str(L.get("label") or "").lower() or (
        L.get("team") and str(L.get("team")).lower() in NG.slug(tm))
    if not ours and last in str(L.get("why") or "").lower():
        return (note.replace(": rule 21, off the ticket", ": named in the why -- rule 21 holds (facing a backup)")
                .replace(": rule 21 takes it off if confirmed", ": named in the why -- facing a backup is the case"))
    return note


BLOWOUT = 10


def spread_of(summary):
    """(favourite abbreviation, points) from ESPN's pickcenter 'GS -3.5', or (None, None)."""
    for p in summary.get("pickcenter") or []:
        m = re.match(r"\s*([A-Z]{2,4})\s+-(\d+(?:\.\d+)?)\s*$", str(p.get("details") or ""))
        if m:
            return m.group(1), float(m.group(2))
    return None, None


NEAR_BLOWOUT = 8   # a spread this big can reach 10 by the start (rule 38 / item 4)


def near_blowout(L, summary=_summary):
    """' (NEAR 10: ...)' for an NBA player over whose game spread is 8-9.5 points, else ''. Item 4 and rule 38
    stop overs at 10+ on either side at the final check, on the CURRENT spread; a leg built at 8.5-9.5 can be
    taken off at tip by one injury report (Dec 7: Giannis ruled Out at the final report; Mitchell's game turned into a 28-point blowout).
    Board overs at 8-9.5 held their price (dog 83.3% / 87.2%, favourite 80.4% / 93.0% vs ~84%), so this is a
    warning to have a back-up leg, not a stop."""
    if L.get("lg") != "nba" or not L.get("player") or not L.get("id"):
        return ""
    import prop_hits as _PH
    if _PH.is_under(L):
        return ""
    try:
        fav, pts = spread_of(summary("nba", str(L["id"]).split(":")[-1]))
    except Exception:
        return ""
    if fav and NEAR_BLOWOUT <= pts < BLOWOUT:
        return f" (NEAR 10: {fav} -{pts:g}; a move to 10 takes this over off at the final check -- have a back-up)"
    return ""


def blowout_flags(legs, summary=_summary):
    """Checklist item 4 on NBA player legs saved with their team."""
    out, cache = [], {}
    for L in legs:
        if L.get("lg") != "nba" or not L.get("player"):
            continue
        if not L.get("team") or not L.get("id"):
            # Dec 8 audit A: the Dec 1-3 tickets saved 61 props with no team, and this check skipped them in silence
            out.append(f"{L.get('label')}: saved without its team or game id -- blowout check not run; save team and id")
            continue
        gid = str(L["id"]).split(":")[-1]
        try:
            if gid not in cache:
                cache[gid] = spread_of(summary("nba", gid))
        except Exception:
            cache[gid] = (None, None)
        fav, pts = cache[gid]
        if not fav or pts < BLOWOUT:
            continue
        import prop_hits as _PH
        under = _PH.is_under(L)  # Dec 8: also 'Name: u2.5 ...' labels
        mine = str(L["team"]).upper() == fav
        if mine and not under:
            out.append(f"blowout: {L.get('label')} -- {fav} is favoured by {pts:g}: no player over on a 10+ favourite (item 4)")
        elif not mine and under:
            out.append(f"blowout: {L.get('label')} -- his team is a {pts:g}-point underdog: no player under on a 10+ dog (item 4)")
        elif not mine and not under:
            # rule 38 (Dec 9 audit E, Davion Mitchell 20+ P+A, sat the last 4:13 of a 28-point loss): board NBA
            # player overs on a 10+ underdog won 78.7% then 78.5% vs 84% stated (318, split Nov 11)
            out.append(f"blowout: {L.get('label')} -- his team is a {pts:g}-point underdog: no player over on a 10+ dog (rule 38)")
    return out


def nfl_flags(legs, summary=_summary):
    """Checklist item 13 at the send step: recheck_ticket.nfl_qb_flags + nfl_inactive_flags."""
    import recheck_ticket as RC
    nfl = [L for L in legs if L.get("lg") == "nfl"]
    if not nfl:
        return []

    def one(gid):
        return summary("nfl", str(gid).split(":")[-1])
    return [f"nfl: {lab} -- {note}" for lab, note in RC.nfl_qb_flags(nfl, one) + RC.nfl_inactive_flags(nfl, one)]


LOW_TOTAL = 42.0


def low_total_flags(legs, summary=_summary):
    """Dec 11 audit E: the user's Dec 10 SGP lost both TD legs and three rushing lines in a 10-9 game whose total
    was 39.5 -- no checklist item looked at the total for player legs. An NFL / college football rushing or
    touchdown prop in a game with a total under 42 is flagged (LESSONS rule 39)."""
    out = []
    for L in legs:
        if L.get("lg") not in ("nfl", "ncaaf") or L.get("kind") != "prop":
            continue
        mk = f"{L.get('market') or ''} {L.get('label') or ''}".lower()
        if not ("rush" in mk or "touchdown" in mk or re.search(r"\btds?\b", mk)):
            continue
        try:
            s = summary(L["lg"], str(L.get("id")).split(":")[-1]) or {}
        except Exception:
            continue
        tot = next((p.get("overUnder") for p in s.get("pickcenter") or [] if p.get("overUnder") is not None), None)
        if tot is not None and float(tot) < LOW_TOTAL:
            out.append(f"low total: {L.get('label')} -- game total {float(tot):g} is under {LOW_TOTAL:g}; "
                       "no rushing or TD legs there (rule 39)")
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


def _day(path):
    import datetime as dt
    m = re.search(r"slate_([a-z]{3})(\d{2})", path)
    if not m:
        return dt.date.today().isoformat()
    mon = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"].index(m.group(1)) + 1
    return f"{dt.date.today().year}-{mon:02d}-{m.group(2)}"


def total_hit_flags(legs, summary=_summary, note_fn=None):
    """NBA/NHL team-total and game-total legs whose season or last-10 count is under the price
    (team_total_hits.line_note). Dec 11: every SA@BOS alt under and the LA/PHI/CAR team totals were SHORT."""
    if note_fn is None:
        import team_total_hits
        note_fn = team_total_hits.line_note
    out = []
    for L in legs:
        if L.get("lg") not in ("nba", "nhl") or L.get("player") or L.get("kind") == "prop":
            continue
        text = str(L.get("label") or "")
        if not re.search(r"\b(Over|Under)\b", text):
            continue
        if price := str(L.get("price") or "").strip():
            if not re.search(r"[+-]\d{3,4}\s*$", text):
                text = f"{text} {price}"
        game = L.get("game") or ""
        if not game and L.get("id"):
            try:
                hdr = (summary(L["lg"], str(L["id"]).split(":")[-1]) or {}).get("header") or {}
                cs = ((hdr.get("competitions") or [{}])[0]).get("competitors") or []
                names = {c.get("homeAway"): (c.get("team") or {}).get("displayName") for c in cs}
                game = f"{names.get('away')} @ {names.get('home')}"
            except Exception:
                game = ""
        try:
            n = note_fn(L["lg"], game, text)
        except Exception:
            n = ""
        if " -- SHORT" in n:
            out.append(f"total: {L.get('label')} -- season count under the price{n}")
    return out


def with_player(legs):
    """Legs with player/market/line filled from the label for props saved label-only ("Tyrese Maxey: 15+
    Points"). Dec 11 audit E: the Dec 10 v6 props carried no player field, so the status (Out / Questionable)
    and blowout checks skipped all five of them in silence."""
    out = []
    for L in legs:
        if L.get("kind") == "prop" and not L.get("player"):
            pl, mk, ln = prop_hits.from_label(L)
            if pl:
                L = dict(L, player=pl, market=L.get("market") or mk,
                         line=L.get("line") if L.get("line") is not None else ln)
        out.append(L)
    return out


def combo_flags(legs, per=3):
    """Slip C's own limit: at most `per` legs from one game (mega_combo.PER_GAME)."""
    n = {}
    for L in legs:
        n.setdefault((L.get("lg"), L.get("id")), []).append(L)
    return [f"rule 53: {len(v)} legs from one {k[0]} game ({v[0].get('label')} ...) -- slip C keeps {per} a game"
            for k, v in n.items() if len(v) > per]


def early_start_flags(legs, summary=_summary, cut=(16, 30), early=False, now=None):
    """Dec 19 hourly: a leg whose game starts before 4:30 PM ET is off every slip (build rule). Dec 18: the
    midday draft put OTT ML on ticket A and CHI@OTT had started at 1 PM -- only the 3:35 build noticed.
    Dec 20 audit D: the early ticket (ticket_script_early*.json, user Dec 20) is made of exactly those games, so
    every leg failed here; for it the check is that the game has not started yet. Dec 20 hourly: and that it
    IS an early game -- an evening leg on the early ticket would be sent hours before its injury report."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    out, seen = [], {}
    for L in legs:
        gid = str(L.get("id") or "").split(":")[-1]
        if not gid or not L.get("lg"):
            continue
        if (L["lg"], gid) not in seen:
            try:
                s = summary(L["lg"], gid) or {}
                seen[(L["lg"], gid)] = ((s.get("header") or {}).get("competitions") or [{}])[0].get("date")
            except Exception:
                seen[(L["lg"], gid)] = None
        iso = seen[(L["lg"], gid)]
        if not iso:
            continue
        t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
        if early:
            if t <= (now or dt.datetime.now(dt.timezone.utc)):
                out.append(f"started: {L.get('label')} -- game started {t.strftime('%I:%M %p').lstrip('0')} ET")
            elif (t.hour, t.minute) >= cut:
                out.append(f"late game: {L.get('label')} -- starts {t.strftime('%I:%M %p').lstrip('0')} ET, after the "
                           "4:30 PM ET cut: it belongs on ticket A, not the early ticket")
            continue
        if (t.hour, t.minute) < cut:
            out.append(f"early start: {L.get('label')} -- game starts {t.strftime('%I:%M %p').lstrip('0')} ET, "
                       "before the 4:30 PM ET cut")
    return out


def gate(path, logs=prop_hits.ticket, summary=_summary, goalies=None):
    """[flag lines] for one ticket file."""
    with open(path) as f:
        legs = with_player(prop_hits.legs_of(json.load(f)))
    # Dec 14 audit D: the long-shot slip (sgp_*.json) was gated with the ticket rules -- rule 13's 2-per-game
    # cap and 'same script' flagged the Dec 13 slip for being what it is meant to be (one game, one script)
    sgp = os.path.basename(path).startswith("sgp_")
    # Dec 17 audit E: slip C (combo_c*.json, rule 53) failed the gate on rule 13 (2 a game) and rule 49 (1 NBA
    # leg) -- ticket A's limits -- so the build had to skip the gate and with it the blowout / injury checks.
    # Slip C keeps its own limit (3 legs a game, README 2026-12-16 walk-forward) and every game check below
    combo = os.path.basename(path).startswith("combo_c")
    out = (combo_flags(legs) if combo else
           list(ticket_rules.sgp_broken(legs) if sgp else ticket_rules.broken(legs)))
    out += [f"log: {x}" for x in prop_hits.flagged(logs(path))]
    out += status_flags(legs, summary)
    out += blowout_flags(legs, summary)
    out += nfl_flags(legs, summary)
    out += low_total_flags(legs, summary)
    out += early_start_flags(legs, summary, early="early" in os.path.basename(path))
    out += questionable_case_flags(legs, summary)
    out += (goalies or (lambda legs, day: goalie_flags(legs, day, summary)))(legs, _day(path))
    out += total_hit_flags(legs, summary)
    out += why_flags(legs)
    # Dec 11 audit D: rule 39 (floor legs, price saved, 6-leg cap) lived only in ticket_rules.check, so
    # gambly_link's gate passed a script ticket with unmarked props
    if not combo:
        out += [x for x in ticket_rules.check(path).get(os.path.basename(path), []) if x not in out]
    # Dec 15 build: a leg facing a confirmed backup that its why names is rule 21 satisfied -- not a block
    return [f for f in out if "rule 21 holds" not in f]


FRESH_H = 24


def _positions(lg, team):
    """{player: position abbreviation} from ESPN's team roster ({} when unreadable)."""
    if lg != "nba" or not team:
        return {}
    try:
        d = prop_hits._get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{team.lower()}/roster")
    except Exception:
        return {}
    return {a.get("displayName"): (a.get("position") or {}).get("abbreviation") for a in d.get("athletes") or []}


def teammate_notes(legs, summary=_summary, pos_fn=_positions, now=None):
    """Notes (never blocks) for NBA under legs whose teammate at the same position was ruled Out in the last
    FRESH_H hours. Dec 16 pre-game: MEM's backup center Quinten Post went Out at 7 PM -- more minutes for
    Edey, whose u17.5 Pts + Reb sat on slip B; nothing in the gate said so."""
    import datetime as dt
    now = now or dt.datetime.now(dt.timezone.utc)
    out, cache = [], {}
    for L in legs:
        if L.get("lg") != "nba" or not L.get("player") or str(L.get("side")).lower() != "under":
            continue
        gid = str(L.get("id") or "").split(":")[-1]
        try:
            if gid not in cache:
                cache[gid] = summary("nba", gid)
            pos = pos_fn("nba", L.get("team")).get(L["player"])
        except Exception:
            continue
        if not pos:
            continue
        for t in cache[gid].get("injuries") or []:
            for i in t.get("injuries") or []:
                a = i.get("athlete") or {}
                if str(i.get("status")).lower() not in OFF or a.get("displayName") == L["player"]:
                    continue
                if (a.get("position") or {}).get("abbreviation") != pos:
                    continue
                if pos_fn("nba", L.get("team")).get(a.get("displayName")) is None:
                    continue                                    # not his teammate
                try:
                    when = dt.datetime.fromisoformat(str(i.get("date")).replace("Z", "+00:00"))
                except ValueError:
                    continue
                # Dec 16 slip B: Spencer u7.5 assists went 8 with MEM's other ball-handler Ty Jerome out since
                # Dec 10 -- an assists under next to an absent guard is noted however old the absence
                handler = "assist" in str(L.get("market") or L.get("label")).lower() and pos == "G"
                if handler or now - when <= dt.timedelta(hours=FRESH_H):
                    out.append(f"note: {L.get('label')} -- teammate {a.get('displayName')} ({pos}) ruled "
                               f"{i.get('status')} {when:%m-%d %H:%MZ}: more minutes at his spot -- the first leg to cut")
    return out


PLACEHOLDER = "write the game reason before sending"


def placeholder_notes(legs):
    """Legs still carrying clean_steps' placeholder why (Dec 21 slip B: all five went out with it and
    Diabate 5+ pts lost on 2 shots -- no game case was ever written)."""
    bad = [L.get("label") or L.get("player") or "?" for L in legs if PLACEHOLDER in str(L.get("why") or "")]
    return ([f"note: {len(bad)} leg(s) still carry the clean_steps placeholder why ({', '.join(bad[:3])}"
             f"{' ...' if len(bad) > 3 else ''}): write each game reason before sending (Dec 8 standard)"] if bad else [])


SHORT_NFL_MARKETS = {
    # Dec 22 hourly (props.json board props, median-date halves): lost units in both halves at their own price
    "Rushing Yards": "108/129 -9.3u (-3.2u, -6.1u)",
    "Anytime Touchdown Scorer": "138/273 -14.4u (-7.7u, -6.7u)",
}


def nfl_market_notes(legs):
    """A note on NFL Rushing Yards / Anytime TD legs: both markets lost money on the board in both halves."""
    return [f"note: {L.get('label')} -- NFL {L.get('market')} board props ran short both halves "
            f"({SHORT_NFL_MARKETS[L.get('market')]}, Dec 22): use the step below or another market"
            for L in legs or [] if L.get("lg") == "nfl" and L.get("market") in SHORT_NFL_MARKETS
            and str(L.get("side") or "over") != "under"]


def small_points_notes(legs):
    """Dec 22 audit E (Dec 21 post-mortem): Diabate 5+ points -820 lost on 2 shots -- a 5-point step belongs to a
    player who takes few shots, so one cold half ends it; his rebounds step depends on minutes alone. A note on an
    NBA Points over at 5+ or lower (slip B and C): use the player's rebounds step, or leave him off."""
    out = []
    for L in legs or []:
        if L.get("lg") != "nba" or L.get("market") != "Points" or ticket_rules.is_under(L):
            continue
        try:
            line = float(L.get("line"))
        except (TypeError, ValueError):
            continue
        if line <= 5.5:
            out.append(f"note: {L.get('label')} -- a points step this small means few shots (Dec 21: Diabate 5+ lost "
                       "on 2 shots); use his rebounds step or leave him off")
    return out


def college_margin_notes(legs):
    """Dec 22 early-ticket post-mortem: Rice ML -900 lost 79-83 OT -- the why cited only the opponent's peer
    record; Rice's own was 7-5, avg margin +2.7, 7 of 12 within 5. A note on a college moneyline at -500 or
    shorter whose why gives no 'avg margin' (peer_results prints it for both sides)."""
    out = []
    for L in legs or []:
        if L.get("lg") not in ("ncaab", "ncaaf") or L.get("kind") != "ml":
            continue
        try:
            p = float(str(L.get("price")).replace("+", ""))
        except (TypeError, ValueError):
            continue
        if p <= -500 and "avg margin" not in str(L.get("why") or "").lower():
            out.append(f"note: {L.get('label')} -- name OUR side's peer avg margin and close games "
                       "(peer_results.py <us> <them>); Dec 22 Rice -900 won its peer games by +2.7, 7 of 12 within 5, and lost")
    return out


def nhl_both_sides_notes(legs):
    """Dec 22 post-mortems (MIN 3-9, NJ 2-3, TB 1-2 SO): all three NHL moneyline whys named only the
    opponent's goalie. A note on an NHL ML whose why names no special-teams matchup (PP / PK)."""
    out = []
    for L in legs or []:
        if L.get("lg") != "nhl" or L.get("kind") != "ml":
            continue
        w = str(L.get("why") or "").lower()
        if not re.search(r"power play|penalty kill|\bpp\b|\bpk\b", w):
            out.append(f"note: {L.get('label')} -- name both goalies' recent form and the PP vs PK matchup "
                       "(Dec 22: MIN lost 3-9 to LA's 3/3 power play; the case named only LA's backup)")
    return out


def gate_notes(path):
    """ticket_rules' non-blocking notes (near-even, unders, NHL -150..-185) for one file; [] for slip C,
    whose legs are the 10-of-10 step by construction. Dec 18 hourly: the gate never printed them."""
    try:
        with open(path) as f:
            legs = prop_hits.legs_of(json.load(f))
    except Exception:
        return []
    boards = opposing_boards_notes(legs)
    if os.path.basename(path).startswith("combo_c"):
        return boards + small_points_notes(legs)
    return (ticket_rules.rule_notes(legs, lambda L: _is_home(L.get("lg"), str(L.get("id")).split(":")[-1], L.get("team"))) + boards + near_even_under_notes(legs) + own_qb_out_notes(legs) + nhl_b2b_notes(legs)
            + nba_home_fav_notes(legs) + placeholder_notes(legs) + nfl_market_notes(legs)
            + small_points_notes(legs) + college_margin_notes(legs) + nhl_both_sides_notes(legs))


def _played_day_before(lg, gid, team, summary=None, board=None):
    """True when `team` played the calendar day before this game (ESPN scoreboard)."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    summary = summary or _summary
    try:
        iso = ((summary(lg, gid) or {}).get("header") or {}).get("competitions", [{}])[0].get("date")
        day = dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York")).date()
        prev = (day - dt.timedelta(days=1)).strftime("%Y%m%d")
        if board is None:
            import prop_hits
            board = prop_hits._get(f"https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/scoreboard?dates={prev}")
        return any(team == (c.get("team") or {}).get("abbreviation")
                   for e in board.get("events") or [] for c in (e.get("competitions") or [{}])[0].get("competitors") or [])
    except Exception:
        return False


def nhl_b2b_notes(legs, played=None):
    """Dec 20 post-mortem: NJ ML -170 lost 2-3 outshot 28-21 on the second night of a back-to-back; Dec 15 NJ
    lost 2-3 outshot 31-21 the same way. A note on an NHL side leg whose team played yesterday and whose why
    has no shots case -- a rested goalie is not rested skaters."""
    played = played or (lambda L: _played_day_before("nhl", str(L.get("id")).split(":")[-1], L.get("team")))
    return [f"note: {L.get('label')} -- {L.get('team')} played last night: name a shots case (shot share, recent "
            "shot totals), not only the goalie (Dec 15 and Dec 20 NJ lost outshot)"
            for L in legs if L.get("lg") == "nhl" and L.get("kind") in ("ml", "spread") and L.get("team")
            and "shot" not in str(L.get("why") or "").lower() and played(L)]


def _is_home(lg, gid, team, summary=None):
    """True / False when ESPN's game header lists `team` as home / away; None when unknown."""
    summary = summary or _summary
    try:
        cs = ((summary(lg, gid) or {}).get("header") or {}).get("competitions", [{}])[0].get("competitors") or []
        for c in cs:
            if (c.get("team") or {}).get("abbreviation") == team:
                return c.get("homeAway") == "home"
    except Exception:
        pass
    return None


def nba_home_fav_notes(legs, home=None):
    """Dec 21 hourly study (ledger, NBA favourites split at 2026-11-13): home favourites -200..-399 won 20/32 vs
    23.3 their prices expected (-4.75u) then 20/31 vs 22.8 (-3.49u) -- short in both halves; road favourites at
    the same price 18/23 vs 16.9 then 19/26 vs 19.1. A note, not a block: the leg needs a game case beyond
    the home record, or a road favourite / step instead."""
    home = home or (lambda L: _is_home("nba", str(L.get("id")).split(":")[-1], L.get("team")))
    out = []
    for L in legs:
        if L.get("lg") != "nba" or L.get("kind") != "ml" or not L.get("team"):
            continue
        try:
            p = int(str(L.get("price")).replace("+", ""))
        except (TypeError, ValueError):
            continue
        if -399 <= p <= -200 and home(L):
            out.append(f"note: {L.get('label')} -- NBA home favourites -200..-399 ran short of their price in both "
                       "halves of the board ledger (20/32 vs 23.3, 20/31 vs 22.8); name tonight's game case")
    return out


def own_qb_out_notes(legs, summary=None):
    """Dec 20 post-mortem: the user's CLE +3.5 lost 13-21 with CLE's QB (Watson) out -- a NEW out on the side
    backed. A note on any NFL side / points leg whose own team lists a QB Out or Doubtful: name the backup's case."""
    summary = summary or _summary
    out, seen = [], {}
    for L in legs:
        if L.get("lg") != "nfl" or L.get("kind") not in ("ml", "spread", "team_over") or not L.get("team"):
            continue
        gid = str(L.get("id") or "").split(":")[-1]
        if gid not in seen:
            try:
                sm = summary("nfl", gid) or {}
            except Exception:
                sm = {}
            # pre-game, ESPN's leaders are the season leaders: only the team's leading passer counts as its
            # starter (a third-string QB on the injury list is not news)
            lead = {(t.get("team") or {}).get("abbreviation"): {l["athlete"]["displayName"]
                    for c in t.get("leaders") or [] if c.get("name") == "passingYards"
                    for l in c.get("leaders") or [] if (l.get("athlete") or {}).get("displayName")}
                    for t in sm.get("leaders") or []}
            seen[gid] = (sm.get("injuries") or [], lead)
        injuries, lead = seen[gid]
        for t in injuries:
            if (t.get("team") or {}).get("abbreviation") != L["team"]:
                continue
            qbs = [i["athlete"]["displayName"] for i in t.get("injuries") or []
                   if ((i.get("athlete") or {}).get("position") or {}).get("abbreviation") == "QB"
                   and i.get("status") in ("Out", "Doubtful")
                   and i["athlete"]["displayName"] in lead.get(L["team"], set())]
            if qbs:
                out.append(f"note: {L.get('label')} -- own QB out ({', '.join(qbs)}): the leg backs the backup; "
                           "name his starts and the case (Dec 20 CLE +3.5 lost without Watson)")
    return out


def near_even_under_notes(legs):
    """Rule 58 (Dec 20 audit A): player unders priced -200 or longer went 2 of 8 on the sent slips (Dec 14-16:
    Rudolph, Meyers, Morant, Clingan, Cissoko, Spencer lost) while the X+ step overs went 33 of 35. A note, not
    a block: the sample is small; the slip should prefer the step over unless the under has its own case."""
    out = []
    for L in legs:
        if L.get("kind") != "prop" or not ticket_rules.is_under(L):
            continue
        try:
            p = int(str(L.get("price")))
        except (TypeError, ValueError):
            continue
        if p > -200:
            out.append(f"note: {L.get('label')} -- rule 58: near-even player unders went 2 of 8 on our slips "
                       "(step overs 33 of 35); prefer a step over unless this under has its own case")
    return out


def opposing_boards_notes(legs):
    """Rebound overs on BOTH teams of one game share one pool of rebounds; a lopsided board game sinks one.
    Dec 19 audit A: Hartenstein 6+ (OKC) and Diabate 6+ (CHA) both lost when CHA won the boards 44-30 -- the
    only opposing pair on our slips so far (on watch, a note, not a block)."""
    by_game = {}
    for L in legs:
        if L.get("kind") == "prop" and "rebound" in str(L.get("market") or "").lower() and not ticket_rules.is_under(L):
            by_game.setdefault(str(L.get("id")), {}).setdefault(L.get("team"), []).append(L.get("label") or L.get("player"))
    out = []
    for gid, teams in by_game.items():
        if len([t for t in teams if t]) >= 2:
            names = "; ".join(x for v in teams.values() for x in v)
            out.append(f"note: opposing rebound overs in one game ({names}) -- they share one pool of boards "
                       "(Dec 18: Hartenstein and Diabate both lost, CHA won the boards 44-30)")
    return out


def all_final(path, summary=_summary):
    """True when every leg's game reads final on ESPN (False on any unreadable game)."""
    try:
        with open(path) as f:
            legs = prop_hits.legs_of(json.load(f))
        games = {(L.get("lg"), str(L.get("id")).split(":")[-1]) for L in legs if L.get("lg") and L.get("id")}
        if not games:
            return False
        for lg, gid in games:
            st = (((summary(lg, gid) or {}).get("header") or {}).get("competitions") or [{}])[0].get("status") or {}
            if not (st.get("type") or {}).get("completed"):
                return False
        return True
    except Exception:
        return False


def main(argv, logs=prop_hits.ticket, summary=_summary, goalies=None):
    files = targets(argv[1:])
    if not files:
        print(__doc__)
        return 2
    bad = done = 0
    for p in files:
        if all_final(p, summary):
            done += 1
            # Dec 22 audit D: gating Dec 21's folder the next morning flagged Ja Morant 'Out' from the new day's
            # report and called both tickets flagged -- a played ticket has nothing left to gate
            print(f"{os.path.basename(p)}: every game is final -- nothing to gate (grade it with live_legs.py)")
            continue
        flags = gate(p, logs, summary, goalies)
        name = os.path.basename(p)
        if flags:
            bad += 1
            for x in flags:
                print(f"{name}: {x}")
        else:
            print(f"{name}: clears every coded check")
        for x in gate_notes(p):
            print(f"{name}: {x}")
        if summary is _summary:
            try:
                with open(p) as f:
                    for x in teammate_notes(with_player(prop_hits.legs_of(json.load(f)))):
                        print(f"{name}: {x}")
            except Exception:
                pass
    if done == len(files):
        print(f"all {done} ticket(s) already played -- nothing gated")
        return 0
    print(f"{bad} ticket(s) flagged -- fix them before anything is sent" if bad
          else f"all {len(files) - done} ticket(s) clear -- now recheck_ticket.py for prices and injuries")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
