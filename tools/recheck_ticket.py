#!/usr/bin/env python3
"""Re-check a saved ticket against the latest official NBA injury report.

The ticket is built at 8 AM from the morning report, but statuses move all
day: a prop player ruled out at 5 PM stays on a saved ticket unless someone
looks again. This reads the saved legs (build_ticket.py --save) and the
latest report, and prints every leg that now needs attention:

  * a prop on a player now Out / Doubtful / Questionable (build_ticket drops
    those at build time; here they are flagged, the ticket is the user's)
  * an NFL prop on a player now Out / Doubtful / Questionable on ESPN's NFL report
  * an NBA moneyline whose team now has a top-minutes player Out / Doubtful /
    Questionable (a caution: priced in on the record, README 2026-11-24)

    python3 tools/recheck_ticket.py work/slate_nov24/ticket.json [today]
    python3 tools/recheck_ticket.py work/slate_nov24/ticket.json today --final   # by game, KEEP / CAUTION / DROP
"""
import json
import re
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BAD = ("Out", "Doubtful", "Questionable")


def _same(a, b):
    """Same player across sources: same last name, and one first name starts
    with the other ('Mitch Marner' / 'Mitchell Marner', 2026-11-24 -- an exact
    match flagged Marner as missing from Vegas's lines)."""
    import unicodedata

    def fold(x):   # accents dropped: DailyFaceoff 'Slafkovsky', the NHL 'Slafkovský'
        # and FanDuel's team tag: 'Sebastian Aho (CAR)' is Carolina's Aho (2026-11-25:
        # the tag read as his surname and he was flagged as missing from the lines)
        x = re.sub(r"\s*\([A-Za-z]{2,4}\)\s*$", "", x or "")
        return unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower().replace(".", "").split()
    a, b = fold(a), fold(b)
    if len(a) < 2 or len(b) < 2 or a[-1] != b[-1]:
        return a == b
    return a[0].startswith(b[0]) or b[0].startswith(a[0])


ESPN_NHL_INJURIES = "https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/injuries"


def espn_nhl_injured(get=None):
    """Set of player names on ESPN's NHL injury list (any status); None when
    it cannot be read -- then DailyFaceoff's word stands alone."""
    import urllib.request
    try:
        d = (get or (lambda u: json.load(urllib.request.urlopen(u, timeout=30))))(ESPN_NHL_INJURIES)
        return {i["athlete"]["displayName"] for t in d.get("injuries") or [] for i in t.get("injuries") or []}
    except Exception:
        return None


def recheck_nhl(legs, lineups, espn_injured=None):
    """[(label, note)] for NHL prop legs whose player is not in either team's
    projected lines (DailyFaceoff), is on the injured list, or is a game-time
    decision. lineups: [{name: note}] for the game's two teams."""
    out = []
    for L in legs:
        if L.get("lg") != "nhl" or L.get("kind") != "prop":
            continue
        pages = lineups(L.get("id")) or []
        if not any(pages):
            continue                       # page unreachable: say nothing rather than guess
        note = next((v for pg in pages for k, v in pg.items() if k != "__source__" and _same(k, L.get("player"))), None)
        src = next((pg.get("__source__") for pg in pages if pg.get("__source__")), None)
        if note is None:
            out.append((L.get("label"), f"{L.get('player')} is not in either team's projected lines"
                        + (f" ({src})" if src else "") + " -- check he is dressing"))
        elif note:
            if note.startswith("on the injured list") and espn_injured is not None \
                    and not any(_same(n, L.get("player")) for n in espn_injured):
                # 2026-11-27: DailyFaceoff had Kirill Marchenko (TOR) on the injured
                # list; ESPN's NHL injury list did not, and FanDuel still priced
                # and shortened his line -- one source alone is a caution, not a drop
                note = ("listed as injured by DailyFaceoff only -- ESPN's injury list does not have him; "
                        "check he is dressing")
            out.append((L.get("label"), f"{L.get('player')}: {note}"))
    return out


PULL_HOURS = 2


def line_key(L):
    """FanDuel's line text for a saved prop leg ('4+', '9.5' for an over, 'u9.5' for an under). Dec 12: legs
    saved with line + side and no line_text read 'not posted' for all six props on the day's two tickets
    while every one was up at FanDuel."""
    if L.get("line_text"):
        return L.get("line_text")
    import ticket_rules
    line = str(L.get("line") or "").strip()
    if not line:
        return None
    line = line.rstrip("+")
    if ticket_rules.is_under(L):
        return "u" + line
    lab = str(L.get("label") or "")
    return line + "+" if re.search(r"\b" + re.escape(line) + r"\+", lab) else line


def price_check(legs, current, starts=None, now=None, status_of=None, rules=True):
    """[(label, note)] for prop legs whose line is no longer posted, or whose
    price has moved, at FanDuel. current: {(player, market, line_text): price}.
    2026-11-24: told the user four legs had gone from FanDuel when they were
    still posted (the re-run had only chosen other players) -- look, don't guess."""
    out = []
    for L in legs:
        if L.get("kind") != "prop":
            continue
        key = (L.get("player"), L.get("market"), line_key(L))
        if key not in current:
            if _hours_to(starts, L.get("id"), now) > PULL_HOURS:
                # 2026-11-27: at 10:53 AM ET six lines were down; 20 minutes later
                # Kuminga's was back and Shead's had gone -- hours before a game
                # FanDuel pulls and re-posts lines, so this is a caution, not a drop
                out.append((L.get("label"), f"not posted at FanDuel right now -- hours before the game lines come and "
                                            f"go (Nov 27: Kuminga's was back in 20 minutes); recheck within "
                                            f"{PULL_HOURS} hours of the start"))
            elif status_of is not None and L.get("lg") == "nba" and status_of(L.get("player")) is None:
                # Dec 12: Embiid's points under came down 25 min before tip with no report entry; the slip was
                # rebuilt without him and he started (6 points in his first 7 minutes) -- FanDuel was moving
                # the number. Off the report, a pulled line is a caution, not a drop.
                out.append((L.get("label"), "pulled at FanDuel, but he is NOT on the injury report -- most likely "
                                            "the line is being moved, not a scratch (Dec 12: Embiid's came down 25 min "
                                            "before tip and he started); look for his new number before swapping -- if none is "
                                            "posted by tip, take it off (Dec 18: Diabate's came down, he stayed on slip C "
                                            "and played 16 minutes, 4 rebounds)"))
            else:
                out.append((L.get("label"), "this line is no longer posted at FanDuel (pulled -- often a late scratch "
                                            "in the game being repriced; see game news)"))
            continue
        # Dec 12: this was `now, was = ...`, overwriting the clock with a price string -- the next leg's
        # _hours_to() crashed, main() swallowed it, and the whole price check printed "no leg affected"
        price_now, was = current[key], L.get("price")
        try:
            moved = float(str(price_now).replace("+", "")) != float(str(was).replace("+", ""))
        except (TypeError, ValueError):
            moved = False
        if moved:
            out.append((L.get("label"), f"FanDuel now {price_now} (was {was}){_direction(was, price_now)}"
                                         f"{rule_breaks(L.get('label'), 'prop', price_now, was) if rules else ''}"))
    return out


