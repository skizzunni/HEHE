"""One-game script ticket: correlated overs from one game, like the user's
Dec 1 CAR @ TB combo (7 legs, both teams' backs, QB and receivers all over
their numbers -- it cashed 111x when the game went 14.5 over its total).

User, 2026-12-01: "I need stuff like this to hit ... Get it done".

How the game is picked: per league, the game with the highest posted total
(the book's own biggest-scoring game). NFL first, then NBA, then NHL.
2026-12-01 backtest (README): the first rule -- our price-blind total
furthest above the posted total -- picked games that went OVER only 31 of
85 times this season (NBA 9/28, NFL 12/29, NHL 10/28) against 42.8 at each
league's base rate (z -2.56); the highest posted total went over 44/85
(z +0.27). The gap rule is dropped.

How the legs are picked: the game's main players (ranked by their biggest
milestone line in the league's main market), one leg each, in that market,
at the FanDuel milestone priced closest to -150 (between -300 and +120). All
legs need the same thing -- points, yards, shots -- so they win together when
the game runs hot. Information only; the stake is the user's call.

  python3 tools/script_ticket.py [today|YYYY-MM-DD] [--legs 7] [--pra] [--save work/slate_x/ticket_script.json]
"""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]

MAIN = {"nba": ("Points",), "nhl": ("Shots on Goal",),
        "nfl": ("Passing Yards", "Rushing Yards", "Receiving Yards")}
ORDER = ("nfl", "nba", "nhl")
# 2026-12-02, user: "Keep around the same earnings but I just need better selections" -- Dec 1's
# points-only legs died when IND @ CLE's bigs went cold (Allen 9, Zubac 5). --pra builds the NBA
# ticket on Pts + Reb + Ast instead, so boards and assists count too. A trial, tracked beside the
# points ticket (forward_check --script); not yet shown better.
PRA = {"nba": ("Pts + Reb + Ast",)}
TARGET, LO, HI = -150, -300, 120
MIN_LEGS = 5
BIG = 100


def _price(p):
    try:
        return int(str(p.get("price")).replace("+", ""))
    except (TypeError, ValueError):
        return None


def _num(line):
    try:
        return float(str(line).rstrip("+"))
    except ValueError:
        return None


def hot_game(rows):
    """The slate row with the highest posted total, by league in ORDER; None
    when no row has one. (Not our blind-total gap: see the module note.)"""
    for lg in ORDER:
        cand = [r for r in rows if r.get("lg") == lg and r.get("total") is not None]
        if cand:
            return max(cand, key=lambda r: float(r["total"]))
    return None


def unpriced_note(rows, priced):
    """'Not priced yet (no player lines): 9 nba games' -- slate games in ORDER
    leagues that FanDuel has no usable player lines for yet, so neither the
    one-game script nor the all-games ticket could use them. '' when none.
    2026-12-03: at 3 AM ET only KC @ LAR had props; the 8:05 build must say
    when the all-games ticket is missing a league so it is rebuilt later."""
    ids = {id(r) for r in priced}
    miss = {}
    for r in rows:
        if r.get("lg") in ORDER and id(r) not in ids:
            miss[r["lg"]] = miss.get(r["lg"], 0) + 1
    if not miss:
        return ""
    return ("Not priced yet (no player lines): " + ", ".join(f"{n} {lg} game{'s' * (n > 1)}" for lg, n in miss.items())
            + " -- rebuild the all-games ticket once they post.")


OFF = ("Out", "Doubtful", "Questionable")
ROSTER = "https://site.api.espn.com/apis/site/v2/sports/{}/teams/{}/roster"


def slate_roster(rows, get=None):
    return set(slate_teams(rows, get))


def team_split(legs, teams):
    """'Legs per team: LAR 4, KC 5' from {normalised name: team}; '' when no leg's
    team is known. 2026-12-03: KC 17 LAR 10 -- three of the four misses (Stafford,
    Mumpfield, Corum TD) needed the same Rams offense; the build says how many legs
    ride on each side (README: script legs vs the game total, caution)."""
    import props_ledger as PL
    count = {}
    for p in legs or []:
        name = p.get("player") or str(p.get("label", "")).split(":")[0]
        team = teams.get(PL.norm_name(name))
        if team:
            count[team] = count.get(team, 0) + 1
    if not count:
        return ""
    return "Legs per team: " + ", ".join(f"{k} {v}" for k, v in sorted(count.items(), key=lambda kv: -kv[1]))


def tag_teams(legs, teams):
    """Saved legs with each player's team added (publish_scripts shows the split
    on the Scripts tab). Legs whose team is unknown are left as they are."""
    import props_ledger as PL
    for p in legs:
        team = teams.get(PL.norm_name(p.get("player") or str(p.get("label", "")).split(":")[0]))
        if team:
            p["team"] = team
    return legs


