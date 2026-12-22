#!/usr/bin/env python3
"""Check a day's tickets against the hard LESSONS.md rules before anything is sent.

  rule 12  RETIRED Dec 14 (no price limits on script tickets; still applies to UFC close winners)
  rule 13  at most 2 legs from one game on anything sent to the user
  rule 15  no filler: a leg priced shorter than -400 is not a pick (user, Dec 5:
           "not pick like curry gna hit 1 3 pointer ... I'm talking ab normal fking picks")
  rule 28  RETIRED Dec 14 -- was: no leg at plus money (+100 or longer) on a script: the user asked for "the script
           that is most likely", and a plus price means the book has the leg less likely than not
  rule 23  one line per player per ticket (the higher of two lines lost 5 of 6)
  rule 32  no leg priced longer than -186 (under 65% implied): the scripts' -100 to -186 legs went 13/24
           then 7/18 against 14.2 and 10.4 implied (Dec 1-3 / Dec 4-6); -186 to -400 went 27/38 vs 27.6
  rule 33  no soccer away "or draw" favourite (board, -250 to -400: 35/52 then 84/116 vs 76% implied,
           short in both halves); a soccer leg must carry side "home"/"away" or it is flagged
  rule 34  no NBA game-total over (board Locks: 24/35 then 22/35 vs 26.3 / 26.5 stated; unders 26/29
           then 23/30 vs 21.8 / 22.7)
  rule 36  no two legs of one game (or one UFC bout) that cannot both land: each team to win, an over
           and an under that cross, a KO/submission with "goes the distance" (Dec 9 audit E)
  rule 31  no NHL shots-on-goal over: 2+ shots at -150 to -400 hit 68% then 71% against 77%
           implied (547 settled lines), and the last-10 room check of rule 18 did not save it
  same script / opposite script (checklist item 6, Dec 5 post-mortems): a game over with a player
           over in one game; a game under with a player over; an underdog spread with the other
           side's team-total under

Rule 11 (a leg the market moved 15+ cents against) needs live prices: that is
tools/price_moves.py, run by the pregame brief. One-game scripts (ticket_script_game*)
are by design all one game and are named, not blocked, by rule 13: they go out only
as the labelled one-game script, never as the main ticket.

UFC tickets on data/ufc.json (cards with a fight still to come) get rule 12 too: no
"to win" leg closer than -150.

    python3 tools/ticket_rules.py work/slate_dec05        # exits 1 when a ticket breaks a rule
"""
import collections
import glob
import json
import os
import re
import sys

PER_GAME = 2
CLOSE_ML = -150
CORE = ("nba", "nfl", "nhl", "mlb", "ncaab", "ncaaf", "wnba", "ufc", "atp", "wta", "golf", None)
MID = -186      # rule 32: a leg longer than this (under 65% implied) is off a script
FILLER = -400     # rule 15: no "Curry 1+ three" legs -- shorter than this is filler, not a pick



def is_under(L):
    """Every way an under is saved: line_text "u2.5", side "under", "under" in the label, or "Name: u2.5 ..."
    (Dec 12 audit: live_legs graded Fox "under 1.5 Threes Made" -- side "under", no line_text -- as an over;
    these checks read line_text only)."""
    lab = str(L.get("label") or "").lower()
    return (str(L.get("line_text") or "").strip().lower().startswith("u") or L.get("side") == "under"
            or "under" in lab or bool(re.search(r":\s*u\d", lab)))

def _main_line_over(L):
    """True for a FanDuel main line 'Over 22.5' (a half-point line, not an alt 'N+' rung)."""
    lt = str(L.get("line_text") or "").strip().lower()
    lab = str(L.get("label") or "")
    if lt.endswith("+") or re.search(r"\d\+", lab):
        return False
    if re.search(r"\bOver \d+\.5\b", lab) or lt.startswith("o"):
        return True
    line = L.get("line")
    return isinstance(line, float) and line != int(line) and "over" in str(L.get("side") or "").lower()


def _small_assist_line(L):
    """True for an 'Assists' (not 'Reb + Ast' / 'Pts + Ast') line at 4.5 or lower."""
    m = str(L.get("market") or "")
    lab = str(L.get("label") or "")
    if m:
        if m.strip().lower() != "assists":
            return False
    elif not re.search(r"(?<![+] )\bAssists\b", lab) or "+" in lab:
        return False
    line = L.get("line")
    if not isinstance(line, (int, float)):
        mm = re.search(r"u(\d+(?:\.\d+)?)|Under (\d+(?:\.\d+)?)", str(L.get("line_text") or "") + " " + lab)
        line = float(mm.group(1) or mm.group(2)) if mm else None
    return line is not None and line <= 4.5


def _price(p):
    try:
        return float(str(p).replace("+", ""))
    except (TypeError, ValueError):
        return None


def _kind(L):
    """over/under for a game total saved as kind "total" + side (Dec 5), else the leg's kind."""
    k = L.get("kind")
    return L["side"] if k == "total" and L.get("side") in ("over", "under") else k


def _price_line(L):
    """The spread's points from a label like "Texas Longhorns +13.5 -194" (first signed number)."""
    import re
    m = re.search(r"\s([+-]\d+(?:\.\d+)?)\s", f" {L.get('label', '')} ")
    return float(m.group(1)) if m else None


def _total_line(L):
    """The game total's number: the saved line, else "Over 140.5" / "Under 6.5" in the label."""
    import re
    if L.get("line") is not None:
        try:
            return abs(float(L["line"]))
        except (TypeError, ValueError):
            pass
    m = re.search(r"\b(?:over|under)\s+(\d+(?:\.\d+)?)", str(L.get("label") or ""), re.I)
    return float(m.group(1)) if m else None


def ufc_conflicts(card, picks_card):
    """['rule 36: ...'] for UFC link tickets whose legs on one bout cannot all land (Dec 9 audit E): two
    fighters to win, a KO/submission with 'goes the distance', a decision with 'does not go the distance',
    under 1.5 rounds with a decision or 'goes the distance'. Two legs that can both land on one bout are
    still rule 43 (Dec 10 audit A: one leg per fight). Legs are data/ufc_picks.json "Fighter:play"."""
    import ufc_tab as U
    out = []
    placed = set(picks_card.get("_placed") or ())
    bouts = card.get("bouts") or []
    for label, legs in sorted((picks_card.get("_link_legs") or {}).items()):
        if label in placed:
            continue
        per = collections.defaultdict(list)
        for x in legs:
            name, _, play = str(x).partition(":")
            b = next((b for b in bouts if U.same(b["a"]["name"], name) or U.same(b["b"]["name"], name)), None)
            if b is not None:
                me = b["a"]["name"] if U.same(b["a"]["name"], name) else b["b"]["name"]
                per[b["id"]].append((me, play or "win"))
        for bid, ps in per.items():
            wins = {n for n, pl in ps if pl in ("win", "ko", "sub", "points")}
            plays = {pl for _, pl in ps}
            bad = len(wins) > 1
            bad |= "distance" in plays and bool(plays & {"ko", "sub", "under-1.5"})
            bad |= "no-distance" in plays and "points" in plays
            bad |= "under-1.5" in plays and "points" in plays
            if bad:
                out.append(f"rule 36: {label}: legs on one bout cannot all land ({', '.join(f'{n}:{p}' for n, p in ps)})")
            elif len(ps) > 1:
                out.append(f"rule 43: {label}: one leg per fight ({', '.join(f'{n}:{p}' for n, p in ps)})")
    return out


