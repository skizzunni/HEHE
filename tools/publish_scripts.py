"""Write the day's saved script tickets to data/scripts.json for the site's
Scripts tab (the board build copies it to site/scripts.json).

User, 2026-12-03: "where is the script posted" -- the script tickets were only
in chat and in work/ (local). This posts what was saved, unchanged: legs,
prices, payout, and the script record so far (forward_check --script).

  python3 tools/publish_scripts.py work/slate_dec03 [--out data/scripts.json]
"""
import datetime as dt
import json
import re
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]

ORDER = ("ticket_script.json", "sgp_long.json", "combo_c.json", "ticket_script_early.json", "ticket_script_v2.json", "ticket_script_big.json", "ticket_script_big_v2.json",
         "ticket_script_big_v3.json",
         # 2026-12-06: window tickets, each bet ~20 min before its games start
         "ticket_script_1pm.json", "ticket_script_1pm_v2.json", "ticket_script_4pm.json", "ticket_script_4pm_v2.json",
         "ticket_script_1k.json", "ticket_script_night.json", "ticket_script_night_v2.json", "ticket_script_late.json",
         "ticket_script_night4.json",
         "ticket_script_all.json",
         "ticket_script_pra.json", "ticket_script_core.json",
         # 2026-12-04: the main script is now one leg per game across the slate (handicapped);
         # the old single-game build is saved as ticket_script_game*.json
         "ticket_script_game.json", "ticket_script_game_big.json", "ticket_script_game_all.json")
NAMES = {"ticket_script_early.json": "Early ticket (games before 4:30 PM ET)", "ticket_script.json": "Script ticket",
         # rule 53 (Dec 17 hourly): slip C was sent in chat but never reached the Scripts tab or its record
         "combo_c.json": "Slip C, many-leg combo (Kalshi)",
         # rule 45 (Dec 11 night): the daily big-payout same-game slip, posted next to the ticket
         "sgp_long.json": "Big-payout same-game slip (long shot)", "ticket_script_big.json": "Script ticket, big",
         # a pregame rebuild (rule 11) or a leg a new rule takes off: saved beside the original, never over it
         "ticket_script_v2.json": "Script ticket, rebuilt", "ticket_script_big_v2.json": "Script ticket, big, rebuilt",
         "ticket_script_1k.json": "Script ticket, $5 to $1k",
         "ticket_script_night.json": "Window ticket, tonight (NBA, NHL, SNF)",
         "ticket_script_night_v2.json": "Window ticket, tonight, rebuilt",
         # rule 21: NHL shots legs whose goalies were unconfirmed at the night check, bet once confirmed
         "ticket_script_late.json": "Late ticket, NHL shots (bet once goalies are confirmed)",
         "ticket_script_big_v3.json": "Script ticket, big, rebuilt again",
         "ticket_script_1pm.json": "Window ticket, 1 PM NFL", "ticket_script_1pm_v2.json": "Window ticket, 1 PM NFL, rebuilt",
         "ticket_script_4pm.json": "Window ticket, afternoon (3 PM NHL, 3:30 NBA, 4 PM NFL)",
         "ticket_script_4pm_v2.json": "Window ticket, afternoon, rebuilt",
         "ticket_script_night4.json": "Script ticket, tonight, Gambly part (add Indiana U27.5 by hand)",
         "ticket_script_all.json": "Script ticket, all games", "ticket_script_pra.json": "Script ticket, Pts + Reb + Ast",
         "ticket_script_core.json": "Script ticket, core 4",
         "ticket_script_game.json": "One-game script", "ticket_script_game_big.json": "One-game script, big",
         "ticket_script_game_all.json": "Script ticket, all games (points)"}



def _legs_of(d):
    """A plain leg list, or the list inside {"legs": [...]} (Dec 14 build: that shape crashed the readers)."""
    if isinstance(d, dict) and isinstance(d.get("legs"), list):
        return d["legs"]
    return d

def kickoff(iso):
    """', Thu 8:15 PM ET' from ESPN's '2026-12-04T01:15Z'; '' when unreadable.
    2026-12-03: the Scripts tab named the game but not when it starts."""
    try:
        from zoneinfo import ZoneInfo
        t = dt.datetime.strptime(str(iso).replace("Z", "+0000"), "%Y-%m-%dT%H:%M%z").astimezone(ZoneInfo("America/New_York"))
        return ", " + t.strftime("%a %I:%M %p ET").replace(" 0", " ")
    except Exception:
        return ""


def game_name(lg, gid, get=None):
    """'LAL @ NO' from ESPN's summary header; '' when unreadable."""
    return game_info(lg, gid, get)[0]


