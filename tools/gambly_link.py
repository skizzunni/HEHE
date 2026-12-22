#!/usr/bin/env python3
"""Shareable Gambly bet-slip links for the script tickets and the UFC picks.

2026-12-04, user: "put the picks into like gambly.com and have the links already
on my site ... U do not need an account for gambly ... As long as there r lines
available. Gambly can build shareable links".

    python3 tools/gambly_link.py ticket work/slate_dec04/ticket_script.json   # [--force: past send_gate flags; --force-all: also past an unanswered backup-QB note]
        -> writes the link next to the ticket (ticket_script.json.gambly);
           publish_scripts puts it on the Scripts tab
    python3 tools/gambly_link.py sgp work/slate_dec12/sgp_long.json
        -> the big-payout same-game slip's link (rule 45: one game, many legs, no send_gate)
    python3 tools/gambly_link.py refresh work/slate_dec04
        -> rebuilds every script ticket's link (again before the first game)
    python3 tools/gambly_link.py ufc-refresh <ESPN event id>
    python3 tools/gambly_link.py ufc <ESPN event id> "<label>" "Fighter A" "Fighter B:ko" "Fighter C:points" ...
        (a play after ':' -- distance / no-distance / under-1.5 / over-2.5 / ko / sub / points)
        -> asks for those fighters to win (vs their opponent on data/ufc.json) on FanDuel and stores the link in
           data/ufc_picks.json under "_links" for that card (UFC tab)
    python3 tools/gambly_link.py ask "<request>" <legs> [name ...]
        -> prints the link for any request

tools/gambly_share.js does the browser part (gambly.com/chat, no login, Share
Slip). A link is only kept when Gambly matched every leg on FanDuel (its
bookSlipWizard for FanDuel says requested == matched, perfect match) and each
leg on the slip is the ticket's leg: the same FanDuel selection when the ticket
has its id, else the same player / team at the same line and side, at a price
within 20 cents of the ticket's, and not live. Gambly reads FanDuel when the
slip is built (user, Dec 4: "Gambly is based on timing so check thoroughly"),
so links are rebuilt before the first game, and a rebuild that fails takes the
old link down.
"""
import collections
import datetime as dt
import json
import urllib.request
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pregame_brief import NHL_ABBR  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PICKS = os.path.join(ROOT, "data", "ufc_picks.json")
UFC = os.path.join(ROOT, "data", "ufc.json")
FANDUEL = "2"                     # Gambly's book id for FanDuel
SHARE = "https://gambly.com/share-bet/{}"
TICKETS = ("ticket_script.json", "sgp_long.json", "ticket_script_v2.json", "ticket_script_big.json", "ticket_script_big_v2.json", "ticket_script_1k.json",
           "ticket_script_game.json", "ticket_script_game_big.json", "ticket_script_early.json")


def leg_text(L):
    """'Luka Doncic: 30+ Points -215 (46%)' -> 'Luka Doncic 30+ Points'."""
    s = str(L.get("label") or "")
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s)              # trailing (46%)
    s = re.sub(r"\s+[+-]\d{3,4}\s*$", "", s)            # trailing price
    s = s.replace(":", "")
    # Dec 13 slip B: "GB Packers Under 27.5 Team Total" came back "not on the slip"; the same leg as
    # "Green Bay Packers Team Total Under 27.5" matched. A team total is asked for in that order from
    # its fields, whatever the label says
    if L.get("kind") in ("team_under", "team_over") and L.get("team") and L.get("line") is not None:
        side = "Under" if L["kind"] == "team_under" else "Over"
        # Dec 17 slip B: "LAC Team Total Under 26.5" was refused as "not on the slip" (LAC is no NHL code
        # and the slip names "Los Angeles Chargers") -- a leg may carry team_name for the ask
        return f'{L.get("team_name") or L["team"]} Team Total {side} {float(L["line"]):g}'
    if L.get("kind") == "ml" and "moneyline" not in s.lower():
        s = re.sub(r"\s+ML$", "", s) + " moneyline"
    # Dec 12 build: "Youngstown State +20.5" went to Youngstown State's BASKETBALL game (+17.5) the same day;
    # a college game leg names its sport so the slip lands on the right game
    sport = {"ncaaf": "college football", "ncaab": "college basketball"}.get(L.get("lg"))
    if sport and L.get("kind") != "prop" and "college" not in s.lower():
        s = s.strip() + f" ({sport})"
    return s.strip()