NBA_MAX = 1


def broken(legs):
    """['rule N: ...'] for one ticket's legs."""
    out = []
    by_game = collections.Counter((L.get("lg"), str(L.get("id"))) for L in legs if L.get("id"))
    for (lg, gid), n in sorted(by_game.items()):
        if n > PER_GAME:
            names = [L.get("label", "?") for L in legs if str(L.get("id")) == gid]
            out.append(f"rule 13: {n} legs from one {lg} game ({names[0]} ...)")
    # rule 23 (Dec 6 trend study): the higher of two lines on one player ("Embiid 20+" and
    # "Embiid 25+") lost 5 of 6 on the scripts; one line per player per ticket
    players = collections.Counter(L.get("player") for L in legs if L.get("player"))
    for name, n in sorted(players.items()):
        if n > 1:
            out.append(f"rule 23: {n} lines on one player ({name}) -- keep only the lower one")
    # Dec 16 hourly (data/both_sides.json, FanDuel NBA main lines Nov 27 - Dec 3 graded, split Nov 30): assists
    # unders at 4.5 or lower won 65/136 vs 73.0 implied (-15.2u) then 75/158 vs 84.0 (-20.0u) -- short both halves
    for L in legs:
        if L.get("kind") == "prop" and L.get("lg") == "nba" and is_under(L) and _small_assist_line(L):
            out.append(f"small assists under: {L.get('label', '?')} -- NBA assists unders at 4.5 or lower ran "
                       "140/294 vs 157.0 implied, short both halves (README 2026-12-16)")
    # Dec 16 hourly (data/both_sides.json, FanDuel NBA main lines Nov 27 - Dec 3, split Nov 30): main-line player
    # OVERS at -101..-139 won 597/1282 vs 689.9 implied then 716/1446 vs 778.3 -- short both halves by 5+ points
    for L in legs:
        if L.get("kind") == "prop" and L.get("lg") == "nba" and not is_under(L) and _main_line_over(L):
            p = _price(L.get("price"))
            if p is not None and -139 <= p <= -101:
                out.append(f"main-line NBA over: {L.get('label', '?')} -- FanDuel's Over X.5 lines at -101..-139 won "
                           "1,313/2,728 vs 1,468 implied, short both halves (README 2026-12-16); take an alt 'N+' rung "
                           "with room or the under")
    # checklist item 6 (Dec 5: Cooley 1+ point and Utah-LA Over 6.5 both needed Utah to score, and
    # lost together): a game over plus a player over in the same game is one bet
    for (lg, gid), n in sorted(by_game.items()):
        g = [L for L in legs if (L.get("lg"), str(L.get("id"))) == (lg, gid)]
        kinds = {_kind(L) for L in g}
        player_over = any(L.get("kind") == "prop" and not is_under(L) for L in g)
        if "over" in kinds and player_over:
            out.append(f"same script: a game over and a player over in one {lg} game ({g[0].get('label', '?')} ...)")
        # Dec 5 post-mortem (Kent Johnson 1+ point with the CBJ@NSH under): a player over in a game we
        # call low-event bets against our own read -- take the under, not the point
        if "under" in kinds and player_over:
            out.append(f"opposite script: a game under and a player over in one {lg} game ({g[0].get('label', '?')} ...)")
        # Dec 5 post-mortem (Texas +13.5 with Georgia team total Under 28.5): the dog's points and the
        # favourite's team-total under are one assumption -- one of them per ticket
        dogs = {L.get("team") for L in g if _kind(L) == "spread" and (_price_line(L) or 0) > 0}
        unders = {L.get("team") for L in g if _kind(L) == "team_under"}
        if dogs and unders and any(u != d for u in unders for d in dogs):
            out.append(f"same script: an underdog spread and the other side's team-total under in one {lg} game "
                       f"({g[0].get('label', '?')} ...)")
        # Dec 9 audit E (rule 36): with spreads, alternates and totals on the ticket, two legs of one game
        # can need opposite results -- each team to win, or an over and an under that cannot both land
        winners = {L.get("team") or L.get("name") or L.get("label") for L in g
                   if L.get("kind") == "ml" or (_kind(L) == "spread" and (_price_line(L) or 0) < 0)}
        if len(winners) > 1:
            out.append(f"rule 36: legs need both teams to win in one {lg} game ({', '.join(sorted(map(str, winners)))})")
        overs = [_total_line(L) for L in g if _kind(L) == "over"]
        unders = [_total_line(L) for L in g if _kind(L) == "under"]
        if any(o is not None and u is not None and u <= o for o in overs for u in unders):
            out.append(f"rule 36: an over and an under in one {lg} game that cannot both land ({g[0].get('label', '?')} ...)")
    for L in legs:
        p = _price(L.get("price"))
        # rules 12 (moneyline closer than -150) and 28 (plus money) retired Dec 14 with rules 15 / 32:
        # each came from one or two losses, not a two-half study, and the user set no price limit
        if L.get("lg") == "nba" and _kind(L) == "over":
            # rule 34 (Dec 8 hourly): board Locks NBA game-total overs 24/35 then 22/35 vs 26.3 / 26.5 stated
            out.append(f"rule 34: NBA game-total over {L.get('label')} -- short of its chance in both halves; "
                       "take the under or a side")
        if (L.get("lg") == "nhl" and L.get("kind") == "prop"
                and (L.get("market") == "Shots on Goal" or L.get("stat") == "SOG"
                     or "Shots on Goal" in str(L.get("label")))
                and not is_under(L)):
            # rule 31 (Dec 6 post-mortem, Scheifele 2+ -170: 8/10 cleared rule 18's room check, 0 shots)
            out.append(f"rule 31: NHL shots-on-goal over {L.get('label')} -- off the ticket; use his points leg or leave it")
        # rule 32 (Dec 7 audit A): plus money is rule 28 and moneylines closer than -150 are rule 12
        # rules 15 / 32 (the -186..-400 price window) retired Dec 14, user: "I legit only ask u to pick winners,
        # I never gave u limitation of any kind ... All I'm asking is wins" -- a price is no longer a block;
        # every leg still needs its game case, log checks and the adversarial check
        if L.get("lg") not in CORE and "or draw" in str(L.get("label")).lower():
            side = L.get("side") or L.get("myside")
            if side == "away":
                out.append(f"rule 33: away 'or draw' favourite {L.get('label')} -- short of its price in both halves")
            elif side != "home":
                out.append(f"rule 33: soccer leg {L.get('label')} has no side saved -- save side home/away")
    # rule 49 (Dec 13 audit A): the script tickets' NBA legs won 18/38 then 14/24 against 21.5 / 17.1 implied --
    # short in both halves, as the board's NBA favourites and props are (rule 48); one NBA leg per ticket at most
    nba = [L.get("label", "?") for L in legs if L.get("lg") == "nba"]
    if len(nba) > NBA_MAX:
        out.append(f"rule 49: {len(nba)} NBA legs ({nba[0]} ...) -- the scripts' NBA legs ran short of their price in "
                   f"both halves; keep at most {NBA_MAX}")
    return out