def game_info(lg, gid, get=None):
    """('LAL @ NO, Thu 7:00 PM ET', '2026-12-04T00:00Z'); ('', '') when
    unreadable. 2026-12-03: the start time also feeds a 'starts in' countdown."""
    try:
        import grade_picks as G
        import urllib.request
        fetch = get or (lambda u: json.load(urllib.request.urlopen(u, timeout=30)))
        d = fetch(G.SUMMARY.format(G.SPORT[lg], gid))
        c = d["header"]["competitions"][0]["competitors"]
        away = [x for x in c if x.get("homeAway") == "away"][0]["team"]["abbreviation"]
        home = [x for x in c if x.get("homeAway") == "home"][0]["team"]["abbreviation"]
        iso = d["header"]["competitions"][0].get("date") or ""
        return f"{away} @ {home}" + kickoff(iso), str(iso)
    except Exception:
        return "", ""


def results(path, grade=None):
    """['won', 'lost', 'open', ...] per leg, from grade_picks; [] when it cannot
    grade (the ticket still posts). 2026-12-03: the tab showed legs but not
    which ones missed."""
    try:
        if grade is None:
            import grade_picks as G
            grade = lambda p: G.main(p)
        return list(grade(path)[1])
    except Exception:
        return []


def notes(path, note=None):
    """[' -- had 14 in 33 min (...)' ...] per leg from grade_picks.detail; [] when
    it cannot read them. 2026-12-03: a lost leg showed only 'lost' -- whether
    Reaves missed 20+ by one point or by ten is the story of the ticket."""
    try:
        if note is None:
            import grade_picks as G
            get = G._once(None)

            def note(p):
                scores, done, d = G.final(p["lg"], p["id"], get, raw=True)
                if done:
                    return G.detail(p, scores, d)
                return live_note(G.detail(p, scores, d), d, prop=p.get("kind") == "prop")
            picks = G.load(path)
        else:
            picks = json.load(open(path))
        # the game's final score is the same on every leg; the leg keeps its own line
        return [str(note(p) or "").removeprefix(" -- ").split(" (final")[0] for p in picks]
    except Exception:
        return []


def live_note(det, summary, prop=False):
    """'so far: had 112 in ...' while the game is being played (ESPN state
    'in'); '' before it starts or when unreadable. 2026-12-04: the Scripts
    tab sat on 'open' all game -- the user follows the legs live."""
    try:
        state = summary["header"]["competitions"][0]["status"]["type"]["state"]
    except (KeyError, IndexError, TypeError):
        return ""
    det = str(det or "").removeprefix(" -- ").split(" (final")[0].strip()
    if state != "in":
        return ""
    if det:
        return "so far: " + det + game_state(summary)
    # 2026-12-04: Mumpfield, Rice and Downs had no line while Kelce read 'had 0'
    # -- a player with no catch yet has no box-score row; say so, not nothing
    return "so far: not in the box score yet" if prop else ""


def game_state(summary):
    """' (End of 3rd Quarter, IND 113 - MIA 94)' from a live ESPN summary; '' when unreadable. Dec 7: the
    user followed Mitchell live ("getting scary") -- the clock and score say how much game is left."""
    try:
        c = summary["header"]["competitions"][0]
        detail = c["status"]["type"]["detail"]
        score = " - ".join(f"{x['team']['abbreviation']} {x.get('score')}" for x in c["competitors"])
        return f" ({detail}, {score})"
    except (KeyError, IndexError, TypeError):
        return ""


def short_by(label, note):
    """How far a lost milestone leg fell short: '20+ Points' with 'had 19' -> 1.
    None when either number is missing (TDs, moneylines, an unread box score).
    2026-12-03: Reaves 19 of 20, Williamson 18 of 20 -- a ticket that dies by
    a point or two reads differently from one that was never close."""
    import re
    m, h = re.search(r"(\d+(?:\.\d+)?)\+", label or ""), re.search(r"had (\d+(?:\.\d+)?)", note or "")
    if not m or not h:
        return None
    gap = float(m.group(1)) - float(h.group(1))
    return gap if gap > 0 else None


def clean_label(L):
    """'Kenneth Walker III: anytime TD -130 (46%)' -> 'Kenneth Walker III:
    anytime TD'. The price has its own column, and no chance goes on the page
    (user, Dec 1: "Don't tell me probability"). 2026-12-03: the TD legs
    carried a trailing chance, so only it was cut and the price stayed."""
    import re
    label = re.sub(r"\s*\(\d+(?:\.\d+)?%\)\s*$", "", str(L.get("label", "")))
    price = str(L.get("price") or "")
    if price and label.endswith(" " + price):
        label = label[: -len(price) - 1]
    return label


def moved(was, now):
    """'shorter' when the price got shorter since the build (-130 -> -150:
    the market moved toward the leg), 'longer' when it drifted away
    (-130 -> -110); '' when either is unreadable or unchanged. 2026-12-03:
    the page showed the new price but not which way it went."""
    def dec(a):
        a = int(str(a).replace("+", ""))
        return 1 + (a / 100 if a > 0 else 100 / -a)
    try:
        a, b = dec(was), dec(now)
    except (TypeError, ValueError, ZeroDivisionError):
        return ""
    return "shorter" if b < a else "longer" if b > a else ""


