"""Saved ticket legs against FanDuel's own price, forward (research, information only).

2026-11-28: the README rows "Every ticket leg against FanDuel's own price,
forward" and "NHL 1+ Shots on Goal in the safest band, forward" came from a
hand parse of graded ticket output -- and the first draft miscounted the legs
(226 for 205). This grades every saved ticket in work/slate_*/ with
tools/grade_picks.py, counts each leg once per day (a leg on both tickets is
one result), and prints won / settled against the chance FanDuel's price
implies, with z, by league and price band.

Bands follow the safest ticket's cuts: NBA props -2500 or shorter, NHL props
-1500 or shorter, NFL props -1000 or shorter; moneylines are left out.

`--scoring` also splits the NBA, NFL and NHL legs by whether the game finished
under or over its ESPN pickcenter total (README row 2026-11-28: the NBA legs'
shortfall came from games that went under their total -- known only after).

`--days` adds each day's count by league and band, so a band that ran short
one night can be told from one that runs short every night.

`--league nhl` (or nba, nfl) keeps one league's legs only, so a night's
check of one band does not need the whole table.

`--match TEXT` keeps only legs whose saved label carries TEXT (a caution or
note tag, e.g. "big favourite"), so a tag the ticket prints can be checked
against the record it claims; "A|B" keeps legs carrying either.

  python3 tools/forward_check.py [--since 2026-11-24] [--root work] [--scoring] [--days] [--league nhl] [--match TEXT] [--halves]
"""
import glob
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
CUTS = {"nba": -2500, "nhl": -1500, "nfl": -1000}
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep",
                                      "oct", "nov", "dec"), 1)}


def implied(price):
    """FanDuel's implied chance from an American price (with the margin in)."""
    p = int(price)
    return -p / (-p + 100) if p < 0 else 100 / (p + 100)


def legs(graded):
    """{(day, league, label): (price, won, event id)} from [(day, picks, results)] --
    props only, settled only, each label once per day."""
    out = {}
    for day, picks, results in graded:
        for p, r in zip(picks, results):
            if p.get("kind") != "prop" or r not in ("won", "lost") or p.get("lg") not in CUTS:
                continue
            out[(day, p["lg"], p.get("label", "").split(" -- ")[0])] = (int(p["price"]), r == "won", p.get("id"))
    return out


def voids(graded):
    """Prop legs voided (did not play), each label once per day -- left out of
    every count; 2026-11-29 Zion Williamson was voided off the safest ticket
    though he was not on the 12:45 PM injury report."""
    return len({(day, p.get("label", "").split(" -- ")[0]) for day, picks, results in graded
                for p, r in zip(picks, results) if p.get("kind") == "prop" and r == "push"})


def table(found):
    """[(league, band, won, n, priced, z)] by league and band."""
    rows = []
    for lg, cut in CUTS.items():
        for heavy in (True, False):
            t = [(pr, w) for (d, l, _), (pr, w, *_) in found.items() if l == lg and (pr <= cut) == heavy]
            if not t:
                continue
            won = sum(w for _, w in t)
            imp = [implied(pr) for pr, _ in t]
            ex, v = sum(imp), sum(i * (1 - i) for i in imp)
            rows.append((lg, f"{cut} or shorter" if heavy else f"longer than {cut}", won, len(t), ex,
                         (won - ex) / math.sqrt(v) if v else 0.0))
    return rows


def _z(t):
    """(won, n, priced, z) for [(price, won)]."""
    won = sum(w for _, w in t)
    imp = [implied(pr) for pr, _ in t]
    ex, v = sum(imp), sum(i * (1 - i) for i in imp)
    return won, len(t), ex, (won - ex) / math.sqrt(v) if v else 0.0


def by_day(found):
    """[(day, league, band, won, n)] -- each day's settled legs by league and band."""
    rows = []
    for day in sorted({d for d, _, _ in found}):
        for lg, cut in CUTS.items():
            for heavy in (True, False):
                t = [w for (d, l, _), (pr, w, *_) in found.items() if d == day and l == lg and (pr <= cut) == heavy]
                if t:
                    rows.append((day, lg, f"{cut} or shorter" if heavy else f"longer than {cut}", sum(t), len(t)))
    return rows