# the bot's own board tickets (ticket.json, ticket_2x, ticket_safe*, ticket_ladder) and the user's placed
# slips (ticket_user_*) are not built by hand and are not checked here
NOT_SENT_BY_HAND = ("ticket.json", "ticket_2x.json", "ticket_safe.json", "ticket_safe_2x.json", "ticket_ladder.json")


BIG_REC = 40.0   # NFL receiving-yard milestone where the board's record ran short (on watch, Dec 9)


GAME_REASON = re.compile(r"\bwithout\b|\bout\b|\bOut\b|injur|suspend|goalie|starts?\b|back-to-back|\bb2b\b|rest|"
                         r"travel|scratch|ruled|missing|absen|last night|"
                         # Dec 20 hourly: a matchup number counts as the note itself says ("LV allows 29.3 points
                         # and 140.8 rush yards a game" was called record-only)
                         r"\ballows? \d|\d+(?:\.\d+)? (?:points|yards|rush yards|goals|shots)(?: a| per) game|team total", re.I)
STREAK = re.compile(r"\b\d+-\d+\b|\bwon \d+ of \d+|\blost \d+ of \d+|\b(?:won|lost) \d+ straight|\d+ of (?:its |their |the )?(?:last )?\d+|"
                    r"all season|this season", re.I)


# Dec 22 audit E: UTA ML -310 (Dec 21) read "...; neither team played last night; ..." -- the same shared fact
# in the negative passed rule 62
BOTH = re.compile(r"\b(?:both|neither) (?:teams?|sides?|clubs?)\b[^;.]*", re.I)


def _game_fact(why):
    """GAME_REASON on the why with 'both teams ...' clauses removed. Dec 21 audit E: NY ML -350 (Dec 18) read
    'NY 8-6 on the road; WSH 4-8 at home and 9-18 overall; both teams played last night' -- a fact shared by
    both sides favours neither, but 'last night' passed rule 42 and the moneyline check."""
    return GAME_REASON.search(BOTH.sub("", str(why or "")))


def streak_notes(legs):
    """Rule 42 (Dec 10 audit E): a game leg whose why is records / streaks with no game fact -- most of the
    12 lost game legs we sent read that way (WSH 'TEN 1-10, lost 5 straight', CIN 'won 4 of 5')."""
    return [f"note: {L.get('label')} -- rule 42: the why is a record / streak with no fact about this game "
            "(who is out, goalie, rest, a matchup number for tonight)"
            for L in legs or [] if L.get("kind") != "prop" and not L.get("player")
            and STREAK.search(str(L.get("why") or "")) and not _game_fact(L.get("why"))]


def ml_reason_notes(legs):
    """Audit A, 2026-12-10: of the 23 graded moneylines sent on script tickets, the 9 whose why named a
    concrete absence won 8 (89% vs 70% priced); the 14 that leaned on ratings / form / matchup words won
    9 (64% vs 70%). Too few to block -- a note asks for the plain game reason (who is out, goalie, rest)."""
    return [f"note: {L.get('label')} -- the why names no absence, goalie or rest; moneylines without one went "
            "9 of 14 on our tickets (with one 8 of 9)"
            for L in legs or [] if L.get("kind") == "ml" and not _game_fact(L.get("why"))]


TOTAL_KINDS = ("over", "under", "team_over", "team_under")


def total_notes(legs):
    """Audit A Dec 10, on watch: game totals and team totals on our sent tickets won 2 of 7 (Utah-LA and
    Winnipeg-Vegas overs, the Indiana / Georgia team-total unders lost) -- each needs the pace / goalie /
    weather case written out, not a season trend."""
    since = total_record()
    return [f"note: {L.get('label')} -- totals / team totals on our tickets went 2 of 7 to Dec 10{since}; write the "
            "pace, goalie or weather case for tonight" for L in legs or [] if L.get("kind") in TOTAL_KINDS]


LEG_LOG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "script_legs.json")


def total_record(path=LEG_LOG):
    """', N of M since Dec 14 (data/script_legs.json)' -- the same count from the graded-leg log, '' when it has
    none. Dec 16 hourly: the note's '2 of 7' stopped at Dec 10 while the slips kept adding totals."""
    try:
        rows = json.load(open(path))
    except (OSError, ValueError):
        return ""
    t = [r for r in rows if r.get("kind") in TOTAL_KINDS and r.get("result") in ("won", "lost")]
    if not t:
        return ""
    first = min(r.get("day", "") for r in t)
    return f", {sum(r['result'] == 'won' for r in t)} of {len(t)} since {first} (data/script_legs.json)"


def prop_under_record(path=LEG_LOG):
    """(won, settled, first day) for player-prop unders in the graded-leg log, or None."""
    try:
        rows = json.load(open(path))
    except (OSError, ValueError):
        return None
    t = [r for r in rows if r.get("kind") == "prop" and r.get("side") == "under" and r.get("result") in ("won", "lost")]
    if not t:
        return None
    return sum(r["result"] == "won" for r in t), len(t), min(r.get("day", "") for r in t)


def under_prop_notes(legs, rec=None):
    """Dec 17 audit A: player-prop unders on our sent slips went 4 of 10 (Dec 14-16; NBA 4/8, NFL 0/2) --
    the weakest group in data/script_legs.json, while X+ step legs held 92% walk-forward (README 2026-12-16).
    A note on each prop under, not a block."""
    rec = prop_under_record() if rec is None else rec
    if not rec or rec[1] < 6 or rec[0] / rec[1] >= 0.6:
        return []
    w, n, first = rec
    return [f"note: {L.get('label')} -- prop unders on our slips went {w} of {n} since {first}; an X+ step "
            "leg (mega_combo, 92% walk-forward) is the alternative" for L in legs or []
            if L.get("kind") == "prop" and is_under(L)]


