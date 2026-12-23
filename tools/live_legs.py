#!/usr/bin/env python3
"""Where every script-ticket leg stands right now, from the ESPN game summary.

The user asks "how we looking" during the games; this answers it from the saved
tickets instead of by hand. One line per leg (deduplicated across tickets):

  moneyline   score and who leads; WON / LOST once final
  over/under  total so far vs the line (an under that is already past it is LOST)
  player prop points / rebounds / assists / threes (and combos like PTS+REB+AST)
              and minutes so far vs the milestone
  spread     margin with the points vs 0; WON / LOST / PUSH once final
  team total one team's own score vs the line (team_over / team_under)
  under prop  line_text "u25.5": room left under the line, LOST once he passes it
  NHL prop   points (goals + assists) / goals / assists / shots on goal and time on ice
  (over/under and props add 'on pace for N' once a fifth of regulation is played)

    python3 tools/live_legs.py work/slate_dec04
"""
import glob
import json
import os
import sys
import urllib.request

SPORT = {"nba": "basketball/nba", "nhl": "hockey/nhl", "nfl": "football/nfl",
         "ncaab": "basketball/mens-college-basketball", "ncaaf": "football/college-football",
         # Dec 8: Rutgers (W) -265 came off the ticket because no tool could grade a women's college game
         "ncaaw": "basketball/womens-college-basketball"}


def game(summ):
    """(status text, final?, {abbr: score}) from an ESPN summary."""
    comp = ((summ.get("header") or {}).get("competitions") or [{}])[0]
    st = (comp.get("status") or {}).get("type") or {}
    scores = {}
    for c in comp.get("competitors") or []:
        try:
            scores[c["team"]["abbreviation"]] = int(c.get("score") or 0)
        except (KeyError, ValueError):
            pass
    return st.get("shortDetail") or st.get("detail") or "", bool(st.get("completed")), scores, st.get("state")


def team_abbr(team, summ):
    """ESPN abbreviation for a ticket's team name ('Rice' -> 'RICE', 'James Madison' -> 'JMU'); the name
    itself when nothing matches. Dec 22: college legs saved by school name read '?' all game."""
    t = str(team or "").lower()
    comp = ((summ.get("header") or {}).get("competitions") or [{}])[0]
    for c in comp.get("competitors") or []:
        tm = c.get("team") or {}
        names = [str(tm.get(k) or "").lower() for k in ("abbreviation", "location", "displayName", "shortDisplayName", "name")]
        if t and (t in names or names[2].startswith(t + " ")):
            return tm.get("abbreviation") or team
    return team


LENGTH = {"nba": (4, 12), "ncaab": (2, 20), "ncaaw": (4, 10), "nhl": (3, 20), "nfl": (4, 15), "ncaaf": (4, 15)}


def elapsed(summ, lg):
    """Share of regulation played (0..1), or None before the start / when unknown."""
    comp = ((summ.get("header") or {}).get("competitions") or [{}])[0]
    st = comp.get("status") or {}
    if (st.get("type") or {}).get("state") != "in" or lg not in LENGTH:
        return None
    periods, mins = LENGTH[lg]
    try:
        per = int(st.get("period") or 0)
        mm, ss = (str(st.get("displayClock") or "0:00").split(":") + ["0"])[:2]
        left = int(mm) + float(ss) / 60
    except ValueError:
        return None
    if per < 1:
        return None
    done = (min(per, periods) - 1) * mins + (mins - left if per <= periods else mins)
    return max(0.0, min(1.0, done / (periods * mins)))


def pace(now, share):
    """' (on pace for N)' from a count so far and the share played; '' early or when unknown."""
    # nothing yet is "nothing yet", not "on pace for 0" (Dec 5: Tkachuk read "on pace for 0" after one period)
    return f" (on pace for {now / share:.0f})" if share and share >= 0.2 and now else ""