def halves(found):
    """[(league, band, (first days, won, n, priced, z), (second days, ...))] --
    the forward legs split at the middle day, so the README's 'z >= 2.8 in
    both halves' bar is read off one line instead of re-run by hand
    (2026-11-30: the NBA -2500 band needed a one-off script for -2.36 / -5.57)."""
    days = sorted({d for d, _, _ in found})
    if len(days) < 2:
        return []
    cut = days[len(days) // 2]
    rows = []
    for lg, c in CUTS.items():
        for heavy in (True, False):
            parts = []
            for lo in (True, False):
                t = [(pr, w) for (d, l, _), (pr, w, *_) in found.items()
                     if l == lg and (pr <= c) == heavy and (d < cut) == lo]
                span = [d for d in days if (d < cut) == lo]
                parts.append((f"{span[0]}..{span[-1]}",) + _z(t) if t else None)
            if all(parts):
                rows.append((lg, f"{c} or shorter" if heavy else f"longer than {c}", parts[0], parts[1]))
    return rows


def verdict(z1, z2, bar=2.8):
    """' -- PAST THE BAR in both halves' when both halves run short by the
    README's bar, ' -- one half only' when one does, '' otherwise."""
    short = [z <= -bar for z in (z1, z2)]
    return " -- PAST THE BAR in both halves" if all(short) else " -- one half only" if any(short) else ""


def day_totals(found):
    """[(day, won, n, priced, z)] -- every settled prop leg of the day, all
    leagues and bands together, against its price. 2026-11-29: the by-day
    rows split each night six ways; whether a night as a whole ran under the
    prices was left to adding them up."""
    rows = []
    for day in sorted({d for d, _, _ in found}):
        rows.append((day,) + _z([(pr, w) for (d, _, _), (pr, w, *_) in found.items() if d == day]))
    return rows


def by_scoring(found, scoring):
    """[(league, 'under' | 'over', games, won, n, priced, z)] -- legs split by
    whether their game finished under its total. scoring(lg, event id) ->
    (final points, total) or None."""
    cache, rows = {}, []
    for lg in ("nba", "nfl", "nhl"):
        tagged = []
        for (d, l, _), (pr, w, eid) in found.items():
            if l != lg or not eid:
                continue
            if (lg, eid) not in cache:
                try:
                    cache[(lg, eid)] = scoring(lg, eid)
                except Exception:
                    cache[(lg, eid)] = None
            sc = cache[(lg, eid)]
            if sc:
                tagged.append((sc[0] < sc[1], pr, w, eid))
        for under in (True, False):
            t = [(pr, w) for u, pr, w, _ in tagged if u == under]
            if t:
                games = len({e for u, _, _, e in tagged if u == under})
                rows.append((lg, "under" if under else "over", games) + _z(t))
    return rows


def only_league(found, lg):
    """found with one league's legs kept; lg None keeps all. An unknown
    league is an error, not an empty table that reads as 'no losses'."""
    if lg is None:
        return found
    if lg not in CUTS:
        raise SystemExit(f"--league must be one of {', '.join(CUTS)}, not {lg!r}")
    return {k: v for k, v in found.items() if k[1] == lg}


def notes_text(graded, lg=None):
    """The --notes block: each note's record and halves, then the no-note
    baseline, for one league or all. A function so it can be tested: on
    2026-11-30 a loop above it reused 'lg' and the all-league run quietly
    printed NFL only (fixed in ee836303)."""
    g = graded_league(graded, lg)
    out = ["by ticket note (each note's legs since it was first put on a ticket):"]
    for note, won, n, ex, z in by_note(g):
        out.append(f"  {note}: {won}/{n} against {ex:.1f} priced (z {z:+.2f})" + note_halves(g, note))
    won, n, ex, z = unflagged(g)
    out.append(f"  (no note, same tickets: {won}/{n} against {ex:.1f} priced (z {z:+.2f}))")
    return "\n".join(out)


def graded_league(graded, lg):
    """graded [(day, picks, results)] with one league's legs kept; None keeps
    all. 2026-11-30: --league filtered the band table but not --notes, so
    every league printed the same no-note line."""
    if lg is None:
        return graded
    only_league({}, lg)                           # same check for an unknown league
    out = []
    for day, picks, results in graded:
        kept = [(p, r) for p, r in zip(picks, results) if p.get("lg") == lg]
        out.append((day, [p for p, _ in kept], [r for _, r in kept]))
    return out


def matching(graded, text):
    """graded [(day, picks, results)] with only the legs whose full label
    (tags included) contains text; None keeps all."""
    if not text:
        return graded
    # 2026-11-29: 'A|B' keeps legs carrying either text (Felton 5+ receiving
    # yards and Shaheed 1+ catches lost the same way: a depth receiver without the ball)
    parts = [t.lower() for t in text.split("|") if t]
    out = []
    for day, picks, results in graded:
        kept = [(p, r) for p, r in zip(picks, results) if any(t in p.get("label", "").lower() for t in parts)]
        out.append((day, [p for p, _ in kept], [r for _, r in kept]))
    return out


NOTE = re.compile(r" -- note: (.+?)(?= \(| \[| --| at [-+]\d|$)")


def _note_legs(graded):
    """{(note, day, label): (price, won)} -- settled prop legs carrying a ticket note."""
    seen = {}
    for day, picks, results in graded:
        for p, r in zip(picks, results):
            if p.get("kind") != "prop" or r not in ("won", "lost"):
                continue
            label = p.get("label", "")
            for m in NOTE.finditer(label):
                seen[(m.group(1), day, label.split(" -- ")[0])] = (int(p["price"]), r == "won")
    return seen


def by_note(graded):
    """[(note, won, n, priced, z)] -- every settled prop leg carrying a ticket
    note ('heavy NBA', 'early kickoff', ...), each label once per day, worst z
    first. 2026-11-30: each note's forward record was read one --match at a
    time; this lists them all in one run."""
    seen = _note_legs(graded)
    rows = []
    for note in sorted({k[0] for k in seen}):
        rows.append((note,) + _z([v for k, v in seen.items() if k[0] == note]))
    return sorted(rows, key=lambda r: r[4])


def unflagged(graded):
    """(won, n, priced, z) for the settled prop legs that carried no ticket
    note, each label once per day -- the baseline the --notes rows are read
    against (2026-11-30: flagged legs 68/75 vs no note 98/108 in the daily
    review; --notes gave the flagged side only)."""
    seen = {}
    for day, picks, results in graded:
        for p, r in zip(picks, results):
            label = p.get("label", "")
            if p.get("kind") == "prop" and r in ("won", "lost") and not NOTE.search(label):
                seen[(day, label.split(" -- ")[0])] = (int(p["price"]), r == "won")
    return _z(list(seen.values()))


def note_halves(graded, note):
    """'; halves 11-28..11-28 1/2 (z -4.21), 11-29..11-29 5/6 (z -2.26) -- one
    half only' -- the note's own days split at the middle, so the README bar
    reads off the --notes line (2026-11-30: Pts + Reb needed a second --match
    --halves run). '' with fewer than two days."""
    seen = {k: v for k, v in _note_legs(graded).items() if k[0] == note}
    days = sorted({k[1] for k in seen})
    if len(days) < 2:
        return ""
    cut = days[len(days) // 2]
    parts = []
    for lo in (True, False):
        span = [d for d in days if (d < cut) == lo]
        won, n, _, z = _z([v for k, v in seen.items() if (k[1] < cut) == lo])
        parts.append((f"{span[0]}..{span[-1]} {won}/{n} (z {z:+.2f})", z))
    return f"; halves {parts[0][0]}, {parts[1][0]}" + verdict(parts[0][1], parts[1][1])


def filters_note(lg, text):
    """' (nhl only; labels with "big favourite")' -- 2026-11-29: a filtered
    count printed under the same header as the full one reads as the whole
    record; say which filter is on."""
    parts = ([f"{lg} only"] if lg else []) + ([f'labels with "{text}"'] if text else [])
    return f" ({'; '.join(parts)})" if parts else ""


def grade_one(path, grade_fn):
    """(picks, results) for one saved ticket, or None when it cannot be read
    or graded -- one bad file (a half-written save, a feed down) must not
    stop the whole forward count."""
    try:
        picks, results, _ = grade_fn(path)
        return picks, results
    except Exception:
        return None


def final_cache(folder, get=None):
    """A fetch that keeps ESPN summaries of finished games on disk (work/ is
    local, never committed) and reads them back on the next run. 2026-11-30:
    every --notes / --match / --league run re-read every finished game on ten
    saved tickets -- over 2 minutes a run, past the shell's limit twice. Only
    a summary whose game reads completed is kept; --fresh skips the cache."""
    import hashlib
    import json
    import grade_picks
    get = get or grade_picks._fetch

    def fetch(u):
        path = os.path.join(folder, hashlib.sha1(u.encode()).hexdigest()[:20] + ".json")
        try:
            with open(path) as f:
                return json.load(f)
        except (OSError, ValueError):
            pass
        d = get(u)
        comp = (((d or {}).get("header") or {}).get("competitions") or [{}])[0]
        if ((comp.get("status") or {}).get("type") or {}).get("completed"):
            try:
                os.makedirs(folder, exist_ok=True)
                with open(path, "w") as f:
                    json.dump(d, f)
            except OSError:
                pass                              # a full disk only costs the speed-up
        return d
    return fetch


# 2026-12-01: --script reads the one-game script tickets (tools/script_ticket.py)
# instead of the safest and wide tickets -- their own forward record, kept apart
TICKETS = {False: ("ticket_safe.json", "ticket.json"), True: ("ticket_script.json", "ticket_script_big.json",
                                                                        "ticket_script_pra.json", "ticket_script_core.json", "ticket_script_all.json",
                                                                        "ticket_script_game.json", "ticket_script_game_big.json",
                                                                        "ticket_script_game_all.json",
                                                                        # Dec 15 audit D: the long-shot slip (sent daily since Dec 11) and the
                                                                        # night slip were never in the record -- their losses went uncounted
                                                                        "sgp_long.json", "ticket_script_night.json")}


def cashed(graded):
    """[(day, won, settled, all_won)] per graded ticket -- did the whole
    ticket cash? Voids drop out the way a book drops them."""
    out = []
    for day, picks, results in graded:
        settled = [r for r in results if r in ("won", "lost")]
        if settled and all(r in ("won", "lost", "push") for r in results):
            out.append((day, settled.count("won"), len(settled), "lost" not in settled))
    return out


SCRIPT_NAMES = {"ticket_script.json": "script", "ticket_script_big.json": "script, big",
                "ticket_script_pra.json": "script, Pts + Reb + Ast", "ticket_script_core.json": "script, core 4",
                "ticket_script_all.json": "script, all games", "ticket_script_game.json": "one-game script",
                "ticket_script_game_big.json": "one-game script, big", "ticket_script_game_all.json": "script, all games (points)",
                "sgp_long.json": "long-shot slip", "ticket_script_night.json": "night slip"}


def _pays(picks):
    """The ticket's payout at its saved prices (x stake); None if a price is unreadable."""
    out = 1.0
    try:
        for p in picks:
            a = float(str(p.get("price")).replace("+", ""))
            out *= 1 + (a / 100 if a > 0 else 100 / -a)
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    return out


def _game_line(picks, scoring):
    """', game went over by 4.5' for a script ticket's one game; '' when unknown.
    2026-12-02: a script ticket lives or dies on the game running hot -- the
    record should say whether it did (Dec 1 IND @ CLE went under by 3.5)."""
    if not scoring:
        return ""
    games = {(p.get("lg"), str(p.get("id"))) for p in picks if p.get("id") and p.get("lg")}
    if len(games) != 1:
        return ""
    try:
        sc = scoring(*games.pop())
    except Exception:
        return ""
    if not sc:
        return ""
    pts, total = sc
    if pts == total:
        return ", game landed on its total"
    return f", game went {'over' if pts > total else 'under'} by {abs(pts - total):g}"


def script_lines(graded, names, scoring=None):
    """One line per settled script ticket: day, which ticket, legs won, what it
    paid or would have paid. 2026-12-02: the plain '12-01: 2/6 legs' twice did
    not say which line was the 63x and which the 105x."""
    out = []
    for (day, picks, results), name in zip(graded, names):
        settled = [r for r in results if r in ("won", "lost")]
        if not settled or not all(r in ("won", "lost", "push") for r in results):
            continue
        x = _pays([p for p, r in zip(picks, results) if r in ("won", "lost")])
        won = "lost" not in settled
        out.append(f"  {day} {SCRIPT_NAMES.get(name, name)}: {settled.count('won')}/{len(settled)} legs"
                   # a same-game slip is priced lower than its legs multiplied (Dec 14: 19x as separate bets,
                   # FanDuel +580 = 6.8x as one slip) -- say which, never the product as the payout
                   + ((f", legs as separate bets about {x:.0f}x (the same-game price is lower)" if name.startswith("sgp_")
                       else f", {'paid' if won else 'would have paid'} about {x:.0f}x") if x else "")
                   + _game_line(picks, scoring)
                   + (" -- CASHED" if won else _missed(picks, results)))
    return out


def _missed(picks, results):
    """'; missed: Toppin 15+ Points, Allen 10+ Points' -- which legs sank a
    script ticket (2026-12-03: the record said 2/6 but not who missed)."""
    out = []
    for p, r in zip(picks, results):
        if r != "lost" or not isinstance(p, dict):
            continue
        if not p.get("player"):
            # 2026-12-16 audit B: 'New Jersey Devils ML -250' (market 'moneyline', no player) read 'missed: moneyline'
            out.append(str(p.get("label") or p.get("team") or p.get("market") or "?"))
            continue
        who = p["player"].split(" ")[-1]
        what = " ".join(x for x in (p.get("line_text"), p.get("market")) if x)
        out.append(" ".join(x for x in (who, what) if x))
    return "; missed: " + ", ".join(out) if out else ""


TICKET_NAMES = {"ticket_safe.json": "safest", "ticket.json": "wide", **SCRIPT_NAMES}


def loss_lines(graded, names, scoring=None):
    """Every lost leg, one line each, oldest first, then a tally by market and
    by how the game scored. 2026-12-03 (user: "Track losses"): the misses were
    spread over each night's grading output; this keeps them in one list. A
    leg on two tickets the same day is listed once, with both ticket names."""
    seen = {}
    for (day, picks, results), name in zip(graded, names):
        for p, r in zip(picks, results):
            if r != "lost" or not isinstance(p, dict):
                continue
            key = (day, p.get("label"))
            if key in seen:
                seen[key][1].append(TICKET_NAMES.get(name, name))
            else:
                seen[key] = [p, [TICKET_NAMES.get(name, name)]]
    out, by_market, by_game = [], {}, {}
    for (day, label), (p, tickets) in sorted(seen.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        game = _game_line([p], scoring) if p.get("id") else ""
        short = str(label).split(" (")[0].split(" -- ")[0]
        out.append(f"  {day} [{' + '.join(tickets)}] {short}{game}")
        m = f"{p.get('lg', '?')} {p.get('market') or p.get('kind') or '?'}"
        by_market[m] = by_market.get(m, 0) + 1
        side = "under" if "went under" in game else "over" if "went over" in game else "unknown"
        by_game[side] = by_game.get(side, 0) + 1
    if not out:
        return ["no lost legs on the saved tickets"]
    tally = ", ".join(f"{m} {n}" for m, n in sorted(by_market.items(), key=lambda kv: (-kv[1], kv[0])))
    games = ", ".join(f"{k} {by_game[k]}" for k in ("under", "over", "unknown") if by_game.get(k))
    return ([f"{len(out)} lost legs:"] + out + [f"by market: {tally}", f"games those legs were in went: {games}"])


def day_of(folder):
    """'slate_nov27' -> '11-27' (sortable within a season); None if unreadable."""
    b = os.path.basename(folder).replace("slate_", "")
    try:
        return f"{MONTHS[b[:3]]:02d}-{int(b[3:]):02d}"
    except (KeyError, ValueError):
        return None


def main(argv):
    import grade_picks
    root = argv[argv.index("--root") + 1] if "--root" in argv else os.path.join(os.path.dirname(HERE), "work")
    since = (argv[argv.index("--since") + 1] if "--since" in argv else "2026-11-24")[5:]
    graded, skipped, names = [], [], []
    # one ESPN read per finished game across every saved ticket (the safest
    # and backup tickets share most games; 2026-11-29 a full run took over 2 min)
    shared = grade_picks._once(None if "--fresh" in argv else final_cache(os.path.join(root, ".espn_final")))
    grade_fn = lambda p: grade_picks.main(p, shared)
    for folder in sorted(glob.glob(os.path.join(root, "slate_*"))):
        day = day_of(folder)
        if not day or day < since:
            continue
        for name in (TICKETS[False] + TICKETS[True] if "--losses" in argv else TICKETS["--script" in argv]):
            path = os.path.join(folder, name)
            if os.path.exists(path):
                g = grade_one(path, grade_fn)
                if g:
                    graded.append((day,) + g)
                    names.append(name)
                else:
                    skipped.append(os.path.relpath(path))
    text = argv[argv.index("--match") + 1] if "--match" in argv else None
    lg = argv[argv.index("--league") + 1] if "--league" in argv else None
    graded = matching(graded, text)
    found = only_league(legs(graded), lg)
    print(f"{len(found)} settled prop legs, each once per day, from {len(graded)} saved tickets"
          + filters_note(lg, text)
          + (f"; {voids(graded)} void (did not play) left out" if voids(graded) else "")
          + (f" (could not grade: {', '.join(skipped)})" if skipped else ""))
    for row_lg, band, won, n, ex, z in table(found):
        print(f"  {row_lg} {band}: {won}/{n} against {ex:.1f} priced (z {z:+.2f})")
    if "--days" in argv:
        print("by day:")
        for day, row_lg, band, won, n in by_day(found):
            print(f"  {day} {row_lg} {band}: {won}/{n}")
        for day, won, n, ex, z in day_totals(found):
            print(f"  {day} all legs: {won}/{n} against {ex:.1f} priced (z {z:+.2f})")
    if "--halves" in argv:
        print("by date half (the README bar: z -2.8 or beyond in both halves before a cut):")
        for row_lg, band, a, b in halves(found):
            print(f"  {row_lg} {band}: {a[0]} {a[1]}/{a[2]} (z {a[4]:+.2f}); {b[0]} {b[1]}/{b[2]} (z {b[4]:+.2f})"
                  + verdict(a[4], b[4]))
    if "--notes" in argv:
        print(notes_text(graded, lg))
    if "--script" in argv:
        rows = cashed(graded)
        print(f"script tickets cashed: {sum(r[3] for r in rows)} of {len(rows)} settled")
        if text is None:                          # --match filters graded; names line up only unfiltered
            import both_sides
            print("\n".join(script_lines(graded, names, both_sides.scoring)))
    if "--losses" in argv and text is None:
        import both_sides
        lines = loss_lines(graded, names, both_sides.scoring)
        print("\n".join(lines))
        if "--save" in argv:
            with open(argv[argv.index("--save") + 1], "w") as f:
                f.write("# Lost legs on the saved tickets\n\nWritten by `tools/forward_check.py --losses --save LOSSES.md`"
                        " after each night's grading.\n\n```\n" + "\n".join(lines) + "\n```\n")
    if "--scoring" in argv:
        import both_sides
        print("by how the game scored against its ESPN total (known only after the game):")
        for row_lg, side, games, won, n, ex, z in by_scoring(found, both_sides.scoring):
            print(f"  {row_lg} games that went {side} ({games}): {won}/{n} against {ex:.1f} priced (z {z:+.2f})")


if __name__ == "__main__":
    main(sys.argv)