def leg_name(L):
    """Who the leg is on: the player before ':' or the team of a moneyline."""
    s = str(L.get("label") or "")
    return s.split(":")[0].strip() if ":" in s else re.sub(r"\s+(ML|moneyline).*$", "", s, flags=re.I).strip()


def ask_for(texts):
    n = len(texts)
    body = ", ".join(texts[:-1]) + (" and " + texts[-1] if n > 1 else texts[0])
    return (f"{n} leg parlay on FanDuel: " if n > 1 else "Single bet on FanDuel: ") + body


def slip_legs(saved):
    """The legs actually on the FanDuel slip, in order: [{who, price, points, side, ref}].
    betAbstracts also lists other books and FanDuel's main lines next to the
    picked alt lines (Dec 4: a Maxey 25+ slip also carried Maxey over 25.5), so
    the slip is read from bookSlipWizard's betDetails ids, never from the list."""
    wiz = (saved.get("bookSlipWizard") or {}).get(FANDUEL) or {}
    by_id = {b.get("id"): b for b in saved.get("betAbstracts") or [] if str(b.get("bookId")) == FANDUEL}
    out = []
    for d in wiz.get("betDetails") or []:
        b = by_id.get(d.get("id")) or {}
        pl = b.get("player") or {}
        # props carry firstName / lastName; UFC too ("Machado" / "Garry, Ian"); team bets carry team.name
        who = " ".join(str(x) for x in (pl.get("name"), pl.get("preferredName"), pl.get("firstName"),
                                         pl.get("lastName"), (b.get("team") or {}).get("name")) if x)
        # a whole-fight bet (goes the distance) names no fighter, only the bout
        who = _fold(who or str((b.get("event") or {}).get("name") or ""))
        m = re.search(r"marketId\[0\]=([\d.]+)&selectionId\[0\]=(\d+)", str(b.get("dl") or ""))
        if b.get("isLiveBet"):
            who += " (live)"
        out.append(dict(start=(b.get("event") or {}).get("eventStart"), live=bool(b.get("isLiveBet")), who=who, price=d.get("price", b.get("price")), points=d.get("points", b.get("points")),
                        side=b.get("overUnder"), ref=f"{m.group(1)}:{m.group(2)}" if m else None))
    return out


def _fold(s):
    """'Luka Dončić' -> 'Luka Doncic'. Dec 6: Sengun's and Doncic's legs were refused as "not on
    the slip" -- [a-z]+ split 'dončić' into 'don' + 'i', so the last names never matched."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c))


def _last(name):
    w = re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", _fold(name).lower())
    w = re.findall(r"[a-z]+", w)
    return w[-1] if w else ""


def _team_in(name, who):
    """A college team leg names the nickname ("Wichita State Shockers ML", "Mercer Bears +27.5") but
    the FanDuel slip names the school only ("Wichita State", "Mercer"); Dec 11 a 3-leg ticket that
    FanDuel matched perfectly was refused as "not on the slip". The slip's words, all of them in
    the ticket's name, count as the same team."""
    gw = re.findall(r"[a-z]+", _fold(who).lower())
    nw = set(re.findall(r"[a-z]+", _fold(name).lower()))
    return bool(gw) and all(x in nw for x in gw)


def _cents(p):
    try:
        v = int(float(str(p).replace("+", "")))
        return v if v > 0 else 200 + v
    except (TypeError, ValueError):
        return None


WITHIN_H = 30    # a slip leg's game must start within this many hours of the slip
UFC_WITHIN_H = 48  # a fight card is built the day before; a bout has no next meeting to confuse