def slate_teams(rows, get=None):
    """{normalised name} of every player on the current ESPN roster of each team
    on the slate; empty when nothing could be read (then no one is dropped).
    2026-12-03, user: "dont bs the picks" -- a leg on a player who was traded or
    released would be dead before tip; a by-hand check of KC @ LAR found all 8
    on their rosters, and this does it for every game, every day."""
    import grade_picks as G
    import props_ledger as PL
    import urllib.request
    fetch = get or (lambda u: json.load(urllib.request.urlopen(u, timeout=30)))
    out = {}
    for r in rows:
        try:
            lg, gid = r["lg"], str(r["id"]).split(":")[-1]
            comp = fetch(G.SUMMARY.format(G.SPORT[lg], gid))["header"]["competitions"][0]["competitors"]
            for c in comp:
                ro = fetch(ROSTER.format(G.SPORT[lg], c["team"]["id"]))
                groups = ro.get("athletes") or []
                items = [a for g in groups for a in (g.get("items") or [])] if groups and isinstance(groups[0], dict) and "items" in groups[0] else groups
                abbr = c["team"].get("abbreviation") or c["team"].get("displayName") or "?"
                out.update({PL.norm_name(a["displayName"]): abbr for a in items if a.get("displayName")})
        except Exception:
            continue
    return out


def with_roster(status_fn, roster):
    """status_fn that also calls anyone off tonight's rosters 'Out' (left off the
    ticket). An empty roster set changes nothing."""
    if not roster:
        return status_fn
    import props_ledger as PL

    def fn(name):
        if PL.norm_name(name) not in roster:
            return "Out"
        return status_fn(name) if status_fn else None
    return fn


def legs_for(game, lg, n=7, target=TARGET, lo=LO, hi=HI, status_fn=None, markets=None):
    """[prop] -- one milestone over per main player, nearest -150. Players
    listed Out / Doubtful / Questionable (status_fn: name -> status) are left
    off: 2026-11-30 nine legs voided on players who did not play, and one
    scratch costs a 7-leg one-game ticket a leg it was built around."""
    def ok(name):
        try:
            return not status_fn or status_fn(name) not in OFF
        except Exception:
            return True
    props = [p for p in game.get("props") or [] if p.get("market") in (markets or MAIN).get(lg, ())
             and str(p.get("line", "")).endswith("+") and _price(p) is not None and ok(p.get("name"))]
    size = {}
    for p in props:
        size[p["name"]] = max(size.get(p["name"], 0), _num(p["line"]) or 0)
    out = []
    for name in sorted(size, key=lambda k: -size[k]):
        mine = [p for p in props if p["name"] == name and lo <= _price(p) <= hi]
        if not mine:
            continue
        # one market per player: the market of his biggest line (a QB's passing, a back's rushing)
        mk = max(mine, key=lambda p: _num(p["line"]) or 0)["market"]
        best = min((p for p in mine if p["market"] == mk), key=lambda p: abs(_price(p) - target))
        out.append(best)
        if len(out) >= n:
            break
    return out


def bump_to(game, legs, goal):
    """The same players, each moved one rung up his ladder (same market, the
    next bigger line), shortest-priced first, until the ticket pays about
    `goal`x. 2026-12-01: the user's CAR @ TB combo paid 111x."""
    legs = list(legs)

    def pays(ls):
        out = 1.0
        for p in ls:
            out *= _dec(_price(p))
        return out
    for i in sorted(range(len(legs)), key=lambda k: _price(legs[k])):
        if pays(legs) >= goal:
            break
        cur = legs[i]
        up = [p for p in game.get("props") or [] if p["name"] == cur["name"] and p["market"] == cur["market"]
              and str(p.get("line", "")).endswith("+") and (_num(p["line"]) or 0) > (_num(cur["line"]) or 0)
              and _price(p) is not None]
        if up:
            legs[i] = min(up, key=lambda p: _num(p["line"]))
    return legs


SPREAD_TARGET, SPREAD_LO, SPREAD_HI, SPREAD_MAX = -200, -300, -120, 10