SHORT_LEGS = 3


def size_note(n):
    """' -- LONG SHOT (18 legs)' past SHORT_LEGS legs, else ''. Dec 6, user: "stop selling me" -- a
    -300 leg still loses about 1 in 4, so a long ticket loses most days with every leg sound (Dec 6:
    about 15 legs won, 3 lost, every long ticket dead). The size is said on the ticket itself."""
    return ""   # Dec 6, user: the leg count is his call -- no size label (rule 30)


def ticket(name, legs, get=None, res=None, why=None, now=None):
    import forward_check as F
    pays = F._pays(legs)
    res = res or []
    why = why or []
    games = sorted({(L.get("lg"), str(L.get("id"))) for L in legs if L.get("id")})
    info = [game_info(lg, gid, get) for lg, gid in games]    # every game: the first one starts the clock
    game = ", ".join(n for n, _ in info if n) if len(games) <= 3 else f"{len(games)} games"
    starts = min((i for _, i in info if i), default="")
    out = dict(name=name_of(name) + size_note(len(legs)), game=game, pays=f"{pays:.1f}" if pays else "?",
                legs=[dict(label=clean_label(L),
                           price=str(L.get("price") or ""), result=res[i] if i < len(res) else "",
                           note=why[i] if i < len(why) and (i < len(res) and res[i] in ("won", "lost", "push")
                                                            or str(why[i]).startswith("so far: ")) else "")
                      for i, L in enumerate(legs)],
                result=("cashed" if res and all(r in ("won", "push") for r in res) else
                        "lost" if "lost" in res else "open"))
    if starts:
        out["starts"] = starts
    # 2026-12-04: the handicapped script carries one line of why on every leg
    # (user: "Need u to predict and analyze") -- shown under the leg on the tab
    for L, src in zip(out["legs"], legs):
        if src.get("why"):
            L["why"] = str(src["why"])
        # FanDuel add-to-slip id (New York) for the leg's button on the tab
        # (user, Dec 4: "have links ready on the website")
        if re.fullmatch(r"\d+\.\d+:\d+", str(src.get("fd") or "")):
            L["fd"] = src["fd"]
    # 2026-12-04: how many legs ride on each team (KC 17 LAR 10: three of the four
    # misses needed the Rams offense); saved by script_ticket from Dec 4 on
    split = {}
    for L in legs:
        if L.get("team"):
            split[L["team"]] = split.get(L["team"], 0) + 1
    if split:
        out["split"] = ", ".join(f"{k} {v}" for k, v in sorted(split.items(), key=lambda kv: -kv[1]))
    if now and not res:                       # only before the game: a settled ticket keeps its saved prices
        cur = [now(L) for L in legs]
        if all(cur):
            for L, c in zip(out["legs"], cur):
                L["now"] = c if c != L["price"] else ""
                if L["now"] and moved(L["price"], c):
                    L["moved"] = moved(L["price"], c)
            if any(L["now"] for L in out["legs"]):
                pays = F._pays([dict(L, price=c) for L, c in zip(legs, cur)])
                out["pays_now"] = f"{pays:.1f}" if pays else ""
    for L in out["legs"]:
        if L["result"] == "lost" and short_by(L["label"], L["note"]):
            L["note"] += f" -- short by {short_by(L['label'], L['note']):g}"
        elif L["note"].startswith("so far: had "):
            # 2026-12-04: mid-game, how much is left says more than the raw stat
            gap = short_by(L["label"], L["note"])
            if gap:
                L["note"] += f" -- needs {gap:g} more"
            elif re.search(r"\d\+", L["label"]):
                L["note"] += " -- line reached, this leg is in" if L["result"] == "won" else " -- line reached"
            elif re.search(r"anytime TD", L["label"]) and re.match(r"so far: had [1-9]", L["note"]):
                # 2026-12-04: Walker scored mid-game; a TD can't be taken back
                L["note"] += " -- scored, this leg is in"
    return out


def record(run=None):
    try:
        out = (run or (lambda: subprocess.run([sys.executable, os.path.join(HERE, "forward_check.py"), "--script"],
                                              capture_output=True, text=True, timeout=300).stdout))()
    except Exception:
        return []
    lines = out.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("script tickets cashed:"):
            return [ln] + [r.strip() for r in lines[i + 1:] if r.startswith("  ")]
    return []


