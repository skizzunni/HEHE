#!/usr/bin/env python3
"""How often a player has cleared a prop line this season, from his ESPN game log.

Before a player prop goes on a script (LESSONS rules 10, 14, 17): the season
and last-10 hit rate at the exact line, plus the price's no-vig-free implied
chance, so a "1+ point -210" is checked against what the player actually does.
Works for any ESPN league with a game log (nhl, nba, nfl, college).

    python3 tools/prop_hits.py nhl "Quinn Hughes" points 1 -210
    python3 tools/prop_hits.py nba "Jayson Tatum" points 25.5 -102 --under
    python3 tools/prop_hits.py nhl "Jason Robertson" shotsTotal 3 -215
    python3 tools/prop_hits.py nba "Nikola Jokic" points+totalRebounds+assists 45.5 -120
    python3 tools/prop_hits.py --ticket work/slate_dec05/ticket_script.json   # every prop leg

The stat is an ESPN game-log name (points, goals, assists, shotsTotal for NHL;
points, totalRebounds, assists, threePointFieldGoalsMade-... for NBA). A line
with .5 is "over the line"; a whole number N is "N or more" (FanDuel's 1+/3+).
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request

SPORT = {"nhl": "hockey/nhl", "nba": "basketball/nba", "nfl": "football/nfl",
         "ncaab": "basketball/mens-college-basketball", "ncaaf": "football/college-football"}
LEAGUE = {"nhl": "nhl", "nba": "nba", "nfl": "nfl", "ncaab": "mens-college-basketball",
          "ncaaf": "college-football"}


def _get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def find(lg, name, get=_get):
    q = urllib.parse.quote(name)
    d = get(f"https://site.web.api.espn.com/apis/common/v3/search?query={q}&limit=10&type=player")
    for x in d.get("items") or []:
        if x.get("league") == LEAGUE[lg] and x.get("displayName", "").lower() == name.lower():
            return x["id"]
    for x in d.get("items") or []:
        if x.get("league") == LEAGUE[lg]:
            return x["id"]
    return None


MARKET = {
    "nhl": {"Points": "points", "Goals": "goals", "Assists": "assists", "Shots on Goal": "shotsTotal"},
    "nba": {"Points": "points", "Rebounds": "totalRebounds", "Assists": "assists",
            "Pts + Reb + Ast": "points+totalRebounds+assists", "Pts + Ast": "points+assists",
            "Pts + Reb": "points+totalRebounds", "Reb + Ast": "totalRebounds+assists",
            "Threes Made": "threePointFieldGoalsMade-threePointFieldGoalsAttempted"},
    # Dec 6 audit C: 12 NFL games on the slate and NFL props were checked by hand only -- the ESPN
    # NFL game log carries these columns (receivers lack the passing ones: a QB line reads passing)
    "nfl": {"Passing Yards": "passingYards", "Passing Touchdowns": "passingTouchdowns",
            "Rushing Yards": "rushingYards", "Rushing Attempts": "rushingAttempts",
            "Receiving Yards": "receivingYards", "Receptions": "receptions",
            "Rushing + Receiving Yards": "rushingYards+receivingYards",
            # Dec 3: Corum anytime TD -115 lost with no game-log check behind it
            "Anytime Touchdown Scorer": "rushingTouchdowns+receivingTouchdowns"},
}


def values(log, stat):
    """[(date, value)] newest first for the regular season, from a gamelog payload.
    stat may be a sum of game-log names: "points+totalRebounds+assists"."""
    names = log.get("names") or []
    parts = stat.split("+")
    for x in parts:
        if x not in names:
            raise KeyError(f"{x} not in {names}")
    if len(parts) > 1:
        cols = [values(log, x) for x in parts]
        return [(c[0][0], sum(v for _, v in c)) for c in zip(*cols)]
    i = names.index(stat)
    ev = log.get("events") or {}
    out = []
    for st in log.get("seasonTypes") or []:
        if "Regular" not in str(st.get("displayName")):
            continue
        for c in st.get("categories") or []:
            for e in c.get("events") or []:
                v = str((e.get("stats") or [None] * (i + 1))[i]).split("-")[0]
                try:
                    out.append(((ev.get(e["eventId"]) or {}).get("gameDate", "")[:10], float(v)))
                except ValueError:
                    pass
    return sorted(out, reverse=True)


THREES = "threePointFieldGoalsMade-threePointFieldGoalsAttempted"
THREES_NOTE = "his last-10 attempts at his season 3P%"


def attempt_model(log, line, last=10):
    """Chance of at least `line` threes from his last-10 attempt counts at his season 3P% (binomial per
    game, averaged), or None. Dec 6 post-mortem: VanVleet 2+ threes -330 read "9/10" in the log, but on
    ~6 attempts at 40% the model gave 77%, the price exactly -- no room; he went 1 for 6. Information
    only until a board study validates it as a gate."""
    from math import comb
    names = log.get("names") or []
    if THREES not in names:
        return None
    i = names.index(THREES)
    rows = []
    for st in log.get("seasonTypes") or []:
        if "Regular" not in str(st.get("displayName")):
            continue
        for c in st.get("categories") or []:
            for e in c.get("events") or []:
                try:
                    mk, at = (int(x) for x in str((e.get("stats") or [])[i]).split("-"))
                    rows.append((((log.get("events") or {}).get(e["eventId"]) or {}).get("gameDate", ""), mk, at))
                except (ValueError, IndexError, TypeError):
                    pass
    rows.sort(reverse=True)
    made, att = sum(r[1] for r in rows), sum(r[2] for r in rows)
    if not rows or not att:
        return None
    p, k = made / att, int(-(-float(line) // 1))
    probs = [1 - sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(min(k, n + 1))) if n >= k else 0.0
             for _, _, n in rows[:last]]
    return sum(probs) / len(probs)


def implied(price):
    p = float(str(price).replace("+", ""))
    return 100 / (p + 100) if p > 0 else -p / (-p + 100)


def hits(vals, line, under=False):
    """(hit, n) for vals against line: x.5 is over/under; whole N is N or more (under: N-1 or fewer)."""
    if float(line) == int(float(line)):
        ok = (lambda v: v < line) if under else (lambda v: v >= line)
    else:
        ok = (lambda v: v < line) if under else (lambda v: v > line)
    return sum(ok(v) for v in vals), len(vals)


def report(lg, name, stat, line, price=None, under=False, get=_get, floor=False):
    pid = find(lg, name, get)
    if not pid:
        return f"{name}: not found in ESPN {lg}"
    log = get(f"https://site.web.api.espn.com/apis/common/v3/sports/{SPORT[lg]}/athletes/{pid}/gamelog")
    vals = [v for _, v in values(log, stat)]
    cameo = 0
    if lg == "nfl" and stat.startswith(("passing", "completions")):
        # Dec 14 MNF: Mason Rudolph u184.5 passing yards 'cleared' 7 of 8 -- six of those were backup games with
        # 0-2 yards; in his starts he threw 286 and 142. A QB's passing line is read from games he really played
        # (10+ attempts); the rest are left out and named
        try:
            att = dict(values(log, "passingAttempts"))
            full = [(d, v) for d, v in values(log, stat) if att.get(d, 0) >= 10]
            cameo = len(vals) - len(full)
            vals = [v for _, v in full]
        except KeyError:
            pass
    if not vals:
        return f"{name}: no games this season" + (f" with 10+ pass attempts ({cameo} cameo games left out)" if cameo else "")
    line = float(line)
    side = "under" if under else ("over" if line != int(line) else "at least")
    h, n = hits(vals, line, under)
    h10, n10 = hits(vals[:10], line, under)
    s = f"{name} {stat} {side} {line:g}: season {h}/{n} ({h / n:.0%}), last 10 {h10}/{n10} ({h10 / n10:.0%}), avg {sum(vals) / n:.1f}"
    if cameo:
        s += f" (QB games with 10+ attempts only: {cameo} cameo games left out)"
    if price is not None:
        s += f"; price {price} implies {implied(price):.0%}"
        if h10 / n10 < implied(price):            # Dec 4: Maxey 4/10 at 56%, Okongwu 5/10 at 53% -- both lost
            s += " -- SHORT: last 10 below the price"
        elif stat == "shotsTotal" and not under and h10 / n10 < implied(price) + 0.10:
            s += " -- THIN: shots overs run short of their price (LESSONS rule 18), needs last 10 10+ points above it"
        elif lg == "nba" and stat == "points" and not under and h10 / n10 < implied(price) + 0.10:
            # rule 24 (Dec 6): 9 of the scripts' 16 NBA points-over losses missed by 3 or fewer
            s += " -- THIN: NBA points overs need last 10 10+ points above the price (LESSONS rule 24)"
        elif lg == "nfl" and stat == "receivingYards" and not under and h10 / n10 < implied(price) + 0.10:
            # rule 27: NFL receiving-yards overs at -150 to -400 ran short of their price in both halves
            s += " -- THIN: NFL receiving-yards overs run short of their price (LESSONS rule 27), needs last 10 10+ points above it"
        elif lg == "nba" and stat == "assists" and not under and h10 / n10 < implied(price) + 0.10:
            # rule 27 (Dec 6 board audit): NBA assists overs priced -150 to -400 hit 71% then 71%
            # against 77% then 78% implied, short in both date halves
            s += " -- THIN: NBA assists overs run short of their price (LESSONS rule 27), needs last 10 10+ points above it"
        if under and implied(price) <= h10 / n10 < implied(price) + 0.10:
            # Dec 16 audit E: slip B's Cissoko u8.5 (6/10 at 58%) and Clingan u15.5 P+A (7/10 at 57%) cleared every
            # check and lost by half a point. A note, not a flag: no under study has a last-10 field to validate on
            s += " (note: an under within 10 points of its price -- the first leg to cut on a slip; not yet validated)"
        if (lg == "nfl" and "Touchdowns" in stat and not under and line < 1 and implied(price) >= 0.40
                and h / n < implied(price)):
            # Dec 13 hourly (data/td_history.json, 254 graded anytime TDs at 40%+ implied, split Nov 8): a scorer
            # whose season TD rate sat under the price hit 20/45 then 26/59 (44% / 44% vs 51% / 52%) -- short
            # both halves; at or above it ran level (28/52 then 39/73)
            s += f" -- TD RATE UNDER PRICE: scored in {h / n:.0%} of games vs {implied(price):.0%} implied (Dec 13 study)"
    if price is not None and n < SMALL:
        # rule 29 (Dec 6: McCarthy U1.5 TDs "7/7" at -265 threw 2): a short log can't show room over the price
        s += f" -- SMALL SAMPLE: {n} games in his log, a check needs {SMALL}+ (LESSONS rule 29)"
    if stat == THREES and not under and price is not None:
        m = attempt_model(log, line)
        if m is not None:
            s += f"; shot model {m:.0%} ({THREES_NOTE})"
            if m <= implied(price):
                # build check (e), Dec 6 post-mortem: VanVleet 2+ -330 read 9/10 in the log but the model
                # said 77% against 77% implied -- no room -- and he went 1 for 6
                s += " -- NO MODEL ROOM: the shot model is not above the price (build check e)"
    # Dec 11 audit D: a floor leg saved without its price skipped this check, so the sent Dec 10 ticket's
    # Cousins 200+ (season 86%) and Jefferson 40+ (83%) read "every prop leg clears" -- floor is a log test
    if not under and (price is not None or floor) and n >= 10:
        # Dec 8 cushion rule (README, tools/cushion_study.py): at -186..-400, props whose line sat above the
        # player's bad night (2nd-lowest of the last 10) or that his season cleared under 90% of the time won
        # 461/646, short of their price in both date halves; legs with the cushion ran level with it
        need = line if line == int(line) else int(line) + 1
        bad = sorted(vals[:10])[1]
        s += f"; bad night (2nd-lowest of last 10) {bad:g}"
        if sorted(vals[:10])[0] >= need and h / n >= 0.95:
            # rule 39 (Dec 11): rank these first -- the stricter cut (lowest of last 10, season 95%+) was ahead of
            # its price in both date halves on a small sample (3/3 then 11/14, README cushion re-run); not an edge yet
            s += "; STRICT FLOOR (lowest of last 10 clears, season 95%+)"
        if bad == need and h / n >= 0.90 and sorted(vals[:10])[0] < need:
            # Dec 13 audit E (Maxey 4+ ast -320, bad night 4, had 2): cushion passes whose line sits exactly on
            # the bad night ran short of their price in both halves (30/41 vs 31.7 exp, 26/35 vs 27.3)
            s += f"; AT THE EDGE: his bad night is exactly the line ({need:g}), no spare (Dec 13 audit)"
        if bad < need or h / n < 0.90:
            s += (f" -- NO CUSHION: the line needs {need:g}, his bad night is {bad:g} and his season clears it "
                  f"{h / n:.0%} (needs 90%+, Dec 8 cushion rule)")
    # "at least X" is "over X - 0.5": Dec 7 audit A -- a whole-number line was never checked against his
    # average (an "at least 25" from a 23-point scorer passed silently)
    if not under and sum(vals) / n < (line if line != int(line) else line - 0.5):
        # the mirror of the under check: an over above his own season average leans on a hot streak
        s += " -- AVG BELOW LINE: his season average is under this over's line"
    if under and sum(vals) / n >= line:
        # Dec 5: Tatum Under 25.5 (season avg 25.9) rode a cold-shooting stretch; he went 4-6 from
        # three for 27. An under below his own average needs more than a slump
        s += " -- AVG ABOVE LINE: his season average is over this under's line"
    if under and len(vals) >= 3 and all(v >= line for v in vals[:2]):
        # Dec 14 MNF: Jakobi Meyers u4.5 receptions read 8 of 12 under, but his last two games (9 and 6, both
        # with the new starting QB) went over -- a role change the season count hides. Information, not a
        # gate flag: not validated as a pick rule
        s += f" (note: his last 2 games both went over this line -- {int(vals[0])}, {int(vals[1])}; role or QB change? check)"
    return s


def is_under(L):
    """An under leg: "under" in the label, line_text "u2.5", or a label "Name: u2.5 ..." (candidates.py's form).
    Dec 8: the gate read "Derrick White: u2.5 Threes Made" as an over and failed it on over checks."""
    lab = str(L.get("label") or "").lower()
    return ("under" in lab or str(L.get("line_text") or "").strip().lower().startswith("u")
            or bool(re.search(r":\s*u\d", lab)))


def from_label(L):
    """(player, market, line) from a label such as "Tyrese Maxey: 15+ Points" or
    "Hunter Henry: 20+ Receiving Yards" when the leg carries no player/market/line fields."""
    m = re.match(r"\s*([^:]+):\s*(u?)(\d+(?:\.\d+)?)\+?\s+(.+?)\s*(?:[+-]\d{3,4})?\s*(?:\([^)]*\))?\s*$",
                 str(L.get("label") or ""))
    if not m:
        return None, None, None
    mk = m.group(4).strip()
    known = {k.lower(): k for k in MARKET.get(L.get("lg")) or {}}
    return m.group(1).strip(), known.get(mk.lower(), mk), m.group(3)


def legs_of(d):
    """The leg list of a saved ticket: a plain list, or {"legs": [...]}.
    Dec 14 build: a ticket saved as {"legs": [...]} crashed send_gate, ticket_rules and prop_hits
    with AttributeError ('str' object has no attribute 'get') -- every reader now takes both."""
    if isinstance(d, dict) and isinstance(d.get("legs"), list):
        return d["legs"]
    return d


def ticket(path, get=_get):
    """report() for every player prop on a saved ticket (nhl/nba/nfl markets in MARKET).
    Dec 10: a ticket written with labels only ("Tyrese Maxey: 15+ Points") was skipped leg by
    leg and the gate said every prop cleared -- labels are now read, and a prop leg that
    still cannot be read is a flag, never a silent pass."""
    with open(path) as f:
        legs = legs_of(json.load(f))
    out = []
    for L in legs:
        if L.get("kind") != "prop":
            continue
        if not (L.get("player") and L.get("market") and L.get("line") is not None):
            pl, mk, ln = from_label(L)
            L = dict(L, player=L.get("player") or pl, market=L.get("market") or mk,
                     line=L.get("line") if L.get("line") is not None else ln)
        stat = (MARKET.get(L.get("lg")) or {}).get(L.get("market"))
        if not stat or not L.get("player") or L.get("line") is None:
            out.append(f"{L.get('label')}: not found (market or line not read)")
            continue
        under = is_under(L)
        try:
            out.append(report(L["lg"], L["player"], stat, L["line"], L.get("price"), under, get,
                              floor=L.get("floor") is True or os.path.basename(path).startswith("ticket_script")))
        except Exception as e:                    # one dead feed: say so, keep going
            out.append(f"{L['player']}: check failed ({type(e).__name__})")
    return out


SMALL = 8          # rule 29: fewer games than this is not a check
FLAGS = (" -- SHORT", " -- NO CUSHION", " -- NO MODEL ROOM", " -- SMALL SAMPLE", " -- THIN", " -- AVG ", ": check failed", ": not found", ": no games")


def flagged(lines):
    """The report lines that should stop a leg: a flag, or a player the log could not be read for."""
    return [x for x in lines if any(f in x for f in FLAGS)]


def send_lines(lines):
    """'Tyrese Maxey 15+ points: 23 of 24 this season, 9 of last 10' from report lines -- the count the
    user is sent per leg (Dec 10: counts were typed by hand into the send)."""
    out = []
    for x in lines:
        m = re.match(r"(.+?) (\w+) (at least|over|under) ([\d.]+): season (\d+)/(\d+) \(\d+%\), last 10 (\d+)/(\d+)", x)
        if not m:
            continue
        name, stat, side, line, h, n, h10, n10 = m.groups()
        ln = f"{float(line):g}+" if side == "at least" else f"{side} {float(line):g}"
        out.append(f"{name} {ln} {stat}: {h} of {n} this season, {h10} of last {n10}"
                   + (" (strict floor)" if "STRICT FLOOR" in x else ""))
    return out


def main(argv):
    if "--ticket" in argv:
        lines = ticket(argv[argv.index("--ticket") + 1])
        for line in lines:
            print(line)
        bad = flagged(lines)
        # Dec 6 audit D: the flags were text only and the command exited 0 either way, so a
        # build gating on the exit code passed Tatum's and Jerome's AVG ABOVE LINE unders
        print(f"{len(bad)} prop leg(s) flagged -- swap or drop before sending" if bad else "every prop leg clears its game log")
        st = sum("STRICT FLOOR" in x for x in lines)
        print(f"strict floor: {st} of {len(lines)} prop leg(s)")
        if not bad:
            # the season count the send message carries per leg ("22 of 23"), straight from the log
            for x in send_lines(lines):
                print("send: " + x)
        return 1 if bad else 0
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) < 4:
        print(__doc__)
        return 2
    lg, name, stat, line = args[:4]
    print(report(lg, name, stat, line, args[4] if len(args) > 4 else None, "--under" in argv))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