def _implied(price):
    try:
        a = int(str(price).replace("+", ""))
    except ValueError:
        return None
    return -a / (-a + 100) if a < 0 else 100 / (a + 100)


def near_even(L):
    """A leg priced -101..-149 (a near coin flip at the book)."""
    q = _implied(L.get("price"))
    return q is not None and 0.5 < q < 0.5983


def near_even_record(path=LEG_LOG):
    """(won, settled, expected wins at the price, first day) for -101..-149 legs on sent slips, or None."""
    try:
        rows = json.load(open(path))
    except (OSError, ValueError):
        return None
    t = [r for r in rows if near_even(r) and r.get("result") in ("won", "lost")]
    if not t:
        return None
    return (sum(r["result"] == "won" for r in t), len(t), sum(_implied(r["price"]) for r in t),
            min(r.get("day", "") for r in t))


def near_even_notes(legs, rec=None):
    """Dec 17 audit A: legs priced -101..-149 on our sent slips went 5 of 11 (Dec 14-16: PHI -126, MIA -122,
    Clingan / Cissoko / Spencer unders) against 6.0 the price expects, while -150..-299 legs went 11 of 13.
    A note on each near-even leg while that group runs short of its price, not a block."""
    rec = near_even_record() if rec is None else rec
    if not rec or rec[1] < 6 or rec[0] >= rec[2]:
        return []
    w, n, exp, first = rec
    return [f"note: {L.get('label')} -- legs at -101..-149 on our slips went {w} of {n} since {first} "
            f"(price expected {exp:.1f}); name the case beyond the price or use a shorter leg"
            for L in legs or [] if near_even(L)]


def nhl_flip_notes(legs, home=None):
    """Dec 18 audit A: WSH ML -172 (Dec 17) was the one NHL leg outside a rule-48 group -- NHL
    favourites at -150..-185 sit in the -101..-185 band that went 84/154 vs 88.9 then 107/178 vs 103.9
    (flips; candidates.py tags it "not a rule-48 group"). Nothing on the ticket repeated that, so the
    leg went out on a backup-goalie case alone. A note, not a block: name the game reason or move to a
    rule-48 favourite (-186..-399)."""
    out = []
    for L in legs or []:
        if L.get("lg") != "nhl" or L.get("kind") != "ml":
            continue
        try:
            p = int(str(L.get("price")).replace("+", ""))
        except (TypeError, ValueError):
            continue
        side = home(L) if home and -399 <= p <= -101 else None
        if p <= -186:
            if side is False:
                # Dec 22 audit A: UTA ML -310 (Dec 21, road) lost 1-5; the rule-48 NHL group is the HOME side --
                # road -186..-399 went 14/20 +0.2u, split by half (-1.3u then +1.6u), -250..-399 4/7 -1.6u
                out.append(f"note: {L.get('label')} -- NHL ROAD favourites -186..-399 are not the rule-48 group "
                           "(home is): 14/20 +0.2u split by half, -250..-399 4/7 -1.6u (UTA -310 lost Dec 21); "
                           "name the game reason or use a home -186..-399 favourite")
            continue
        # Dec 21 hourly: split by side (ledger, 405 NHL favourites, split Nov 14) the band is two groups --
        # HOME -101..-185 46/82 vs 47.7 then 53/98 vs 57.5 (short both halves; WSH -172 and NJ -170 lost),
        # ROAD -101..-185 41/67 vs 38.6 (+3.7u) then 33/52 vs 30.1 (+4.7u) (ahead both halves)
        if side is True:
            out.append(f"note: {L.get('label')} -- NHL HOME favourites -101..-185 ran short of their price in both "
                       "halves (46/82 vs 47.7, 53/98 vs 57.5; WSH -172 and NJ -170 lost); name the game reason "
                       "(rule 55) or use a -186..-399 home favourite")
        elif side is False:
            continue                     # road -101..-185: made money at its price in both halves
        elif -185 <= p <= -150:
            out.append(f"note: {L.get('label')} -- NHL favourites -101..-185 are not a rule-48 group "
                       "(84/154 vs 88.9 then 107/178 vs 103.9, flips); name the game reason (rule 55) "
                       "or use a -186..-399 favourite")
    return out


def nhl_deep_under_notes(legs):
    """Dec 18 audit B: the board's safe-locks NHL alternate unders at -1800/-2000 won 124 of 134 against 129.4
    their prices expected -- game totals 24/26 then 34/37, team totals 37/40 then 29/31, short in both halves of
    each (a team scoring 6 beat 5 of the 10 losses). A note, not a block: a deep NHL under needs the goalie and
    pace case written, or a ladder leg instead."""
    out = []
    for L in legs or []:
        if L.get("lg") != "nhl" or "under" not in f"{L.get('kind') or ''} {L.get('side') or ''} {L.get('label') or ''}".lower():
            continue
        if L.get("player"):
            continue
        try:
            p = int(str(L.get("price")).replace("+", ""))
        except (TypeError, ValueError):
            continue
        if p <= -1000:
            out.append(f"note: {L.get('label')} -- NHL alternate unders at -1000 or shorter won 124/134 vs 129.4 "
                       "on the board (short both halves); write the goalie and pace case")
    return out


def nfl_step_price_notes(legs):
    """Dec 18 hourly (README 13:55 row): NFL X+ step legs (nfl_ladder rule) cleared 86% then 83% walk-forward on 408
    legs. A price shorter than -600 (86%+ implied) asks more of the leg than those steps delivered. Note, not a block."""
    out = []
    for L in legs or []:
        if L.get("lg") != "nfl" or L.get("kind") != "prop" or is_under(L):
            continue
        try:
            p = int(str(L.get("price")).replace("+", ""))
        except (TypeError, ValueError):
            continue
        if p < -600:
            out.append(f"note: {L.get('label')} -- NFL step legs cleared 83-86% walk-forward (README 2026-12-18); "
                       f"{p} asks more -- keep NFL legs few on the slip")
    return out


def rule_notes(legs, home=None):
    """Every non-blocking note in one list (Dec 18 hourly: send_gate, the last step before a send,
    printed none of them -- they showed only when ticket_rules ran by hand)."""
    return (notes(legs) + under_prop_notes(legs) + near_even_notes(legs) + nhl_flip_notes(legs, home)
            + nhl_deep_under_notes(legs) + nfl_step_price_notes(legs) + qb_out_backup_notes(legs)
            + backup_only_notes(legs))