# build_ticket's combo codes (Dec 6: AD 20+ Pts + Ast and Sabonis 25+ PRA read "not tracked" live)
COMBO = {"PA": "PTS+AST", "PR": "PTS+REB", "RA": "REB+AST", "PRA": "PTS+REB+AST"}
# Dec 8 hourly: the Dec 7 NBA legs were saved with "market" only (no "stat") and graded "not tracked"
NBA_MARKET = {"Points": "PTS", "Rebounds": "REB", "Assists": "AST", "Threes Made": "3PM",
              "Pts + Reb + Ast": "PTS+REB+AST", "Pts + Ast": "PTS+AST", "Pts + Reb": "PTS+REB",
              "Reb + Ast": "REB+AST"}
KEYS = {"PTS": "points", "REB": "rebounds", "AST": "assists",
        "3PM": "threePointFieldGoalsMade-threePointFieldGoalsAttempted"}


# NFL box-score categories: market -> [(category, key)]; summed (Dec 6 audit: NFL props were "not tracked")
NFL_MARKET = {
    "Passing Yards": [("passing", "passingYards")],
    "Passing Touchdowns": [("passing", "passingTouchdowns")],
    "Rushing Yards": [("rushing", "rushingYards")],
    "Rushing Attempts": [("rushing", "rushingAttempts")],
    "Receiving Yards": [("receiving", "receivingYards")],
    "Receptions": [("receiving", "receptions")],
    "Rushing + Receiving Yards": [("rushing", "rushingYards"), ("receiving", "receivingYards")],
    "Anytime Touchdown Scorer": [("rushing", "rushingTouchdowns"), ("receiving", "receivingTouchdowns"),
                                 ("kickReturns", "kickReturnTouchdowns"), ("puntReturns", "puntReturnTouchdowns")],
}