def merge_record(new, prev, legs=""):
    """The script record with the last published days kept. Dec 14 hourly: the session moved to a new
    container and work/slate_* (what forward_check grades) was gone -- the next publish would have shown
    'script tickets cashed: 0 of 0' and dropped Dec 1-12. Lines are keyed by their 'MM-DD name' prefix;
    a day graded now replaces the same line from before; the header is counted again from the lines."""
    rows = {}
    for src in (prev or [])[1:], (new or [])[1:]:
        for ln in src:
            if ":" in ln:
                rows[ln.split(":", 1)[0]] = ln
    if not rows:
        return list(new or prev or [])
    lines = [rows[k] for k in sorted(rows)]
    cashed = sum("CASHED" in ln for ln in lines)
    return [f"script tickets cashed: {cashed} of {len(lines)} settled{legs}"] + lines


def leg_tally(path=None):
    """'; legs 13 of 20 won since 12-14' from data/script_legs.json, '' when it has none. Dec 16 hourly: a ticket
    that cashed 0 of 2 can still have most of its legs right -- the tab now says both."""
    try:
        rows = [r for r in json.load(open(path or LEG_LOG)) if r.get("result") in ("won", "lost")]
    except (OSError, ValueError):
        return ""
    if not rows:
        return ""
    # Dec 18 hourly: the header gave one leg count for three formats; slip C 7/7 sat inside 31 of 41
    import collections
    import leg_log
    by = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        k = leg_log._slip(r.get("file")).split(" (")[0]
        by[k][0] += r["result"] == "won"
        by[k][1] += 1
    parts = ", ".join(f"{k} {w}/{n}" for k, (w, n) in sorted(by.items()) if k != "?")
    return (f"; legs {sum(r['result'] == 'won' for r in rows)} of {len(rows)} won since "
            f"{min(r.get('day', '') for r in rows)}" + (f" ({parts})" if parts else ""))


def misses(run=None):
    """The loss log's tally lines (forward_check --losses): which markets keep
    missing, and how their games went. 2026-12-03, user: "Track losses"."""
    try:
        out = (run or (lambda: subprocess.run([sys.executable, os.path.join(HERE, "forward_check.py"), "--losses"],
                                              capture_output=True, text=True, timeout=300).stdout))()
    except Exception:
        return []
    return [ln for ln in out.splitlines() if ln.startswith(("by market:", "games those legs were in went:"))
            or (ln.endswith("lost legs:") and ln.split(" ")[0].isdigit())]


def near_misses(root, grade=None, note=None):
    """One line: how far the lost milestone legs on every saved script ticket
    fell short, deduped by day and leg -- 'Script legs lost: 11 -- by 1-2: 5,
    by 3-5: 4, by 6+: 2'. 2026-12-03, user: "dont want all scripts to lose ALL
    the time" -- whether they die by a point or by ten says which fix to try
    (a rung lower vs a different player). '' when nothing could be read."""
    import glob
    seen = {}
    for path in sorted(glob.glob(os.path.join(root, "slate_*", "ticket_script*.json"))):
        try:
            legs = _legs_of(json.load(open(path)))
        except Exception:
            continue
        res, why = results(path, grade), notes(path, note)
        day = os.path.basename(os.path.dirname(path))
        for i, L in enumerate(legs):
            if i < len(res) and res[i] == "lost" and i < len(why):
                label = clean_label(L)
                gap = short_by(label, why[i])
                if gap:
                    seen[(day, label)] = gap
    if not seen:
        return ""
    g = list(seen.values())
    return (f"Script legs lost: {len(g)} -- by 1-2: {sum(x <= 2 for x in g)}, "
            f"by 3-5: {sum(2 < x <= 5 for x in g)}, by 6+: {sum(x > 5 for x in g)}")


def current_prices(day, get_games=None):
    """leg -> FanDuel's price now for the same player, market and line, or
    None. 2026-12-03: Stafford 200+ went -174 -> -186 between the 8 AM build
    and noon; the tab shows the price the user will actually get."""
    try:
        if get_games is None:
            import build_ticket
            import both_sides
            import slate_sheet
            rows = both_sides.not_started(slate_sheet.main(day))
            games = {str(g["id"]).split(":")[-1]: g for g in build_ticket._fd_props(rows)}
        else:
            games = get_games()
    except Exception:
        return lambda L: None

    def now(L):
        g = games.get(str(L.get("id")).split(":")[-1]) or {}
        m = [p for p in g.get("props") or [] if p.get("name") == L.get("player") and p.get("market") == L.get("market")
             and str(p.get("line")) == str(L.get("line_text"))]
        return str(m[0]["price"]) if m and m[0].get("price") else None
    return now


def injury_check(tickets, status=None, day=None):
    """['Travis Kelce: Questionable', ...] for any script player now on the
    injury report, or [] when all clear; None when the report could not be
    read. 2026-12-03, user: "dont bs the picks" -- the tab says when every
    player was last checked, and flags anyone listed since the build."""
    try:
        if status is None:
            import build_ticket
            status = build_ticket._report_status(day)
        names = sorted({L["label"].split(":")[0] for t in tickets for L in t["legs"] if ":" in L["label"]})
        return [f"{n}: {status(n)}" for n in names if status(n)]
    except Exception:
        return None