SECOND_REASON = re.compile(r"\bwithout\b|\bout\b|injur|back-to-back|\bb2b\b|\brest|last night|travel|shot|"
                           r"\ballows? \d|goals? (?:a|per) game|power play|penalty kill", re.I)


def backup_only_notes(legs):
    """Dec 21 audit A: NHL moneylines on our tickets whose case led with the other team's backup goalie went
    2 of 5 (SJ, MIN won; NJ Dec 15, WSH Dec 17, NJ Dec 20 lost). Rule 55 asks for a second reason; Dec 20's NJ
    leg had only a home record beside the backup. A note, not a block: name a second game fact."""
    return [f"note: {L.get('label')} -- rule 55: the case is the other team's backup goalie with no second game "
            "fact (absence, rest, shots, a matchup number); backup-led NHL MLs went 2 of 5 on our tickets"
            for L in legs or [] if L.get("lg") == "nhl" and L.get("kind") == "ml"
            and re.search(r"backup", str(L.get("why") or ""), re.I)
            and not SECOND_REASON.search(str(L.get("why") or ""))]


QB_OUT = re.compile(r"\bQB\b|quarterback", re.I)
BACKUP = re.compile(r"backup|starts?\b|first start|rookie|third-string|\d+-\d+ as (?:a )?starter", re.I)


def qb_out_backup_notes(legs):
    """Dec 20 post-mortem (early ticket, WSH ML -290 lost 21-22): the why was 'ATL without starting QB Penix'
    and veteran backup Andy Dalton threw for 297. A side leg whose why rests on a QB out must say who plays
    instead and why he is worse -- a note, not a block."""
    return [f"note: {L.get('label')} -- the why names a QB out but not who replaces him: name the backup and his "
            "record as a starter (Dec 20: Dalton beat WSH)"
            for L in legs or [] if L.get("kind") in ("ml", "spread") and QB_OUT.search(str(L.get("why") or ""))
            and not BACKUP.search(str(L.get("why") or ""))]


def notes(legs):
    """['note: ...'] that do not block: NFL receiving-yard props at 40+ yards. On watch, not a rule
    (Dec 9): the board's 40+ receiving lines since Oct 27 cashed 9 of 13 then 12 of 18 (69% / 67%
    vs 81% stated) while 5-35 yard lines held their price in the first half; found by splitting four
    markets into line buckets, so it may be chance until more weeks agree."""
    out = []
    for L in legs or []:
        if L.get("lg") == "nfl" and L.get("market") == "Receiving Yards" and not is_under(L):
            try:
                big = float(L.get("line")) >= BIG_REC
            except (TypeError, ValueError):
                continue
            if big:
                out.append(f"note: {L.get('label')} -- 40+ receiving lines ran 21 of 31 vs 81% stated; needs a plain case")
        # Dec 12 audit B (ledger.json, settled board moneylines at 65-80% / about -186..-400, split by date):
        # NBA HOME favourites 19/30 then 20/30 vs 21.8 / 21.2 their prices said -- short in both halves.
        # A note, not a block: the leg needs a case beyond the home edge (an absence, rest, matchup)
        side = L.get("side") or L.get("myside")
        p = _price(L.get("price"))
        if (L.get("lg") == "nba" and L.get("kind") == "ml" and side == "home" and p is not None
                and -400 <= p <= -186):
            out.append(f"note: {L.get('label')} -- NBA home favourites at this price won 39 of 60 vs 43.0 "
                       "expected (short in both halves); needs a case beyond home court")
    return out + ml_reason_notes(legs) + streak_notes(legs) + total_notes(legs) + weather_notes(legs) + sell_notes(legs)


WEATHER = re.compile(r"\bwind|\bgusts?\b|\brain\b|\bsnow|\bweather|\bmph\b", re.I)


def weather_notes(legs):
    """Dec 12 hourly: the Dec 12 ticket's Youngstown +20.5 why leaned on '30 mph gusts keep the score down'
    -- but README's weather study rejected it (NFL wind 15+ / rain unders +35% / +45% then -23% / -27%;
    passing props no worse in bad weather). Weather is not a reason for a spread, total or prop leg."""
    return [f"note: {L.get('label')} -- the why leans on weather; weather unders and props were rejected in "
            "both directions (README) -- give a reason that tested, or drop the weather words"
            for L in legs or [] if WEATHER.search(str(L.get("why") or ""))]


SELL = re.compile(r"\block|\bsafe(st)?\b|\bstrict\b|\bguarantee|\bcan'?t lose|\bsure thing|\bfree money", re.I)


def sell_notes(legs):
    """Dec 12 night (Maxey 4+ assists, 'STRICT floor', 24 of 24, had 2): the user, "stop selling me". A floor
    leg at -186..-400 is a fair price, not an edge (README 2026-12-11: about 1 in 4 misses), so no why may
    call a leg a lock, safe, strict or guaranteed."""
    return [f"note: {L.get('label')} -- the why sells it ('{SELL.search(str(L.get('why') or '')).group(0)}'); "
            "say the record and the price, not lock / safe / strict"
            for L in legs or [] if SELL.search(str(L.get("why") or ""))]


MAX_SCRIPT_LEGS = 4   # Dec 14 (user: "Fewest legs"): 2-4 legs; was 6
MIN_SCRIPT_LEGS = 2   # Dec 14 (user: "u do this no legs bullshit again imma get mad")


SGP_MIN, SGP_MAX = 5, 9


def sgp_size(path):
    """The user's spec for slip B: 5-9 legs on one game script (Dec 14 night: "Just add more picks to the long
    slip") -- a 3-leg 'long shot' or a 12-leg pile both miss what was asked."""
    try:
        n = len(_legs_of(json.load(open(path))))
    except (OSError, ValueError, TypeError):
        return []
    return [] if SGP_MIN <= n <= SGP_MAX else [f"slip size: {n} legs -- the long-shot slip is {SGP_MIN}-{SGP_MAX} legs on one script"]