def _when(s):
    try:
        t = dt.datetime.fromisoformat(re.sub(r"\.\d+", "", str(s)).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None


MOVE = 20        # a slip price more than this many cents off the ticket's price is refused


def want(L):
    """What the slip must hold for one ticket leg: name, fd ref, price, line."""
    s = str(L.get("label") or "")
    w = dict(name=L.get("name") or leg_name(L), ref=L.get("fd"), price=L.get("price"))
    if w["price"] is None:
        m = re.search(r"\s([+-]\d{3,4})(?:\s*\([^)]*\))?\s*$", s)
        w["price"] = m.group(1) if m else None
    m = re.search(r"(\d+(?:\.\d+)?)\+", s)
    if m:
        w["points"], w["side"] = float(m.group(1)) - 0.5, "over"
    m = re.search(r"\b(over|under)\s+(\d+(?:\.\d+)?)", s, re.I)
    if m:
        w["points"], w["side"] = float(m.group(2)), m.group(1).lower()
    # a spread / puck line ("San Jose Sharks +1.5 -220"): the slip must carry the same number. The team's
    # selection id is the same on the main and every alternate spread (Dec 9 audit D), so without this an
    # alternate -3.5 leg would pass against a slip holding the main -7.5
    # Dec 13: an anytime-TD prop (line 1.0, no "N+" in its label) read as a spread of 1 and every leg came
    # back "not on the slip" -- a prop's line comes from its label, never the spread branch
    if L.get("kind") == "spread" or (L.get("line") is not None and "points" not in w and L.get("kind") != "prop"):
        m = re.search(r"\s([+-]\d{1,2}(?:\.\d)?)\s+[+-]\d{3,4}\b", s)
        line = float(m.group(1)) if m else L.get("line")
        if line is not None:
            w["points"], w["side"] = abs(float(line)), "spread"
    return w


def _unmatched(saved, W, legs):
    """': not matched -- <leg>, ...' naming the ticket legs FanDuel left off the slip.
    Dec 14 build: the slip came back 'matched 4 of 5' with no leg named, and five rebuilds, one leg
    dropped each time, were needed to find it was the moneyline next to a spread on the same team
    (FanDuel will not pair the two in a same-game slip)."""
    got = slip_legs(saved)
    left, miss = list(got), []
    for w in W:
        hit = next((g for g in left if _last(w["name"]) in re.findall(r"[a-z]+", g["who"].lower())
                    or _team_in(w["name"], g["who"])), None)
        if hit is None:
            miss.append(str(w["name"]))
        else:
            left.remove(hit)
    note = ""
    kinds = collections.defaultdict(set)
    for L in legs:
        if isinstance(L, dict) and L.get("id"):
            kinds[str(L["id"])].add(L.get("kind"))
    if any({"ml", "spread"} <= k for k in kinds.values()):
        note = " (a moneyline and a spread in one game: FanDuel will not pair them in a same-game slip -- keep one)"
    if not miss and not note:
        return ""
    return (": not matched -- " + ", ".join(miss) if miss else "") + note


def check(saved, legs, within=WITHIN_H):
    """'' when the slip holds exactly these legs at these lines and prices, else
    why not. legs: ticket legs or dicts from want(). Gambly snapshots FanDuel
    when the slip is built (user, Dec 4: "Gambly is based on timing so check
    thoroughly"): a slip built before a line was posted, on a moved line, or
    after a price ran is refused, not posted."""
    W = [L if "ref" in L and "name" in L else want(L) for L in legs]
    n = len(W)
    wiz = (saved.get("bookSlipWizard") or {}).get(FANDUEL) or {}
    if not saved.get("sharedBetSlipId"):
        return "no share id"
    if wiz.get("requestedCount") != n or wiz.get("matchedCount") != n or not wiz.get("perfectMatch"):
        return f"FanDuel matched {wiz.get('matchedCount')} of {n}" + _unmatched(saved, W, legs)
    got = slip_legs(saved)
    if len(got) != n:
        return f"slip has {len(got)} legs, ticket {n}"
    if any(g["live"] for g in got):
        return "a game has started: the slip is live odds"
    # tonight's game, not the next meeting: half of a slate can be on a back-to-back,
    # and a slip that matched tomorrow's game would carry the wrong night's line
    at = _when(saved.get("snapshotTimestamp"))
    for g in got:
        t = _when(g.get("start"))
        if at and t and not (dt.timedelta(minutes=-5) <= t - at <= dt.timedelta(hours=within)):
            return f"{g['who']}: game starts {g['start'][:16]}, not within {within}h of the slip"
    left = list(got)
    bad = []

    def line_ok(w, g):
        if w.get("points") is None:
            return True
        if g["points"] is None:
            return False
        if w.get("side") == "spread":                 # Gambly gives the number ("points": 1.5), side "n/a"
            return abs(abs(float(g["points"])) - w["points"]) < 0.01
        return abs(float(g["points"]) - w["points"]) < 0.01 and (g["side"] or "").lower() == w["side"]

    def named(w, g):
        # a player/team leg: its last name is in the slip's name; a game total
        # ("CHI @ STL Under 6.5"): the slip names one of the two teams
        gw, nw = re.findall(r"[a-z]+", g["who"].lower()), re.findall(r"[a-z]+", str(w["name"]).lower())
        # "WPG @ VGK Over 6.5": an NHL abbreviation stands for the nickname on the slip
        # (Dec 5: two totals written this way were refused as "not on the slip")
        nw += [x for t in re.findall(r"\b[A-Z]{2,3}\b", str(w["name"])) if t in NHL_ABBR
               for x in re.findall(r"[a-z]+", NHL_ABBR[t].lower())]
        return _last(w["name"]) in gw or bool(gw and gw[-1] in nw) or _team_in(w["name"], g["who"])

    for w in W:
        # the same FanDuel selection when the ticket knows it, else same player/team + line.
        # Gambly's add-to-slip link carries a different market id (42.x) for the same
        # FanDuel selection as the sportsbook API (736.x) (seen Dec 4), so a ref that
        # differs only there counts when the selection id, the name and the line agree
        hit = next((g for g in left if w.get("ref") and g["ref"] == w["ref"]), None)
        if hit is None and w.get("ref"):
            sel = str(w["ref"]).rsplit(":", 1)[-1]
            hit = next((g for g in left if str(g["ref"] or "").rsplit(":", 1)[-1] == sel
                        and named(w, g) and line_ok(w, g)), None)
        if hit is None and not w.get("ref"):
            hit = next((g for g in left if (_last(w["name"]) in re.findall(r"[a-z]+", g["who"].lower())
                                            or _team_in(w["name"], g["who"])) and line_ok(w, g)), None)
        if hit is None:
            bad.append(f"{w['name']}: not on the slip")
            continue
        left.remove(hit)
        c0, c1 = _cents(w.get("price")), _cents(hit["price"])
        if c0 is not None and c1 is not None and abs(c1 - c0) > MOVE:
            bad.append(f"{w['name']}: price {w['price']} -> {int(hit['price']):+d}")
    return "; ".join(bad)


def share(ask, run=None):
    """Gambly's saved-slip JSON for one request (None when it failed)."""
    if run:
        return run(ask)
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "slip.json")
        r = subprocess.run(["node", os.path.join(HERE, "gambly_share.js"), ask, out],
                           capture_output=True, text=True, timeout=180)
        if r.returncode or not os.path.exists(out):
            err = (r.stderr or r.stdout).strip()
            LAST_ERR[0] = err
            print(err[-300:], file=sys.stderr)
            return None
        with open(out) as f:
            return json.load(f)