def last_check(folder):
    """The latest pregame brief saved in the folder (brief_HHMM.txt), as
    {"at": "06:45 PM ET", "stay": ["Script ticket: 9 of 9 legs stay", ...]} for
    the script tickets; None when there is none or it is unreadable.
    2026-12-03: the tab said when the last check would run but not what it found."""
    import glob
    import re
    try:
        briefs = sorted(glob.glob(os.path.join(folder, "brief_*.txt")))
        if not briefs:
            return None
        text = open(briefs[-1]).read()
        m = re.search(r"\(as of (\d\d?:\d\d [AP]M ET)\)", text)
        stay, cur = [], None
        for line in text.splitlines():
            h = re.match(r"^\[(ticket_script[\w]*\.json)\]$", line.strip())
            if h:
                cur = h.group(1)
                continue
            s = re.match(r"^(\d+ of \d+ legs stay)\.", line.strip())
            if s and cur in NAMES:
                stay.append(f"{NAMES[cur]}: {s.group(1)}")
                cur = None
        return dict(at=m.group(1).lstrip("0"), stay=stay) if m and stay else None
    except Exception:
        return None


def gambly(path):
    """(link, when FanDuel was read for it) from <ticket>.gambly
    (tools/gambly_link.py), or (None, None). 2026-12-04, user: "have the links
    already on my site"; "Gambly is based on timing so check thoroughly"."""
    try:
        with open(path + ".gambly") as f:
            lines = f.read().split("\n")
    except OSError:
        return None, None
    url = lines[0].strip()
    at = lines[1].strip() if len(lines) > 1 and re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d UTC", lines[1].strip()) else None
    return (url, at) if re.fullmatch(r"https://gambly\.com/share-bet/[A-Za-z0-9_-]+", url) else (None, None)


def gambly_off(path):
    """{at, why} when the last Gambly link build or rebuild for this ticket failed
    (tools/gambly_link.py writes <ticket>.gambly_off), else None."""
    try:
        with open(path + ".gambly_off") as f:
            at, _, why = f.read().partition("\n")
    except OSError:
        return None
    at, why = at.strip(), why.strip()
    if not re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d UTC", at):
        return None
    return dict(at=at, why=why[:200])


def _base(name):
    """("ticket_script_1pm", 2) for ticket_script_1pm_v2.json; version 1 when there is no _vN."""
    m = re.fullmatch(r"(.+?)(?:_v(\d+))?\.json", name)
    return (m.group(1), int(m.group(2) or 1)) if m else (name, 1)


def current(folder):
    """The tickets to publish: ORDER, plus any later _vN rebuild on disk, and only the newest
    version of each ticket (2026-12-06: the 1 PM, combined and night tickets were rebuilt at the
    pregame check -- a superseded ticket and its old Gambly link left on the Scripts tab could be
    bet by mistake)."""
    names = list(ORDER)
    on_disk = sorted(f for f in os.listdir(folder) if re.fullmatch(r"(?:ticket_script|sgp_long|combo_c)\w*_v\d+\.json", f)
                     # Dec 13: the user's own anytime-TD ticket (ticket_td8.json) had its Gambly link only in chat
                     or re.fullmatch(r"ticket_td\w*\.json", f)) \
        if os.path.isdir(folder) else []
    names += [f for f in on_disk if f not in names]
    top = {}
    for n in names:
        if os.path.exists(os.path.join(folder, n)):
            b, v = _base(n)
            top[b] = max(top.get(b, 0), v)
    return [n for n in names if top.get(_base(n)[0]) == _base(n)[1]]


def name_of(name):
    if name in NAMES:
        return NAMES[name]
    if name.startswith("ticket_td"):
        return "Anytime TD ticket (the list you asked for)"
    b, v = _base(name)
    return f"{NAMES.get(b + '.json', b)}, rebuilt (v{v})" if v > 1 else name


FREE_OTA = {"ABC", "CBS", "NBC", "FOX"}     # over-the-air: free with an antenna


def watch_note(L, summary=None, fetch=None):
    """Where a leg's game airs and ESPN's free gamecast link (Dec 8, user: watch live).
    Legit sources only: the listed TV/streaming carriers, never stream-ripping sites."""
    if not L.get("lg") or not L.get("id"):
        return None
    gid = str(L["id"]).split(":")[-1]
    try:
        if summary is None:
            import live_legs
            summary = (fetch or live_legs.fetch)(L["lg"], gid)
        comp = (summary.get("header") or {}).get("competitions", [{}])[0]
        casts = comp.get("broadcasts") or []
    except Exception:
        return None
    names = []
    for b in sorted(casts, key=lambda b: ((b.get("market") or {}).get("type") != "National")):
        if (b.get("type") or {}).get("shortName") == "Radio":
            continue
        n = (b.get("media") or {}).get("shortName")
        if n and n not in names:
            names.append(n)
    url = ""
    for ln in (summary.get("header") or {}).get("links") or []:
        h = ln.get("href") or ""
        if h.startswith("https://www.espn.com/"):
            url = h
            break
    if not names and not url:
        return None
    out = {"where": " \u00b7 ".join(names[:4])}
    if url:
        out["url"] = url
    if any(n in FREE_OTA for n in names):
        out["free"] = True
    return out