def sgp_broken(legs):
    """Rule 45 (Dec 12 hourly): the big-payout same-game slip had no coded check -- check() only globbed
    ticket_*.json, so sgp_long.json went out unread. Many legs from one game is the point (rule 13 does not
    apply), but every leg must follow ONE script: one game, no legs needing both teams to win, no over and
    under that cannot both land, and no player over beside a game under (the Dec 11 SAS@BOS slip: the game
    went 178 under 213.5 and the player overs died with it)."""
    out = []
    games = {(L.get("lg"), str(L.get("id"))) for L in legs if L.get("id")}
    if len(games) > 1:
        out.append(f"rule 45: the same-game slip spans {len(games)} games -- one game only")
    if any(not L.get("id") for L in legs):
        out.append("rule 45: a leg has no game id saved -- save lg and id so the checks run")
    out += [x for x in broken([dict(L, id=None) for L in legs]) if not x.startswith(("rule 13", "rule 15", "rule 28", "rule 32", "rule 12", "rule 49"))]
    out += [x for x in broken(legs) if x.startswith(("rule 36", "opposite script"))]
    # the mirror (Dec 12 hourly): a game over with a player under bets against its own script too
    for (lg, gid) in sorted(games):
        g = [L for L in legs if (L.get("lg"), str(L.get("id"))) == (lg, gid)]
        if any(_kind(L) == "over" for L in g) and any(L.get("kind") == "prop" and is_under(L) for L in g):
            out.append(f"opposite script: a game over and a player under in one {lg} game ({g[0].get('label', '?')} ...)")
        # Dec 14 MNF post-mortem: PIT team total Under 16.5 won (9) but Rudolph Under 184.5 passing yards (223)
        # and Meyers Under 4.5 receptions (9) lost -- a team held down trails and throws; its QB and receivers
        # pile up volume. A 'team held down' script carries the team total, not its passing/receiving unders
        held = set().union(*[_team_word(L.get("team")) for L in g if L.get("kind") == "team_under"])
        for L in g:
            if (L.get("kind") == "prop" and is_under(L) and _team_word(L.get("team")) & held
                    and re.search(r"pass|recei|recep", str(L.get("market") or L.get("label", "")), re.I)):
                out.append(f"opposite volume: {L.get('label', '?')} -- a team held under its total trails and throws; "
                           "its QB / receiver unders lost on Dec 14 (Rudolph 223, Meyers 9) -- keep the team total, drop this")
        # Dec 15 audit A: the slips' lost legs were legs against their own script (Dec 11 player overs under a
        # game under; Dec 14 volume unders beside a team under). Same team, opposite direction is the same
        # fault: a team held under its total with its own player's scoring / yardage OVER, or a team over its
        # total with its own player's scoring UNDER (passing / receiving unders under a team under stay above)
        over_t = set().union(*[_team_word(L.get("team")) for L in g if L.get("kind") == "team_over"])
        for L in g:
            tw = _team_word(L.get("team"))
            if L.get("kind") != "prop" or not SCORING.search(str(L.get("market") or L.get("label", ""))):
                continue
            if not is_under(L) and tw & held:
                out.append(f"same-team clash: {L.get('label', '?')} -- an over on a team the slip holds under its "
                           "total; one of the two loses if the other wins")
            elif is_under(L) and tw & over_t:
                out.append(f"same-team clash: {L.get('label', '?')} -- an under on a team the slip puts over its "
                           "total; one of the two loses if the other wins")
        # Dec 16 hourly (DEN@POR slip B: U233.5 won at 231, Morant u3.5 reb lost at 7 -- POR 15 offensive boards
        # on 42% shooting): a game under is a game of misses, and misses are rebounds. ESPN box scores, 381 NBA
        # games split Nov 15: games under the closing total had 89.9 then 88.6 total rebounds vs 85.3 then 84.3
        # in games over it (above-average boards in 64/101 then 56/96 under games vs 33/87 then 38/97 over)
        if lg == "nba" and any(_kind(L) == "under" for L in g):
            for L in g:
                if L.get("kind") == "prop" and is_under(L) and re.search(r"reb", str(L.get("market") or L.get("label", "")), re.I):
                    out.append(f"opposite script: {L.get('label', '?')} -- a rebounds under beside a game under; under "
                               "games had about 4.5 more rebounds in both halves (89.9 / 88.6 vs 85.3 / 84.3, README)")
    return out


SCORING = re.compile(r"point|pts|goal|touchdown|\btd\b|yard|pass|rush|recei|recep|shots? on", re.I)


def _team_word(t):
    """Keys a team's spellings share: 'Pittsburgh Steelers' / 'PIT' -> {'pit', ...}. Dec 15 hourly: the first
    version keyed 'Jacksonville Jaguars' as 'jac' and 'JAX' as 'jax', so the same team never matched; city
    initials (KC, GB, SF, TB, NE, LV) and the usual odd abbreviations are now keys too."""
    t = str(t or "").strip()
    if not t:
        return frozenset()
    if t.isupper() and len(t) <= 4:
        return frozenset({t.lower()})
    words = t.lower().replace(".", "").split()
    odd = {"jacksonville": "jax", "washington": "wsh", "phoenix": "phx", "utah": "utah", "golden": "gs",
           "montreal": "mtl", "montréal": "mtl", "winnipeg": "wpg", "calgary": "cgy", "nashville": "nsh",
           "columbus": "cbj", "vegas": "vgk", "brooklyn": "bkn", "oklahoma": "okc", "new": ""}
    keys = {words[0][:3], odd.get(words[0], words[0][:3])}
    if len(words) >= 3:                                  # 'Kansas City Chiefs' -> 'kc', 'New England' -> 'ne'
        keys.add(words[0][0] + words[1][0])
    return frozenset(k for k in keys if k)


GRADED = ("ml", "spread", "over", "under", "team_over", "team_under", "prop")


def ungradable(path):
    """['grading: ...'] for legs the site's grader (grade_picks) cannot settle, read as it reads them
    (after its own fixes for text lines and side-carrying totals). Dec 12: a text line blanked the whole
    ticket on the site, and the slip's game total and under props would have settled wrong or never."""
    import grade_picks as G
    try:
        legs = G.load(path)
    except (OSError, ValueError):
        return []
    out = []
    for L in legs:
        k, name = L.get("kind"), L.get("label", "?")
        if k not in GRADED:
            out.append(f"grading: {name} has kind {k!r} -- the grader reads only {', '.join(GRADED)}")
            continue
        if k != "ml" and not isinstance(L.get("line"), (int, float)):
            out.append(f"grading: {name} has no number for its line ({L.get('line')!r})")
        if k in ("ml", "spread", "team_over", "team_under") and not L.get("team"):
            out.append(f"grading: {name} has no team saved")
        if k == "prop" and not L.get("player"):
            out.append(f"grading: {name} has no player saved")
        if k == "prop" and "under" in str(name).lower() and not str(L.get("line_text") or "").startswith("u"):
            out.append(f"grading: {name} reads as an under but is saved as an over (set side: under)")
        if not L.get("id") or not L.get("lg"):
            out.append(f"grading: {name} has no lg / game id saved")
    return out


def _legs_of(d):
    """A plain leg list, or the list inside {"legs": [...]} (same as prop_hits.legs_of)."""
    if isinstance(d, dict) and isinstance(d.get("legs"), list):
        return d["legs"]
    return d