LAST_ERR = [""]


def no_slip_why(err):
    """Plain reason for a failed share. Dec 22: three builds said only 'no slip' after Gambly's chat box
    never appeared -- the site, not the legs, was the problem."""
    if "Ask Gambly" in (err or "") and "Timeout" in (err or ""):
        return "no slip: Gambly's page never showed its chat box (site down or changed) -- send the legs as straights"
    return "no slip"


def link(ask, legs, run=None, tries=2, within=WITHIN_H):
    """(url, '', saved) or (None, why, None)."""
    why = "no slip"
    for _ in range(tries):
        LAST_ERR[0] = ""
        saved = share(ask, run)
        if not saved:
            why = no_slip_why(LAST_ERR[0])
            continue
        why = check(saved, legs, within)
        if not why:
            return SHARE.format(saved["sharedBetSlipId"]), "", saved
    return None, why, None


def _stamp(saved):
    return str(saved.get("snapshotTimestamp") or dt.datetime.now(dt.timezone.utc).isoformat())[:16].replace("T", " ") + " UTC"


def ticket(path, run=None):
    """Build (or rebuild) the ticket's Gambly link. <ticket>.gambly holds the
    link and when FanDuel was read for it; a rebuild that fails removes the old
    link rather than leave a stale slip up."""
    with open(path) as f:
        legs = json.load(f)
    url, why, saved = link(ask_for([leg_text(L) for L in legs]), legs, run)
    side = path + ".gambly"
    off = path + ".gambly_off"
    if url:
        with open(side, "w") as f:
            f.write(url + "\n" + _stamp(saved) + "\n")
        if os.path.exists(off):
            os.remove(off)
    else:
        if os.path.exists(side):
            os.remove(side)
        # why there is no link, and since when: the Scripts tab says so instead of
        # leaving the user to wonder where the link went (price ran, line pulled)
        with open(off, "w") as f:
            f.write(dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC") + "\n" + why[:200] + "\n")
    return url, why


def refresh(folder, run=None, names=None):
    """Rebuild every ticket's link in the folder (run again before the first
    game: Gambly snapshots FanDuel when the slip is built). Dec 19 audit D: the fixed TICKETS list refreshed
    ticket_script.json / sgp_long.json / ticket_script_v2.json and skipped the versions actually sent (v3, v14);
    the default is now the newest version of each ticket (publish_scripts.current), slip C left out (no link)."""
    if names is None:
        try:
            import publish_scripts
            names = [n for n in publish_scripts.current(folder) if not n.startswith("combo_c")]
        except Exception:
            names = TICKETS
    out = {}
    for n in names:
        p = os.path.join(folder, n)
        if os.path.exists(p):
            out[n] = ticket(p, run)
    return out


def bout_side(event, name, card_path=UFC):
    """(fighter dict, opponent name) for the fighter on that card in data/ufc.json."""
    import ufc_tab as U
    try:
        with open(card_path) as f:
            cards = json.load(f).get("cards") or []
    except (OSError, ValueError):
        return {}, ""
    for c in cards:
        if str(c.get("id")) == str(event):
            for b in c.get("bouts") or []:
                for me, them in (("a", "b"), ("b", "a")):
                    if U.same(b[me]["name"], name):
                        return dict(b[me], _bout=b), b[them]["name"]
    return {}, ""


def opponent(event, name, card_path=UFC):
    return bout_side(event, name, card_path)[1]


DISTANCE = {"distance": ("Yes", "goes the distance"), "no-distance": ("No", "does not go the distance")}
METHOD = {"ko": ("KO/TKO", "KO/TKO"), "sub": ("Submission", "submission"), "points": ("Points", "decision")}


def U_same(row, want_text):
    """'Damian Pinas by KO/TKO' row vs the asked fighter + method, accents and case folded."""
    return _fold(row).lower() == _fold(want_text).lower()


def ufc(event, label, fighters, run=None, picks_path=PICKS, card_path=None):
    # "Adesanya to win vs Kopylov" -- Gambly dropped a bare "Israel Adesanya
    # moneyline" from a 2-leg UFC slip on Dec 4 and matched both this way
    # "Fighter:distance" / "Fighter:no-distance" is the whole-fight distance bet
    # for that fighter's bout (user, Dec 4: close fights get a method/distance play;
    # Gambly builds the distance market; method of victory too since Dec 9 -- see METHOD)
    texts, legs = [], []
    for f in fighters:
        name, _, play = f.partition(":")
        me, o = bout_side(event, name, card_path or UFC)
        if play in DISTANCE:
            row, words = DISTANCE[play]
            hit = next((r for r in ((me.get("_bout") or {}).get("markets") or {}).get("distance") or [] if r[0] == row), None)
            texts.append(f"{name} vs {o} fight {words}")
            legs.append(dict(name=f"{name} vs {o}", ref=hit[2] if hit else None, price=hit[1] if hit else None))
            continue
        if play in METHOD:
            # "Fighter:ko" / ":sub" / ":points" -- method of victory (Dec 9 audit D: Gambly now builds it;
            # "Damian Pinas to win by KO/TKO vs Chris Ewert" matched FanDuel's -340 selection)
            row, words = METHOD[play]
            hit = next((r for r in ((me.get("_bout") or {}).get("markets") or {}).get("method") or []
                        if U_same(r[0], f"{name} by {row}")), None)
            texts.append(f"{name} to win by {words} vs {o}" if o else f"{name} to win by {words}")
            legs.append(dict(name=name, ref=hit[2] if hit else None, price=hit[1] if hit else None))
            continue
        if play.startswith(("under-", "over-")):
            # "Fighter:under-1.5" -- the bout's total rounds (user, Dec 5: no -500 "doesn't go
            # the distance" filler; two strikers get "under 1.5 rounds" at a real price)
            side, _, n = play.partition("-")
            row = f"{side.title()} {n}"
            hit = next((r for r in ((me.get("_bout") or {}).get("markets") or {}).get("rounds") or [] if r[0] == row), None)
            texts.append(f"{name} vs {o} fight total rounds {side} {n}")
            legs.append(dict(name=f"{name} vs {o}", ref=hit[2] if hit else None, price=hit[1] if hit else None))
            continue
        texts.append(f"{name} to win vs {o}" if o else f"{name} to win")
        legs.append(dict(name=name, ref=me.get("ref"), price=me.get("price")))
    # rule 47 (Dec 12, Dyer-Hill): Dyer and Conceicao went on the card link with no saved price, so the
    # 20-cent check and the stated payout skipped them. A leg with no FanDuel price is not a leg.
    unpriced = [L["name"] for L in legs if L.get("price") in (None, "")]
    if unpriced:
        url, why, saved = None, "no FanDuel price saved for " + ", ".join(unpriced) + " (rule 47) -- rerun ufc_tab.py", None
    else:
        url, why, saved = link(ask_for(texts), legs, run, within=UFC_WITHIN_H)
    P = {}
    if os.path.exists(picks_path):
        with open(picks_path) as fh:
            P = json.load(fh)
    card = P.setdefault(str(event), {})
    card.setdefault("_link_legs", {})[label] = list(fighters)
    if url:
        card.setdefault("_links", {})[label] = url
        card.setdefault("_link_at", {})[label] = _stamp(saved)
    else:
        (card.get("_links") or {}).pop(label, None)       # never leave a stale slip up
    with open(picks_path, "w") as fh:
        json.dump(P, fh, indent=1)
    return url, why


def begun_fighters(event, get=None):
    """Names in the event's fights that are no longer 'pre' on ESPN (in progress, walkouts, or over).
    Dec 12: the refresh kept Dyer (lost) and Conceicao (won) on the slip; FanDuel had taken both fights
    down, so the rebuild matched 11 of 13 and made no link at all for the fights still to come."""
    url = "https://site.api.espn.com/apis/site/v2/sports/mma/ufc/scoreboard"
    try:
        d = get(url) if get else json.load(urllib.request.urlopen(url, timeout=30))
    except Exception:
        return set()
    out = set()
    for e in d.get("events") or []:
        if str(e.get("id")) != str(event):
            continue
        for c in e.get("competitions") or []:
            if (c.get("status") or {}).get("type", {}).get("state") != "pre":
                out |= {x["athlete"]["displayName"] for x in c.get("competitors") or [] if x.get("athlete")}
    return out


def live_legs(legs, begun):
    """The link's legs less those on fights that have begun (a leg reads 'Fighter' or 'Fighter:play')."""
    gone = {_fold(n) for n in begun}
    return [L for L in legs if _fold(L.split(":")[0]) not in gone]


def _fold(name):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c)).lower().strip()