def _hours_to(starts, gid, now=None):
    """Hours until a leg's game starts; 0 when unknown (unknown keeps the drop)."""
    import datetime as dt
    st = (starts or {}).get(str(gid))
    if not st:
        return 0.0
    try:
        t = dt.datetime.fromisoformat(str(st).replace("Z", "+00:00"))
    except ValueError:
        return 0.0
    now = now or dt.datetime.now(dt.timezone.utc)
    return (t - now).total_seconds() / 3600


def _implied(price):
    try:
        a = float(str(price).replace("+", ""))
    except (TypeError, ValueError):
        return None
    return -a / (100 - a) if a < 0 else 100 / (100 + a)


def _direction(was, now):
    """', the market rates it less likely (92.9% -> 90.5%)' in plain words."""
    a, b = _implied(was), _implied(now)
    if a is None or b is None or a == b:
        return ""
    word = "more" if b > a else "less"
    return f", the market rates it {word} likely ({100 * a:.1f}% -> {100 * b:.1f}%)"


def rule_breaks(label, kind, now, was=None):
    """'' always since Dec 14: the coded price rules (12, 15, 28, 32) are retired at the user's word
    ("I never gave u limitation of any kind"), so a price move alone never takes a leg off;
    price_check still prints the move so the leg's case can be re-read."""
    return ""


def _same_team(a, b):
    """'Minnesota Wild' ~ 'Minnesota' ~ 'MIN'-free names: equal, or one name holds the other word-wise."""
    a, b = str(a or "").lower().strip(), str(b or "").lower().strip()
    if not a or not b:
        return False
    return a == b or a.startswith(b + " ") or b.startswith(a + " ") or a.endswith(" " + b) or b.endswith(" " + a)


def ml_check(legs, rows, now=None):
    """[(label, note)] for moneyline legs whose DraftKings price (ESPN) has
    moved since the ticket, with the no-vig chance now. rows: slate_sheet rows.
    Audit D Dec 10: run after the games, it read each final's closing price and
    said 'take it off' -- a started game now gets one 'under way or final' line."""
    out = []
    by = {str(r.get("id")): r for r in rows or []}
    for L in legs:
        if L.get("kind") != "ml":
            continue
        r = by.get(str(L.get("id")))
        if not r or r.get("home_ml") is None or r.get("away_ml") is None:
            continue
        if r.get("start") and _hours_to({str(L.get("id")): r["start"]}, L.get("id"), now) < 0:
            out.append((L.get("label"), "game under way or final -- price moves no longer apply"))
            continue
        # Dec 22: "Minnesota Wild" never equalled the sheet's home name, so every home leg read the
        # road team's price (MIN -215 shown as "now +170")
        tm = L.get("team")
        home = _same_team(tm, r.get("home")) or _same_team(tm, r.get("home_name"))
        away = _same_team(tm, r.get("away")) or _same_team(tm, r.get("away_name"))
        if home == away:
            continue                              # unknown or ambiguous team: no price claim
        # Dec 12: was `now = ...` -- the same clock-overwrite bug as price_check
        price_now = r["home_ml"] if home else r["away_ml"]
        try:
            moved = float(price_now) != float(str(L.get("price")).replace("+", ""))
        except (TypeError, ValueError):
            continue
        if moved:
            mh = r.get("market_home")
            p = "" if mh is None else f", {round(100 * (mh if home else 1 - mh))}% no-vig"
            out.append((L.get("label"), f"DraftKings now {int(price_now):+d} (was {L.get('price')}){p}"
                                         f"{_direction(L.get('price'), price_now)}{rule_breaks(L.get('label'), 'ml', price_now, L.get('price'))}"))
    return out


def total_check(legs, fd_rows):
    """[(label, note)] for game-total legs whose FanDuel main total has moved off the saved line. Dec 12: the
    same-game slip's 'Under 215.5' sat on the main total market; by 2 PM the main total was 213.5, so the slip's
    selection no longer meant 215.5 and nothing re-checked a total leg. fd_rows: slate_prices.rows()."""
    out = []
    for L in legs:
        if L.get("kind") != "total" or L.get("side") not in ("over", "under"):
            continue
        lab = str(L.get("label") or "")
        r = next((r for r in fd_rows or [] if lab.startswith(r.get("game") or "\0")), None)
        main = ((r or {}).get("total") or {}).get(L["side"])
        if not main:
            continue
        try:
            moved = float(main[0]) != float(L.get("line"))
        except (TypeError, ValueError):
            continue
        if moved:
            out.append((lab, f"FanDuel's main total is now {main[0]:g} ({L['side']} {main[1]}) -- the saved "
                             f"{L.get('line')} is an alternate line now; rebuild the leg and its link"))
    return out


def saved_files(path):
    """[(file name, what)] of the 2x and ladder saved with this ticket."""
    stem = os.path.splitext(os.path.basename(path))[0]
    pre = "ticket_" if stem == "ticket" else stem + "_"
    return [(pre + "2x.json", "2x"), (pre + "ladder.json", "ladder stand-in")]


def recheck(legs, status_fn, team_out_fn=None, nfl_status_fn=None):
    """[(leg label, note)] for legs that need a look. status_fn(display name)
    -> report status or None; team_out_fn(team abbr) -> [(name, min, status)];
    nfl_status_fn(display name) -> ESPN NFL report status or None (2026-11-25:
    NFL prop legs were never re-checked)."""
    out = []
    for L in legs:
        if L.get("lg") == "nfl" and L.get("kind") == "prop" and nfl_status_fn:
            st = nfl_status_fn(L.get("player") or "")
            if st in BAD:
                out.append((L.get("label"), f"{L.get('player')} is now {st} on ESPN's NFL injury report"))
            continue
        if L.get("lg") != "nba":
            continue
        if L.get("kind") == "prop":
            st = status_fn(L.get("player") or "")
            if st in BAD:
                out.append((L.get("label"), f"{L.get('player')} is now {st} on the official report"))
        elif L.get("kind") == "ml" and team_out_fn:
            try:
                miss = team_out_fn(L.get("team"))
            except Exception:
                miss = []
            if miss:
                out.append((L.get("label"), "caution: " + ", ".join(f"{n} ({s})" for n, _, s in miss)))
    return out


def snapshot(legs, current, rows):
    """{leg label: current price} -- FanDuel for props, DraftKings for winners."""
    by = {str(r.get("id")): r for r in rows or []}
    snap = {}
    for L in legs:
        if L.get("kind") == "prop":
            snap[L.get("label")] = current.get((L.get("player"), L.get("market"), line_key(L)))
        elif L.get("kind") == "ml":
            # Dec 12: UNC Wilmington (college -- no slate_sheet row) read "not posted" all day; a winner whose
            # game has no priced row was not checked, so it gets no entry rather than a None
            r = by.get(str(L.get("id"))) or {}
            if L.get("team") not in (r.get("home"), r.get("away")) or r.get("home_ml") is None:
                continue
            snap[L.get("label")] = r.get("home_ml") if L.get("team") == r.get("home") else r.get("away_ml")
    return snap