def check(folder):
    """{ticket file: [broken rules]} for every hand-built ticket in the folder (one-game scripts skipped).
    Dec 6: was ticket_script* only -- a combined or window ticket saved under any other name (the Dec 6
    build adds window and combined tickets) would have gone out unchecked."""
    res = {}
    # Dec 8 audit D: given a ticket FILE, the folder glob found nothing and the run printed "tickets OK"
    paths = [folder] if os.path.isfile(folder) else sorted(glob.glob(os.path.join(folder, "ticket_*.json"))
                                                             + glob.glob(os.path.join(folder, "sgp_*.json")))
    for p in paths:
        name = os.path.basename(p)
        if name.startswith("sgp_"):
            try:
                with open(p) as f:
                    b = sgp_broken(_legs_of(json.load(f))) + ungradable(p)
                    b += sgp_size(p)
            except (OSError, ValueError):
                continue
            if b:
                res[name] = b
            continue
        if name.startswith(("ticket_script_game", "ticket_user")) or name in NOT_SENT_BY_HAND:
            continue
        try:
            with open(p) as f:
                legs = _legs_of(json.load(f))
        except (OSError, ValueError):
            continue
        b = broken(legs) + ungradable(p)
        # rule 39 (Dec 9, changed Dec 10 night at the user's ask: "Make these for me" -- floor-line prop
        # parlays). A prop on the script ticket must be a FLOOR leg: marked floor=true only after
        # prop_hits clears it (no SHORT / NO CUSHION / THIN / SMALL SAMPLE); send_gate re-runs prop_hits.
        if name.startswith("ticket_script"):
            b += [f"rule 39: player prop on the script ticket ({L.get('label', '?')}) is not a floor leg -- run prop_hits and mark floor only if it clears"
                  for L in legs if (L.get("player") or L.get("kind") == "prop") and L.get("floor") is not True]
            # Dec 11: the Dec 10 floor legs were saved without prices, so cushion_study --tickets could not score them
            b += [f"rule 39: floor leg ({L.get('label', '?')}) has no FanDuel price saved -- add it so the leg can be scored"
                  for L in legs if L.get("floor") is True and not str(L.get("price") or "").strip()]
            # a touchdown is never a floor leg, floor=true or not (Dec 10: the user's SGP lost both TD legs in a
            # 10-9 game with one touchdown)
            b += [f"rule 39: touchdown leg ({L.get('label', '?')}) is never a floor leg"
                  for L in legs if L.get("floor") is True and ("touchdown" in str(L.get("market") or "").lower()
                                                               or re.search(r"\b(TD|TDs|touchdown)\b", str(L.get("label") or ""), re.I))]
            # Dec 11: the sent Dec 10 v6 saved its props with no team, so send_gate's blowout check could not
            # run on them; a leg with no lg or game id skips every live check (status, goalie, total, blowout)
            b += [f"rule 39: {L.get('label', '?')} is missing {', '.join(m)} -- save it so every gate check runs"
                  for L in legs for m in [[k for k in ("lg", "id") + (("team",) if L.get("kind") == "prop" or L.get("player") else ())
                                           if not str(L.get(k) or "").strip()]] if m]
            # Dec 11 (cushion_study --band, 784 props): floor legs at -186..-400 won 61 of 82, about 1 in 4
            # still misses, so each extra leg costs the ticket -- the script ticket is the BEST 2-4 legs (Dec 14)
            if len(legs) > MAX_SCRIPT_LEGS:
                b += [f"rule 39: {len(legs)} legs on the script ticket -- keep the best {MAX_SCRIPT_LEGS} (floor legs miss about 1 in 4 at this price)"]
            # Dec 14 audit E: the build prompt asks for 2-4 legs every day and nothing checked the floor --
            # a 1-leg send or an empty ticket is never an answer (find the next-best line on another game)
            if len(legs) < MIN_SCRIPT_LEGS:
                b += [f"rule 39: {len(legs)} leg(s) on the script ticket -- send at least {MIN_SCRIPT_LEGS}; "
                      "find the next-best line on another game"]
        if b:
            res[name] = b
    return res


def ufc_broken(card, placed=()):
    """['rule 12: ...'] for a UFC card's linked tickets (data/ufc.json card's link_legs):
    a "to win" leg closer than -150. User, Dec 5: "if u can't pick winners pick smth else"
    -- a close fight gets the distance/finish leg, not the winner."""
    out = []
    for label, t in sorted((card.get("link_legs") or {}).items()):
        if label in placed:                       # already bet by the user: nothing left to rebuild
            continue
        for L in t.get("legs") or []:
            p = _price(L.get("price"))
            if " to win" in str(L.get("text")) and p is not None and p > CLOSE_ML:
                out.append(f"rule 12: {label}: close winner {L.get('text')} {L.get('price')}")
    return out


DURABLE = 0.10   # stopped in under 10% of pro fights


def stopped_share(f):
    """Share of a fighter's pro fights lost by KO/TKO or submission, from ufc.json's
    "ko"/"sub" ("wins-losses") and "rec" ("W-L-D"); None when unread."""
    try:
        n = sum(int(x) for x in str(f.get("rec")).split("-")[:3])
        lost = sum(int(str(f.get(k) or "0-0").split("-")[1]) for k in ("ko", "sub"))
    except (ValueError, IndexError):
        return None
    return lost / n if n else None


def ufc_durability(card):
    """['watch: ...'] for finish legs ("doesn't go the distance", "under N rounds") where BOTH
    fighters have been stopped in under 10% of their fights. Dec 5 post-mortem: Daniyalbekov won
    every round but Bryczek (stopped 2 of 26) lasted 15 minutes -- a finish leg needs someone who
    gets finished, not only someone who finishes. Validated Dec 5 on 895 UFC fights 2022-26 (LESSONS
    rule 19): when neither fighter had been stopped, 29% then 40% ended early vs 54-56% when one had
    been stopped in 20%+ of his fights -- so ufc_check blocks these legs on unplaced tickets."""
    bouts = {frozenset((b["a"]["name"], b["b"]["name"])): b for b in card.get("bouts") or []
             if b.get("a") and b.get("b")}
    out = []
    for label, t in sorted((card.get("link_legs") or {}).items()):
        for L in t.get("legs") or []:
            txt = str(L.get("text"))
            if " vs " not in txt or not ("doesn't go the distance" in txt or ": under " in txt):
                continue
            a, b = txt.split(":")[0].split(" vs ")
            bout = bouts.get(frozenset((a.strip(), b.strip())))
            sh = [stopped_share(bout[k]) for k in "ab"] if bout else [None]
            if None not in sh and max(sh) < DURABLE:
                out.append(f"watch: {label}: {txt} -- both rarely stopped "
                           f"({bout['a']['name']} {sh[0]:.0%}, {bout['b']['name']} {sh[1]:.0%})")
    return out