def ufc_refresh(event, run=None, picks_path=PICKS, card_path=None, get=None):
    with open(picks_path) as fh:
        P = json.load(fh)
    begun = begun_fighters(event, get)
    return {k: ufc(event, k, live_legs(v, begun), run, picks_path, card_path)
            for k, v in ((P.get(str(event)) or {}).get("_link_legs") or {}).items()}


def gate_flags(path, gate=None):
    """send_gate's flag lines for a ticket file ([] when it clears)."""
    if gate is None:
        import send_gate
        gate = send_gate.gate
    return list(gate(path))


def next_version(path):
    """work/x/ticket_script.json -> ticket_script_v2.json; _v2 -> _v3 (rule: never overwrite a saved ticket)."""
    m = re.fullmatch(r"(.+?)(?:_v(\d+))?\.json", path)
    return f"{m.group(1)}_v{int(m.group(2) or 1) + 1}.json"


def repriced(legs, why):
    """The legs with every 'NAME: price A -> B' move in why applied to price and label, or None when why
    holds no price move. Dec 16 build: HOU ML -920 moved to -950 and the _v2 was written by hand."""
    moves = re.findall(r"([^;]+?): price ([+-]?\d+) -> ([+-]?\d+)", why or "")
    if not moves:
        return None
    out = [dict(L) for L in legs]
    for name, old, new in moves:
        name = name.strip()
        for L in out:
            if name.lower() in str(L.get("label") or "").lower() and str(L.get("price")).lstrip("+") == old.lstrip("+"):
                L["price"] = new
                L["label"] = re.sub(r"[+-]?\d+\s*$", new, str(L["label"]).rstrip())
                break
    return out