def ml_chance(legs, rows):
    """{leg label: DraftKings no-vig chance now} for moneyline legs."""
    by = {str(r.get("id")): r for r in rows or []}
    out = {}
    for L in legs:
        r = by.get(str(L.get("id"))) or {}
        if L.get("kind") == "ml" and r.get("market_home") is not None:
            out[L.get("label")] = r["market_home"] if L.get("team") == r.get("home") else 1 - r["market_home"]
    return out


def log_prices(path, legs, current, rows, now=None):
    """Append one line to price_log.jsonl beside the saved ticket: every leg's
    current price (FanDuel for props, DraftKings for winners) with the time.
    2026-11-24: prices moved a lot through the day (Hertl 1+ shots -1300 ->
    -950) and nothing kept the path, so "does a drifting price predict a
    loss?" could never be tested. This builds that history."""
    import datetime as dt
    snap = snapshot(legs, current, rows)
    rec = dict(t=(now or dt.datetime.now(dt.timezone.utc)).isoformat()[:19], prices=snap)
    out = os.path.join(os.path.dirname(os.path.abspath(path)), "price_log.jsonl")
    with open(out, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return out


def pull_history(path):
    """'Pulled earlier and posted again: Jonathan Kuminga (down 15:53-15:55 UTC)'
    from price_log.jsonl beside the ticket: legs whose line was missing at an
    earlier re-check and is posted in the latest one. 2026-11-27: six lines
    went down at 10:53 AM ET and were back within the hour -- a pull is not
    news until it lasts. '' when nothing came back."""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(path)), "price_log.jsonl")) as f:
            recs = [json.loads(x) for x in f if x.strip()]
    except (OSError, ValueError):
        return ""
    if len(recs) < 2:
        return ""
    last = recs[-1].get("prices") or {}
    back, still = [], []
    for lab, now in last.items():
        down = [r["t"][11:16] for r in recs[:-1] if lab in (r.get("prices") or {}) and r["prices"][lab] is None]
        who = lab.split(":")[0]
        if now is None and down:
            # missing now and at an earlier check too: say since when
            still.append(f"{who} (down since {down[0]} UTC, {len(down) + 1} checks)")
        elif now is not None and down:
            back.append(f"{who} (down {down[0]}" + (f"-{down[-1]}" if down[-1] != down[0] else "") + " UTC)")
    out = []
    if back:
        out.append("Pulled earlier and posted again: " + "; ".join(back))
    if still:
        out.append("Still not posted across checks: " + "; ".join(still))
    return "\n".join(out)


def game_news(legs, rows, team_out_fn, report_rows=None, mmdd=None):
    """['DET @ ORL: Detroit Pistons without Cade Cunningham (34.1 min, Out)', ...]
    -- top-minutes players out or doubtful/questionable on EITHER team of each
    NBA game on the ticket. 2026-11-24: Cade Cunningham went Out at 6:30 PM;
    the re-check only looked at ticket players, so all it said was that two
    Detroit prop lines had vanished (FanDuel repricing after the news)."""
    ids = {str(L.get("id")) for L in legs if L.get("lg") == "nba"}
    out = []
    for r in rows or []:
        if str(r.get("id")) not in ids or r.get("lg") != "nba":
            continue
        for abbr, name in ((r.get("away"), r.get("away_name")), (r.get("home"), r.get("home_name"))):
            try:
                miss = team_out_fn(abbr) or []
            except Exception:
                miss = []
            if miss:
                out.append(f"{r.get('game')}: {name or abbr} without " +
                           ", ".join(f"{n} ({m:g} min, {st})" for n, m, st in miss))
                # Dec 15 (slip B: Cissoko u8.5 pts with Camara, 33.7 min, Questionable): an under prop's volume
                # rises when a top-minutes TEAMMATE sits -- say so while the status can still change
                # Doubtful players almost always sit and are usually already priced (Dec 15: Lillard, Doubtful, had
                # missed 3 straight) -- only a true game-time call can change the under's volume after the build
                maybe = [n for n, m, st in miss if str(st) in ("Questionable", "Day-To-Day", "GTD")]
                for L in legs:
                    if (maybe and L.get("kind") == "prop" and str(L.get("side")) == "under" and str(L.get("id")) == str(r.get("id"))
                            and str(L.get("team") or "").upper() == str(abbr or "").upper()
                            and L.get("player") not in maybe):
                        out.append(f"UNDER AT RISK: {L.get('label')} -- if {', '.join(maybe)} sits, those minutes and "
                                   "shots go to teammates; re-check at the final report")
            # 2026-11-24: Orlando had Banchero, Isaac and three more out all
            # along -- long absences are not in "recent minutes", so the news
            # showed only Detroit's scratch and the Magic pick missed that both
            # sides were short. List every player Out on the report too.
            outs = sorted(x["player"].split(", ")[-1] + " " + x["player"].split(", ")[0]
                          for x in report_rows or [] if x.get("date") == mmdd and x.get("team") == name
                          and x.get("status") == "Out")
            if outs:
                out.append(f"{r.get('game')}: {name} has {len(outs)} Out on the report -- " + ", ".join(outs))
    return out


def star_out_flags(legs, team_out_fn):
    """[(leg label, note)] for an NBA over whose OWN team has a top-minutes player Out that the leg's reason
    does not name (news since the build). Dec 7 post-mortem: Giannis was ruled Out at the final report, the
    price on Davion Mitchell 20+ P+A shortened (more usage), and MIA lost by 28 -- Mitchell sat the last 4:13
    one short. Not a cut (no study yet): it says re-check the CURRENT spread and team total before sending."""
    out, cache = [], {}
    for L in legs:
        import ticket_rules as T
        if L.get("lg") != "nba" or not L.get("team") or T.is_under(L):
            continue
        t = L["team"]
        if t not in cache:
            try:
                cache[t] = [x for x in (team_out_fn(t) or []) if x[2] == "Out"]
            except Exception:
                cache[t] = []
        why = str(L.get("why") or "").lower()
        new = [f"{n} ({m:g} min)" for n, m, _ in cache[t]
               if not any(len(w) > 3 and w.lower().strip(".") in why for w in n.split())]
        if new and L.get("kind") == "ml":
            # Dec 18 post-mortem (LESSONS 56): the Knicks ML anchor carried this note (Shamet out) and was only
            # re-priced -255 -> -350; NY lost 105-108 while every prop on slip B hit
            out.append((L.get("label"), f"own team ({t}) now without {', '.join(new)} -- a moneyline does not "
                                        f"absorb its own late outs: on slip B rebuild props-only on the same script; "
                                        f"on ticket A re-make the case or swap the leg (LESSONS 56)"))
        elif new:
            out.append((L.get("label"), f"own team ({t}) now without {', '.join(new)} -- re-check the CURRENT "
                                        f"spread and team total: a team that loses its top player can be blown out "
                                        f"and the over loses its 4th-quarter minutes (Dec 7 Mitchell)"))
    return out