def cushion_note(L, report=None):
    """'bad night N, line needs M' for an open prop over (Dec 8 cushion rule), '' when it can't be read."""
    import prop_hits as H
    stat = (H.MARKET.get(L.get("lg")) or {}).get(L.get("market"))
    text = str(L.get("line_text") or L.get("line") or "")
    if L.get("kind") != "prop" or not stat or text.strip().lower().startswith("u") or not L.get("player"):
        return ""
    try:
        r = (report or H.report)(L["lg"], L["player"], stat, L["line"], L.get("price"))
    except Exception:
        return ""
    m = re.search(r"bad night \(2nd-lowest of last 10\) ([\d.]+)", r or "")
    if not m:
        return ""
    line = float(L["line"])
    need = line if line == int(line) else int(line) + 1
    return f"bad night {m.group(1)}, line needs {need:g}" + (" -- NO CUSHION" if "NO CUSHION" in r else "")


def build(folder, get=None, run=None, now=None, grade=None, losses=None, note=None, status=None, prices=None,
          cushion=None, watch=None):
    tickets = []
    import forward_check as F
    day = F.day_of(folder) or os.path.basename(folder)
    when = now or dt.datetime.now(dt.timezone.utc)
    price_now = prices if prices is not None else (current_prices(f"{when.year}-{day}") if len(day) == 5 else None)
    for name in current(folder):
        path = os.path.join(folder, name)
        if os.path.exists(path):
            legs = _legs_of(json.load(open(path)))
            if legs:
                res = results(path, grade)
                tickets.append(ticket(name, legs, get, res if any(r in ("won", "lost", "push") for r in res) else [],
                                      notes(path, note), price_now))
                tickets[-1]["src"] = legs          # the site build regrades from these (live())
                if cushion and not any(r in ("won", "lost", "push") for r in res):
                    # Dec 8: the room each prop has under its line, shown on the tab
                    for out_L, src in zip(tickets[-1]["legs"], legs):
                        c = cushion(src)
                        if c:
                            out_L["cushion"] = c
                if watch and not any(r in ("won", "lost", "push") for r in res):
                    for out_L, src in zip(tickets[-1]["legs"], legs):
                        w = watch(src)
                        if w:
                            out_L["watch"] = w
                g, at = gambly(path)
                if g:
                    tickets[-1]["gambly"] = g
                    if at:
                        tickets[-1]["gambly_at"] = at
                else:
                    off = gambly_off(path)
                    if off:
                        tickets[-1]["gambly_off"] = off
    built = when.strftime("%Y-%m-%d %H:%M UTC")
    flags = injury_check(tickets, status, f"{when.year}-{day}" if len(day) == 5 else None)
    tickets = [t for t in tickets if t.get("result") != "lost"]     # Dec 7, user: a lost ticket comes off
    near = near_misses(os.path.dirname(os.path.abspath(folder)), grade, note)
    out = dict(day=day, built=built, tickets=tickets, record=record(run), injuries=flags,
               misses=misses(losses) + ([near] if near else []))
    lc = last_check(folder)
    if lc:
        out["last_check"] = lc
    return out


def live_results(picks, get=None):
    """Each leg's result as soon as it is decided: an over that has reached its line is won mid-game (a
    count can't go back down), an under already past its line is lost mid-game; the rest settle at the
    final. 'open' when the game can't be read. Dec 7, user: "Should be as soon as it's over"."""
    import grade_picks as G
    get = G._once(get)
    out = []
    for p in picks:
        try:
            scores, done, d = G.final(p["lg"], p["id"], get, raw=True)
            if not d:
                # Dec 9: ESPN 403'd the board build, every read came back empty, and every settled leg was
                # shown "open" again (the Dec 8 4-0 ticket sat "underway" the next day) -- unread is not open
                out.append(None)
                continue
            r = G.grade(p, scores, done, d)
            if (r == "open" and p.get("kind") == "prop" and p.get("market")
                    and str(p.get("line_text") or "").strip().lower().startswith("u") and G.board_prop(p, d) == "lost"):
                r = "lost"
        except Exception:
            r = None                              # unreadable this run: live() keeps the last build's result
        out.append(r)
    return out