def reprice_hint(why):
    """A one-line pointer to --reprice when every reason a link failed is a price move, else ''."""
    parts = [x.strip() for x in (why or "").split(";") if x.strip()]
    if parts and all(re.search(r": price [+-]?\d+ -> [+-]?\d+$", x) for x in parts):
        return "only prices moved: add --reprice to write the next _vN at the new prices"
    return ""


def qb_unanswered(path):
    """ticket_rules' backup-QB notes for a ticket file ([] when unreadable)."""
    import ticket_rules
    try:
        with open(path) as f:
            return ticket_rules.qb_out_backup_notes(json.load(f))
    except (OSError, ValueError):
        return []


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd in ("ticket", "sgp") and os.path.isdir(argv[2]):
        # Dec 21 audit D: `gambly_link.py ticket work/slate_dec21` died with IsADirectoryError inside send_gate.
        # A link is one slip, so name the files instead of guessing which one to build.
        import publish_scripts
        names = [n for n in publish_scripts.current(argv[2]) if os.path.exists(os.path.join(argv[2], n))]
        print(f"{argv[2]} is a folder -- give one ticket file: "
              + (", ".join(os.path.join(argv[2], n) for n in names) or "no current tickets in it"))
        return 2
    if cmd == "ticket":
        # Dec 10: a rushed 7-leg ticket got its link without send_gate ever running (it would
        # have flagged rule 13, four legs from one NFL game). The link now waits on the gate;
        # --force (the user asked for that ticket as is) builds it anyway and prints the flags.
        flags = gate_flags(argv[2])
        if flags:
            for x in flags:
                print("gate: " + x)
            if "--force" not in argv:
                print("no link: send_gate flagged the ticket -- fix it, or --force when the user asked for it as is")
                return 1
        qb = qb_unanswered(argv[2])
        if qb and "--force-all" not in argv:
            # Dec 20 WSH -290 (Dalton) and Dec 21 KC -770 (DeVito, built with --force for the goalie wait) both
            # lost to the backup QB the why never named: --force no longer covers that note
            for x in qb:
                print("gate: " + x)
            print("no link: answer the backup-QB note in the why (who starts, his record as a starter) -- "
                  "--force does not cover it; --force-all only when the user asked for this ticket as is")
            return 1
        url, why = ticket(argv[2])
    elif cmd == "sgp":
        # rule 45: the big-payout same-game slip. Many legs from one game by design, so send_gate's
        # rule 13 does not apply; the link still needs FanDuel's perfect match on every leg and price,
        # and every leg must follow one script (ticket_rules.sgp_broken)
        import ticket_rules
        with open(argv[2]) as f:
            flags = ticket_rules.sgp_broken(json.load(f))
        for x in flags:
            print("gate: " + x)
        if flags and "--force" not in argv:
            print("no link: the same-game slip breaks one script -- fix it, or --force when the user asked for it as is")
            return 1
        url, why = ticket(argv[2])
    elif cmd == "ufc":
        url, why = ufc(argv[2], argv[3], argv[4:])
    elif cmd == "refresh":
        for k, (u, w) in refresh(argv[2]).items():
            print(f"{k}: {u or 'no link: ' + w}")
        return 0
    elif cmd == "ufc-refresh":
        for k, (u, w) in ufc_refresh(argv[2]).items():
            print(f"{k}: {u or 'no link: ' + w}")
        return 0
    elif cmd == "ask":
        url, why, _ = link(argv[2], [dict(name=x, ref=None, price=None) for x in argv[4:]] or
                           [dict(name="", ref=None, price=None)] * int(argv[3]))
    else:
        print(__doc__)
        return 2
    print(url or "no link: " + why)
    if not url and cmd in ("ticket", "sgp") and "--reprice" not in argv and reprice_hint(why):
        # Dec 18: FanDuel moved WSH prices between three tries and the build re-priced the slip by hand
        # each time; --reprice already writes the next _vN with the new prices.
        print(reprice_hint(why))
    if not url and cmd in ("ticket", "sgp") and "--reprice" in argv:
        with open(argv[2]) as f:
            new = repriced(json.load(f), why)
        if new:
            dest = next_version(argv[2])
            while os.path.exists(dest):
                dest = next_version(dest)
            with open(dest, "w") as f:
                json.dump(new, f, indent=1)
            print(f"repriced: wrote {dest} -- re-run the gates and the link on it")
    return 0 if url else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