def opp_out_flags(legs, rows, team_out_fn, min_out=3):
    """[(leg label, note)] for an NBA over whose OPPONENT has `min_out`+ top-minutes players Out. Dec 21
    post-mortem: Randle 15+ pts (35+ min in his last five) played 22 in a 112-95 win over a Portland side
    missing five -- the favourite's star sat with the lead. Not a cut (no study yet): a note to check the
    spread before keeping a star's over on slip C."""
    import ticket_rules as T
    teams = {str(r.get("id")): (r.get("away"), r.get("home")) for r in rows or [] if r.get("lg") == "nba"}
    out, cache = [], {}
    for L in legs:
        g = teams.get(str(L.get("id")))
        if L.get("lg") != "nba" or not g or not L.get("team") or T.is_under(L) or L.get("kind") == "ml":
            continue
        opp = g[1] if str(L["team"]).upper() == str(g[0] or "").upper() else g[0] if str(L["team"]).upper() == str(g[1] or "").upper() else None
        if not opp:
            continue
        if opp not in cache:
            try:
                cache[opp] = [x for x in (team_out_fn(opp) or []) if x[2] == "Out"]
            except Exception:
                cache[opp] = []
        if len(cache[opp]) >= min_out:
            out.append((L.get("label"), f"opponent ({opp}) without {len(cache[opp])} rotation players "
                                        f"({', '.join(n for n, _, _ in cache[opp][:4])}) -- blowout risk: a big lead "
                                        f"sits the starters in the 4th; check the spread (Dec 21 Randle, 22 min)"))
    return out


def unsubmitted(rep, mmdd, legs, rows):
    """Teams in the ticket's NBA games that the report lists as NOT YET
    SUBMITTED for the day: their players' statuses are not in yet, so 'no
    leg affected' would be false comfort (2026-11-24)."""
    ids = {str(L.get("id")) for L in legs if L.get("lg") == "nba"}
    if not ids:
        return []     # Dec 20 early ticket (NFL only): printed 'Atlanta Hawks: report NOT YET SUBMITTED'
    names = {n for r in rows or [] if str(r.get("id")) in ids for n in (r.get("home_name"), r.get("away_name")) if n}
    if ids and rows and not names:
        return []     # Dec 16 audit D: games not on this slate listed every team that had not filed (CLE, SA)
    return sorted({t for d, _, t in rep.get("not_submitted") or [] if d == mmdd and (not names or t in names)})


def off_slate(legs, rows, day):
    """A plain line when none of the ticket's games is on the day's slate, else ''. Dec 16 audit D: re-checking
    the Dec 15 slip with today's date said all four props were 'pulled at FanDuel' -- the game was over."""
    ids = {str(L.get("id")) for L in legs if L.get("id")}
    if not ids or not rows or ids & {str(r.get("id")) for r in rows}:
        return ""
    return (f"None of this ticket's games is on {day}'s slate (already played, or another day) -- nothing to "
            "re-check; pass the ticket's own date")


def text(flags, asof=None, pending=(), leagues=None):
    head = f"Ticket re-check against the official NBA injury report{f' of {asof}' if asof else ''}:"
    if leagues is not None and "nba" not in leagues:
        # Dec 13 hourly: the 8-leg NFL anytime-TD ticket printed "the official NBA injury report" -- its legs are
        # checked against ESPN's NFL injury report and FanDuel's prices
        names = sorted(x.upper() for x in leagues if x)
        head = f"Ticket re-check ({', '.join(names)}) against ESPN's injury report and FanDuel's prices:"
    wait = [f"  {t}: report NOT YET SUBMITTED -- its players' statuses are not in; check again" for t in pending]
    if not flags and not wait:
        return head + " no leg affected."
    if not flags:
        return "\n".join([head] + wait + ["  no leg affected among the teams that have reported."])
    # 2026-11-27: Marchenko printed "on the injured list" and, on a later line,
    # "FanDuel now -1600 ... more likely" -- read alone it looked like two
    # answers. One line per leg, its drop reasons first, says it once.
    by, order = {}, []
    for lab, note in flags:
        if lab not in by:
            order.append(lab)
        by.setdefault(lab, []).append(note)
    lines = []
    for lab in order:
        ns = sorted(by[lab], key=lambda n: not any(w in n for w in DROP_WORDS))
        tag = "DROP: " if any(w in n for n in ns for w in DROP_WORDS) else ""
        lines.append(f"  {tag}{lab} -- " + "; ".join(ns))
    return "\n".join([head] + wait + lines)


CATCH_MARKETS = ("Receptions", "Receiving Yards", "Rush + Rec Yards")


def _passers(s):
    """{team: season passing-yards leader} from an ESPN summary's leaders; {} when unreadable. Dec 7: SEA's
    backup Nick Mullens was inactive and the gate took JSN off for "its own QB is Out" while Darnold started."""
    out = {}
    try:
        for t in s.get("leaders") or []:
            for c in t.get("leaders") or []:
                if c.get("name") == "passingYards" and c.get("leaders"):
                    out[t["team"]["abbreviation"]] = c["leaders"][0]["athlete"]["displayName"]
    except (KeyError, TypeError, IndexError):
        return {}
    return out


def _backup_qb(team, name, passers):
    """True when the team has a known passing leader and this QB is not him (a backup listed is no news)."""
    return bool(passers.get(team)) and passers[team] != name


def _not_pre(s):
    """True when an ESPN summary's game is under way or final."""
    try:
        return s["header"]["competitions"][0]["status"]["type"]["state"] in ("in", "post")
    except (KeyError, IndexError, TypeError):
        return False


def nfl_qb_flags(legs, summary):
    """[(leg label, note)] for every NFL leg whose game has a QB listed Out / Doubtful /
    Questionable (checklist item 13: a QB change kills every leg on that team). summary(game
    id) -> ESPN summary JSON. Dec 6: CIN ML -355 went on the 8 AM build with Burrow
    questionable and only a note in the reason; recheck flagged nothing for team legs."""
    out, cache = [], {}
    for L in legs:
        if L.get("lg") != "nfl" or not L.get("id"):
            continue
        gid = str(L["id"])
        if gid not in cache:
            try:
                s = summary(gid)
                if _not_pre(s):
                    # Dec 15 audit D: run after MNF it still said 'Lawrence is Questionable -- wait for the
                    # inactive list' on a final game; once a game starts the injury list is history
                    cache[gid] = []
                    continue
                lead = _passers(s)
                cache[gid] = [(t["team"]["abbreviation"], i["athlete"]["displayName"], i.get("status"))
                              for t in s.get("injuries") or [] for i in t.get("injuries") or []
                              if ((i.get("athlete") or {}).get("position") or {}).get("abbreviation") == "QB"
                              and i.get("status") in BAD
                              and not _backup_qb(t["team"]["abbreviation"], i["athlete"]["displayName"], lead)]
            except Exception:
                cache[gid] = []
        for team, name, st in cache[gid]:
            whose = "its own" if team == L.get("team") else "the other side's"
            if (whose == "its own" and L.get("kind") == "prop" and st in ("Out", "Doubtful")
                    and str(L.get("market") or "") in CATCH_MARKETS):
                # Dec 6 post-mortem: McBride 5+ catches was 12/12 with Beck throwing; with the backup he saw 4
                # targets. A pass-catcher's log was built with another QB -- the leg is off
                out.append((L.get("label"), f"its own QB {name} ({team}) is {st} -- his catch numbers came with "
                                            f"another QB throwing: take it off"))
                continue
            out.append((L.get("label"), f"{whose} QB {name} ({team}) is {st} -- wait for the inactive list"))
    return out