def live(d, results_fn=live_results, notes_fn=None, prev=None):
    """Regrade the posted tickets in place from their saved legs ("src") and take off any ticket that has
    lost. The board build runs this every five minutes, so the Scripts tab follows the games without a
    publish. Dec 7, user: "as soon as it's over ... There's no point having it on the site if it's
    already lost." A ticket without "src" (posted before Dec 7) is left as it was."""
    import tempfile
    # prev: the last deployed scripts.json. A leg it settled stays settled when ESPN can't be read this run,
    # and a ticket it took off stays off -- one failed read must not bring a lost ticket back. Same day only.
    same = bool(prev) and prev.get("day") == d.get("day")
    off = set(prev.get("off") or []) if same else set()
    was = {(t.get("name"), L.get("label")): L.get("result") for t in (prev.get("tickets") or [] if same else [])
           for L in t.get("legs") or []}
    keep = []
    for t in d.get("tickets") or []:
        src = t.get("src")
        if t.get("name") in off:
            continue
        if src:
            def kept(L):
                # unread this run: the last deployed result, else the result published with the file
                for x in (was.get((t.get("name"), L.get("label"))), L.get("result")):
                    if x in ("won", "lost", "push"):
                        return x
                return "open"
            res = [r if r is not None else kept(L) for r, L in zip(results_fn(src), t["legs"])]
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump(src, f)
            try:
                why = notes(f.name, notes_fn)
            finally:
                os.unlink(f.name)
            settled = any(r in ("won", "lost", "push") for r in res)
            nt = ticket("x", src, lambda u: {}, res if settled else [], why)
            for L, n in zip(t["legs"], nt["legs"]):
                L["result"], L["note"] = n["result"], n["note"]
            t["result"] = nt["result"]
        if t.get("result") != "lost":
            keep.append(t)
        else:
            off.add(t.get("name"))
    d["tickets"] = keep
    d["off"] = sorted(n for n in off if n)
    # when this regrade ran, shown on the tab beside "posted": the results are this fresh
    d["graded"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return d


def ungradable(legs):
    """['<leg>: missing id, kind -- the site cannot grade it live'] for a leg the board build's live() could
    never settle (no league, game id or kind; a prop with no player or market/stat). Dec 7: the Scripts tab
    now follows the games from these saved fields, so a leg without them would sit on "open" all night."""
    out = []
    for L in legs:
        need = ["lg", "id", "kind"] + (["player"] if L.get("kind") == "prop" else [])
        miss = [k for k in need if not L.get(k)]
        if L.get("kind") == "prop" and not (L.get("market") or L.get("stat")):
            miss.append("market")
        if miss:
            out.append(f"{L.get('label', '?')}: missing {', '.join(miss)} -- the site cannot grade it live")
    return out


def blocked(folder):
    """{ticket: [flags]} from the offline send-gate checks (coded rules + a matchup reason on every
    moneyline) on the tickets about to be published. Dec 7: publishing never ran the rules, so a
    ticket that broke one could reach the Scripts tab and its Gambly link before the gate was run."""
    import send_gate
    import ticket_rules
    res = {}
    for n in current(folder):
        try:
            with open(os.path.join(folder, n)) as f:
                legs = _legs_of(json.load(f))
        except (OSError, ValueError):
            continue
        # rule 45: the same-game slip is one game by design -- read it with sgp_broken (one game, one
        # script), not the ticket rules (rule 13's two-per-game, rule 32's price band)
        # a ticket the user asked for as is ("<file>.asked" beside it -- Dec 14: "just add more picks to the
        # long slip", built with --force past rule 49) is held only to grading, like the TD list; without this it
        # blocked the whole folder and the day's sent ticket could not be republished or graded on the site
        if n.startswith("ticket_td") or os.path.exists(os.path.join(folder, n + ".asked")):
            # the list the user asked for (Dec 13: 8 anytime TDs, priced -120..-190 by their choice): the script
            # rules are not theirs to meet, but every leg must still grade
            b = ungradable(legs)
            if b:
                res[n] = b
            continue
        if n.startswith("combo_c"):
            # slip C keeps its own limit (3 a game, rule 53), not ticket A's rules 13 / 49
            b = send_gate.combo_flags(legs) + ungradable(legs)
            if b:
                res[n] = b
            continue
        rules = ticket_rules.sgp_broken if n.startswith("sgp_") else ticket_rules.broken
        b = rules(legs) + (send_gate.why_flags(legs) if not n.startswith("sgp_") else []) + ungradable(legs)
        if b:
            res[n] = b
    return res


def none_day(folder, reason, prev_path=None, now=None):
    """scripts.json for a day with no ticket: the day, the reason in one line, and the script record carried
    over from the last file so the tab still shows it. Dec 9: without this the tab kept showing yesterday's
    ticket as if it were today's."""
    try:
        with open(prev_path) as f:
            prev = json.load(f)
    except (OSError, ValueError, TypeError):
        prev = {}
    m = re.search(r"slate_([a-z]{3})(\d{2})", os.path.basename(os.path.normpath(folder)))
    months = "jan feb mar apr may jun jul aug sep oct nov dec".split()
    day = f"{months.index(m.group(1)) + 1:02d}-{m.group(2)}" if m and m.group(1) in months else ""
    now = now or dt.datetime.now(dt.timezone.utc)
    return {"day": day, "built": now.strftime("%Y-%m-%d %H:%M UTC"), "tickets": [], "none": str(reason),
            "record": prev.get("record") or [], "injuries": None, "misses": []}


LEG_LOG = os.path.join(os.path.dirname(HERE), "data", "script_legs.json")
LOG_KEYS = ("lg", "id", "kind", "team", "player", "market", "line", "line_text", "side", "price")


def log_legs(folder, day, path=LEG_LOG, grade=None):
    """Append every settled leg of the day's sent tickets to data/script_legs.json, one row per leg, keyed by
    day + file + label so a re-run replaces, never doubles. 2026-12-16 audit A: lost tickets come off the tab
    (Dec 7) and work/ is gone in a new container, so the graded-leg history kept only winning legs and the
    loss-pattern audit had nothing to read. Returns the number of rows written for the day."""
    try:
        rows = json.load(open(path))
    except (OSError, ValueError):
        rows = []
    new = []
    for name in current(folder):
        f = os.path.join(folder, name)
        if not os.path.exists(f):
            continue
        legs = _legs_of(json.load(open(f)))
        res = results(f, grade)
        if not res or len(res) != len(legs):
            continue
        for L, r in zip(legs, res):
            if r in ("won", "lost", "push") and isinstance(L, dict):
                new.append(dict({k: L[k] for k in LOG_KEYS if L.get(k) not in (None, "")},
                                day=day, file=name, label=L.get("label", "?"), result=r))
    if not new:
        return 0
    keys = {(x["day"], x["file"], x["label"]) for x in new}
    rows = [x for x in rows if (x.get("day"), x.get("file"), x.get("label")) not in keys] + new
    rows.sort(key=lambda x: (x.get("day", ""), x.get("file", "")))
    json.dump(rows, open(path, "w"), indent=0)
    return len(new)


def today_folder(now=None):
    """work/slate_<mon><dd> for today's ET date. Dec 20: a bare `publish_scripts.py` died on argv[1]."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    d = now or dt.datetime.now(ZoneInfo("America/New_York"))
    return os.path.join(os.path.dirname(HERE), "work", "slate_" + d.strftime("%b").lower() + d.strftime("%d"))


def main(argv):
    if "--live" in argv:                       # the board build: python3 publish_scripts.py --live IN --out OUT
        src = argv[argv.index("--live") + 1]
        out = argv[argv.index("--out") + 1]
        prev = None
        if "--prev" in argv:
            try:
                prev = json.load(open(argv[argv.index("--prev") + 1]))
            except (OSError, ValueError):
                prev = None
        d = live(json.load(open(src)), prev=prev)
        json.dump(d, open(out, "w"), indent=1)
        print(f"regraded {src} -> {out}: {len(d['tickets'])} open or cashed ticket(s)")
        return d
    folder = argv[1] if len(argv) > 1 and not argv[1].startswith("--") else today_folder()
    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(os.path.dirname(HERE), "data", "scripts.json")
    if "--none" in argv:                       # no leg reached Strong today: say so on the tab (Dec 9)
        d = none_day(folder, argv[argv.index("--none") + 1], out)
        json.dump(d, open(out, "w"), indent=1)
        print(f"wrote {out}: no ticket for {d['day']}")
        return d
    bad = {} if "--force" in argv else blocked(folder)
    if bad:
        for n, b in bad.items():
            for x in b:
                print(f"{n}: {x}")
        print("NOT published: fix or rebuild these tickets (send_gate.py), or --force for a settled day's record")
        return None
    d = build(folder, cushion=cushion_note, watch=watch_note)
    try:
        prev = json.load(open(out))
    except (OSError, ValueError):
        prev = {}
    real = "--out" not in argv                 # the real publish keeps the graded-leg log; a test --out does not
    n = log_legs(folder, d["day"]) if real else 0
    d["record"] = merge_record(d.get("record"), prev.get("record"), leg_tally() if real else "")
    if not any(str(m).endswith("lost legs:") for m in d.get("misses") or []) and prev.get("misses"):
        d["misses"] = prev["misses"]          # no saved tickets graded here: keep the last loss tally
    json.dump(d, open(out, "w"), indent=1)
    print(f"wrote {out}: {len(d['tickets'])} script tickets for {d['day']}")
    if n:
        print(f"logged {n} settled leg(s) to {LEG_LOG}")
    return d


if __name__ == "__main__":
    main(sys.argv)