MIDDLE = 0.20   # rule 19 clears at 10%; the board's finish props did badly under 20%


def ufc_middle(card):
    """['note: ...'] for finish legs whose most-stopped fighter has been stopped in 10-20% of his
    fights -- clear of rule 19 but short of the 20%+ band that rule 19's study found finishing
    54-56%. On watch, not a rule (Dec 9): the board's settled "doesn't go the distance" props since
    Oct 27 cashed 2 of 7 in this band vs 7 of 9 at 20%+, too few fights to adopt. Printed only;
    ufc_check does not block on it."""
    bouts = {frozenset((b["a"]["name"], b["b"]["name"])): b for b in card.get("bouts") or []
             if b.get("a") and b.get("b")}
    out = []
    for label, t in sorted((card.get("link_legs") or {}).items()):
        for L in t.get("legs") or []:
            txt = str(L.get("text"))
            m = re.match(r"^(.+?) to win by (?:KO/TKO|submission) vs (.+)$", txt)
            if m:
                # a KO/submission win needs this opponent to be the one stopped
                bout = bouts.get(frozenset((m.group(1).strip(), m.group(2).strip())))
                opp = next((bout[k] for k in "ab" if bout and bout[k]["name"] == m.group(2).strip()), None)
                sh = stopped_share(opp) if opp else None
                if sh is not None and sh < MIDDLE:
                    out.append(f"note: {label}: {txt} -- {opp['name']} stopped in only {sh:.0%} of his fights")
                continue
            if " vs " not in txt or not ("doesn't go the distance" in txt or ": under " in txt):
                continue
            a, b = txt.split(":")[0].split(" vs ")
            bout = bouts.get(frozenset((a.strip(), b.strip())))
            sh = [stopped_share(bout[k]) for k in "ab"] if bout else [None]
            if None not in sh and DURABLE <= max(sh) < MIDDLE:
                out.append(f"note: {label}: {txt} -- most-stopped only {max(sh):.0%} "
                           f"({bout['a']['name']} {sh[0]:.0%}, {bout['b']['name']} {sh[1]:.0%})")
    return out


def five_rounds(bout):
    """True when the bout's FanDuel rounds market has a line of 3.5 or more (a 5-round fight)."""
    for name, *_ in (bout.get("markets") or {}).get("rounds") or []:
        try:
            if float(str(name).split()[-1]) >= 3.5:
                return True
        except ValueError:
            pass
    return False


def ufc_distance(card):
    """['watch: ...'] for "goes the distance" legs in a 5-round fight, or where either fighter has
    been stopped in 10%+ of his fights. Dec 5 post-mortem: Garry-Amosov goes the distance -180 lost
    to a round-4 stoppage. Validated Dec 5 on ESPN UFC results 2022-26 (LESSONS rule 20, split at
    Jul 13 2025): 3-round fights between two men stopped under 10% went the distance 70% then 65%,
    vs 48% then 45% when one had been stopped 20%+; 5-round fights went the distance 47% then 40%."""
    bouts = {frozenset((b["a"]["name"], b["b"]["name"])): b for b in card.get("bouts") or []
             if b.get("a") and b.get("b")}
    out = []
    for label, t in sorted((card.get("link_legs") or {}).items()):
        for L in t.get("legs") or []:
            txt = str(L.get("text"))
            if " vs " not in txt or not txt.endswith(": goes the distance"):
                continue
            a, b = txt.split(":")[0].split(" vs ")
            bout = bouts.get(frozenset((a.strip(), b.strip())))
            if not bout:
                continue
            sh = [stopped_share(bout[k]) for k in "ab"]
            if five_rounds(bout):
                out.append(f"watch: {label}: {txt} -- 5-round fight")
            elif None not in sh and max(sh) >= DURABLE:
                out.append(f"watch: {label}: {txt} -- one gets stopped "
                           f"({bout['a']['name']} {sh[0]:.0%}, {bout['b']['name']} {sh[1]:.0%})")
    return out


def ufc_check(path, picks_path=None):
    """{card name: [broken]} for every card in data/ufc.json with a pre-fight bout. Tickets the
    user already placed (data/ufc_picks.json "_placed") are skipped: the check gates what is sent."""
    try:
        with open(path) as f:
            cards = json.load(f).get("cards") or []
    except (OSError, ValueError):
        return {}
    try:
        with open(picks_path or os.path.join(os.path.dirname(path), "ufc_picks.json")) as f:
            picks = json.load(f)
    except (OSError, ValueError):
        picks = {}
    res = {}
    for c in cards:
        if any(b.get("state") == "pre" for b in c.get("bouts") or []):
            placed = (picks.get(str(c.get("id"))) or {}).get("_placed") or ()
            b = ufc_broken(c, placed)
            open_c = dict(c, link_legs={k: v for k, v in (c.get("link_legs") or {}).items() if k not in placed})
            b += [x.replace("watch:", "rule 19:", 1) for x in ufc_durability(open_c)]
            b += [x.replace("watch:", "rule 20:", 1) for x in ufc_distance(open_c)]
            b += ufc_conflicts(c, picks.get(str(c.get("id"))) or {})
            if b:
                res[c.get("name", "?")] = b
    return res


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    if not os.path.exists(argv[1]):
        print(f"no ticket found at {argv[1]} -- nothing was checked")
        return 2
    res = check(argv[1])
    ufc = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "ufc.json")
    res.update(ufc_check(ufc))
    try:
        with open(ufc) as f:
            for c in json.load(f).get("cards") or []:
                if any(b.get("state") == "pre" for b in c.get("bouts") or []):
                    for x in ufc_durability(c) + ufc_distance(c) + ufc_middle(c):
                        print(f"{c.get('name', '?')}: {x}")
    except (OSError, ValueError):
        pass
    paths = [argv[1]] if os.path.isfile(argv[1]) else sorted(glob.glob(os.path.join(argv[1], "ticket_script*.json"))
                                                                    + glob.glob(os.path.join(argv[1], "sgp*.json")))
    for p in paths:
        try:
            with open(p) as f:
                d = json.load(f)
                for x in rule_notes(d):
                    print(f"{os.path.basename(p)}: {x}")
        except (OSError, ValueError):
            pass
    for name, b in res.items():
        for x in b:
            print(f"{name}: {x}")
    print("tickets OK by every coded rule (12, 13, 15, 23, 28, 31, 32, 33, 36, 39, same/opposite script, 45 same-game slip, UFC 12/19/20)" if not res else f"{len(res)} ticket(s) break a rule -- rebuild before sending")
    return 1 if res else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