def nfl_inactive_flags(legs, summary):
    """[(leg label, note)] for NFL legs whose own team has a QB/RB/WR/TE ruled inactive on game day
    (ESPN fantasyStatus INACTIVE: questionable through Friday, out at the 90-minute list). Dec 6: Tee
    Higgins was a surprise inactive and CIN ML -355 (on the 8 AM ticket) was pulled by hand under rule
    11; CIN lost 10-27. Players ruled OUT by Friday were known at the build and are not flagged."""
    out, cache = [], {}
    for L in legs:
        if L.get("lg") != "nfl" or not L.get("id") or not L.get("team"):
            continue
        gid = str(L["id"])
        if gid not in cache:
            try:
                s = summary(gid)
                lead = _passers(s)
                cache[gid] = [(t["team"]["abbreviation"], i["athlete"]["displayName"],
                               ((i.get("athlete") or {}).get("position") or {}).get("abbreviation"),
                               str((t.get("team") or {}).get("id") or ""), str(i["athlete"].get("id") or ""))
                              for t in s.get("injuries") or [] for i in t.get("injuries") or []
                              if ((i.get("details") or {}).get("fantasyStatus") or {}).get("description") == "INACTIVE"
                              and ((i.get("athlete") or {}).get("position") or {}).get("abbreviation") in SKILL
                              and not (((i.get("athlete") or {}).get("position") or {}).get("abbreviation") == "QB"
                                       and _backup_qb(t["team"]["abbreviation"], i["athlete"]["displayName"], lead))]
            except Exception:
                cache[gid] = []
        for team, name, pos, *ids in cache[gid]:
            # Dec 7: RB Jadarian Price was Out at the build and named in JSN's reason ("RB Price out") --
            # an absence the leg was built on is not a change since the build
            if name.split()[-1].lower() in str(L.get("why") or "").lower():
                continue
            if team == L.get("team"):
                # Dec 18 audit D: WRs Cowing and Cooks (SF, 3rd and 2nd on ESPN's depth chart) were flagged on
                # every SF and LAC leg of Dec 17's slip -- 8 lines for two depth players. ESPN's depth chart
                # names the starters: a listed non-starter is skipped; a starter is said plainly
                # an under on his own team (team total under, player under) gains from his absence
                if "under" in f"{L.get('kind') or ''} {L.get('side') or ''} {L.get('label') or ''}".lower():
                    continue
                st = starters(ids[0]) if len(ids) == 2 and ids[0] else None
                if st and ids[1] and ids[1] not in st:
                    continue
                if st:
                    out.append((L.get("label"), f"{pos} {name} ({team}) is a game-day inactive and a starter on "
                                                f"ESPN's depth chart -- rule 11 takes the leg off"))
                    continue
                # Dec 13 SNF: "rule 11 takes the leg off if he starts" was printed for WR Skyler Bell, a depth
                # player who could not start -- he is inactive; the question is whether he was a starter
                out.append((L.get("label"), f"{pos} {name} ({team}) is a game-day inactive -- changed since the build: "
                                            f"if he is one of {team}'s starters, rule 11 takes the leg off; "
                                            f"a depth player's absence is not a reason"))
    return out


SKILL = ("QB", "RB", "WR", "TE")
_STARTERS = {}


def starters(team_id, fetch=None):
    """{athlete id} first in each offensive slot of ESPN's NFL depth chart for team_id; None when unreadable.
    Each slot lists its players in depth order (Dec 18: SF wr slot 1 = 16737, 3043116, 4575665 Cowing, ...)."""
    if team_id in _STARTERS:
        return _STARTERS[team_id]
    import datetime as dt
    import re as _re
    url = (f"https://sports.core.api.espn.com/v2/sports/football/leagues/nfl/seasons/"
           f"{dt.date.today().year}/teams/{team_id}/depthcharts")
    try:
        if fetch is None:
            import urllib.request
            with urllib.request.urlopen(url, timeout=20) as r:
                d = json.loads(r.read())
        else:
            d = fetch(url)
        off = next(c for c in d.get("items") or [] if "qb" in (c.get("positions") or {}))
        first = {}
        for k, v in off["positions"].items():
            for a in v.get("athletes") or []:
                m = _re.search(r"athletes/(\d+)", (a.get("athlete") or {}).get("$ref", ""))
                if m:
                    first.setdefault((k, a.get("slot")), m.group(1))
        out = set(first.values()) or None
    except Exception:
        out = None
    _STARTERS[team_id] = out
    return out


DOG_ML = 150      # a team at +150 or longer is expected to trail
FAV_ML = -150     # a team shorter than -150 is expected to lead


def script_flags(legs, rows):
    """[(leg label, note)] for NFL props whose game script works against them (Dec 6 post-mortems):
    a QB passing under on a team expected to trail (McCarthy U1.5 TDs, NYG +260, threw 2 chasing), and
    a rushing over on a team not clearly favoured (Cook 70+ needed BUF to lead; BUF lost). rows:
    slate_sheet rows with home/away and home_ml/away_ml."""
    by = {str(r.get("id")): r for r in rows or []}
    out = []
    for L in legs:
        if L.get("lg") != "nfl" or L.get("kind") != "prop" or not L.get("team"):
            continue
        r = by.get(str(L.get("id")))
        if not r or r.get("home_ml") is None or r.get("away_ml") is None:
            continue
        ml = r["home_ml"] if L.get("team") == r.get("home") else r["away_ml"] if L.get("team") == r.get("away") else None
        if ml is None:
            continue
        mk = str(L.get("market") or "")
        import prop_hits as _PH
        under = _PH.is_under(L)  # Dec 8: also 'Name: u2.5 ...' labels
        if under and mk.startswith("Passing") and float(ml) >= DOG_ML:
            out.append((L.get("label"), f"game script against it: {L['team']} is {int(float(ml)):+d} and expected to "
                                        f"trail -- a trailing team throws (Dec 6: McCarthy U1.5 TDs): take it off"))
        if not under and mk in ("Rushing Yards", "Rushing Attempts") and float(ml) > FAV_ML:
            out.append((L.get("label"), f"game script not set: {L['team']} is {int(float(ml)):+d}, not a clear "
                                        f"favourite -- a rushing over needs his team leading (Dec 6: Cook 70+): take it off"))
    return out