def spread(rows, games, goal, status_fn=None, target=SPREAD_TARGET, lo=SPREAD_LO, hi=SPREAD_HI,
           most=SPREAD_MAX, leagues=("nfl", "nba")):
    """All-games script ticket. 2026-12-03, user: "Script need to be better ...
    Consider not just one game but all games with the same or more X times".
    Dec 2's one-game ticket died on Austin Reaves (13 of 20) sitting behind
    Doncic (34): two scorers from one team share the same shots, and one cold
    game sinks every leg. Here each game gives its STAR only (the player with
    the biggest line in the league's main market), at the rung nearest -200
    (between -300 and -120 -- a shorter rung than the one-game ticket's -150),
    hottest posted total first, one leg per game; a second round takes each
    game's next star -- dropped the same night (no filler legs). NHL is left
    out: 1+ shots legs are the biggest leak in LOSSES.md (17 of 71). Stops at
    `goal`x or `most` legs. A trial, tracked beside the one-game tickets."""
    order = sorted((r for r in rows if r.get("lg") in leagues),
                   key=lambda r: (leagues.index(r["lg"]), -float(r.get("total") or 0)))
    stars = []
    for r in order:
        g = games.get(str(r.get("id")).split(":")[-1]) or {}
        ranked = legs_for(g, r["lg"], n=2, target=target, lo=lo, hi=hi, status_fn=status_fn)
        stars.append([(r, p) for p in ranked])
    # 2026-12-03, user: "dont bs the picks" -- no second-round filler: one star per
    # game, and when that falls short of `goal` the ticket ships shorter and says so
    out, pays = [], 1.0
    for cand in stars:
        if pays >= goal or len(out) >= most:
            break
        if cand:
            out.append(cand[0])
            pays *= _dec(_price(cand[0][1]))
    return out, pays


def spread_text(legs, pays, goal):
    if not legs:
        return "All-games script ticket: no priced stars on the slate."
    out = [f"All-games script ticket -- each game's star, one leg per game (pays at least the one-game ticket's {goal:.1f}x):"]
    out += [f"  {p['label']} {p['price']} ({r.get('game')})" for r, p in legs]
    out.append(f"{len(legs)} legs, pays about {pays:.1f}x as one ticket."
               + (f" Short of {goal:.1f}x: not enough games with a priced star, and no filler legs added." if pays < goal else ""))
    return "\n".join(out)


def spread_saved(legs):
    import build_ticket
    return [dict(label=f"{p['label']} {p['price']}", id=str(r["id"]).split(":")[-1], lg=r["lg"], kind="prop",
                 player=p["name"], stat=build_ticket.STAT.get(p["market"], p["market"]), market=p["market"],
                 line_text=str(p["line"]), line=_num(p["line"]), price=p["price"], **({"fd": p["fd"]} if p.get("fd") else {}))
            for r, p in legs]


def _dec(price):
    a = float(price)
    return 1 + (a / 100 if a > 0 else 100 / -a)


def ticket(game_row, game, n=7, target=TARGET, lo=LO, hi=HI, status_fn=None, markets=None):
    lg = game_row["lg"]
    legs = legs_for(game, lg, n, target, lo, hi, status_fn, markets)
    pays = 1.0
    for p in legs:
        pays *= _dec(_price(p))
    return dict(lg=lg, match=game_row.get("game"), total=game_row.get("total"),
                blind_total=game_row.get("blind_total"), start=game_row.get("start"), legs=legs, pays=pays)


def text(t):
    if not t or not t["legs"]:
        return "Script ticket: no game with enough priced milestones today."
    when = ""
    if t.get("start"):
        try:
            import build_ticket
            when = f", {build_ticket.kickoff_et(t['start'])}"
        except Exception:
            when = ""                             # 2026-12-01: the start time is extra; never sink the ticket over it
    out = [f"Script ticket -- {t['match']} ({t['lg'].upper()}{when}), the slate's highest posted total "
           f"({t['total']}); every leg needs this game to run hot:"]
    out += [f"  {p['label']} {p['price']}" for p in t["legs"]]
    out += [f"  {p['label'].split(' (')[0]}" for p in t.get("td") or []]
    out.append(f"{len(t['legs']) + len(t.get('td') or [])} legs, pays about {t['pays']:.1f}x as one ticket.")
    return "\n".join(out)


def with_td(t, td):
    """Add anytime-TD legs (td_fallback.legs format) to an NFL script ticket:
    the user's Dec 1 CAR @ TB 111x had both backs to score. Multiplies them
    into the payout; legs without a usable price are left off."""
    keep = []
    for L in td or []:
        try:
            t["pays"] *= _dec(int(str(L["price"]).replace("+", "")))
            keep.append(L)
        except (KeyError, TypeError, ValueError):
            continue
    t["td"] = keep
    return t


def saved_legs(t, gid):
    """grade_picks' file format."""
    import build_ticket
    return list(t.get("td") or []) + [dict(label=f"{p['label']} {p['price']}", id=str(gid).split(":")[-1], lg=t["lg"], kind="prop",
                 player=p["name"], stat=build_ticket.STAT.get(p["market"], p["market"]), market=p["market"],
                 line_text=str(p["line"]), line=_num(p["line"]), price=p["price"], **({"fd": p["fd"]} if p.get("fd") else {}))
            for p in t["legs"]]