def _key(name):
    """'jj mccarthy' for 'J.J. McCarthy' and 'J.J McCarthy' -- dots, accents, apostrophes, hyphens and
    Jr/Sr/II/III don't decide a match (Dec 6: the ticket's 'J.J McCarthy' read 'not in box score'
    while ESPN listed 'J.J. McCarthy' at quarterback)."""
    import re
    import unicodedata
    t = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[.'\u2019]", "", t).replace("-", " ")
    words = [w for w in t.split() if w not in ("jr", "sr", "ii", "iii", "iv")]
    return " ".join(words)


def _same(a, b):
    return bool(a) and bool(b) and _key(a) == _key(b)


def nfl_stat(summ, name, market):
    """A player's total for an NFL prop market from the box score, or None if he is not listed."""
    cats = NFL_MARKET.get(market)
    if not cats:
        return None
    total, seen = 0, False
    for t in (summ.get("boxscore") or {}).get("players") or []:
        for s in t.get("statistics") or []:
            keys = s.get("keys") or []
            for cat, key in cats:
                if s.get("name") != cat or key not in keys:
                    continue
                for a in s.get("athletes") or []:
                    if _same((a.get("athlete") or {}).get("displayName"), name):
                        seen = True
                        st = a.get("stats") or []
                        if st:
                            total += _n(st[keys.index(key)])
    return total if seen else None


NHL_KEYS = {"PTS": ["goals", "assists"], "G": ["goals"], "A": ["assists"], "SOG": ["shotsTotal"]}
NHL_MARKET = {"Points": "PTS", "Goals": "G", "Assists": "A", "Shots on Goal": "SOG"}


def nhl_stat(summ, name, stat):
    """(total, time on ice) for a skater's stat ("PTS" = goals + assists, "G", "A", "SOG")
    from an NHL box score, or None if he is not listed."""
    cols = NHL_KEYS.get(stat)
    if not cols:
        return None
    for t in (summ.get("boxscore") or {}).get("players") or []:
        for s in t.get("statistics") or []:
            keys = s.get("keys") or []
            if not all(c in keys for c in cols):
                continue
            for a in s.get("athletes") or []:
                if _same((a.get("athlete") or {}).get("displayName"), name):
                    st = a.get("stats") or []
                    if not st:
                        return 0, "DNP"
                    toi = st[keys.index("timeOnIce")] if "timeOnIce" in keys else "?"
                    return sum(_n(st[keys.index(c)]) for c in cols), toi
    return None


def _n(v):
    """'5-7' (made-attempted) -> 5; '12' -> 12."""
    return int(str(v or 0).split("-")[0] or 0)


def player_stat(summ, name, stat="PTS"):
    """(total, minutes) of a stat ("PTS", "REB+AST", "3PM" ...) for a player in an NBA/college
    box score, or None if not listed or the stat is not a box-score column."""
    parts = stat.split("+")
    if not all(p in KEYS for p in parts):
        return None
    for t in (summ.get("boxscore") or {}).get("players") or []:
        for s in t.get("statistics") or []:
            keys = s.get("keys") or []
            if not all(KEYS[p] in keys for p in parts):
                continue
            for a in s.get("athletes") or []:
                if _same((a.get("athlete") or {}).get("displayName"), name):
                    st = a.get("stats") or []
                    if not st:
                        return 0, "DNP"
                    m = st[keys.index("minutes")] if "minutes" in keys else "?"
                    return sum(_n(st[keys.index(KEYS[p])]) for p in parts), m
    return None


def player_points(summ, name):
    """(points, minutes) for a player in an NBA/college box score, or None if not listed."""
    for t in (summ.get("boxscore") or {}).get("players") or []:
        for s in t.get("statistics") or []:
            keys = s.get("keys") or []
            if "points" not in keys:
                continue
            for a in s.get("athletes") or []:
                if _same((a.get("athlete") or {}).get("displayName"), name):
                    st = a.get("stats") or []
                    if not st:
                        return 0, "DNP"
                    m = st[keys.index("minutes")] if "minutes" in keys else "?"
                    return int(st[keys.index("points")] or 0), m
    return None


NO_STAT = ("CHECK: not in the final box score -- 0 if he played (an over LOST), void if he was inactive; "
           "read the slip")


def leg_state(leg, summ):
    status, final, scores, state = game(summ)
    share = None if final else elapsed(summ, leg.get("lg"))
    if state == "pre":
        return f"not started ({status})"
    if leg.get("team") and leg["team"] not in scores:
        leg = dict(leg, team=team_abbr(leg["team"], summ))
    kind = leg.get("kind")
    if kind == "total" and leg.get("side") in ("over", "under"):
        kind = leg["side"]          # a game total saved as kind "total" + side (Dec 5)
    if kind == "ml":
        me = leg.get("team")
        opp = [s for t, s in scores.items() if t != me]
        if me not in scores or not opp:
            return f"? ({status})"
        a, b = scores[me], opp[0]
        word = ("WON" if a > b else "LOST") if final else ("leading" if a > b else "trailing" if a < b else "tied")
        return f"{word} {a}-{b} ({status})"
    if kind in ("over", "under"):
        tot, line = sum(scores.values()), float(leg["line"])
        if kind == "under":
            word = "LOST" if tot > line else "WON" if final else f"{line - tot:g} to spare"
        else:
            word = "WON" if tot > line else "LOST" if final else f"needs {line - tot + 0.5:g} more"
        return f"{word}: total {tot} vs {line:g}{pace(tot, share)} ({status})"
    if kind == "spread":
        me = leg.get("team")
        opp = [v for t, v in scores.items() if t != me]
        if me not in scores or not opp:
            return f"? ({status})"
        m = scores[me] - opp[0] + float(leg["line"])
        word = ("WON" if m > 0 else "LOST" if m < 0 else "PUSH") if final else ("covering" if m > 0 else "not covering")
        return f"{word} by {abs(m):g}: {me} {scores[me]}-{opp[0]} with {float(leg['line']):+g} ({status})"
    if kind in ("team_over", "team_under"):
        me, line = scores.get(leg.get("team")), float(leg["line"])
        if me is None:
            return f"? ({status})"
        if kind == "team_under":
            word = "LOST" if me > line else "WON" if final else f"{line - me:g} to spare"
        else:
            word = "WON" if me > line else "LOST" if final else f"needs {line - me + 0.5:g} more"
        return f"{word}: {leg['team']} has {me} vs {line:g}{pace(me, share)} ({status})"
    stat = str(leg.get("stat") or "")
    stat = COMBO.get(stat, stat)
    if not stat and leg.get("lg") in ("nba", "ncaab", "ncaaw", "wnba"):
        stat = NBA_MARKET.get(leg.get("market"), "")
    # Dec 12 audit D: "De'Aaron Fox: under 1.5 Threes Made" (side "under", no line_text) was graded as an
    # over -- 1 three read LOST although the under won. Any of the under forms counts (prop_hits.is_under).
    import prop_hits
    under = (str(leg.get("line_text") or "").strip().lower().startswith("u") or leg.get("side") == "under"
             or prop_hits.is_under(leg))
    if kind == "prop" and leg.get("lg") == "nhl":
        st = stat if stat in NHL_KEYS else NHL_MARKET.get(leg.get("market"), "")
        got = nhl_stat(summ, leg.get("player"), st)
        if got is None:
            return f"{NO_STAT} ({status})" if final else f"not in box score ({status})"
        n, toi = got
        need = float(leg["line"])
        need = need if need == int(need) else int(need) + 1     # 2.5 shots = 3 or more
        word = "HIT" if n >= need else "LOST" if final else f"needs {need - n:g}"
        return f"{word}: {n} {st} in {toi} TOI{pace(n, share) if word.startswith('needs') else ''} ({status})"
    if kind == "prop" and leg.get("lg") in ("nfl", "ncaaf") and leg.get("market") in NFL_MARKET:
        n = nfl_stat(summ, leg.get("player"), leg.get("market"))
        if n is None:
            return (f"{NO_STAT} ({status})" if final else f"not in box score ({status})" if state != "pre"
                    else f"not started ({status})")
        need = float(leg["line"])
        unit = "TD" if leg.get("market") == "Anytime Touchdown Scorer" else leg.get("market").lower()
        if under:
            word = "LOST" if n > need else "WON" if final else f"{need - n:g} to spare"
            return f"{word}: {n} {unit} ({status})"
        need = need if need == int(need) else int(need) + 1
        word = "HIT" if n >= need else "LOST" if final else f"needs {need - n:g}"
        return f"{word}: {n} {unit}{pace(n, share) if word.startswith('needs') else ''} ({status})"
    if kind == "prop" and stat and all(p in KEYS for p in stat.split("+")):
        got = player_stat(summ, leg.get("player"), stat)
        if got is None:
            return f"{NO_STAT} ({status})" if final else f"not in box score ({status})"
        pts, mins = got
        need = float(leg["line"])
        unit = "pts" if stat == "PTS" else stat
        if under:
            word = "LOST" if pts > need else "WON" if final else f"{need - pts:g} to spare"
            return f"{word}: {pts} {unit} in {mins} min{pace(pts, share) if not final else ''} ({status})"
        need = need if need == int(need) else int(need) + 1     # Dec 22: 10+ saved as 9.5 read "needs 1.5" at 8
        word = "HIT" if pts >= need else "LOST" if final else f"needs {need - pts:g}"
        return f"{word}: {pts} {unit} in {mins} min{pace(pts, share) if word.startswith('needs') else ''} ({status})"
    return f"not tracked ({status})"


def fetch(lg, gid):
    url = f"https://site.api.espn.com/apis/site/v2/sports/{SPORT[lg]}/summary?event={gid}"
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def with_label_fields(L):
    """A prop leg saved with a label only ("Tyrese Maxey: 15+ Points") gets player / market /
    line from the label (prop_hits.from_label). Dec 10: every prop on the 7-leg ticket read
    "not tracked" live because those fields were missing."""
    if L.get("kind") != "prop" or (L.get("player") and L.get("market") and L.get("line") is not None):
        return L
    import prop_hits
    pl, mk, ln = prop_hits.from_label(L)
    return dict(L, player=L.get("player") or pl, market=L.get("market") or mk,
                line=L.get("line") if L.get("line") is not None else ln)


SLIP_MARKET = {"rec yds": "Receiving Yards", "receiving yards": "Receiving Yards", "rush yds": "Rushing Yards",
               "rushing yards": "Rushing Yards", "pass yds": "Passing Yards", "passing yards": "Passing Yards",
               "receptions": "Receptions", "points": "Points", "rebounds": "Rebounds", "assists": "Assists"}


def slip_leg(text, slip):
    """A leg dict from one line of a user's slip ("Eli Raridon 2+ receptions", "Rhamondre Stevenson anytime TD",
    "MIN ML"), or None. Dec 10: the user's own 13-leg SGP was saved but never tracked or graded."""
    import re
    base = dict(lg=slip.get("lg") or "nfl", id=str(slip.get("espn_id") or ""), label=text)
    m = re.match(r"^\s*(.+?)\s+anytime\s+TD\s*$", text, re.I)
    if m:
        return dict(base, kind="prop", player=m.group(1), market="Anytime Touchdown Scorer", line=1)
    m = re.match(r"^\s*(.+?)\s+(\d+(?:\.\d+)?)\+\s+(.+?)\s*$", text)
    if m and m.group(3).lower() in SLIP_MARKET:
        return dict(base, kind="prop", player=m.group(1), market=SLIP_MARKET[m.group(3).lower()], line=m.group(2))
    m = re.match(r"^\s*([A-Z]{2,4})\s+ML\s*$", text)
    if m:
        return dict(base, kind="ml", team=m.group(1))
    return None


def slips(folder):
    """{file name: [leg dicts]} for the user's own slips saved in the slate folder (user_slip*.json)."""
    out = {}
    for p in sorted(glob.glob(os.path.join(folder, "user_slip*.json"))):
        try:
            with open(p) as f:
                d = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(d, list):
            # Dec 20 hourly: user_slip_combo.json saved as a plain list of leg dicts (as Dec 16 / 17 were)
            # crashed the whole live view ('list' object has no attribute 'get'); its legs are already structured
            out[os.path.basename(p)] = [L for L in d if isinstance(L, dict)]
            continue
        out[os.path.basename(p)] = [x for x in (slip_leg(t, d) for t in d.get("legs") or []) if x]
    return out


def _slip_files(folder):
    """The current same-game slip (sgp_long*, newest _vN only). Dec 12: ticket_lines listed the slip but legs()
    read only ticket_script*, so the slip always printed '0 in, 0 out, 4 to go' whatever the game did."""
    try:
        import publish_scripts as P
        # Dec 20 hourly: slip C (combo_c*) was counted in the summary lines but its legs were never listed
        return [os.path.join(folder, n) for n in P.current(folder) if n.startswith(("sgp", "combo_c"))]
    except Exception:
        return []


def _extra_tickets(folder):
    """Other sent tickets in the folder (ticket_td8.json, ticket_td.json ...). Dec 13 audit D: the user's 8-leg
    anytime-TD ticket was saved as ticket_td8.json and live_legs printed 'no legs found' for the slate."""
    return [p for p in sorted(glob.glob(os.path.join(folder, "ticket_*.json")))
            if not os.path.basename(p).startswith("ticket_script")]


def legs(folder):
    seen, out = set(), []
    for p in (sorted(glob.glob(os.path.join(folder, "ticket_script*.json"))) + _slip_files(folder)
              + _extra_tickets(folder)):
        try:
            with open(p) as f:
                rows = json.load(f)
        except (OSError, ValueError):
            continue
        for L in rows:
            L = with_label_fields(L)
            key = leg_key(L)
            if key and key not in seen and L.get("lg") in SPORT:
                seen.add(key)
                out.append(L)
    for rows in slips(folder).values():
        for L in rows:
            key = leg_key(L)
            if key and key not in seen and L.get("lg") in SPORT:
                seen.add(key)
                out.append(L)
    return out


def leg_key(L):
    """One bet however it was labelled: a team leg by game + kind + team (+ side/line), a prop by game + player +
    market + line; else the label without its price. Dec 8: v2 renamed "Nebraska Cornhuskers ML" to "Nebraska ML"
    for Gambly and the same bet was listed twice."""
    k = L.get("kind")
    if L.get("id") and k in ("ml", "spread", "team_over", "team_under", "over", "under", "total") and (L.get("team") or k in ("over", "under", "total")):
        return (L.get("lg"), str(L["id"]), k, L.get("team"), L.get("side"), str(L.get("line") or ""))
    if L.get("id") and k == "prop" and L.get("player"):
        return (L.get("lg"), str(L["id"]), L.get("player"), L.get("market") or L.get("stat"), str(L.get("line_text") or L.get("line")))
    return (L.get("label") or "").rsplit(" ", 1)[0]


def tally(states):
    """'3 in, 1 out, 7 to go' from leg_state lines: WON/HIT count in, LOST out."""
    won = sum(s.startswith(("WON", "HIT")) for s in states)
    lost = sum(s.startswith("LOST") for s in states)
    chk = sum(s.startswith("CHECK") for s in states)
    dead = sum(s.startswith("feed failed") for s in states)   # Dec 22: a dead feed read as "to go"
    behind = sum(s.startswith(("trailing", "not covering")) for s in states)   # Dec 22: --brief hid 3 ML legs all behind
    return (f"{won} in, {lost} out, {len(states) - won - lost - chk - dead} to go" + (f" ({behind} behind)" if behind else "")
            + (f", {chk} to check (no stat line)" if chk else "")
            + (f", {dead} unknown (feed failed -- re-run)" if dead else "")
            + (" -- ticket is dead" if lost else ""))


def lost_names(rows, states):
    """' (lost: A, B)' naming the legs that killed a ticket, '' when none lost (Dec 21: 'ticket is dead'
    did not say which of 12 legs did it)."""
    bad = [(L.get("label") or L.get("player") or "?").rsplit(" -", 1)[0] for L, s in zip(rows, states) if s.startswith("LOST")]
    return f" (lost: {', '.join(bad)})" if bad else ""


def ticket_lines(folder, state_of):
    """One line per saved script ticket: its name and tally(). The newest version of each ticket comes
    first; a ticket a later _vN replaced is marked "(replaced)" and listed after (Dec 6: seven files for
    four tickets, the old 1 PM and combined tickets read like live ones; the user may still hold one)."""
    import publish_scripts as P
    now = P.current(folder)
    rest = [os.path.basename(p) for p in sorted(glob.glob(os.path.join(folder, "ticket_script*.json")))]
    out = []
    for name in now + [n for n in rest if n not in now]:
        p = os.path.join(folder, name)
        try:
            with open(p) as f:
                rows = json.load(f)
        except (OSError, ValueError):
            continue
        st = [state_of.get(leg_key(with_label_fields(L)), "") for L in rows]
        out.append(f"{name}{'' if name in now else ' (replaced)'}: {tally(st)}{lost_names(rows, st)}")
    for name, rows in slips(folder).items():
        out.append(f"{name} (user's slip): {tally([state_of.get(leg_key(L), '') for L in rows])}")
    return out


def main(argv, get=fetch):
    if len(argv) < 2:
        print(__doc__)
        return 2
    brief = "--brief" in argv                    # tallies only, no line per leg (Dec 21: 40 leg lines hid the 3 tallies)
    argv = [a for a in argv if a != "--brief"]
    folder = argv[1]
    if os.path.isfile(folder):                   # Dec 9 audit D: a ticket file printed nothing at all
        folder = os.path.dirname(folder) or "."
    found = legs(folder)
    if not found:
        print(f"no ticket_script*.json legs found in {folder}")
        return 1
    argv = [argv[0], folder] + argv[2:]
    cache, state_of = {}, {}
    for L in found:
        k = (L["lg"], str(L["id"]))
        try:
            cache.setdefault(k, get(*k))
            s = leg_state(L, cache[k])
        except Exception as e:                    # one dead feed: say so, keep going
            s = f"feed failed ({type(e).__name__})"
        state_of[leg_key(L)] = s
        if not brief:
            print(f"{L['label']}: {s}")
    if not brief:
        print()
    for line in ticket_lines(argv[1], state_of):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