def main(path, day, final=False):
    import datetime as dt
    import key_absences as K
    import nba_injury_report as R
    _, txt = R.latest()
    rep = R.parse(txt or "") if txt else {"rows": [], "asof": None}
    mmdd = dt.date.fromisoformat(day).strftime("%m/%d/%Y")
    status = {r["player"]: r["status"] for r in rep["rows"] if r["date"] == mmdd}   # report names are unique enough
    team_out = lambda abbr: K.key_missing(K.recent_minutes(abbr, day), status)
    import prop_hits
    with open(path) as f:
        legs = prop_hits.legs_of(json.load(f))   # Dec 15 audit D: a {"legs": [...]} file crashed here
    import build_ticket as BT
    nfl = BT.nfl_status() if any(L.get("lg") == "nfl" for L in legs) else {}
    flags = recheck(legs, lambda n: K.status_of(n, status), team_out, lambda n: K.status_of(n, nfl))
    import nhl_goalies as NG
    import urllib.request
    cache = {}

    def lineups(gid):
        if gid not in cache:
            try:
                s = json.load(urllib.request.urlopen(
                    f"https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/summary?event={gid}", timeout=30))
                comps = s["header"]["competitions"][0]["competitors"]
                cache[gid] = [NG.fetch_lineup(c["team"]["displayName"]) for c in comps]
            except Exception:
                cache[gid] = []
        return cache[gid]
    try:
        import build_ticket as B
        import slate_sheet
        rows = slate_sheet.main(day)
        gone = off_slate(legs, rows, day)
        if gone:
            return gone
        pg = B._fd_props(rows)
        current = {(p["name"], p.get("market"), str(p.get("line"))): p.get("price") for g in pg for p in g["props"]}
        starts = {str(r.get("id")): r.get("start") for r in rows}
        # the report's status only when it was read: an empty report says nothing about who is off it
        off = (lambda n: K.status_of(n, status)) if status else None
        # Dec 13 audit: a list the user asked for (ticket_td8.json: 8 anytime TDs, 7 of them priced outside the
        # script window on purpose) got "now breaks rule 32 ... take it off" for one leg that drifted 5 cents --
        # the price rules are for the script tickets; other tickets get the move, not the order
        rules = os.path.basename(path).startswith(("ticket_script", "sgp"))
        prices = (price_check(legs, current, starts, status_of=off, rules=rules) if current else []) + ml_check(legs, rows) + script_flags(legs, rows)
        if any(L.get("kind") == "total" for L in legs):
            import slate_prices
            prices += total_check(legs, slate_prices.rows(day))
        snap = snapshot(legs, current, rows)
        try:
            log_prices(path, legs, current, rows)
        except OSError:
            pass
        prices_ok = bool(current)
    except Exception as e:
        # Dec 12: a crash here (price_check's clock bug) printed "no leg affected" -- say the price check did
        # not run, so a silent failure never reads as a clean ticket
        prices, rows, snap, prices_ok = [("all legs", f"PRICE CHECK DID NOT RUN ({type(e).__name__}: {e}) -- FanDuel "
                                                "prices and pulled lines were NOT checked; re-run before sending")], [], None, False
    inj = espn_nhl_injured() if any(L.get("lg") == "nhl" for L in legs) else None
    def nfl_summary(gid):
        return json.load(urllib.request.urlopen(
            f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={gid}", timeout=30))
    allf = flags + recheck_nhl(legs, lineups, inj) + prices + nfl_qb_flags(legs, nfl_summary) + nfl_inactive_flags(legs, nfl_summary)
    allf += star_out_flags(legs, team_out) + opp_out_flags(legs, rows, team_out)
    pending = unsubmitted(rep, mmdd, legs, rows)
    news = game_news(legs, rows, team_out, rep.get("rows"), mmdd)
    if final:
        games = {str(r.get("id")): r.get("game") for r in rows or []}
        try:
            import build_ticket as B
            rec = B.prop_record()
        except Exception:
            rec = {}
        saved = {}
        # the 2x and ladder saved with THIS ticket: ticket_2x.json beside
        # ticket.json, ticket_safe_2x.json beside ticket_safe.json (2026-11-25)
        for fname, name in saved_files(path):
            try:
                saved[name] = [L.get("label") for L in json.load(open(os.path.join(os.path.dirname(path), fname)))]
            except (OSError, ValueError):
                pass
        import datetime as _dt
        now_utc = _dt.datetime.now(_dt.timezone.utc)

        def _begun(r):
            try:
                return _dt.datetime.fromisoformat(str(r.get("start")).replace("Z", "+00:00")) <= now_utc
            except ValueError:
                return False
        started = {str(r.get("id")) for r in rows or [] if r.get("start") and _begun(r)}
        out = final_text(legs, allf, games, rep.get("asof"), now_prices=snap, now_chance=ml_chance(legs, rows), record=rec,
                         saved=saved, started=started)
        back = [d for d in (json.load(open(path + ".dropped")) if os.path.exists(path + ".dropped") else [])]
        rep_ok = bool(rep.get("asof") and rep.get("rows"))

        fresh = fresh_fn(rep_ok, prices_ok, cache, nfl_ok=bool(nfl))
        now = note_dropped(path, legs, allf, fresh=fresh, started=started)
        back = [d for d in back if d not in now]
        if back:
            out += "\nBack on the ticket (no longer a drop on this report): " + "; ".join(back)
        ph = pull_history(path)
        return "\n".join([f"NOTE: {t} has NOT YET SUBMITTED its injury report -- recheck before tip." for t in pending]
                         + [out] + ([ph] if ph else [])
                         + (["Game news (either team, top minutes):"] + [f"  {n}" for n in news] if news else []))
    ph = pull_history(path)
    return text(allf, rep.get("asof"), pending, {L.get("lg") for L in legs}) + (f"\n{ph}" if ph else "") + (
        "\nGame news (either team, top minutes):\n" + "\n".join(f"  {n}" for n in news) if news else "")


def fresh_fn(rep_ok, prices_ok, lineups, nfl_ok=False):
    """fn(leg) -> may a drop on this leg be undone on this run? Only when its
    own sources were read: FanDuel's prices (a pulled line is a drop --
    2026-11-25 Holloway), and the NBA report (NBA legs) or that game's NHL
    lines (NHL legs). Anything else (NFL, college) keeps its drop."""
    def fresh(L):
        if not prices_ok:
            return False
        if L.get("lg") == "nhl":
            got = lineups.get(L.get("id"), lineups.get(str(L.get("id"))))
            return bool(got) and all(got)
        if L.get("lg") == "nfl":
            # 2026-11-26: Worthy was dropped at 12:15 PM (FanDuel pulled his line),
            # the line came back and the 4:10 PM recheck said KEEP, but an NFL drop
            # was never undone -- the grader kept leaving him out. With prices and
            # ESPN's NFL report both read this run, the current drops are the list.
            return bool(nfl_ok)
        return bool(rep_ok) and L.get("lg") == "nba"
    return fresh


def note_dropped(path, legs, flags, fresh=False, started=()):
    """Record the legs this --final run DROPs in <ticket>.dropped (labels,
    added to any earlier drops), so grade_picks grades the ticket the user
    keeps. The saved ticket itself is never rewritten. 2026-11-25: Evgeni
    Malkin was dropped (injured list) but the tracker still counted all 70."""
    notes = {}
    for lab, why in flags:
        notes.setdefault(lab, []).append(why)
    # a leg whose game has started is already bet and can no longer be dropped:
    # FanDuel takes pre-game lines down at tip, which read as "no longer posted"
    # (2026-11-25 6:45 PM: Klay, Edgecombe -- both reached -- and Brown dropped
    # mid-game in MIA @ PHI). Drops made before the start stand.
    begun = {str(x) for x in started}
    drop = [L.get("label") for L in legs if verdict(notes.get(L.get("label"), []))[0] == "DROP"
            and str(L.get("id")) not in begun]
    side = path + ".dropped"
    try:
        old = json.load(open(side))
    except (OSError, ValueError):
        old = []
    # With a fresh injury report the current drops are the whole list: a player
    # upgraded since (2026-11-25: Brunson Questionable at 12:45 PM) comes back.
    # Without one (report unreadable) earlier drops are kept, never cleared.
    # fresh: True / False, or fn(leg) -> was this leg's own source read this run
    ok = fresh if callable(fresh) else (lambda L: fresh)
    by = {L.get("label"): L for L in legs}
    keep_old = [d for d in old if d not in drop and (not (d in by and ok(by[d])) or str(by[d].get("id")) in begun)]
    new = [d for d in old if d in drop or d in keep_old] + [d for d in drop if d not in old]
    if new != old:
        json.dump(new, open(side, "w"), indent=1)
    return new


DROP_WORDS = ("is now Out", "is now Doubtful", "is now Questionable", "on the injured list", "no longer posted")


def verdict(notes):
    """('DROP' | 'CAUTION' | 'KEEP', reasons) for one leg's re-check notes. A
    drop follows the ticket's own build rules (a prop player Out / Doubtful /
    Questionable is left off; a line no longer posted cannot be bet); anything
    else that changed is a caution and the leg stays -- the user decides."""
    if any(w in n for n in notes for w in DROP_WORDS):
        return "DROP", notes
    if any(not n.startswith(("FanDuel now", "DraftKings now")) for n in notes):
        return "CAUTION", notes
    return "KEEP", notes


def final_text(legs, flags, games=None, asof=None, now_prices=None, now_chance=None, record=None, saved=None,
               started=()):
    """The final ticket by game: each leg KEEP / CAUTION / DROP with its notes,
    then the kept count and -- when prices are known -- the kept legs' all-win
    chance and payout at the current prices (a price move can move a prop into
    another band of the record: Hertl -1300 -> -950, 2026-11-24).
    games: {event id: 'AWAY @ HOME'}."""
    notes = {}
    for lab, note in flags:
        notes.setdefault(lab, []).append(note)
    by = {}
    for L in legs:
        by.setdefault(str(L.get("id")), []).append(L)
    out = [f"Final ticket, re-checked{f' (injury report {asof})' if asof else ''}:"]
    kept = 0
    for gid, ls in by.items():
        out.append(f"  {(games or {}).get(gid) or gid}")
        for L in ls:
            v, why = verdict(notes.get(L.get("label"), []))
            if str(L.get("id")) in {str(x) for x in started}:
                # under way: already bet; a pulled pre-game line means nothing now
                v, why = "LIVE", []
            kept += v != "DROP"
            out.append(f"    {v:7} {L.get('label')}" + (f" -- {'; '.join(why)}" if why else ""))
    out.append(f"{kept} of {len(legs)} legs stay.")
    if now_prices is not None:
        kept_legs = [L for L in legs if verdict(notes.get(L.get("label"), []))[0] != "DROP"
                     or str(L.get("id")) in {str(x) for x in started}]
        # 2026-11-26 8 PM: two of three games were under way and the line read
        # "pays about 3.73x at current prices" -- in-play prices on legs already
        # bet. A started leg keeps its saved price; only open games are repriced.
        began = {str(x) for x in started}
        pre = {k: v for k, v in (now_prices or {}).items()
               if not any(L.get("label") == k and str(L.get("id")) in began for L in legs)}
        out.append(all_win_line(kept_legs, pre, now_chance or {}, record or {}))
        # fresh suggestions only from games not yet started: a 6:45 PM recheck
        # must not offer a leg in the 5 PM game already under way (2026-11-25)
        open_legs = [L for L in kept_legs if str(L.get("id")) not in {str(x) for x in started}]
        b = best_2x(leg_odds(open_legs, now_prices, now_chance or {}, record or {}) or [])
        if b:
            out.append(f"Most likely 2x from these legs: {_legs(len(b['legs']))}, about {100 * b['chance']:.0f}% all win, "
                       f"pays {b['pays']:.2f}x -- " + "; ".join(_short(L, now_prices) for L in b["legs"]) + ".")
        lad = ladder_now(open_legs, now_prices, now_chance or {}, record or {})
        if lad:
            out.append(lad)
        live = {L.get("label") for L in legs if str(L.get("id")) in {str(x) for x in started}}
        quiet = {k: v for k, v in notes.items() if k not in live}      # started legs are not drops
        for name, labels in (saved or {}).items():
            out.append(saved_line(name, labels, legs, quiet, now_prices, now_chance or {}, record or {}))
    return "\n".join(out)


def ladder_now(kept, now_prices, now_chance, record):
    """The ladder stand-in worked out again on the kept legs at current prices
    (one leg per game, up to 6, paying 2x-5x, likeliest) -- 2026-11-25: the
    morning's stand-in slid to 1.93x by 1 PM, under the ladder's 2x floor,
    and nothing offered one that still fits. "" when nothing does."""
    import math
    import build_ticket as B
    odds = leg_odds(kept, now_prices, now_chance, record) or []
    games = {}
    for L, d, c in odds:
        price = now_prices.get(L.get("label")) or L.get("price")
        games.setdefault(str(L.get("id")), []).append(dict(L, price=price, chance=c))
    combo = B.ladder_fallback({"games": games})
    if not combo:
        return ""
    return (f"Ladder stand-in now (one leg per game, 2x-5x): {_legs(len(combo))}, about "
            f"{100 * math.prod(L['chance'] for L in combo):.0f}% all win, pays "
            f"{math.prod(B._dec(L['price']) for L in combo):.2f}x -- " + "; ".join(_short(L, now_prices) for L in combo) + ".")


def saved_line(name, labels, legs, notes, now_prices, now_chance, record):
    """The morning's saved combination (the one the user may have placed) at
    current prices -- 2026-11-25: the recheck's own 'most likely 2x' moved to
    other legs during the day and said nothing about the one sent at 8 AM."""
    import math
    by = {L.get("label"): L for L in legs}
    mine = [by[x] for x in labels if x in by]
    gone = [L for L in mine if verdict(notes.get(L.get("label"), []))[0] == "DROP"]
    if gone:
        return (f"Your morning {name}: {len(gone)} of its {len(mine)} legs now DROP ("
                + "; ".join(_short(L, now_prices) for L in gone) + ") -- check it before tip.")
    odds = leg_odds(mine, now_prices, now_chance, record)
    if not odds:
        return f"Your morning {name}: {len(mine)} legs, a price is missing now."
    return (f"Your morning {name}: {len(mine)} legs, now about {100 * math.prod(c for _, _, c in odds):.0f}% all win, "
            f"pays {math.prod(d for _, d, _ in odds):.2f}x at current prices.")


def _legs(n):
    """'1 leg' / '3 legs' -- 2026-12-02 the brief printed 'Most likely 2x from these legs: 1 legs'."""
    return f"{n} leg{'' if n == 1 else 's'}"


def prop_chance(L, price, record):
    """A prop leg's chance: the lower of the board cap and its band's record.
    Outside every band (longer than -300 -- the script tickets' -150 and +106
    legs) the price's own implied chance, capped: 2026-12-02 the brief read a
    +106 script leg as 87% and a 7-leg ~31x ticket as 'about 39% all win'."""
    import build_ticket as B
    band = B._band(price)
    if band is None:
        return min(B.PROP_CAP, 1 / B._dec(price))
    w, n = record.get((L.get("lg"), band), (0, 0))
    return min(B.PROP_CAP, w / n) if n >= B.RECORD_MIN else B.PROP_CAP


def leg_odds(kept, now_prices, now_chance, record):
    """[(leg, decimal payout now, chance)] -- the chances all_win_line uses."""
    import build_ticket as B
    out = []
    for L in kept:
        price = now_prices.get(L.get("label")) or L.get("price")
        try:
            d = B._dec(price)
        except (TypeError, ValueError):
            return None
        if L.get("kind") == "prop":
            c = prop_chance(L, price, record)
        else:
            c = now_chance.get(L.get("label"), 1 / d)
        out.append((L, d, c))
    return out


def best_2x(odds, target=2.0, cap=16):
    """The subset of legs paying at least `target` with the highest chance that
    all win (exhaustive up to `cap` legs). Several legs from one game may go
    together: same-game heavy props won together as often as independent ones
    (README 2026-11-24). None when even all of them do not reach it."""
    import math
    if not odds:
        return None
    if len(odds) > cap:
        return _best_cover(odds, target)
    best = None
    n = len(odds)
    for mask in range(1, 1 << n):
        pays, p = 1.0, 1.0
        for i in range(n):
            if mask >> i & 1:
                pays *= odds[i][1]
                p *= odds[i][2]
        if pays >= target and (best is None or p > best[0] or (p == best[0] and pays > best[1])):
            best = (p, pays, mask)
    if not best:
        return None
    p, pays, mask = best
    return dict(chance=p, pays=pays, legs=[odds[i][0] for i in range(n) if mask >> i & 1])


def _best_cover(odds, target):
    """best_2x for any number of legs, exactly: the cheapest cover of log
    `target` where a leg costs -log(chance) and brings log(payout).
    Branch and bound over groups of identical legs (same payout and chance --
    a fallback ticket has dozens of 87% legs at -1000, and treating them one
    by one makes the search explode), sorted by cost per unit of payout, cut
    by the fractional (greedy) bound. 2026-11-25: best_2x gave up past 16
    legs, so a 70-leg fallback ticket printed no "most likely 2x" at all."""
    import math
    W = math.log(target)
    groups = {}
    for i, (_, d, c) in enumerate(odds):
        if d > 1 and 0 < c <= 1:
            groups.setdefault((round(-math.log(c), 12), round(math.log(d), 12)), []).append(i)
    G = sorted(((c, w, ix) for (c, w), ix in groups.items()), key=lambda g: g[0] / g[1])
    if sum(w * len(ix) for _, w, ix in G) < W - 1e-12:
        return None
    best = [math.inf, None]

    def bound(k, need):
        lb = 0.0
        for c, w, ix in G[k:]:
            if w * len(ix) >= need:
                return lb + c * need / w
            lb += c * len(ix)
            need -= w * len(ix)
        return math.inf

    def go(k, cost, need, chosen):
        if need <= 1e-12:
            if cost < best[0] - 1e-12:
                best[0], best[1] = cost, list(chosen)
            return
        if k == len(G) or cost + bound(k, need) >= best[0] - 1e-12:
            return
        c, w, ix = G[k]
        top = min(len(ix), math.ceil(need / w - 1e-12))   # more than that overshoots for nothing
        for m in range(top, -1, -1):
            go(k + 1, cost + c * m, need - w * m, chosen + ix[:m])

    go(0, 0.0, W, [])
    if best[1] is None:
        return None
    idx = sorted(best[1])
    pays = math.prod(odds[i][1] for i in idx)
    return dict(chance=math.prod(odds[i][2] for i in idx), pays=pays, legs=[odds[i][0] for i in idx])


def _short(L, now_prices):
    """'Trae Young 15+ Pts + Ast at -1100 now' / 'BOS moneyline at -453 now'."""
    now = now_prices.get(L.get("label")) or L.get("price")
    now = f"{int(now):+d}" if isinstance(now, (int, float)) else now
    what = (f"{L.get('player')} {L.get('line_text')} {L.get('market')}" if L.get("kind") == "prop"
            else f"{L.get('team')} moneyline")
    return f"{what} at {now} now"


def all_win_line(kept, now_prices, now_chance, record):
    """'All 13 kept legs win: about 12% -- pays about 2.70x at current prices.'
    A prop's chance is the lower of the board cap and its band's record at the
    current price (build_ticket.apply_record's rule); a winner's is the
    no-vig chance now."""
    import build_ticket as B
    import math
    p, pays = 1.0, 1.0
    for L in kept:
        price = now_prices.get(L.get("label")) or L.get("price")
        try:
            pays *= B._dec(price)
        except (TypeError, ValueError):
            return "All-win chance at current prices: unavailable (a price is missing)."
        if L.get("kind") == "prop":
            p *= prop_chance(L, price, record)
        else:
            p *= now_chance.get(L.get("label"), 1 / B._dec(price))
    import build_ticket as B
    return (f"All {len(kept)} kept legs win: {B.chance_text(p)} -- pays about {pays:.2f}x at current prices. "
            "Each leg stands on its own; the size is your call.")


def ticket_files(path):
    """[path] for a file; for a slate folder, its current tickets (publish_scripts.current: newest _vN only)
    that exist. Dec 21 hourly: `recheck_ticket.py work/slate_dec21` died with IsADirectoryError."""
    if not os.path.isdir(path):
        return [path]
    import publish_scripts
    return [os.path.join(path, n) for n in publish_scripts.current(path) if os.path.exists(os.path.join(path, n))]


if __name__ == "__main__":
    import build_ticket as B
    args = [a for a in sys.argv[1:] if a != "--final"]
    day = B.resolve_day(args[1] if len(args) > 1 else None)
    files = ticket_files(args[0])
    if not files:
        print(f"no current tickets in {args[0]}")
    for f in files:
        if len(files) > 1:
            print(f"== {os.path.basename(f)}")
        print(main(f, day, final="--final" in sys.argv))