def record_text(run=None):
    """The script tickets' record so far, from forward_check --script (2026-12-02:
    the user sees each new ticket next to how the last ones did). '' when the
    check cannot run -- the ticket never waits on it."""
    import subprocess
    try:
        out = (run or (lambda: subprocess.run([sys.executable, os.path.join(HERE, "forward_check.py"), "--script"],
                                              capture_output=True, text=True, timeout=300).stdout))()
    except Exception:
        return ""
    lines = out.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("script tickets cashed:"):
            rows = [r for r in lines[i + 1:] if r.startswith("  ")]
            return "\n".join(["Script tickets so far -- " + ln.split(": ", 1)[1]] + rows)
    return ""


def main(argv):
    import build_ticket
    import both_sides
    import slate_sheet
    args = [a for a in argv[1:] if not a.startswith("--")]
    day = dt.date.today().isoformat() if not args or args[0] == "today" else args[0]
    n = int(argv[argv.index("--legs") + 1]) if "--legs" in argv else 7
    rows = both_sides.not_started(slate_sheet.main(day))
    games = {str(g["id"]).split(":")[-1]: g for g in build_ticket._fd_props(rows)}
    try:
        status_fn = build_ticket._report_status(day)
    except Exception as ex:                       # the ticket still builds, and says so
        status_fn = None
        print(f"(injury report unavailable: {type(ex).__name__} -- check every player before betting)")
    teams = slate_teams(rows)
    roster = set(teams)
    if not roster:
        print("(team rosters unavailable -- check every player is still on his team before betting)")
    status_fn = with_roster(status_fn, roster)
    # only games FanDuel has priced (Dec 1: LAC @ PHX had the biggest gap but no props yet), counted
    # AFTER the injury report -- a game with 5 legs before it and 3 after must not be picked
    priced = [r for r in rows if len(legs_for(games.get(str(r.get("id")).split(":")[-1]) or {}, r.get("lg"), n,
                                              status_fn=status_fn)) >= MIN_LEGS]
    priced_all = rows
    note = unpriced_note(rows, priced)
    if note:
        print(note)
    row = hot_game(priced)
    if not row:
        print("Script ticket: no priced game on the slate with a posted and a price-blind total.")
        return None
    game = games[str(row["id"]).split(":")[-1]]
    t = ticket(row, game, n, status_fn=status_fn, markets=PRA if "--pra" in argv and row["lg"] == "nba" else None)
    if row["lg"] == "nfl":
        try:
            import td_fallback
            gid = str(row["id"]).split(":")[-1]
            with_td(t, td_fallback.legs([g for g in td_fallback.main(day) if str(g["id"]).split(":")[-1] == gid], top=2))
        except Exception as ex:                   # the yards legs still print
            print(f"(anytime-TD legs unavailable: {type(ex).__name__})")
    print(text(t))
    split = team_split(list(t["legs"]) + list(t.get("td") or []), teams)
    if split:
        print(split)
    # 2026-12-01, user: "I need tickets like these everyday" -- their CAR @ TB combo paid 111x;
    # the same game and players one rung higher on each ladder (nearest -110) pays in that range
    big = dict(t, legs=bump_to(game, t["legs"], BIG))
    big["pays"] = 1.0
    for p in big["legs"]:
        big["pays"] *= _dec(_price(p))
    with_td(big, t.get("td"))                     # the TD legs ride on the big version too
    if big["legs"] and big["pays"] > t["pays"] * 1.5:
        print("\nBigger version (like your CAR @ TB 111x), same game and players, the shortest legs moved one rung up:\n" + text(big).split("\n", 1)[1])
        if "--save" in argv:
            path = argv[argv.index("--save") + 1].replace(".json", "_big.json")
            if os.path.exists(path):
                print(f"not saved: {path} already exists (saved tickets are never overwritten)")
            else:
                json.dump(tag_teams(saved_legs(big, game.get("id", row["id"])), teams), open(path, "w"), indent=1)
                print(f"saved: {path}")
    if "--save" in argv and t["legs"]:
        path = argv[argv.index("--save") + 1]
        if os.path.exists(path):
            print(f"not saved: {path} already exists (saved tickets are never overwritten)")
        else:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            json.dump(tag_teams(saved_legs(t, game.get("id", row["id"])), teams), open(path, "w"), indent=1)
            print(f"saved: {path}")
    if "--all" in argv:
        sp, sp_pays = spread(priced_all, games, max(t["pays"], 1.0), status_fn)
        print("\n" + spread_text(sp, sp_pays, t["pays"]))
        if "--save" in argv and sp:
            path = argv[argv.index("--save") + 1].replace(".json", "_all.json")
            if os.path.exists(path):
                print(f"not saved: {path} already exists (saved tickets are never overwritten)")
            else:
                json.dump(tag_teams(spread_saved(sp), teams), open(path, "w"), indent=1)
                print(f"saved: {path}")
    rec = record_text() if "--no-record" not in argv else ""
    if rec:
        print("\n" + rec)
    return t


if __name__ == "__main__":
    main(sys.argv)
