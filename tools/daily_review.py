"""The daily review: what lost, why, and what to change for tomorrow.

    python3 tools/daily_review.py        # run by every board rebuild

Runs after each rebuild, so it updates as games finish. It reads everything
the site records -- picks (ledger.json), locks (locks.json), the lottery
(lottery.json), props (props.json) -- and writes:

  review/log.json            one entry per day, kept forever (the history the
                             page no longer shows)
  review/latest.md           the newest day in words
  review/anchor_weights.json the model's share of the say against the price,
                             per league, refitted on every graded pick

The refit is the self-improvement step. A pick blends the model with the
de-vigged price (dashboard.ANCHOR_W). Each day the weight that would have
predicted every graded pick best (log-loss) is found per league and used for
the next day's picks, within bounds and only with enough games behind it.
"""
import datetime as dt
import json
import math
import os
from collections import defaultdict
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import sys
sys.path.insert(0, ROOT)
from record_eligibility import record_priced
OUT = os.path.join(ROOT, "review")
ET = ZoneInfo("America/New_York")
MIN_FIT = 40                 # graded picks a league needs before its own weight
# 0 .. 0.40. Zero is in the grid: "market only" must be a real choice, not
# 5% (until 2026-10-18 the grid started at 0.05 and its first score was
# mislabelled market-only)
W_GRID = [i / 20 for i in range(0, 9)]
W_DEFAULT = 0.0          # no tested weight anywhere: the market alone (the baseline)


def load(name, default):
    try:
        with open(os.path.join(ROOT, name)) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


# First regular-season day per league; graded picks before it were
# exhibitions (picked before dashboard skipped ESPN's preseason flag).
REGULAR_START = {"nba": "2026-10-16", "nhl": "2026-10-06", "nfl": "2026-09-09",
                 "ncaab": "2026-11-02"}


def exhibition(e):
    start = REGULAR_START.get(e.get("league"))
    played = e.get("played") or e.get("date") or ""
    return bool(start and played and played < start)


def implied(price):
    try:
        v = float(str(price).replace("+", ""))
    except (TypeError, ValueError):
        return None
    if -100 < v < 100:
        return None
    return 100 / (v + 100) if v > 0 else -v / (-v + 100)


def dec(price):
    q = implied(price)
    return 1 / q if q else None


def day_of(e):
    return (e.get("played") or e.get("date") or (e.get("settled") or "")[:10]
            or (e.get("logged") or "")[:10])


def lg_(x):
    x = min(max(x, 1e-6), 1 - 1e-6)
    return math.log(x / (1 - x))


def picks_view(e):
    """(model p, market p) for the side picked, from the raw pair saved when
    the pick was made; None without one. Older entries only have the shown
    confidence (already a blend) and one side's price -- they measured a
    blend against a guess, so they are kept for description only, never
    fitted (until 2026-10-18 all 372 MLB and 79 NFL fitting rows were them)."""
    pa, qa = e.get("p_model_away"), e.get("p_market_away")
    if pa is not None and qa is not None and e.get("myside") in ("away", "home") and 0 < qa < 1:
        if e["myside"] == "away":
            return pa, qa
        return 1 - pa, 1 - qa
    return None


def refit(graded):
    by = defaultdict(list)
    for e in sorted((e for e in graded if record_priced(e)), key=lambda e: day_of(e) or ""):
        v = picks_view(e)
        if v:
            by[e["league"]].append((v[0], v[1], e["status"] == "won"))
    out, detail = {}, {}
    for lg, rs in by.items():
        if len(rs) < MIN_FIT:
            continue
        scores = []
        for w in W_GRID:
            ll = 0.0
            for pm, q, won in rs:
                p = 1 / (1 + math.exp(-((1 - w) * lg_(q) + w * lg_(pm))))
                ll -= math.log(p if won else 1 - p)
            scores.append((ll / len(rs), w))
        best = min(scores)
        # the model gets a say only if that holds on games it was not fitted
        # on: weight from the older half by date, scored on the newer half
        # against market-only. Otherwise market only (w = 0).
        m = len(rs) // 2
        def ll(rows, w):
            t = 0.0
            for pm, q, won in rows:
                p = 1 / (1 + math.exp(-((1 - w) * lg_(q) + w * lg_(pm))))
                t -= math.log(p if won else 1 - p)
            return t / len(rows)
        w_old = min(W_GRID, key=lambda w: ll(rs[:m], w))
        held = ll(rs[m:], w_old) < ll(rs[m:], 0.0)
        w = best[1] if held else 0.0
        out[lg] = w
        detail[lg] = dict(n=len(rs), weight=w, fitted=best[1], held_out=held, logloss=round(best[0], 4),
                          market_only=round(scores[0][0], 4),          # w = 0
                          model_40=round(scores[-1][0], 4))            # w = 0.40, the most allowed
    return out, detail


TWO_WAY = {"mlb", "nba", "nfl", "ncaaf", "nhl", "wnba", "ncaab"}
CUTS = [0.55 + 0.025 * i for i in range(11)]          # 0.55 .. 0.80
CALL_TARGET = 0.75
CALL_MIN_N = 25
# Tennis strong calls start at 65%: on 1,386 Sept-Oct matches the model never
# saw, its 60-70% band won 66.7%; ledger tennis picks at 65%+ won 81.8% (143).
CALL_FLOOR = {"atp": 0.65, "wta": 0.65}


def chance_and_result(e):
    """(chance of the side the board now calls, did it win) for a graded pick.

    The board follows the market's favourite in two-way sports, so an old
    pick against the favourite is re-scored as the favourite. Leagues with no
    price fall back to the pick's own stated chance."""
    won = e["status"] == "won"
    qa = e.get("p_market_away")
    if qa is not None and e.get("myside") in ("away", "home"):
        q = qa if e["myside"] == "away" else 1 - qa
        return (q, won) if q >= 0.5 else (1 - q, not won)
    q = implied(e.get("price"))
    if q is not None:
        q = min(q / 1.03, 0.99)
        if e["league"] in TWO_WAY and q < 0.5:
            return 1 - q, not won
        return q, won
    if e.get("conf"):
        return e["conf"] / 100, won
    return None


def published(e):
    """(chance shown, did it win) for a graded pick, exactly as published."""
    if not e.get("conf"):
        return None
    return e["conf"] / 100, e["status"] == "won"


def call_group(league):
    """The group a league's strong calls qualify in: every soccer league
    picks by the same market rule and has too few games alone, so soccer
    qualifies as one group -- by the same test as every other league
    (until 2026-10-19 soccer skipped the test and was given 75%)."""
    try:
        import ledger
        if league in ledger.SOCCER:
            return "soccer"
    except Exception:
        pass
    return league


def fit_calls(graded):
    """Per league, the lowest cutoff whose own record reaches CALL_TARGET on
    CALL_MIN_N+ games AND holds in both halves by date, on the chances as
    published. A league where none qualifies gets no strong calls and is
    listed as unqualified (until 2026-10-18 it fell back to the best cutoff
    on 15+ games, so "strong" appeared where nothing had qualified)."""
    by = defaultdict(list)
    for e in sorted((e for e in graded if record_priced(e)), key=lambda e: day_of(e) or ""):     # halves by date
        x = published(e)
        if x:
            by[call_group(e["league"])].append(x)
    cuts, detail = {}, {}
    for lg, rs in by.items():
        table = []
        for c in CUTS:
            sel = [w for q, w in rs if q >= c]
            if sel:
                table.append((c, len(sel), sum(sel) / len(sel)))
        # a cut-off counts only if it held in BOTH the older and the newer
        # half of the league's picks -- the lowest one that reached the target
        # once was often a lucky streak
        m = len(rs) // 2
        def holds(c):
            a = [w for q, w in rs[:m] if q >= c]
            b = [w for q, w in rs[m:] if q >= c]
            return (len(a) >= CALL_MIN_N // 2 and len(b) >= CALL_MIN_N // 2
                    and sum(a) / len(a) >= CALL_TARGET and sum(b) / len(b) >= CALL_TARGET)
        ok = [t for t in table if t[1] >= CALL_MIN_N and t[2] >= CALL_TARGET and holds(t[0])
              and t[0] >= CALL_FLOOR.get(lg, 0)]
        if not ok:
            detail[lg] = dict(cutoff=None, games=len(rs), note="insufficient evidence: no cutoff qualified",
                              all_hit=round(100 * sum(w for _, w in rs) / len(rs), 1))
            continue
        pick = ok[0]
        cuts[lg] = round(pick[0], 3)
        detail[lg] = dict(cutoff=round(pick[0], 3), calls=pick[1], hit=round(100 * pick[2], 1),
                          games=len(rs), all_hit=round(100 * sum(w for _, w in rs) / len(rs), 1))
    return cuts, detail


# ------------------------------------------- frozen strong-call cut-offs
# Since 2026-10-20 the cut-offs are not refitted daily. Each league's cut-off
# is frozen for FREEZE_DAYS; when the window ends it is refrozen from the
# FREEZE_DAYS before it. A league (soccer as one group) earns strong calls
# only if, in that prior window, its graded book-priced picks at or above the
# cut-off number at least STRONG_MIN_N, hit at least CALL_TARGET, have a Wilson
# 95% lower bound of at least CALL_TARGET - LB_MARGIN, and pass a one-sided
# exact binomial test against CALL_TARGET - LB_MARGIN after a Holm correction
# across every league tested (family-wise one-sided alpha HOLM_ALPHA). The
# lowest qualifying cut-off on the CUTS grid is the candidate; strong calls
# are the day's calls at or above it.
FREEZE_DAYS = 14
STRONG_MIN_N = 150
LB_MARGIN = 0.03
HOLM_ALPHA = 0.025


def wilson(w, n, z=1.96):
    if not n:
        return None
    p = w / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def binom_sf(k, n, p):
    """P(X >= k) for X ~ Binomial(n, p)."""
    if k <= 0:
        return 1.0
    lp, lq = math.log(p), math.log(1 - p)
    tot = 0.0
    for i in range(k, n + 1):
        tot += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq)
    return min(tot, 1.0)


def fit_frozen(graded, start):
    """Cut-offs frozen from `start` (ISO date) for FREEZE_DAYS, fitted on the
    FREEZE_DAYS before it. -> (cutoffs, detail)."""
    import calibration as C
    d0 = dt.date.fromisoformat(start)
    lo, hi = (d0 - dt.timedelta(days=FREEZE_DAYS)).isoformat(), (d0 - dt.timedelta(days=1)).isoformat()
    # Only exact-market priced picks can be calls, including captured DC quotes.
    from tennis_eligibility import captured_quote
    rows = [e for e in C.graded(graded) if lo <= C.day_of(e) <= hi
            and (e.get("league") not in ("atp", "wta") or captured_quote(e))]
    by = defaultdict(list)
    for e in rows:
        by[call_group(e["league"])].append((e["conf"] / 100, e["status"] == "won"))
    floor = CALL_TARGET - LB_MARGIN
    detail, cand = {}, {}
    for lg, rs in sorted(by.items()):
        best = None
        for c in CUTS:
            if c < CALL_FLOOR.get(lg, 0):
                continue
            sel = [w for q, w in rs if q >= c]
            n, k = len(sel), sum(sel)
            if n < STRONG_MIN_N:
                break                                  # higher cut-offs only shrink N
            lb, ub = wilson(k, n)
            if k / n >= CALL_TARGET and lb >= (CALL_TARGET if lg in ("atp", "wta") else floor):
                best = (c, n, k, lb, ub)
                break
        tested = sum(1 for q, w in rs) >= STRONG_MIN_N
        detail[lg] = dict(window=[lo, hi], games=len(rs), tested=tested, cutoff=None,
                          all_hit=round(100 * sum(w for _, w in rs) / len(rs), 1) if rs else None)
        if best:
            c, n, k, lb, ub = best
            cand[lg] = binom_sf(k, n, floor)
            detail[lg].update(candidate=round(c, 3), calls=n, hit=round(100 * k / n, 1),
                              wilson95=[round(100 * lb, 1), round(100 * ub, 1)], p=cand[lg])
        elif tested:
            detail[lg]["note"] = "no cut-off reached the target with its Wilson bound"
        else:
            detail[lg]["note"] = f"fewer than {STRONG_MIN_N} graded picks in the window"
    m = sum(1 for v in detail.values() if v["tested"])
    cuts = {}
    for i, (lg, pv) in enumerate(sorted(cand.items(), key=lambda x: x[1])):
        thr = HOLM_ALPHA / (m - i)
        detail[lg]["holm_threshold"] = thr
        if pv > thr:
            detail[lg]["note"] = "failed the Holm-corrected test"
            break                                      # Holm stops at the first failure
        cuts[lg] = detail[lg]["candidate"]
        detail[lg]["cutoff"] = cuts[lg]
    return cuts, detail


def frozen_report(graded, cfg):
    """How the frozen strong calls are doing in their window: N, dates, Wilson."""
    import calibration as C
    lo, hi = cfg.get("frozen_from"), cfg.get("frozen_to")
    cuts = cfg.get("cutoffs") or {}
    rows = [e for e in C.graded(graded) if lo and lo <= C.day_of(e) <= hi]
    strong = [e for e in rows if cuts.get(call_group(e["league"])) is not None
              and e["conf"] / 100 >= cuts[call_group(e["league"])]]
    k = sum(e["status"] == "won" for e in strong)
    ak = sum(e["status"] == "won" for e in rows)
    w = wilson(k, len(strong))
    return dict(window=[lo, hi], n=len(strong), won=k, hit=round(100 * k / len(strong), 1) if strong else None,
                wilson95=[round(100 * w[0], 1), round(100 * w[1], 1)] if w else None,
                days=len({C.day_of(e) for e in strong}), all_n=len(rows),
                all_hit=round(100 * ak / len(rows), 1) if rows else None)


def frozen_cutoffs(graded, today, path):
    """The cut-off file for `today`: kept while its window runs, refrozen
    when it has ended (or was never frozen)."""
    try:
        with open(path) as fh:
            cfg = json.load(fh)
    except (OSError, ValueError):
        cfg = {}
    t = today.isoformat()
    if not cfg.get("frozen_to") or t > cfg["frozen_to"]:
        cuts, detail = fit_frozen(graded, t)
        cfg = dict(frozen_from=t, frozen_to=(today + dt.timedelta(days=FREEZE_DAYS - 1)).isoformat(),
                   target=CALL_TARGET, min_n=STRONG_MIN_N, lb_margin=LB_MARGIN, holm_alpha=HOLM_ALPHA,
                   cutoffs=cuts, detail=detail,
                   unqualified=sorted(k for k, v in detail.items() if v.get("cutoff") is None))
    cfg["holdout"] = frozen_report(graded, cfg)
    cfg["updated"] = dt.datetime.now(ET).isoformat(timespec="minutes")
    return cfg


STUCK_DAYS = 6          # props, locks and lottery void an unplayed game after 5 days


# Game picks wait longer: the ledger voids an unplayed or rescheduled game
# only after its VOID_AFTER_DAYS (7), so flagging picks at 6 raised false
# alarms (2026-10-26: a Saudi game moved to December, voided the next day).
def _pick_stuck_days():
    try:
        import ledger as _l
        return _l.VOID_AFTER_DAYS + 2
    except Exception:
        return 9


PICK_STUCK_DAYS = _pick_stuck_days()


def pool_ctx(w, F):
    """For a Locks / Safe Locks caution, the same bet type across every saved
    line over the last pool days, so a short card split can be read against
    the pool it was drawn from. '' when not a card caution or no pool."""
    f = F.get((w.get("league"), w.get("t"))) if w.get("where") in ("Locks", "Safe Locks") else None
    if not f or not f.get("n"):
        return ""
    pct = 100 * f["won"] / f["n"]
    return (f" (all saved lines since {f['since']}: {f['won']}/{f['n']}, {round(pct)}% vs {round(f['said'])}%"
            + (" -- pool on par" if pct >= f["said"] - 2 else " -- pool short too") + ")")


def caution_line():
    """The cautions in force (locks.watch_kinds per card, locks.watch_pool),
    one line, or None."""
    try:
        import locks
        W = [dict(w, where="Locks") for w in locks.watch_kinds(locks.load())]
        W += [dict(w, where="Safe Locks") for w in locks.watch_kinds(locks.load(locks.SAFE_LEDGER))]
        W += [dict(w, where="all saved lines") for w in locks.watch_pool()]
    except Exception:
        return None
    try:                                  # calls by league and chance band (ledger.call_cautions)
        import ledger
        C = ledger.call_cautions(ledger.load())
    except Exception:
        C = []
    try:                                  # bet types ahead of their chance (locks.bright_pool)
        B = locks.bright_pool()
    except Exception:
        B = []
    try:                                  # last 7 pool days of every saved line (locks.pool_form)
        F = {(f["league"], f["t"]): f for f in locks.pool_form()}
    except Exception:
        F = {}
    gm = lambda x: f" ({x['games']} games)" if x.get("games") and x["games"] < x.get("n", 0) else ""
    parts = [f"{w['league'].upper()} {w['t']} on {w['where']} {w['won']}/{w['n']} vs {w['said']}%" + gm(w) + pool_ctx(w, F) for w in W]
    parts += [f"{c['league'].upper()} calls at {c['band']}-{c['band'] + 10}% {c['won']}/{c['n']} vs {c['said']}%" for c in C]
    out = ("Cautions in force: " + "; ".join(parts) + ".") if parts else None
    if B:
        ahead = "Running ahead: " + "; ".join(f"{b['league'].upper()} {b['t']} on all saved lines {b['won']}/{b['n']} vs {b['said']}%"
                                              + gm(b) for b in B) + "."
        out = f"{out} {ahead}" if out else ahead
    return out


def _games(s):
    """' -- by game, one line each: 31/38 (82% vs 82%)' when the test's legs
    include several alternate lines of the same game."""
    g = s.get("games")
    if not g or g == s.get("n"):
        return ""
    return f" -- by game, one line each: {s['games_won']}/{g} ({round(100 * s['games_won'] / g)}% vs {round(s['games_said'])}%)"


MIN_GAMES = 30          # a "short" verdict on fewer games than this is reported, not acted on


def _verdict(s, fine_text):
    """The test's verdict in words. A registered "short" on fewer than
    MIN_GAMES distinct games says so: legs count alternate lines, and a
    dozen games are too few to drop a band (2026-11-18: NFL 14+ was 9/13)."""
    if s["verdict"] == "short" and s.get("games") is not None and s["games"] < MIN_GAMES:
        return f"short on legs, but only {s['games']} games -- too few to act on yet"
    return {"waiting": f"waiting for {s['need']} legs", "short": "SHORT again -- propose excluding the band",
            "fine": fine_text}[s["verdict"]]


def prereg_line():
    """Where the pre-registered spread-band test stands (locks.prereg_status)."""
    try:
        import locks
        s = locks.prereg_status()
    except Exception:
        return None
    rec = f"{s['won']}/{s['n']}" + (f" ({round(100 * s['won'] / s['n'])}% vs {round(s['said'])}% stated)" if s["n"] else "")
    what = _verdict(s, "fine -- the caution on this band is off (locks.apply_prereg)")
    # the main-line history behind the band (README, 2026-11-10 spread studies)
    hist = (" History at the main closing spread: dogs getting 7.5-14 covered 53% then 61% in the NFL"
            " (2023, 2024; n 30, 51) and 49% then 56% in college (n 105, 208).")
    return f"Pre-registered test, {s['name']}: {rec}{_games(s)}; {what}.{hist}"


def prereg_more_line(status_fn=None):
    """The later pre-registered tests (locks.PREREGS after the first), one
    clause each: name, record since its start date, and verdict."""
    try:
        import locks
        tests = locks.PREREGS[1:]
        status_fn = status_fn or (lambda t: locks.prereg_status(test=t))
        S = [status_fn(t) for t in tests]
    except Exception:
        return None
    parts = []
    for s in S:
        rec = f"{s['won']}/{s['n']}" + (f" ({round(100 * s['won'] / s['n'])}% vs {round(s['said'])}% stated)" if s["n"] else "")
        what = _verdict(s, "fine -- the caution on this band is off")
        parts.append(f"{s['name']} (legs from {s.get('since')}): {rec}{_games(s)}; {what}")
    return ("Pre-registered tests also running: " + "; ".join(parts) + ".") if parts else None


def value_prereg_line(status_fn=None, finds=None):
    """The pre-registered home-side value-bet test (value_bets.PREREG_HOME,
    registered 2026-11-14): home finds since its start, against fair, with
    the away finds of the same days beside it, and its verdict."""
    try:
        import value_bets
        s = (status_fn or value_bets.prereg_status)()
        if finds is None:
            finds = list(value_bets.load()["finds"].values())
    except Exception:
        return None
    if not s or not s.get("n"):
        return None
    xs = [f for f in finds if f.get("kind") == "value" and f.get("status") in ("won", "lost")
          and f.get("side") == "away" and str(f.get("seen") or "")[:10] >= s["since"]]
    away = ""
    if xs:
        aw = sum(f["status"] == "won" for f in xs)
        af = 100 * sum(f.get("fair") or 0 for f in xs) / len(xs)
        away = f"; away finds the same days {aw}/{len(xs)} ({round(100 * aw / len(xs))}% vs {round(af)}% fair)"
    what = {"waiting": f"{s['need'] - s['n']} more to decide",
            "short": "SHORT by 5+ points -- propose dropping home value bets to the user",
            "fine": "fine -- the concern is dropped"}[s["verdict"]]
    return (f"Pre-registered test, {s['name']} (finds from {s['since']}, needs {s['need']}): "
            f"{s['won']}/{s['n']} ({round(100 * s['won'] / s['n'])}% vs {s['fair']}% fair){away}; {what}.")


def nhl_dog_prereg_line(update_fn=None, today=None):
    """The pre-registered NHL dog +1.5 vs -200 favourite test (2026-11-23):
    grades the new days since the last run, then its record and verdict."""
    try:
        import prereg_nhl_dog as P
        c = (update_fn or P.update)()
        s = P.status(c["bets"])
    except Exception:
        return None
    today = today or dt.datetime.now(ET).date()
    when = P.eta(c["bets"], today)
    pace = f" (about {when:%b %-d, %Y} at the current pace)" if when else ""
    if not s["n"]:
        return (f"Pre-registered test, NHL dog +1.5 vs a -200 favourite (games from {P.SINCE}): no games yet; "
                f"decides at {P.NEED}{pace}.")
    what = {"waiting": f"{s['need'] - s['n']} more to decide{pace}",
            "supports": "SUPPORTS it -- put it to the user", "dropped": "dropped -- it did not hold up"}[s["verdict"]]
    return (f"Pre-registered test, NHL dog +1.5 vs a -200 favourite (games from {P.SINCE}): "
            f"{s['won']}/{s['n']} covered vs {s['expected']} expected (z {s['z']:+.2f}, ROI {s['roi']:+.1f}%); {what}.")


def slate_day(path, today=None):
    """The ET date a work/slate_<mon><dd> folder is for (slate_nov24 -> Nov 24,
    in the latest year not after today). 2026-11-25: folders were ordered by
    modification time, so writing a brief into an old slate's folder moved it
    to "latest". A folder name that does not parse sorts first."""
    import datetime as _dt
    today = today or _dt.date.today()
    name = os.path.basename(os.path.normpath(path)).replace("slate_", "")
    for year in (today.year, today.year - 1):
        try:
            d = _dt.datetime.strptime(f"{name[:5].title()}{year}", "%b%d%Y").date()
        except ValueError:
            continue
        if d <= today + _dt.timedelta(days=1):
            return d
    return _dt.date.min


def both_sides_line(book=None):
    """Over vs under on every two-sided FanDuel main line (tools/both_sides.py),
    one clause per side: 'Both sides: over 40/70 (57%, -3.1%), under 30/70 ...'.
    The user, 2026-11-25: "see what other side brings". None before any grade."""
    try:
        import both_sides as BS
        book = BS.load() if book is None else book
    except Exception:
        return None
    done = [e for e in book.values() if e.get("status") in ("won", "lost")]
    if not done:
        return None
    parts = []
    for side in ("over", "under"):
        s = [e for e in done if e.get("side") == side]
        if s:
            w = sum(e["status"] == "won" for e in s)
            parts.append(f"{side} {w}/{len(s)} ({round(100 * w / len(s))}%, return "
                         f"{100 * sum(BS._ret(e) for e in s) / len(s):+.1f}%)")
    return ("Both sides of FanDuel's main prop lines: " + ", ".join(parts) +
            widest_side_gap(done, BS._ret) +
            " -- information only until a side holds in both date halves (tools/both_sides.py report).")


def widest_side_gap(done, ret, min_n=10):
    """'; widest gap: nfl Receiving Yards, under 28/47 (+12.3%) vs over 19/47
    (-23.8%)' -- the league and market where the two sides' flat returns differ
    most, with min_n graded lines a side. 2026-11-27: the review gave only the
    totals, so where the other side does better was a separate command."""
    groups = {}
    for e in done:
        groups.setdefault((e.get("league"), e.get("market")), {}).setdefault(e.get("side"), []).append(e)
    best = None
    for (lg, mk), sides in groups.items():
        o, u = sides.get("over", []), sides.get("under", [])
        if len(o) < min_n or len(u) < min_n:
            continue
        ro, ru = sum(map(ret, o)) / len(o), sum(map(ret, u)) / len(u)
        if best is None or abs(ru - ro) > abs(best[0]):
            best = (ru - ro, lg, mk, o, u, ro, ru)
    if not best:
        return ""
    _, lg, mk, o, u, ro, ru = best
    w = lambda s: sum(e["status"] == "won" for e in s)
    hi, lo = (("under", u, ru), ("over", o, ro)) if ru >= ro else (("over", o, ro), ("under", u, ru))
    return (f"; widest gap: {lg} {mk}, {hi[0]} {w(hi[1])}/{len(hi[1])} ({100 * hi[2]:+.1f}%) "
            f"vs {lo[0]} {w(lo[1])}/{len(lo[1])} ({100 * lo[2]:+.1f}%)")


def user_tickets_line(root=None, grade_fn=None, last=3):
    """The user's saved tickets (work/slate_*/ticket*.json) for the last `last`
    slates: each one's legs won-lost and whether every leg won -- the record
    the user actually plays, beside the board's. 2026-11-24: the 13- and
    25-leg tickets were tracked live but kept no record anywhere."""
    import glob
    root = root or ROOT
    files = sorted(glob.glob(os.path.join(root, "work", "slate_*", "ticket*.json")))
    if not files:
        return None
    dirs = sorted({os.path.dirname(f) for f in files}, key=slate_day)[-last:]
    try:
        import grade_picks
        grade_fn = grade_fn or grade_picks.main
        bits = []
        lost = {}
        shorts = []
        noted = {}
        for d in dirs:
            for f in sorted(glob.glob(os.path.join(d, "ticket*.json"))):
                picks, res, sm = grade_fn(f)
                kind = {"ticket_ladder.json": "ladder stand-in", "ticket_2x.json": "2x combo",
                         "ticket_td.json": "touchdown scorers", "ticket_safe.json": "safest ticket",
                         "ticket_safe_2x.json": "safest 2x combo",
                         "ticket_safe_ladder.json": "safest ladder stand-in",
                         "ticket_other.json": "other-side card", "ticket_script.json": "script ticket",
                         "ticket_script_big.json": "script ticket, big", "ticket_script_pra.json": "script ticket, Pts + Reb + Ast",
                         "ticket_script_core.json": "script ticket, core 4",
                         "ticket_script_all.json": "script ticket, all games",
                         "ticket_script_game.json": "one-game script", "ticket_script_game_big.json": "one-game script, big",
                         "ticket_script_game_all.json": "script ticket, all games (points)"}.get(os.path.basename(f), "ticket")
                tag = f"{os.path.basename(d).replace('slate_', '')} {len(picks)}-leg {kind}"
                # 2026-11-30: a cashed ticket says what it paid (Nov 29's 5-leg 2x combo, about 2.01x)
                state = ("all won" + grade_picks._pays(picks).replace(" (pays", ", pays").replace(")", "")
                         if not sm["lost"] and not sm["open"] else
                         f"{sm['open']} open" if not sm["lost"] else "lost")
                bits.append(f"{tag} {sm['won']}-{sm['lost']}" + (f"-{sm['push']}" if sm["push"] else "") + f" ({state})")
                if kind in ("ticket", "safest ticket"):
                    sh = short_ticket_result(picks, res)
                    if sh:
                        bits[-1] += f" [{sh}]"
                        shorts.append(sh.endswith("(all won)"))
                    note_tally(noted, os.path.basename(d), picks, res)
                for pk, rr in zip(picks, res):
                    if rr == "lost":
                        lost.setdefault((os.path.basename(d), pk.get("label")), (pk, set()))[1].add(kind)
    except Exception:
        return None
    # 2026-11-28: the short ticket's forward record in one place, not read off each bracket
    tally = (f" Short tickets: {sum(shorts)} of {len(shorts)} all won (each pays about 1.1x; the 38-day"
             " replay still lost money)." if shorts else "")
    return ("Your tickets: " + "; ".join(bits) + "." + tally + note_clause(noted)
            + (" " + lost_legs_clause(lost) if lost else ""))


def note_tally(noted, day, picks, res):
    """Settled legs into noted[(day, label)] = (has a ticket note, won), each
    leg once per day across the ticket and the safest ticket."""
    from forward_check import NOTE
    for pk, r in zip(picks, res):
        if r in ("won", "lost"):
            label = pk.get("label", "")
            noted[(day, label.split(" -- ")[0])] = (bool(NOTE.search(label)), r == "won")


def note_clause(noted):
    """' Legs with a caution note: 45/52 (87%); no note: 120/130 (92%).' --
    2026-11-30: the notes (heavy NBA, heavy NHL shots, Pts + Reb, early
    kickoff, ...) are cautions, not cuts; this keeps the flagged legs' record
    beside the rest in the daily review. '' when no settled leg has a note."""
    f = [w for has, w in noted.values() if has]
    p = [w for has, w in noted.values() if not has]
    if not f:
        return ""
    pct = lambda x: f"{sum(x)}/{len(x)} ({100 * sum(x) / len(x):.0f}%)"
    return f" Legs with a caution note: {pct(f)}; no note: {pct(p)}." if p else f" Legs with a caution note: {pct(f)}."


def short_ticket_result(picks, res, n=6):
    """'short 6: 6-0' -- the ticket's short-ticket line replayed on its own
    graded legs: the shortest price in each game, then the n shortest
    (build_ticket.short_text). '' until the ticket has n+ games and every one
    of those legs is settled. 2026-11-27: the short ticket is information on
    every ticket; this keeps its forward record on the tickets actually saved."""
    def price(p):
        try:
            return int(str(p.get("price")).replace("+", ""))
        except (TypeError, ValueError):
            return None
    best = {}
    for pk, r in zip(picks, res):
        pr = price(pk)
        if pr is None or not pk.get("id"):
            continue
        if pk["id"] not in best or pr < best[pk["id"]][0]:
            best[pk["id"]] = (pr, r)
    if len(best) < n:
        return ""
    pick = sorted(best.values())[:n]
    if any(r not in ("won", "lost", "push") for _, r in pick):
        return ""
    w = sum(r == "won" for _, r in pick)
    l = sum(r == "lost" for _, r in pick)
    return f"short {n}: {w}-{l}" + (" (all won)" if not l else "")


def lost_legs_clause(lost):
    """'Legs that lost them (each counted once a slate): nfl Receptions 2, ...;
    on two tickets at once: Colston Loveland (nov26)'. 2026-11-27: Nov 24-26
    every ticket lost by one or two legs; which kinds, and which legs sank
    two tickets at once, was nowhere in the review."""
    by = {}
    who = {}                    # (slate, player or short label) -> tickets it lost on
    for (slate, label), (pk, kinds) in lost.items():
        m = pk.get("market") or {"ml": "moneyline", "spread": "spread", "total": "total"}.get(pk.get("kind"), pk.get("kind") or "?")
        k = f"{pk.get('lg') or '?'} {m}"
        by[k] = by.get(k, 0) + 1
        name = pk.get("player") or str(label or "?").split(" (")[0]
        who.setdefault((slate, name), set()).update(kinds)
    multi = [f"{name} ({slate.replace('slate_', '')})" for (slate, name), kinds in sorted(who.items())
             if len(kinds) > 1]
    out = "Legs that lost them (each counted once a slate): " + ", ".join(
        f"{k} {n}" for k, n in sorted(by.items(), key=lambda kv: (-kv[1], kv[0]))) + "."
    if multi:
        out += " Lost on more than one ticket at once: " + ", ".join(multi) + "."
    return out


def research_picks_line(pattern=None, grade_fn=None):
    """The researched pick lists (work/slate_*/final_picks.json, graded by
    tools/grade_picks.py from final scores): record and flat $1 return, all
    lists together. Information only -- they are the user's lists, judged on
    results apart from the board."""
    import glob
    pattern = pattern or os.path.join(ROOT, "work", "slate_*", "final_picks.json")
    files = sorted(glob.glob(pattern))
    # Dec 10: a no-ticket day (Dec 9) has passes but no picks list -- its passes went ungraded
    passed = sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(pattern)), "*", "passed_picks.json")))
    if not files and not passed:
        return None
    line = ""
    if files:
        try:
            import grade_picks
            grade_fn = grade_fn or grade_picks.main
            tot = dict(won=0, lost=0, push=0, open=0, units=0.0)
            for f in files:
                _, _, s = grade_fn(f)
                for k in tot:
                    tot[k] += s[k]
        except Exception:
            return None
        done = tot["won"] + tot["lost"]
        line = (f"Researched pick lists ({len(files)} saved): {tot['won']}-{tot['lost']}"
                + (f"-{tot['push']}" if tot["push"] else "")
                + (f" ({round(100 * tot['won'] / done)}%)" if done else "")
                + f", {tot['open']} open, {tot['units']:+.2f} units at $1 a pick.")
    # the legs researched and then passed, held or withdrawn (passed_picks.json beside
    # each list): does the judgement add anything? 2026-11-23: picks 4-6 (-2.36),
    # passes 4-7 (-2.93) -- one night says nothing yet; this keeps the count.
    if passed:
        pt = dict(won=0, lost=0, push=0, open=0, units=0.0)
        try:
            if grade_fn is None:
                import grade_picks
                grade_fn = grade_picks.main
            for f in passed:
                _, _, s = grade_fn(f)
                for k in pt:
                    pt[k] += s[k]
        except Exception:
            return line or None
        line += ((" " if line else "") + f"The ones passed, held or withdrawn: {pt['won']}-{pt['lost']}, {pt['units']:+.2f} units"
                 " -- if they keep beating the picks, the filtering is costing money.")
    return line


def priced_calibration_line(ledger=None, min_half=15):
    """ledger.priced_calibration as one review line: each group's date halves
    won% against stated% with a z-score, naming any group past the 99.5% bar
    (z 2.8) in both halves. Information only."""
    import ledger as _L
    if ledger is None:
        ledger = load("ledger.json", {})
    P = _L.priced_calibration(ledger, min_half)
    if not P:
        return None

    def cell(h):
        w, n, said = h
        p, r = said / 100, w / n
        z = (r - p) / ((p * (1 - p) / n) ** 0.5) if 0 < p < 1 else 0.0
        return f"{round(100 * r)}% vs {round(said)}% (z {z:+.1f})", z
    parts, hot = [], []
    for row in P["rows"]:
        k = row["group"] if row["group"].startswith("soccer") else row["group"].upper()
        (ta, za), (tb, zb) = cell(row["halves"][0]), cell(row["halves"][1])
        parts.append(f"{k} {ta} then {tb}")
        if (za >= 2.8 and zb >= 2.8) or (za <= -2.8 and zb <= -2.8):
            hot.append(k)
    return (f"Priced-era picks by league, by half (split {P['mid']}): " + "; ".join(parts) + "."
            + (f" Past the 99.5% bar in both halves: {', '.join(hot)}." if hot else " None past the 99.5% bar in both halves."))


def home_away_line(ledger=None, leagues=("nba", "nhl", "ncaaf", "nfl"), min_half=8):
    """Priced-era picks by the side taken, home or away, per league and date
    half: won vs stated. Information only (2026-11-13: NBA road picks 75%
    then 79% vs 63%, 68% stated -- the board's best group, not a leak)."""
    if ledger is None:
        ledger = load("ledger.json", {})
    parts = []
    for lg in leagues:
        R = [v for v in ledger.values() if isinstance(v, dict) and v.get("league") == lg and v.get("status") in ("won", "lost")
             and v.get("date") and v.get("conf") is not None and not v.get("record_excluded")
             and v.get("myside") in ("home", "away") and (v.get("first") or {}).get("prices")]
        days = sorted({v["date"] for v in R})
        if len(days) < 2:
            continue
        mid = days[len(days) // 2]
        cells = []
        for side in ("home", "away"):
            H = [[v for v in R if v["myside"] == side and (v["date"] >= mid) == h] for h in (False, True)]
            if not all(len(x) >= min_half for x in H):
                continue
            rec = lambda x: f"{round(100 * sum(v['status'] == 'won' for v in x) / len(x))}% vs {round(sum(v['conf'] for v in x) / len(x))}%"
            cells.append(f"{side} {rec(H[0])} then {rec(H[1])}")
        if cells:
            parts.append(f"{lg.upper()} " + ", ".join(cells))
    return ("Home and away picks, by half: " + "; ".join(parts) + ".") if parts else None


def pool_rows(league, t, led=None, lo=0.70, hi=0.95, pools=None, one_per_game=True):
    """Every saved pool line (Locks and Safe Locks pools, deduplicated) of one
    league and game bet type at lo-hi stated, graded from the ledger score:
    [{date, status, p}]. Props are not covered (they grade elsewhere).
    `pools`: [(path, {day: pool})] already loaded, for callers that ask for
    many league / type pairs (pool_overall_line: 30 reads became 2).
    one_per_game: keep only the line nearest the band's middle per game and
    bet type. A game's alternate lines (over 200.5, 202.5, 204.5 ...) win or
    lose together, so counting them all inflated every z -- NBA overs at
    80-95% read z +4.4 / +3.8 on 777 lines but +1.5 / +1.5 on 83 games
    (2026-11-18)."""
    import locks
    import ledger
    import stacks
    led = led if led is not None else ledger.load()
    if pools is None:
        pools = [(path, locks.load(path).get("pools") or {}) for path in (None, locks.SAFE_LEDGER)]
    rows, seen = [], set()
    for _path, P in pools:
        for d, x in sorted(P.items()):
            for L in x.get("legs") or []:
                sp = L.get("spec") or {}
                if L.get("league") != league or sp.get("t") != t or not (lo <= (L.get("p") or 0) < hi):
                    continue
                k = (L.get("gid"), L.get("label"))
                if k in seen:
                    continue
                seen.add(k)
                sc = (led.get(L.get("gid")) or {}).get("scores") or {}
                h, a = sc.get(L.get("home")), sc.get(L.get("away"))
                if isinstance(h, int) and isinstance(a, int):
                    r = stacks.settle_score(sp, L["home"], L["away"], h, a)
                    if r in ("won", "lost"):
                        rows.append(dict(date=d, status=r, p=L["p"], gid=L.get("gid")))
    if one_per_game:
        mid, best = (lo + hi) / 2, {}
        for r in rows:
            cur = best.get(r["gid"])
            if cur is None or abs(r["p"] - mid) < abs(cur["p"] - mid):
                best[r["gid"]] = r
        rows = sorted(best.values(), key=lambda r: r["date"])
    return rows


def ladder_pool_line(report=None, rows_fn=None):
    """Today's ladder legs, each with its league and bet type's record on every
    saved pool line, by half -- a far bigger sample than the Locks alone
    (2026-11-14: NBA overs on Locks 73% then 90% vs 83%; every saved NBA over
    82% then 88% vs 82%, on par). Information only."""
    R = report if report is not None else _report()
    legs = ((R or {}).get("today") or {}).get("legs") or []
    rows_fn = rows_fn or pool_rows
    parts, done = [], set()
    for L in legs:
        t = L.get("t") or (L.get("spec") or {}).get("t")
        if L.get("kind") == "prop" or not t or (L.get("league"), t) in done:
            continue
        done.add((L.get("league"), t))
        H = _halves_by(rows_fn(L.get("league"), t), lambda x: "x", 10)
        if H:
            (a, b) = H[0][1]
            parts.append(f"{str(L.get('league')).upper()} {t} {round(a[0])}% then {round(b[0])}% vs {round(a[1])}%, {round(b[1])}% "
                         f"on {a[2] + b[2]} games")
    return ("Ladder leg types on the saved pools, one line per game, by half: " + "; ".join(parts) + ".") if parts else None


EG_BANDS = ((0.92, 1.01, "92%+"), (0.85, 0.92, "85-92%"), (0, 0.85, "under 85%"))


def every_game_band_line(rows=None):
    """Every graded every-game line (each game's safest bet, frozen 8 AM
    pools) by stated chance and date half -- the 10-leg is built from the top
    band. 2026-11-18: 92%+ 32/33 (97% vs 93%), 85-92% 92% then 93% vs 90%."""
    if rows is None:
        import ledger
        import locks
        led = ledger.load()
        rows = [(d, g) for d, x in sorted((locks.load(locks.SAFE_LEDGER).get("pools") or {}).items())
                for g in locks.every_game(x.get("legs"), led) if g["status"] in ("won", "lost")]
    days = sorted({d for d, _ in rows})
    if len(rows) < 20 or len(days) < 2:
        return None
    mid = days[len(days) // 2]

    def rec(S):
        if not S:
            return "none"
        w = sum(g["status"] == "won" for g in S)
        return f"{w}/{len(S)} ({round(100 * w / len(S))}% vs {round(100 * sum(g['p'] for g in S) / len(S))}%)"
    parts = []
    for lo, hi, name in EG_BANDS:
        f = lambda half: [g for d, g in rows if (d < mid) == half and lo <= g["p"] < hi]
        parts.append(f"{name} {rec(f(True))} then {rec(f(False))}")
    return f"Every game's safest line by chance, halves split {mid}: " + "; ".join(parts) + "."


def ladder_alt_line(ladder_days=None, alt_days=None, target=2.0):
    """The ladder's real days against the every-game ticket to 2x on the same
    days (ten_leg.to_target): days cashed each, by half, and head to head.
    Information only -- the ladder's rule is the user's. 2026-11-19: on 13
    common days the every-game 2x cashed 8, the ladder 4 (7 days only the
    every-game won, 3 only the ladder) -- too few days to call."""
    if ladder_days is None:
        import ladder
        ladder_days = {e["day"]: e["result"] == "won" for r in ladder.replay() for e in r["days"]
                       if e["result"] in ("won", "lost")}
    if alt_days is None:
        import locks
        import ten_leg
        alt_days = ten_leg.to_target_days(locks.SAFE_LEDGER, target=target)
    days = sorted(set(ladder_days) & set(alt_days))
    if len(days) < 4:
        return None
    h = len(days) // 2
    rec = lambda D, src: f"{sum(src[d] for d in D)}/{len(D)}"
    only_alt = sum(alt_days[d] and not ladder_days[d] for d in days)
    only_lad = sum(ladder_days[d] and not alt_days[d] for d in days)
    return (f"Ladder vs every-game ticket to {target:g}x, same {len(days)} days (the last 14 saved cards only; older days drop off): ladder {rec(days[:h], ladder_days)} then "
            f"{rec(days[h:], ladder_days)}; every-game {rec(days[:h], alt_days)} then {rec(days[h:], alt_days)}; "
            f"only the every-game cashed on {only_alt} days, only the ladder on {only_lad}"
            + (f" -- a fair coin splits {max(only_alt, only_lad)}-{min(only_alt, only_lad)} or wider "
               f"{round(100 * sign_p(only_alt, only_lad))}% of the time" if only_alt + only_lad else "") + ".")


def sign_p(a, b):
    """Two-sided sign-test chance that a fair coin splits a+b days at least
    as unevenly as a-b: how much a head-to-head record means."""
    n, k = a + b, max(a, b)
    if not n:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n)


def ladder_type_line(report=None):
    """Every ladder leg so far by bet type, the weak spot named (the 8 AM
    ticket's ladder_ticket.type_line), so the hourly review shows where
    tickets break, not only the morning message."""
    if report is None:
        report = _report()                   # the run's one ladder.report()
    from ladder_ticket import type_line
    return type_line(report)


def ladder_misses_line(report=None):
    """How the ladder's lost runs died: on one leg or more, and how close the
    one-leg misses were. Information only. 2026-11-21: 7 of 10 lost runs died
    on a single leg, three of them by 2 points or less (0.5, 1.5, 1.5)."""
    import re
    if report is None:
        report = _report()
    H = [h for h in (report or {}).get("history") or [] if h.get("status") == "lost" and h.get("lost_on")]
    if not H:
        return None
    one = [h for h in H if len(h["lost_on"]) == 1]
    by = [float(m.group(1)) for h in one for m in [re.search(r"missed by ([\d.]+)", h["lost_on"][0])] if m]
    close = [b for b in by if b <= 2]
    return (f"Ladder runs lost: {len(one)} of {len(H)} died on a single leg"
            + (f", {len(close)} of those by 2 or less ({', '.join(f'{b:g}' for b in sorted(close))})" if close else "")
            + f"; {len(H) - len(one)} on two or more.")


def ten_leg_line(rec=None):
    """The daily 10-leg (ten_leg.py) replayed on every frozen 8 AM pool:
    days cashed vs the average stated all-win chance, and its payout."""
    if rec is None:
        import locks
        import ten_leg
        rec = ten_leg.record(locks.SAFE_LEDGER)
    if not rec.get("days"):
        return None
    return (f"Daily 10-leg, replayed on every 8 AM card: cashed {rec['cashed']} of {rec['days']} days "
            f"({round(100 * rec['cashed'] / rec['days'])}%) vs {round(100 * rec['stated'])}% stated"
            + (f", at about {rec['pays']:.2f}x." if rec.get("pays") else "."))


def td_calibration_line(book=None):
    """Every graded anytime-touchdown chance (data/td_history.json, all
    listed players) by date half: scored vs stated, with z. The 2+ and
    first-TD estimates are built on these. 2026-11-18: 144/1061 vs 124.8
    (z +2.0) then 150/1062 vs 123.6 (z +2.7) -- players score more than
    stated; a raise needs both halves past 2.8."""
    import math
    if book is None:
        book = load(os.path.join("data", "td_history.json"), {})
    R = sorted((e for e in (book or {}).values() if isinstance(e, dict) and e.get("status") in ("won", "lost")
                and e.get("p") and e.get("date")), key=lambda e: e["date"])
    if len(R) < 40:
        return None
    h = len(R) // 2

    def rec(S):
        w = sum(e["status"] == "won" for e in S)
        p = sum(e["p"] for e in S)
        v = sum(e["p"] * (1 - e["p"]) for e in S) or 1
        return f"{w}/{len(S)} scored vs {p:.1f} stated (z {(w - p) / math.sqrt(v):+.1f})"
    two = [e for e in R if isinstance(e.get("tds"), (int, float))]
    return (f"Anytime touchdown chances, by half: {rec(R[:h])} to {R[h - 1]['date']}, then {rec(R[h:])}"
            + (f"; 2+ touchdowns graded so far: {sum(e['tds'] >= 2 for e in two)} of {len(two)} players." if two else "."))


VALUE_BANDS = ((0, 0.3), (0.3, 0.45), (0.45, 0.6), (0.6, 1.01))


def value_league_line(finds=None, min_n=30):
    """Graded value bets by league and start-date half, won vs fair with z,
    the leagues short in both halves named. Information only. 2026-11-20:
    the value-bet shortfall is the later half, not one league -- all 555 at
    118/277 then 102/278 vs 123.2 / 124.5 (z -0.7 / -3.0); NBA 58/126 then
    66/166 (z -0.6 / -2.1); no league short in both halves past the bar."""
    import math
    if finds is None:
        finds = (load("value.json", {}) or {}).get("finds") or {}
    R = sorted((e for e in finds.values() if isinstance(e, dict) and e.get("status") in ("won", "lost")
                and e.get("fair") and e.get("start") and e.get("kind", "value") == "value"), key=lambda e: e["start"])
    if len(R) < 40:
        return None
    h = len(R) // 2

    def z(S):
        w = sum(e["status"] == "won" for e in S)
        p = sum(e["fair"] for e in S)
        v = sum(e["fair"] * (1 - e["fair"]) for e in S) or 1
        return w, (w - p) / math.sqrt(v)
    parts = []
    for lg in sorted({e.get("league") for e in R}, key=lambda k: -sum(e.get("league") == k for e in R)):
        A, B = [e for e in R[:h] if e.get("league") == lg], [e for e in R[h:] if e.get("league") == lg]
        if len(A) + len(B) < min_n or not A or not B:
            continue
        (wa, za), (wb, zb) = z(A), z(B)
        parts.append(f"{str(lg).upper()} {wa}/{len(A)} (z {za:+.1f}) then {wb}/{len(B)} (z {zb:+.1f})")
    (wa, za), (wb, zb) = z(R[:h]), z(R[h:])
    return (f"Value bets by league, by half: all {wa}/{h} (z {za:+.1f}) then {wb}/{len(R) - h} (z {zb:+.1f})"
            + ("; " + "; ".join(parts) if parts else "") + ".")


VALUE_EDGES = ((0, 0.02, "under 2%"), (0.02, 0.04, "2-4%"), (0.04, 9, "4%+"))


def value_edge_line(finds=None):
    """Graded value bets by their stated edge (ev) and start-date half, won
    vs fair with z. Information only. 2026-11-21: the bigger the stated edge
    the worse -- 4%+ 11/31 then 3/26 vs 13.2 / 9.4 expected (z -0.9 / -2.9,
    ROI -48%); under 2% z -0.5 / -1.6. Short both halves but only the second
    past the 2.8 bar, so no edge cap is adopted; a large stated edge is
    more likely a wrong fair price than a real one."""
    import math
    if finds is None:
        finds = (load("value.json", {}) or {}).get("finds") or {}
    R = sorted((e for e in finds.values() if isinstance(e, dict) and e.get("status") in ("won", "lost")
                and e.get("fair") and e.get("start") and e.get("ev") is not None and e.get("kind", "value") == "value"),
               key=lambda e: e["start"])
    if len(R) < 40:
        return None
    mid = R[len(R) // 2]["start"]

    def rec(S):
        if not S:
            return "none"
        w = sum(e["status"] == "won" for e in S)
        p = sum(e["fair"] for e in S)
        v = sum(e["fair"] * (1 - e["fair"]) for e in S) or 1
        return f"{w}/{len(S)} (z {(w - p) / math.sqrt(v):+.1f})"
    parts = []
    for lo, hi, name in VALUE_EDGES:
        f = lambda X: [e for e in X if lo <= e["ev"] < hi]
        parts.append(f"{name} {rec(f([e for e in R if e['start'] < mid]))} then {rec(f([e for e in R if e['start'] >= mid]))}")
    return "Value bets by stated edge, by half: " + "; ".join(parts) + "."


def value_band_line(finds=None):
    """Graded value bets (value.json, kind value) by fair-chance band and
    start-date half, won vs the fair chance, with z. Information only.
    2026-11-18: 45-60% short both halves (z -2.03, -1.79); 60%+ on par."""
    import math
    if finds is None:
        finds = (load("value.json", {}) or {}).get("finds") or {}
    R = sorted((e for e in finds.values() if isinstance(e, dict) and e.get("status") in ("won", "lost")
                and e.get("fair") and e.get("start") and e.get("kind", "value") == "value"), key=lambda e: e["start"])
    if len(R) < 40:
        return None
    h = len(R) // 2

    def rec(S):
        if not S:
            return "none"
        w = sum(e["status"] == "won" for e in S)
        p = sum(e["fair"] for e in S)
        v = sum(e["fair"] * (1 - e["fair"]) for e in S) or 1
        return f"{w}/{len(S)} (z {(w - p) / math.sqrt(v):+.1f})"
    parts = []
    for lo, hi in VALUE_BANDS:
        f = lambda S: [e for e in S if lo <= e["fair"] < hi]
        parts.append(f"{round(100 * lo)}-{min(100, round(100 * hi))}% {rec(f(R[:h]))} then {rec(f(R[h:]))}")
    return "Value bets by fair chance, by half: " + "; ".join(parts) + "."


def ticket_size_line(recs=None, sizes=(6, 8, 10, 12, 15)):
    """The every-game ticket replayed at several sizes: how often each
    cashed and what it paid -- does 10 legs still give a fair chance?
    2026-11-18: 6 legs 12/13 at 1.34x, 10 11/13 at 1.64x, 12 10/13 at 1.82x,
    15 6/11 at 2.18x."""
    if recs is None:
        import ledger
        import locks
        import ten_leg
        led = ledger.load()
        recs = {n: ten_leg.record(locks.SAFE_LEDGER, led=led, n=n) for n in sizes}
    parts = [f"{n} legs {r['cashed']}/{r['days']}" + (f" at {r['pays']:.2f}x" if r.get("pays") else "")
             for n, r in sorted(recs.items()) if r.get("days")]
    return ("Ticket size, replayed on every 8 AM card: " + "; ".join(parts) + ".") if parts else None


POOL_GAME_TYPES = ("spread", "over", "under", "teamunder", "teamover", "win")


def pool_overall_line(rows_fn=None, leagues=("nba", "ncaaf", "nhl", "nfl", "ncaab")):
    """Every saved pool game line at 70-95% stated, all leagues and bet types
    together, won vs stated by date half with z. Information only: the whole
    pool the Locks and the ladder draw from. 2026-11-17: 5288/6348 vs 5184.8
    (z +3.39) then 5102/6349 vs 5209.7 (z -3.57) -- ahead early, short lately."""
    import math
    if rows_fn is None:                      # read the ledger and both pool files once, not per pair
        import ledger
        import locks
        led = ledger.load()
        pools = [(path, locks.load(path).get("pools") or {}) for path in (None, locks.SAFE_LEDGER)]
        rows_fn = lambda lg, t: pool_rows(lg, t, led=led, pools=pools)
    R = sorted((r for lg in leagues for t in POOL_GAME_TYPES for r in rows_fn(lg, t)), key=lambda r: r["date"])
    if len(R) < 40:
        return None
    h = len(R) // 2

    def rec(S):
        w = sum(r["status"] == "won" for r in S)
        p = sum(r["p"] for r in S)
        v = sum(r["p"] * (1 - r["p"]) for r in S) or 1
        z = round((w - p) / math.sqrt(v), 1) + 0.0          # no "-0.0" (CI's float rounding differs)
        return f"{100 * w / len(S):.1f}% vs {100 * p / len(S):.1f}% (z {z:+.1f})"
    return (f"Pool game lines (one per game and bet type), every league, by half: {rec(R[:h])} to {R[h - 1]['date']}, "
            f"then {rec(R[h:])} on {len(R)} game lines.")


NATIONAL = ("intl", "unl", "wcq")          # national-team competitions on the board


def national_line(ledger=None):
    """National-team soccer picks (friendlies, Nations League, World Cup
    qualifiers) against club soccer: won vs stated, and how many losses were
    draws. Information only (2026-11-13: 16/20, 80% vs 77% -- the first
    international window on the board; too few to split). Split by bet,
    straight win vs "or draw" (2026-11-14: two Nations League "or draw"
    picks at 79% and 81% lost the same night; "or draw" overall is on
    par in both halves, national teams 7/10 vs 8.0 -- too few to judge)."""
    if ledger is None:
        ledger = load("ledger.json", {})
    soc = {v.get("league") for v in ledger.values() if isinstance(v, dict) and v.get("dc")} | set(NATIONAL)
    R = [v for v in ledger.values() if isinstance(v, dict) and v.get("league") in soc and v.get("status") in ("won", "lost")
         and v.get("conf") is not None and not v.get("record_excluded")]
    nat = [v for v in R if v["league"] in NATIONAL]
    if not nat:
        return None
    club = [v for v in R if v["league"] not in NATIONAL]

    def rec(x):
        w = sum(v["status"] == "won" for v in x)
        return f"{w}/{len(x)} ({round(100 * w / len(x))}% vs {round(sum(v['conf'] for v in x) / len(x))}% stated)"
    lost = [v for v in nat if v["status"] == "lost"]
    dr = sum(1 for v in lost if v.get("scores") and len(set(v["scores"].values())) == 1)
    by_bet = [f"{name} {rec(x)}" for name, x in (("straight win", [v for v in nat if not v.get("dc")]),
                                                 ("or draw", [v for v in nat if v.get("dc")])) if x]
    return (f"National-team soccer: {rec(nat)}" + (f", {dr} of {len(lost)} losses draws" if lost else "")
            + (f" ({'; '.join(by_bet)})" if len(by_bet) == 2 else "")
            + (f"; club soccer {rec(club)}." if club else "."))


MOVE_BANDS = (("moved 6+ against", lambda m: m >= 0.06), ("3-6 against", lambda m: 0.03 <= m < 0.06),
              ("steady", lambda m: abs(m) < 0.03), ("moved 3+ toward", lambda m: m <= -0.03))


def price_move_line(ledger=None):
    """Every graded board pick by how its price moved after the call, by date
    half, won vs stated with z. Information only. 2026-11-19: 6+ against on
    par (14/21, 10/16); moved 3+ toward ahead both halves (z +2.1, +2.7) but
    short of the 2.8 bar."""
    import ledger as L
    if ledger is None:
        ledger = load("ledger.json", {})

    def mv(e):
        a, b = L._implied(e.get("first_price")), L._implied(e.get("price"))
        return None if a is None or b is None else a - b
    R = sorted((e for e in ledger.values() if isinstance(e, dict) and e.get("status") in ("won", "lost") and e.get("date")
                and not e.get("record_excluded") and e.get("conf") is not None and mv(e) is not None), key=lambda e: e["date"])
    if len(R) < 40:
        return None
    h = len(R) // 2

    def rec(S):
        if not S:
            return "none"
        w = sum(e["status"] == "won" for e in S)
        p = sum(e["conf"] for e in S) / 100
        v = sum(e["conf"] / 100 * (1 - e["conf"] / 100) for e in S) or 1
        return f"{w}/{len(S)} (z {(w - p) / math.sqrt(v):+.1f})"
    parts = [f"{name} {rec([e for e in R[:h] if f(mv(e))])} then {rec([e for e in R[h:] if f(mv(e))])}" for name, f in MOVE_BANDS]
    return "Board picks by price move after the call, by half: " + "; ".join(parts) + "."


def dc_move_line(ledger=None, cut=0.03, min_n=20):
    """Soccer win-or-draw board picks whose price moved `cut`+ against them
    after the call, by date half, won vs stated with z. Information only.
    2026-11-19 (Deportivo Maldonado or draw lost 0-1 after a 3-point move):
    13/25 then 16/25 vs 18.0 / 17.6 expected (z -2.2 / -0.7) -- behind, short
    of the 2.8 bar in both halves; steady or toward ran ahead (z +2.2 / +1.2)."""
    import ledger as L
    if ledger is None:
        ledger = load("ledger.json", {})

    def mv(e):
        a, b = L._implied(e.get("first_price")), L._implied(e.get("price"))
        return None if a is None or b is None else a - b
    R = sorted((e for e in ledger.values() if isinstance(e, dict) and e.get("dc") and e.get("status") in ("won", "lost")
                and e.get("date") and not e.get("record_excluded") and e.get("conf") is not None
                and (mv(e) or 0) >= cut), key=lambda e: e["date"])
    if len(R) < min_n:
        return None
    h = len(R) // 2

    def rec(S):
        w = sum(e["status"] == "won" for e in S)
        p = sum(e["conf"] for e in S) / 100
        v = sum(e["conf"] / 100 * (1 - e["conf"] / 100) for e in S) or 1
        return f"{w}/{len(S)} vs {p:.1f} expected (z {(w - p) / math.sqrt(v):+.1f})"
    return (f"Win-or-draw picks whose price moved {round(100 * cut)}+ points against, by half: "
            f"{rec(R[:h])} then {rec(R[h:])} -- information only.")


DC_BANDS = ((0, 70), (70, 80), (80, 101))


def dc_band_line(ledger=None, bands=DC_BANDS, min_n=20):
    """Soccer win-or-draw board picks by stated chance, by date half, won vs
    stated with z. Information only. 2026-11-20 (four win-or-draw losses on
    Nov 19, all favourites by one goal or two): under 70% 68/98 then 58/98
    (z +0.5 / -1.6); 70-80% ahead in both (z +1.3 / +3.0); 80%+ on par
    (z +0.4 / -0.9) -- no band short in both halves."""
    if ledger is None:
        ledger = load("ledger.json", {})
    R = sorted((e for e in ledger.values() if isinstance(e, dict) and e.get("dc") and e.get("status") in ("won", "lost")
                and e.get("date") and not e.get("record_excluded") and e.get("conf") is not None), key=lambda e: e["date"])
    parts = []
    for lo, hi in bands:
        S = [e for e in R if lo <= e["conf"] < hi]
        if len(S) < min_n:
            continue
        h = len(S) // 2

        def rec(X):
            w = sum(e["status"] == "won" for e in X)
            p = sum(e["conf"] for e in X) / 100
            v = sum(e["conf"] / 100 * (1 - e["conf"] / 100) for e in X) or 1
            return f"{w}/{len(X)} (z {(w - p) / math.sqrt(v):+.1f})"
        name = f"under {hi}%" if lo == 0 else f"{lo}%+" if hi > 100 else f"{lo}-{hi}%"
        parts.append(f"{name} {rec(S[:h])} then {rec(S[h:])}")
    return ("Win-or-draw picks by stated chance, by half: " + "; ".join(parts) + ".") if parts else None


BOARD_BANDS = ((50, 60), (60, 70), (70, 80), (80, 90), (90, 101))

ROI_GROUPS = (("soccer win-or-draw", lambda e: bool(e.get("dc"))),
              ("NBA", lambda e: e.get("league") == "nba"), ("NHL", lambda e: e.get("league") == "nhl"),
              ("NFL", lambda e: e.get("league") == "nfl"), ("college football", lambda e: e.get("league") == "ncaaf"))


def _dec(a):
    a = float(str(a).replace("+", ""))
    return 1 + (a / 100 if a > 0 else 100 / -a)


def board_roi_line(ledger=None, groups=ROI_GROUPS, min_n=40):
    """What $1 on every graded board pick of a type returned at the price it
    was taken, by date half. Winning often is not the same as winning money:
    2026-11-23 the strategy lab found win-or-draw loses at the close in every
    league and season (83,806 matches), and the board's own record agrees
    (-1.9% then -8.7% on 793). Information only."""
    if ledger is None:
        ledger = load("ledger.json", {})
    R = sorted((e for e in ledger.values() if isinstance(e, dict) and e.get("status") in ("won", "lost")
                and e.get("price") and e.get("date") and not e.get("record_excluded")), key=lambda e: e["date"])
    parts = []
    for name, f in groups:
        S = [e for e in R if f(e)]
        if len(S) < min_n:
            continue
        h = len(S) // 2

        def roi(X):
            try:
                return 100 * sum((_dec(e["price"]) - 1) if e["status"] == "won" else -1 for e in X) / len(X)
            except (TypeError, ValueError, ZeroDivisionError):
                return None
        a, b = roi(S[:h]), roi(S[h:])
        if a is None or b is None:
            continue
        a, b = round(a, 1) + 0.0, round(b, 1) + 0.0          # no "-0.0%"
        parts.append(f"{name} {a:+.1f}% then {b:+.1f}% (n {len(S)})")
    return ("Money at the taken price, $1 a pick, by date half: " + "; ".join(parts)
            + " -- winning often is not winning money.") if parts else None


def board_band_line(ledger=None, bands=BOARD_BANDS, min_n=20):
    """Graded board picks by stated chance, split at the median date, won vs
    stated with z. Information only. 2026-11-20: every band on or ahead in
    both halves; 70-80% ahead most, 246/316 then 279/337 vs 234.3 / 250.1
    (z +1.5 / +3.6) -- the picks there are under-stated, not over, but the
    first half misses the 2.8 bar, so the stated chances stay as they are."""
    if ledger is None:
        ledger = load("ledger.json", {})
    R = sorted((e for e in ledger.values() if isinstance(e, dict) and e.get("status") in ("won", "lost") and e.get("date")
                and not e.get("record_excluded") and e.get("conf") is not None), key=lambda e: e["date"])
    if len(R) < 40:
        return None
    mid = R[len(R) // 2]["date"]

    def rec(X):
        w = sum(e["status"] == "won" for e in X)
        p = sum(e["conf"] for e in X) / 100
        v = sum(e["conf"] / 100 * (1 - e["conf"] / 100) for e in X) or 1
        return f"{w}/{len(X)} (z {(w - p) / math.sqrt(v):+.1f})"
    parts = []
    for lo, hi in bands:
        A = [e for e in R if lo <= e["conf"] < hi and e["date"] < mid]
        B = [e for e in R if lo <= e["conf"] < hi and e["date"] >= mid]
        if len(A) + len(B) < min_n or not A or not B:
            continue
        parts.append(f"{lo}{'%+' if hi > 100 else '-' + str(hi) + '%'} {rec(A)} then {rec(B)}")
    return ("Board picks by stated chance, by half: " + "; ".join(parts) + ".") if parts else None


NOT_SOCCER = {"nba", "nhl", "nfl", "ncaaf", "ncaab", "mlb", "wnba", "atp", "wta", "ufc"}


def soccer_side_line(ledger=None):
    """Soccer board picks split into straight 'to win' sides and 'win or
    draw' picks, by date half, won vs stated with z and the draws that sank
    the straight sides. Information only. 2026-11-21 (Man City, West Ham and
    Chelsea Women all drew): straight sides 153/184 then 153/184 vs 133.4 /
    137.1 expected (z +3.3 / +2.7) with 22 then 19 lost to draws -- they win
    more than stated, so a draw-heavy day is noise, not a broken side."""
    if ledger is None:
        ledger = load("ledger.json", {})
    R = sorted((e for e in ledger.values() if isinstance(e, dict) and e.get("status") in ("won", "lost") and e.get("date")
                and not e.get("record_excluded") and e.get("conf") is not None and e.get("league") not in NOT_SOCCER),
               key=lambda e: e["date"])
    if len(R) < 40:
        return None

    def halves(X):
        h = len(X) // 2
        out = []
        for S in (X[:h], X[h:]):
            w = sum(e["status"] == "won" for e in S)
            p = sum(e["conf"] for e in S) / 100
            v = sum(e["conf"] / 100 * (1 - e["conf"] / 100) for e in S) or 1
            d = sum(e["status"] == "lost" and "drawn" in (e.get("diagnosis") or "") for e in S)
            out.append((w, len(S), (w - p) / math.sqrt(v), d))
        return out
    ml = [e for e in R if not e.get("dc")]
    dc = [e for e in R if e.get("dc")]
    parts = []
    if len(ml) >= 20:
        (a, b) = halves(ml)
        parts.append(f"to win {a[0]}/{a[1]} (z {a[2]:+.1f}, {a[3]} lost to draws) then {b[0]}/{b[1]} (z {b[2]:+.1f}, {b[3]} to draws)")
    if len(dc) >= 20:
        (a, b) = halves(dc)
        parts.append(f"win or draw {a[0]}/{a[1]} (z {a[2]:+.1f}) then {b[0]}/{b[1]} (z {b[2]:+.1f})")
    return ("Soccer picks by kind, by half: " + "; ".join(parts) + ".") if parts else None


def soccer_weekday_line(ledger=None, min_n=20):
    """Soccer board picks by weekday, split at the median date, won vs stated
    with z, weekdays short in both halves named. Information only.
    2026-11-20 (nine soccer losses by mid-afternoon on a Friday, 0.2% day):
    Fridays 43/56 then 40/58 vs 40.5 / 43.0 (z +0.8 / -0.9) -- no weekday
    short in both halves; Sundays ahead (z +2.1 / +1.8)."""
    import datetime as _dt
    if ledger is None:
        ledger = load("ledger.json", {})
    R = sorted((e for e in ledger.values() if isinstance(e, dict) and e.get("status") in ("won", "lost") and e.get("date")
                and not e.get("record_excluded") and e.get("conf") is not None and e.get("league") not in NOT_SOCCER),
               key=lambda e: e["date"])
    if len(R) < 40:
        return None
    mid = R[len(R) // 2]["date"]

    def rec(X):
        w = sum(e["status"] == "won" for e in X)
        p = sum(e["conf"] for e in X) / 100
        v = sum(e["conf"] / 100 * (1 - e["conf"] / 100) for e in X) or 1
        return w, len(X), (w - p) / math.sqrt(v)
    parts, short = [], []
    for wd, name in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")):
        day = [e for e in R if _dt.date.fromisoformat(e["date"]).weekday() == wd]
        A, B = [e for e in day if e["date"] < mid], [e for e in day if e["date"] >= mid]
        if len(day) < min_n or not A or not B:
            continue
        a, b = rec(A), rec(B)
        parts.append(f"{name} {a[0]}/{a[1]} (z {a[2]:+.1f}) then {b[0]}/{b[1]} (z {b[2]:+.1f})")
        if a[2] < 0 and b[2] < 0:
            short.append(name)
    return ("Soccer board picks by weekday, by half: " + "; ".join(parts) + " -- "
            + (f"short in both halves: {', '.join(short)}." if short else "none short in both halves.")) if parts else None


def board_league_line(ledger=None, min_n=40, top=3):
    """Graded board picks by league, split at the median date: the leagues
    weakest in their worse half, won vs stated with z. Information only.
    2026-11-20 (three soccer losses before noon): of 10 leagues with 40+
    picks only NCAAF is short in both halves, and barely -- 119/167 then
    93/135 (z -0.2 / -0.4); ARG z -0.8 / +1.5. Nothing near the bar."""
    if ledger is None:
        ledger = load("ledger.json", {})
    R = sorted((e for e in ledger.values() if isinstance(e, dict) and e.get("status") in ("won", "lost") and e.get("date")
                and not e.get("record_excluded") and e.get("conf") is not None), key=lambda e: e["date"])
    if len(R) < 2 * min_n:
        return None
    mid = R[len(R) // 2]["date"]

    def rec(X):
        w = sum(e["status"] == "won" for e in X)
        p = sum(e["conf"] for e in X) / 100
        v = sum(e["conf"] / 100 * (1 - e["conf"] / 100) for e in X) or 1
        return w, len(X), (w - p) / math.sqrt(v)
    rows = []
    for lg in {e.get("league") for e in R}:
        A = [e for e in R if e.get("league") == lg and e["date"] < mid]
        B = [e for e in R if e.get("league") == lg and e["date"] >= mid]
        if len(A) + len(B) < min_n or not A or not B:
            continue
        a, b = rec(A), rec(B)
        rows.append((min(a[2], b[2]), str(lg).upper(), a, b))
    if not rows:
        return None
    rows.sort()
    short = [r[1] for r in rows if r[2][2] < 0 and r[3][2] < 0]
    return ("Board picks by league, weakest first, by half: " + "; ".join(
        f"{lg} {a[0]}/{a[1]} (z {a[2]:+.1f}) then {b[0]}/{b[1]} (z {b[2]:+.1f})" for _, lg, a, b in rows[:top])
        + f" -- of {len(rows)} leagues; " + (f"short in both halves: {', '.join(short)}." if short else "none short in both halves."))


def switched_line(ledger=None, min_n=20):
    """Board picks whose side changed between the first call and kick-off
    (the price moved past the other team), by date half, won vs stated with
    z. Information only. 2026-11-21 (Iowa State, North Carolina, the Blazers
    all switched late; the first two lost): 47/68 then 45/69 vs 41.7 / 43.1
    expected (z +1.3 / +0.5) -- a switched pick has done no worse."""
    if ledger is None:
        ledger = load("ledger.json", {})
    R = sorted((e for e in ledger.values() if isinstance(e, dict) and e.get("status") in ("won", "lost") and e.get("date")
                and not e.get("record_excluded") and e.get("conf") is not None and (e.get("first") or {}).get("pick")
                and (e["first"]["pick"] != e.get("pick") or bool(e["first"].get("dc")) != bool(e.get("dc")))),
               key=lambda e: e["date"])
    if len(R) < min_n:
        return None
    h = len(R) // 2

    def rec(X):
        w = sum(e["status"] == "won" for e in X)
        p = sum(e["conf"] for e in X) / 100
        v = sum(e["conf"] / 100 * (1 - e["conf"] / 100) for e in X) or 1
        return f"{w}/{len(X)} vs {p:.1f} expected (z {(w - p) / math.sqrt(v):+.1f})"
    return f"Picks that switched side before kick-off, by half: {rec(R[:h])} then {rec(R[h:])} -- information only."


def coin_flip_line(ledger=None, cut=60):
    """Board picks called under `cut`% (the near coin flips), won vs stated by
    date half, split by how the price moved after the call (3+ points against,
    steady, 3+ toward). Information only. 2026-11-14: against 10/17 then
    10/15 (vs 9.2, 8.1) -- a move against a coin flip has not meant a loss."""
    import ledger as L
    if ledger is None:
        ledger = load("ledger.json", {})
    R = [e for e in ledger.values() if isinstance(e, dict) and e.get("status") in ("won", "lost") and e.get("date")
         and not e.get("record_excluded") and e.get("conf") is not None and e["conf"] < cut]
    if len(R) < 20:
        return None
    R.sort(key=lambda e: e["date"])
    h = len(R) // 2

    def rec(S):
        if not S:
            return "none"
        w = sum(e["status"] == "won" for e in S)
        return f"{w}/{len(S)} ({round(100 * w / len(S))}% vs {round(sum(e['conf'] for e in S) / len(S))}%)"

    def mv(e):
        a, b = L._implied(e.get("first_price")), L._implied(e.get("price"))
        return None if a is None or b is None else a - b
    parts = [f"all {rec(R[:h])} then {rec(R[h:])}"]
    for name, f in (("price moved against 3+", lambda m: m >= 0.03), ("steady", lambda m: abs(m) < 0.03),
                    ("moved toward 3+", lambda m: m <= -0.03)):
        pick = lambda S: [e for e in S if mv(e) is not None and f(mv(e))]
        parts.append(f"{name} {rec(pick(R[:h]))} then {rec(pick(R[h:]))}")
    return f"Coin flips (called under {cut}%), by half: " + "; ".join(parts) + "."


def dc_side_line(ledger=None, min_n=30):
    """Soccer "or draw" picks split by the side taken (home or away), each
    with its date halves: won% against stated%. Priced, graded rows only.
    A watch line, not a rule: on 2026-11-09 both sides ran at or above their
    stated chance in both halves (home 77% vs 74% on 402, away 74% vs 72%
    on 199), so nothing is cut."""
    if ledger is None:
        ledger = load("ledger.json", {})
    rows = sorted((v for v in ledger.values() if isinstance(v, dict) and v.get("dc")
                   and v.get("status") in ("won", "lost") and not v.get("record_excluded")
                   and v.get("myside") in ("home", "away") and v.get("conf") is not None),
                  key=lambda v: v.get("date") or "")
    if len(rows) < min_n:
        return None
    mid = rows[len(rows) // 2].get("date") or ""

    def rec(s):
        return f"{round(100 * sum(v['status'] == 'won' for v in s) / len(s))}%" if s else "-"
    parts = []
    for side in ("home", "away"):
        s = [v for v in rows if v["myside"] == side]
        if not s:
            continue
        said = round(sum(v["conf"] for v in s) / len(s))
        a = [v for v in s if (v.get("date") or "") < mid]
        b = [v for v in s if (v.get("date") or "") >= mid]
        flag = " SHORT" if sum(v["status"] == "won" for v in s) / len(s) * 100 < said - 3 else ""
        parts.append(f"{side} {rec(s)} vs {said}% stated on {len(s)} (halves {rec(a)}, {rec(b)}){flag}")
    out = "Soccer or-draw picks by side: " + "; ".join(parts) + "."
    short = []                      # chance bands 2+ points short of stated in both date halves
    for lo, hi in ((60, 65), (65, 70), (70, 75), (75, 80), (80, 101)):
        hv = [[v for v in rows if lo <= v["conf"] < hi and ((v.get("date") or "") < mid) == first] for first in (True, False)]
        if all(len(h) >= 10 for h in hv) and all(
                100 * sum(v["status"] == "won" for v in h) / len(h) < sum(v["conf"] for v in h) / len(h) - 2 for h in hv):
            short.append(f"{lo}-{min(hi, 100)}% ({rec(hv[0])}, then {rec(hv[1])})")
    if short:
        out += " Short in both halves: " + ", ".join(short) + "."
    soc = {v.get("league") for v in rows}
    sw = [v for v in ledger.values() if isinstance(v, dict) and not v.get("dc") and v.get("league") in soc
          and v.get("status") in ("won", "lost") and not v.get("record_excluded") and v.get("conf") is not None]
    if sw:
        lost = [v for v in sw if v["status"] == "lost"]
        drawn = sum(1 for v in lost if len(set((v.get("scores") or {}).values())) == 1 and v.get("scores"))
        said = round(sum(v["conf"] for v in sw) / len(sw))
        out += (f" Straight wins: {rec(sw)} vs {said}% stated on {len(sw)}"
                + (f"; {drawn} of {len(lost)} losses were draws" if lost else "") + ".")
        # the blend hides two eras: picks saved with their full price history
        # (first.prices, the current pipeline) and older ones without it
        new_ = [v for v in sw if ((v.get("first") or {}).get("prices") or {}).get("draw") is not None]
        old_ = [v for v in sw if v not in new_]
        if new_ and old_:
            nm = sorted(new_, key=lambda v: v.get("date") or "")
            md = nm[len(nm) // 2].get("date") or ""
            ha = [v for v in nm if (v.get("date") or "") < md]
            hb = [v for v in nm if (v.get("date") or "") >= md]
            sd = lambda x: round(sum(v["conf"] for v in x) / len(x)) if x else 0
            out += (f" With full price history: {rec(new_)} vs {sd(new_)}% stated on {len(new_)}"
                    f" (halves {rec(ha)} vs {sd(ha)}%, {rec(hb)} vs {sd(hb)}%); older picks without it:"
                    f" {rec(old_)} vs {sd(old_)}% on {len(old_)}.")
    return out


def _all_lock_legs():
    """Every Locks + Safe Locks leg ever saved, or None when unreadable."""
    try:
        import locks
        return [x for p_ in (None, locks.SAFE_LEDGER)
                for x in ((locks.load(p_) if p_ else locks.load()).get("legs") or {}).values()]
    except Exception:
        return None


def _halves_by(legs, keyfn, min_half=1):
    """Graded legs grouped by keyfn, each split at the median date:
    [(key, [(won%, stated%, n), (won%, stated%, n)])] for groups with
    min_half+ legs in each half, or None when there are under 40 legs."""
    G = sorted((x for x in legs or [] if x.get("status") in ("won", "lost") and x.get("p") is not None and x.get("date")),
               key=lambda x: x["date"])
    if len(G) < 40:
        return None
    mid = G[len(G) // 2]["date"]
    by = {}
    for x in G:
        k = keyfn(x)
        if k is not None:
            by.setdefault(k, ([], []))[0 if x["date"] < mid else 1].append(x)
    out = []
    for k, hv in by.items():
        if all(len(h) >= max(1, min_half) for h in hv):
            out.append((k, [(100 * sum(x["status"] == "won" for x in h) / len(h), 100 * sum(x["p"] for x in h) / len(h), len(h)) for h in hv]))
    return out


def locks_type_line(legs=None):
    """Locks + Safe Locks legs by bet type (ladder.leg_type), each with its
    two date halves against stated. Flags a type short in both halves.
    2026-11-11: props 80.0% then 76.5% vs 86.2% / 78.8% stated -- the only
    type short in both halves, on 79 legs (not yet significant)."""
    import ladder
    H = _halves_by(legs if legs is not None else _all_lock_legs(), ladder.leg_type)
    if H is None:
        return None
    order = ("win", "spread", "total", "team total", "prop")
    H = sorted(H, key=lambda kv: order.index(kv[0]) if kv[0] in order else 99)
    parts = [f"{t} {round(r[0][0])}% then {round(r[1][0])}% (vs {round(r[0][1])}%, {round(r[1][1])}%)" for t, r in H]
    short = [t for t, r in H if all(w < said for w, said, _ in r)]
    return ("Locks by bet type, by half: " + "; ".join(parts) + "."
            + (f" Short in both halves: {', '.join(short)}." if short else ""))


US_LEAGUES = {"nba", "nhl", "nfl", "ncaaf", "ncaab", "ncaaw", "mlb", "wnba", "ufc"}


def locks_soccer_line(legs=None):
    """Locks + Safe Locks soccer legs against the US-league legs, both date
    halves, with z. Information only. 2026-12-09 (four Champions League
    "or draw" board losses in one night; user: "what's going on"): soccer
    31/34 then 18/25 (91% / 72% vs 83% / 78%; z +1.3 / -0.7) -- ahead then
    short, not short in both halves; US 86% / 85% vs 84% / 84%."""
    import math
    H = _halves_by(legs if legs is not None else _all_lock_legs(),
                   lambda x: "US" if str(x.get("league") or "").lower() in US_LEAGUES else "soccer")
    if H is None:
        return None
    def z(w, said, n):
        q = said / 100
        return (w - said) / 100 / math.sqrt(q * (1 - q) / n) if 0 < q < 1 and n else 0.0
    parts = []
    for k, r in sorted(H, key=lambda kv: kv[0] != "soccer"):
        parts.append(f"{k} {round(r[0][0])}% then {round(r[1][0])}% (vs {round(r[0][1])}%, {round(r[1][1])}%; "
                     f"z {z(*r[0]):+.1f} / {z(*r[1]):+.1f}; {r[0][2] + r[1][2]} legs)")
    short = [k for k, r in H if all(w < said for w, said, _ in r)]
    return ("Locks soccer vs US, by half: " + "; ".join(parts) + "."
            + (f" Short in both halves: {', '.join(short)}." if short else ""))


def _total_side(x):
    l = str(x.get("label") or "").lower()
    return "over" if l.startswith("over") or " over " in l else ("under" if l.startswith("under") or " under " in l else None)


def locks_total_side_line(legs=None, min_half=8):
    """Locks + Safe Locks game and team totals by league and over / under,
    both date halves: the pairs short of stated in both halves. Information
    only. 2026-12-09 (Ladder's NHL totals legs): NBA overs 78% then 84% vs
    83% / 85% (z -1.0 / -0.4, 153 legs) the only pair short both ways; NHL
    overs 94% / 85% vs 87% / 83%, NHL unders 86% / 90% vs 87% / 88%."""
    import ladder
    H = _halves_by([x for x in (legs if legs is not None else _all_lock_legs()) or []
                    if ladder.leg_type(x) in ("total", "team total") and _total_side(x)],
                   lambda x: f"{str(x.get('league') or '').upper()} {_total_side(x)}s", min_half)
    if H is None:
        return None
    short = sorted(((k, r) for k, r in H if all(w < said for w, said, _ in r)),
                   key=lambda kv: sum(w - said for w, said, _ in kv[1]))
    if not short:
        return f"Locks totals by league and side: none of {len(H)} short of stated in both halves."
    return ("Locks totals by league and side, short in both halves: " + "; ".join(
        f"{k} {round(r[0][0])}% then {round(r[1][0])}% (vs {round(r[0][1])}%, {round(r[1][1])}%; {r[0][2] + r[1][2]} legs)"
        for k, r in short) + f" -- of {len(H)}; information only.")


def locks_league_type_line(legs=None, min_half=4):
    """Locks + Safe Locks legs by league AND bet type, both date halves: the
    pairs short of stated in both halves, worst first (an empty list says
    so). Information only. 2026-11-20: of 10 pairs only NFL props, 79% then
    73% vs 86% / 80% stated on 30 legs -- a few legs short, far from the bar."""
    import ladder
    H = _halves_by(legs if legs is not None else _all_lock_legs(),
                   lambda x: f"{str(x.get('league') or '').upper()} {ladder.leg_type(x)}", min_half)
    if H is None:
        return None
    short = sorted(((k, r) for k, r in H if all(w < said for w, said, _ in r)),
                   key=lambda kv: sum(w - said for w, said, _ in kv[1]))
    if not short:
        return f"Locks by league and bet type: none of {len(H)} pairs short of stated in both halves."
    return ("Locks by league and bet type, short in both halves: " + "; ".join(
        f"{k} {round(r[0][0])}% then {round(r[1][0])}% (vs {round(r[0][1])}%, {round(r[1][1])}%; {r[0][2] + r[1][2]} legs)"
        for k, r in short[:4]) + f" -- of {len(H)} pairs; information only.")


def prop_locks_line(days=None, props=None, min_half=8):
    """The Prop Locks list (prop_locks.json, graded through props.json by key) by league x market,
    both date halves, against FanDuel's implied price. Information only. 2026-12-10 audit B: 485/530
    (92% then 91% vs 96% / 97%); NHL Shots on Goal 70/76 then 105/122 (92% / 86% vs 95%) the widest
    gap, short in both halves; NBA Points 95% / 98% vs 99%."""
    if days is None:
        days = (load("prop_locks.json", {}) or {}).get("days") or {}
    if props is None:
        props = load("props.json", {})
    G = []
    for d in sorted(days):
        for x in (days[d] or {}).get("legs") or []:
            st = (props.get(x.get("key")) or {}).get("status")
            if st in ("won", "lost") and x.get("imp"):
                G.append((d, x, st))
    if len(G) < 40:
        return None
    mid = sorted({d for d, _, _ in G})[len({d for d, _, _ in G}) // 2]
    by = {}
    for d, x, st in G:
        a = by.setdefault(f"{str(x.get('league') or '').upper()} {x.get('market')}", ([0, 0, 0.0], [0, 0, 0.0]))[d >= mid]
        a[0] += st == "won"
        a[1] += 1
        a[2] += x["imp"]
    parts, short = [], []
    for k, (A, B) in sorted(by.items(), key=lambda kv: -(kv[1][0][1] + kv[1][1][1])):
        if A[1] < min_half or B[1] < min_half:
            continue
        parts.append(f"{k} {A[0]}/{A[1]} then {B[0]}/{B[1]} ({round(100 * A[0] / A[1])}% / {round(100 * B[0] / B[1])}%"
                     f" vs {round(100 * A[2] / A[1])}% / {round(100 * B[2] / B[1])}%)")
        if all(a[0] / a[1] < a[2] / a[1] - 0.05 for a in (A, B)):
            short.append(k)
    return ("Prop Locks by league and market, by half: " + "; ".join(parts) + "."
            + (f" More than 5 points short of the price in both halves: {', '.join(short)}." if short else ""))


def nfl_pool_band_line(props=None, min_half=20):
    """Every saved, graded NFL prop line (props.json) by market x price band (-186..-349, -350..-400,
    past -400), both date halves, against the stated chance. Information only. 2026-12-10 hourly: the
    Locks' NFL props trail (17/28) and 21 of 35 Locks NFL props are -390/-400 Receiving Yards; the pool's
    -350..-400 Receiving Yards ran 79/100 (vs 78.8) then 91/129 (vs 101.7) -- short in the second half
    only, so no rule; this line watches it."""
    if props is None:
        props = load("props.json", {})

    def cents(v):
        try:
            return int(str(v).replace("+", ""))
        except (TypeError, ValueError):
            return None

    def band(c):
        if c is None or c > -186:
            return None
        return "-186..-349" if c > -350 else "-350..-400" if c >= -400 else "past -400"

    rs = sorted((v for v in props.values() if isinstance(v, dict) and v.get("league") == "nfl"
                 and v.get("status") in ("won", "lost") and v.get("date")), key=lambda v: v["date"])
    if len(rs) < 2 * min_half:
        return None
    mid = rs[len(rs) // 2]["date"]
    by = {}
    for v in rs:
        b = band(cents(v.get("price")))
        p = v.get("p") or v.get("imp")
        if b is None or not p:
            continue
        a = by.setdefault(f"{v.get('market')} {b}", ([0, 0, 0.0], [0, 0, 0.0]))[v["date"] >= mid]
        a[0] += v["status"] == "won"
        a[1] += 1
        a[2] += p
    parts, short = [], []
    for k, (A, B) in sorted(by.items(), key=lambda kv: -(kv[1][0][1] + kv[1][1][1])):
        if A[1] < min_half or B[1] < min_half:
            continue
        parts.append(f"{k} {A[0]}/{A[1]} then {B[0]}/{B[1]} (vs {A[2]:.1f} / {B[2]:.1f})")
        if all(a[0] < a[2] - 2 * (a[2] * (1 - a[2] / a[1])) ** 0.5 for a in (A, B)):
            short.append(k)
    if not parts:
        return None
    return ("NFL saved prop lines by market and price, by half: " + "; ".join(parts) + "."
            + (f" Short by 2+ standard errors in both halves: {', '.join(short)}." if short else ""))


def locks_prop_market_line(legs=None, min_half=3):
    """Locks + Safe Locks prop legs by league and market, both date halves
    against stated, for markets with min_half+ legs in each half: where the
    props shortfall sits. Information only (2026-11-13: NFL Receiving Yards
    6/7 then 6/11 while the whole saved NFL line pool is on par -- noise).
    The halves split the prop legs' own dates."""
    props = [x for x in (legs if legs is not None else _all_lock_legs()) if x.get("kind") == "prop"]
    H = _halves_by(props, lambda x: f"{str(x.get('league') or '').upper()} {x.get('market') or '?'}", min_half)
    if not H:
        return None
    H.sort(key=lambda kv: -(kv[1][0][2] + kv[1][1][2]))
    parts = [f"{k} {round(r[0][2] * r[0][0] / 100)}/{r[0][2]} then {round(r[1][2] * r[1][0] / 100)}/{r[1][2]} "
             f"(vs {round(r[0][1])}%, {round(r[1][1])}%)" for k, r in H]
    short = [k for k, r in H if all(w < said for w, said, _ in r)]
    return ("Locks props by market, by half: " + "; ".join(parts) + "."
            + (f" Short in both halves: {', '.join(short)}." if short else " No market short in both halves."))


def every_game_rows():
    """The every-game list's graded legs from the frozen 8 AM pools, each
    with its pool date (locks.every_game, as the board grades it)."""
    import locks
    import ledger
    led, out = ledger.load(), []
    for d, x in sorted((locks.load(locks.SAFE_LEDGER).get("pools") or {}).items()):
        for g in locks.every_game(x.get("legs"), led):
            if g.get("status") in ("won", "lost"):
                out.append(dict(g, date=d))
    return out


def every_game_type_line(rows=None):
    """Every game's safest line by bet type, both date halves against stated.
    Information only (2026-11-13: totals 95% then 94% vs 90% stated, team
    totals 96% then 93% vs 90%; straight wins 81% then 83% vs 85%, 84% --
    under the 99.5% bar either way)."""
    import ladder
    H = _halves_by(rows if rows is not None else every_game_rows(), ladder.leg_type)
    if not H:
        return None
    order = ("win", "spread", "total", "team total", "prop")
    H = sorted(H, key=lambda kv: order.index(kv[0]) if kv[0] in order else 99)
    parts = [f"{t} {round(r[0][0])}% then {round(r[1][0])}% (vs {round(r[0][1])}%, {round(r[1][1])}%)" for t, r in H]
    short = [t for t, r in H if all(w < said for w, said, _ in r)]
    ahead = [t for t, r in H if all(w > said for w, said, _ in r)]
    return ("Every game's safest line by bet type, by half: " + "; ".join(parts) + "."
            + (f" Short in both halves: {', '.join(short)}." if short else "")
            + (f" Ahead in both halves: {', '.join(ahead)}." if ahead else ""))


_SPORT_PATH = {"nba": "basketball/nba", "nfl": "football/nfl", "nhl": "hockey/nhl", "wnba": "basketball/wnba",
               "mlb": "baseball/mlb", "ncaab": "basketball/mens-college-basketball",
               "ncaaf": "football/college-football"}


def roster_check(legs, fetch=None):
    """Today's ladder prop legs whose player is on neither team's current
    ESPN roster: ["Name (AWAY @ HOME)"]. Empty when every player checks out
    or a roster cannot be read (never a false alarm from a failed fetch)."""
    import urllib.request
    def _get(url):
        with urllib.request.urlopen(url, timeout=20) as r:
            return json.load(r)
    fetch = fetch or _get
    bad, ids = [], {}
    for L in legs or []:
        if L.get("kind") != "prop" or not L.get("name"):
            continue
        path = _SPORT_PATH.get(L.get("league"))
        if not path:
            continue
        try:
            if path not in ids:
                T = fetch(f"https://site.api.espn.com/apis/site/v2/sports/{path}/teams?limit=500")
                ids[path] = {t["team"]["displayName"]: t["team"]["id"]
                             for lg in T["sports"][0]["leagues"] for t in lg["teams"]}
            names = set()
            for side in ("home", "away"):
                tid = ids[path].get(L.get(side))
                if tid is None:
                    raise KeyError(side)
                R = fetch(f"https://site.api.espn.com/apis/site/v2/sports/{path}/teams/{tid}/roster")
                ath = R.get("athletes") or []
                if ath and isinstance(ath[0], dict) and "items" in ath[0]:      # grouped by position
                    ath = [a for g in ath for a in g.get("items") or []]
                names |= {a.get("displayName") for a in ath}
        except Exception:
            continue
        if names and L["name"] not in names:
            bad.append(f"{L['name']} ({L.get('match')})")
    return bad


def with_teams(legs, book=None):
    """Ladder legs carry no team names: fill home/away from the Locks store
    (same game id and label)."""
    try:
        import locks
        book = book or locks.load()
        idx = {(v.get("gid"), v.get("label")): v for v in (book.get("legs") or {}).values()}
    except Exception:
        return legs or []
    out = []
    for L in legs or []:
        src = idx.get((L.get("gid"), L.get("label"))) or {}
        out.append(dict(L, home=L.get("home") or src.get("home"), away=L.get("away") or src.get("away")))
    return out


def injury_check(legs, teams=None):
    """Ladder prop legs whose player is on ESPN's injury report (Out,
    Doubtful, Questionable, Day-To-Day): ["Name: Status (MATCH)"]."""
    if teams is None:
        try:
            import injuries
            teams = injuries.fetch()
        except Exception:
            return []
    out = []
    for L in legs or []:
        if L.get("kind") != "prop" or not L.get("name"):
            continue
        T = (teams or {}).get(L.get("league")) or {}
        for side in ("home", "away"):
            for name, status in T.get(L.get(side)) or []:
                if name == L["name"]:
                    out.append(f"{name}: {status} ({L.get('match')})")
    return out


def injury_context(legs, teams=None):
    """Out / Doubtful players on both sides of each ladder game, one line
    (ladder.mark_outs, the same notes the page shows). Information only."""
    if teams is None:
        try:
            import injuries
            teams = injuries.fetch()
        except Exception:
            return None
    import ladder
    legs = ladder.mark_outs([dict(L) for L in legs or []], teams)
    parts, seen = [], set()
    for L in legs:
        key = (L.get("league"), L.get("home"), L.get("away"))
        if key in seen or not L.get("outs"):
            continue
        seen.add(key)
        order = [t for t in (L.get("away"), L.get("home")) if t in L["outs"]]
        parts.append(f"{L.get('match')}: " + "; ".join(f"{t} without {', '.join(L['outs'][t])}" for t in order))
    return ("Ladder games, players out or doubtful: " + " | ".join(parts) + ".") if parts else None


def injury_study_line(ledger=None):
    """tools/injury_study.py in one line: board picks by who had more players
    Out at tip-off, each with its two halves. Information only."""
    try:
        import injury_study
        import injuries
        days = {f[:-5] for f in os.listdir(injuries.DIR) if f.endswith(".json")}
        R = injury_study.rows(ledger if ledger is not None else load("ledger.json", {}), days)
    except Exception:
        return None
    if len(R) < 30:
        return None
    return (f"Injuries at tip-off ({len(R)} games, {len({r['date'] for r in R})} days, early read): "
            + "; ".join(injury_study.table(R)) + ".")


def lessons_line(ledger=None, min_half=12, gap=3.0):
    """What the losses teach: every graded, priced board pick grouped by
    league, bet (straight win / or draw) and 10-point chance band, each group
    split by date half. A group short of its stated chance by `gap`+ points in
    BOTH halves (each half `min_half`+ picks) is listed as a candidate fix --
    to be tested, never applied from this line alone."""
    if ledger is None:
        ledger = load("ledger.json", {})
    rows = [v for v in ledger.values() if isinstance(v, dict) and v.get("status") in ("won", "lost")
            and not v.get("record_excluded") and v.get("date") and v.get("conf") is not None and v.get("league")]
    if len(rows) < 100:
        return None
    rows.sort(key=lambda v: v["date"])
    mid = rows[len(rows) // 2]["date"]
    G = {}
    for v in rows:
        band = min(90, int(v["conf"] // 10 * 10))
        key = (v["league"], "or draw" if v.get("dc") else "win", band)
        G.setdefault(key, ([], []))[0 if v["date"] < mid else 1].append(v)
    flagged = []
    for (lg, bet, band), halves in G.items():
        if any(len(h) < min_half for h in halves):
            continue
        rec = [(100 * sum(x["status"] == "won" for x in h) / len(h), sum(x["conf"] for x in h) / len(h), len(h)) for h in halves]
        if all(w < said - gap for w, said, _ in rec):
            short = sum(said - w for w, said, _ in rec) / 2
            flagged.append((short, lg, bet, band, rec))
    if not flagged:
        return f"Lessons from losses: no league / bet / chance band is {gap:g}+ points short in both halves ({len(rows)} picks)."
    flagged.sort(reverse=True)
    return ("Lessons from losses (short in both halves -- candidates to test, not rules): "
            + "; ".join(f"{lg.upper()} {bet} {band}-{band + 10}%: {round(r[0][0])}% then {round(r[1][0])}% vs "
                        f"{round(r[0][1])}%, {round(r[1][1])}% stated ({r[0][2]}+{r[1][2]})"
                        for _, lg, bet, band, r in flagged[:5]) + ".")


def team_line(ledger=None, min_n=10, top=3):
    """Teams the board has backed 10+ times, worst against their stated
    chance, each with the chance of a record that bad by luck alone and how
    many of the teams checked would be expected that far behind by chance
    (with 50 teams, one or two always look bad). Information only."""
    import math
    if ledger is None:
        ledger = load("ledger.json", {})
    c = {}
    for v in ledger.values():
        if isinstance(v, dict) and v.get("status") in ("won", "lost") and not v.get("record_excluded") \
                and v.get("conf") is not None and v.get("pick") and v.get("league"):
            a = c.setdefault((v["league"], v["pick"]), [0, 0, 0.0])
            a[0] += v["status"] == "won"
            a[1] += 1
            a[2] += v["conf"] / 100
    teams = [(k, w, n, p / n) for k, (w, n, p) in c.items() if n >= min_n]
    if not teams:
        return None

    def low_tail(k, n, p):                 # P(X <= k), X ~ Binomial(n, p)
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
    rows = sorted((low_tail(w, n, p), k, w, n, p) for k, w, n, p in teams if w / n < p)
    if not rows:
        return None
    bits = [f"{lg.upper()} {team} {w}/{n} vs {round(100 * p)}% stated "
            f"({100 * pv:.1f}% by luck; about {pv * len(teams):.1f} of {len(teams)} teams expected this far behind by chance)"
            for pv, (lg, team), w, n, p in rows[:top]]
    return "Teams backed most, furthest behind (10+ picks): " + "; ".join(bits) + "."


def hi_sweep_line(ledger=None, today=None, cuts=(70, 80)):
    """The board's high-chance picks as their own sweep (ledger.hi_sweep, the
    same numbers as the page tile): today's record of picks stated at 70%+
    and 80%+, and on how many graded days each set went without a loss."""
    import ledger as _lg
    if ledger is None:
        ledger = load("ledger.json", {})
    today = (today or dt.date.today()).isoformat() if not isinstance(today, str) else today
    parts = []
    for cut in cuts:
        S = _lg.hi_sweep(ledger, today, cut)
        w, l, o = S["today"]
        parts.append(f"{cut}%+ today {w}-{l}" + (f", {o} open" if o else "")
                     + f"; swept {S['swept']} of {S['days']} past days" + (f" (last {S['last']})" if S["last"] else ""))
    return "High-chance sweep: " + " | ".join(parts) + "."


def b2b_line(ledger=None, leagues=("nhl", "nba")):
    """The board's running record when one side played the night before, per
    league (ledger.b2b_record): picks on the tired side and against it. The
    NHL study says tired teams fall short of their price; the NBA study says
    the price already has it."""
    import ledger as _lg
    if ledger is None:
        ledger = load("ledger.json", {})
    parts = []
    for lg in leagues:
        R = _lg.b2b_record(ledger, lg)
        bits = [f"{lab} {R[k][0]}/{R[k][1]} vs {round(R[k][2])}%" for k, lab in (("mine", "on the tired side"), ("theirs", "against it")) if R[k][1]]
        if bits:
            parts.append(f"{lg.upper()} " + ", ".join(bits))
    return ("Back-to-backs, board record so far: " + "; ".join(parts) + ".") if parts else None


def locks_league_line(legs=None, min_half=15):
    """Locks + Safe Locks legs by league, each with its two date halves
    against stated; a league short in both halves (each half min_half+ legs)
    is flagged. 2026-11-12: none was."""
    H = _halves_by(legs if legs is not None else _all_lock_legs(), lambda x: x.get("league"), min_half)
    if not H:
        return None
    H = sorted(H, key=lambda kv: -(kv[1][0][2] + kv[1][1][2]))
    parts = [f"{lg.upper()} {round(r[0][0])}% then {round(r[1][0])}% (vs {round(r[0][1])}%, {round(r[1][1])}%)" for lg, r in H]
    short = [lg.upper() for lg, r in H if all(w < said for w, said, _ in r)]
    return ("Locks by league, by half: " + "; ".join(parts) + "."
            + (f" Short in both halves: {', '.join(short)}." if short else " No league short in both halves."))


def draw_rate_line(ledger=None, min_n=20, top=5):
    """How often board soccer games ended level, by league (graded games
    with a two-team score), highest first: where a straight-win pick most
    often loses to a draw. Information only (2026-11-10: 22% overall, EFL3
    41% of 37 -- small samples)."""
    if ledger is None:
        ledger = load("ledger.json", {})
    soc = {v.get("league") for v in ledger.values() if isinstance(v, dict) and v.get("dc")}
    c = {}
    for v in ledger.values():
        if isinstance(v, dict) and v.get("league") in soc and v.get("status") in ("won", "lost") \
                and isinstance(v.get("scores"), dict) and len(v["scores"]) == 2:
            a = c.setdefault(v["league"], [0, 0])
            a[0] += len(set(v["scores"].values())) == 1
            a[1] += 1
    if not c:
        return None
    d, n = sum(a for a, _ in c.values()), sum(b for _, b in c.values())
    rows = sorted(((a / b, b, k) for k, (a, b) in c.items() if b >= min_n), reverse=True)[:top]
    if not rows:
        return None
    return (f"Soccer draws on the board: {round(100 * d / n)}% of {n} games; most in "
            + ", ".join(f"{k.upper()} {round(100 * r)}% of {b}" for r, b, k in rows)
            + " -- where a straight win most often loses to a draw.")


def nhl_b2b_line(today=None, games_fn=None, ledger=None):
    """NHL games today where one side played yesterday and the other did not,
    and whether the board's pick is the tired side. Information only: in
    2022-25 the team on a back-to-back ran under its closing price every
    season (home -9.8/-0.6/-7.3 pts, away -1.0/-2.5/-6.4) but betting against
    it lost in 2023-24, so it is on watch, not a rule (README)."""
    today = today or dt.date.today()
    if games_fn is None:
        try:
            os.environ.setdefault("LEAGUE", "hockey/nhl")
            import nba_history as H
            if H.LEAGUE != "hockey/nhl":
                return None
            games_fn = H.games_on
        except Exception:
            return None
    try:
        yest, now = games_fn(today - dt.timedelta(days=1), finished=False), games_fn(today, finished=False)
    except Exception:
        return None
    played = {s["id"] for g in yest for s in (g["home"], g["away"])}
    if ledger is None:
        ledger = load("ledger.json", {})
    picks = {v.get("pick") for v in ledger.values() if isinstance(v, dict) and v.get("league") == "nhl"
             and v.get("date") == today.isoformat()}
    out = []
    for g in now:
        h, a = g["home"], g["away"]
        if (h["id"] in played) == (a["id"] in played):
            continue
        tired, fresh = (h, a) if h["id"] in played else (a, h)
        mark = " -- the board has the tired side" if tired["name"] in picks else (
            " -- the board has the rested side" if fresh["name"] in picks else "")
        out.append(f"{tired['name']} ({'home' if tired is h else 'away'}, played yesterday) v {fresh['name']} (rested){mark}")
    try:                                  # the board's own record in the spot, so far
        import ledger as _lg
        R = _lg.b2b_record(ledger)
        so_far = (f" Board record so far: picks on the tired side {R['mine'][0]}/{R['mine'][1]}"
                  + (f" vs {round(R['mine'][2])}% stated" if R['mine'][1] else "")
                  + f"; against the tired side {R['theirs'][0]}/{R['theirs'][1]}"
                  + (f" vs {round(R['theirs'][2])}% stated" if R['theirs'][1] else "") + ".")
    except Exception:
        so_far = ""
    if not out:
        return None
    return ("NHL back-to-backs today (watch, not a rule: tired teams ran under their price in each of the last 3 "
            "seasons, betting against them lost in one): " + "; ".join(out) + "." + so_far)


def ufc_line(today=None, back=8):
    """The most recent UFC card in the last `back` days, its picks graded
    (ufc_model.card_record), one line or None."""
    try:
        import ufc_model
    except Exception:
        return None
    today = today or dt.date.today()
    for i in range(1, back + 1):
        day = (today - dt.timedelta(days=i)).strftime("%Y%m%d")
        try:
            r = ufc_model.card_record(day)
        except Exception:
            r = None
        if r:
            c = r["close"]
            return (f"UFC {day[:4]}-{day[4:6]}-{day[6:]}: picks (the price favourite) {r['won']}-{r['lost']}"
                    + (f"; close fights (under 60%) {c[0]} of {c[1]}" if c[1] else "")
                    + (f"; lost: {', '.join(r['losses'])}" if r["losses"] else "") + ".")
    return None


def card_check(now=None, book=None, report_fn=None):
    """After 8:15 AM Eastern, today's Locks card must be saved -- the ladder
    ticket is set from it. A MISSING line when it is not, else None."""
    now = now or dt.datetime.now(ET)
    if (now.hour, now.minute) < (8, 15):
        return None
    if book is None:
        import locks
        book = locks.load()
    day = now.date().isoformat()
    if day in (book.get("days") or {}):
        # the card is saved: there must also be a ladder ticket for it (open
        # today, or already settled today)
        try:
            import ladder
            r = report_fn(book) if report_fn else ladder.report(book)
        except Exception:
            return None
        if r.get("today") or (r.get("last") or {}).get("day") == day:
            return None
        return (f"MISSING today's ladder ticket ({day}): the 8 AM card is saved but no ticket was built from it"
                " (no combination paying 2x-5x?); check ladder.choose.")
    return (f"MISSING today's 8 AM Locks card ({day}) at {now.strftime('%-I:%M %p')} ET -- the ladder ticket"
            " cannot be set until it is saved; check the board build.")


def _ufc_bands():
    """ufc_bands.json (tools/ufc_bands.py), or {}."""
    try:
        with open(os.path.join(ROOT, "ufc_bands.json")) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def ufc_next_line(today=None, ahead=7, picks_fn=None, rates=None):
    """The next UFC card in the coming `ahead` days with prices posted: each
    fight's price favourite and chance, close fights (under 60%) flagged."""
    if picks_fn is None:
        try:
            import picks as P
            picks_fn = P.ufc_picks
        except Exception:
            return None
    today = today or dt.date.today()
    for i in range(0, ahead + 1):
        day = (today + dt.timedelta(days=i)).strftime("%Y%m%d")
        try:
            r = picks_fn(day)
        except Exception:
            r = None
        if r:
            fights = sorted(r.items(), key=lambda kv: -(kv[1].get("conf") or 0))
            close = sum((v.get("conf") or 0) < 0.60 for _, v in fights)
            B = _ufc_bands()
            band = lambda c: "50-60" if c < 60 else "60-70" if c < 70 else "70-80" if c < 80 else "80-100"
            used = sorted({band(100 * (v.get("conf") or 0)) for _, v in fights} & set(B), key=lambda k: -int(k.split("-")[0]))
            rec = ("; favourites since 2021 by band: " + ", ".join(
                f"{k}% won {round(100 * B[k]['won'] / B[k]['n'])}% ({B[k]['roi']:+g}% a bet)" for k in used)) if used else ""
            if rates is None:
                try:
                    import ufc_model
                    rates = ufc_model.distance_rates(load("ufc_history.json", {}))
                except Exception:
                    rates = {}
            lean = {}
            if rates:
                import ufc_model
                for k, _ in fights:
                    if isinstance(k, (tuple, list)) and len(k) == 2:
                        lean[tuple(k)] = ufc_model.distance_lean(k[0], k[1], rates)
            dl = [f"{k[0]} v {k[1]}" for k, x in lean.items() if x == "distance"]
            fl = [f"{k[0]} v {k[1]}" for k, x in lean.items() if x == "finish"]
            how = ((" Likely to go the distance (both usually do; such fights went 63-78%): " + ", ".join(dl) + ".") if dl else "") \
                + ((" Likely to end early (both usually finish or get finished; such fights went the distance 31-32%): "
                    + ", ".join(fl) + ".") if fl else "")
            return (f"Next UFC card {day[:4]}-{day[4:6]}-{day[6:]} ({len(fights)} fights priced, {close} close): "
                    + "; ".join(f"{v['pick']} {round(100 * (v.get('conf') or 0))}%" + (" (close)" if (v.get("conf") or 0) < 0.60 else "")
                                for _, v in fights) + rec + "." + how)
    return None


def prop_fair_line():
    """Props won against the book's fair chance and our capped one, by band."""
    try:
        import props_ledger
        B = props_ledger.fair_bands()
    except Exception:
        return None
    if not B:
        return None
    pc = lambda x: f"{round(100 * x[0] / x[1])}%" if x[1] else "-"
    return "Props by the book's fair chance (won, by half; fair / our stated): " + "; ".join(
        f"{b['band']} {pc(b['halves'][0])}, {pc(b['halves'][1])} ({round(b['halves'][1][2] or 0)}% / {round(b['halves'][1][3] or 0)}%)"
        for b in B) + "."


def form_line(min_n=100, gap=5):
    """Bet types running cold over the last 7 pool days (locks.pool_form):
    5+ points under their stated chance on 100+ legs, one line or None.
    Information for the hourly report, never a pick rule."""
    try:
        import locks
        F = locks.pool_form()
    except Exception:
        return None
    cold = [f for f in F if f["n"] >= min_n and 100 * f["won"] / f["n"] <= f["said"] - gap]
    if not cold:
        return None
    cold.sort(key=lambda f: 100 * f["won"] / f["n"] - f["said"])
    try:
        C = locks.cold_check()
    except Exception:
        C = {}
    c, r = C.get("cold") or [0, 0, None], C.get("rest") or [0, 0, None]
    tail = (f" Walk-forward: legs of a type running cold won {100 * c[0] / c[1]:.1f}% the next day vs {100 * r[0] / r[1]:.1f}%"
            f" for the rest ({c[1]} and {r[1]} legs), so a cold week is noise, not a signal." if c[1] and r[1] else "")
    return "Running cold (last 7 days, all saved lines at 70-95%): " + "; ".join(
        f"{f['league'].upper()} {f['t']} {f['won']}/{f['n']} ({round(100 * f['won'] / f['n'])}% vs {round(f['said'])}%)" for f in cold) + "." + tail


_PERIODS = {"nba": (4, 12), "wnba": (4, 10), "ncaab": (2, 20), "nfl": (4, 15), "ncaaf": (4, 15), "nhl": (3, 20)}


def _elapsed(live, n, mins):
    """Minutes played from a live clock like "9:23 - 2nd", or None."""
    import re
    c = re.search(r"(\d+):(\d+)\s*-\s*(\d)", live)
    s = re.match(r"^\s*(\d+(?:\.\d+)?)\s*-\s*(\d)", live)
    e = re.search(r"End of (\d)", live, re.I)
    if c:
        return (int(c.group(3)) - 1) * mins + (mins - (int(c.group(1)) + int(c.group(2)) / 60))
    if s:
        return (int(s.group(2)) - 1) * mins + (mins - float(s.group(1)) / 60)
    if e:
        return int(e.group(1)) * mins
    if re.search(r"half", live, re.I):
        return n * mins / 2
    return None


def prop_pace(L):
    """A live "N+" prop's pace: "on pace for 14 (8 so far), behind the pace
    it needs" -- None before 25% of the game or when it cannot be read."""
    import re
    F = _PERIODS.get(L.get("league") or "")
    need = re.match(r"^\s*(\d+(?:\.\d+)?)\+\s*$", str(L.get("line") or ""))
    if not (F and need and L.get("live") and L.get("so_far") is not None):
        return None
    v, target = float(L["so_far"]), float(need.group(1))
    if v >= target:
        return None
    el = _elapsed(str(L["live"]), *F)
    if not el or el < 0.25 * F[0] * F[1]:
        return None
    pace = v / el * F[0] * F[1]
    return f"on pace for {round(pace)}, " + ("on track" if pace >= target else "behind the pace it needs")


def pace_text(L):
    """The board's paceNote in words for a live game or team total: "on pace
    for 240, on track" / "already over" / "too early to project"; None when
    it cannot be read (props, unknown clock or league)."""
    import re
    lab, live, sc = str(L.get("label") or ""), str(L.get("live") or ""), str(L.get("live_score") or "")
    F = _PERIODS.get(L.get("league") or "")
    if not (F and live and sc):
        return None
    m, team = re.match(r"^(Over|Under)\s+([\d.]+)", lab, re.I), None
    if m:
        side, line = m.group(1).lower(), float(m.group(2))
        pts = [int(x) for x in re.findall(r"-?\d+(?=\s*(?:-|$))", sc)]
        if len(pts) < 2:
            return None
        total = pts[-2] + pts[-1]
    else:
        t = re.match(r"^(.+?)\s+(over|under)\s+([\d.]+)", lab, re.I)
        if not t:
            return None
        team, side, line = t.group(1), t.group(2).lower(), float(t.group(3))
        part = next((x for x in re.split(r"\s+-\s+", sc) if x.startswith(team)), None)
        v = re.search(r"(-?\d+)\s*$", part or "")
        if not v:
            return None
        total = int(v.group(1))
    if total > line:
        return f"already over ({total}, line {line:g})" if side == "over" else f"gone over ({total}, line {line:g})"
    n, mins = F
    c = re.search(r"(\d+):(\d+)\s*-\s*(\d)", live)
    s = re.match(r"^\s*(\d+(?:\.\d+)?)\s*-\s*(\d)", live)
    e = re.search(r"End of (\d)", live, re.I)
    if c:
        el = (int(c.group(3)) - 1) * mins + (mins - (int(c.group(1)) + int(c.group(2)) / 60))
    elif s:
        el = (int(s.group(2)) - 1) * mins + (mins - float(s.group(1)) / 60)
    elif e:
        el = int(e.group(1)) * mins
    elif re.search(r"half", live, re.I):
        el = n * mins / 2
    else:
        return None
    if el <= 0:
        return None
    if el < 0.25 * n * mins:
        return f"{total} so far, line {line:g}, too early to project"
    pace = total / el * n * mins
    good = pace > line if side == "over" else pace < line
    # what is left to happen: points an over still needs, or room an under has
    left = (f", needs {int(line) + 1 - total} more" if side == "over"
            else f", room for {math.ceil(line) - 1 - total} more")
    return f"on pace for {round(pace)} ({total} so far, line {line:g}{left}), " + ("on track" if good else "behind the pace it needs")


def leg_text(L, mark=None):
    """One ladder leg for the review: what, which game, and where it stands --
    "Over 214.5 points (WAS at ATL, 7:00 PM; live Q2 5:12, ATL 55 - WAS 50)"."""
    mark = mark or {"won": "won", "lost": "LOST", "void": "void", "push": "void"}
    st = L.get("status")
    where = [str(L["match"])] if L.get("match") else []
    if st in (None, "open"):
        if L.get("live"):
            bit = f"live {L['live']}" + (f", {L['live_score']}" if L.get("live_score") else "")
            p = pace_text(L)
            if p:
                bit += f", {p}"
            if L.get("so_far") is not None:
                v = L["so_far"]
                bit += f", {int(v) if float(v).is_integer() else v} so far"
                import re
                need = re.match(r"^\s*(\d+(?:\.\d+)?)\+\s*$", str(L.get("line") or ""))
                if need:                    # "2+": reached, or how many more
                    left = float(need.group(1)) - float(v)
                    bit += ", line reached" if left <= 0 else f", needs {int(left) if left.is_integer() else left} more"
                pp = prop_pace(L)
                if pp:
                    bit += f", {pp}"
            where.append(bit)
        else:
            where.append((f"{L['tip']}, " if L.get("tip") else "") + "open")
    else:
        where.append(mark.get(st, st))
    pr = L.get("prop_rec")
    if pr and pr.get("n") and st in (None, "open"):      # a prop leg's own history at a similar chance
        where.append(f"props like it {pr['won']}/{pr['n']}")
    sc = season_flag(L.get("season")) if st in (None, "open") else ""
    if sc:
        where.append(sc)
    return f"{L['label']} ({'; '.join(where)})"


def season_flag(text):
    """A prop leg's season check (ladder.add_season) cut to what stops it, or "" when it passes:
    "season 6/11 -- SHORT, NO CUSHION". 2026-12-10: the review showed the Ladder's Jefferson
    60+ as "props like it 176/237" while his own season was 6/11."""
    import re
    if not text:
        return ""
    flags = re.findall(r" -- ([A-Z][A-Z ]+[A-Z])\b", str(text))
    if not flags:
        return ""
    m = re.search(r"season (\d+/\d+)", str(text))
    return f"season {m.group(1) if m else '?'} -- " + ", ".join(dict.fromkeys(flags))


def now_text(legs):
    """Where the open ticket stands once a leg has settled: "4 of 5 won; the
    ticket now rests on 1 leg, 76% on its stated chance" (stated chances
    taken as independent; a live game's state is not priced in)."""
    done = [L for L in legs if L.get("status") in ("won", "lost", "void", "push")]
    if not done:
        return ""
    won = sum(L.get("status") == "won" for L in done)
    if any(L.get("status") == "lost" for L in done):
        return f"; {won} of {len(legs)} won, a leg lost -- the ticket is lost"
    left = [L for L in legs if L.get("status") in (None, "open")]
    if not left:
        return f"; {won} of {len(legs)} won"
    p = 1.0
    for L in left:
        p *= L.get("p") or 0
    return (f"; {won} of {len(legs)} won, the ticket now rests on {len(left)} leg{'s' if len(left) > 1 else ''},"
            f" {100 * p:.0f}% on {'their' if len(left) > 1 else 'its'} stated chance before play")


def rule_text(day=None):
    """How the next ladder ticket is built, from ladder.py's constants."""
    import ladder
    day = day or dt.date.today().isoformat()
    if day >= ladder.FLEX_FROM:
        return (f"the top Locks paying {ladder.PAY_MIN:g}x-{ladder.PAY_MAX:g}x, leg count {ladder.FLEX_MIN}-{ladder.FLEX_MAX}"
                f" by the best chance of reaching ${ladder.TARGET:,.0f}")
    return f"the top {ladder.FIXED_LEGS} Locks"


_CACHE = None          # set to {} only while main() runs: one ladder report per review


def _report(book=None):
    """ladder.report(book), built once per review run (main) -- it was being
    rebuilt six times, about 5 s of a 25 s review. Outside main(), uncached."""
    import ladder
    if _CACHE is None or book is not None:
        return ladder.report(book)
    if "ladder" not in _CACHE:
        _CACHE["ladder"] = ladder.report()
        try:                                # each prop leg's season check (display only)
            ladder.add_season(_CACHE["ladder"])
        except Exception:
            pass
    return _CACHE["ladder"]


def runs_line(book=None):
    """Every ladder run so far in one line: start, days, peak, and the leg
    that ended it."""
    try:
        import ladder
        R = _report(book)
        H = R.get("history") or []
    except Exception:
        return None
    if not H:
        return None
    S = R.get("skip_props") or {}
    a, w = S.get("all") or [0, 0, None], S.get("without") or [0, 0, None]
    skip = (f" Replayed on every saved card: as ranked {a[0]}/{a[1]} cashed at {a[2]}x, without props"
            f" {w[0]}/{w[1]} at {w[2]}x." if a[1] and w[1] else "")
    return "Ladder runs: " + "; ".join(
        f"{i + 1}) {h['start']}, {h['days']} day{'s' if h['days'] != 1 else ''}, peak ${h['peak']:.2f}"
        + (f", lost on {', '.join(h.get('lost_on') or [])}" if h.get("status") == "lost" else f", {h.get('status')}")
        for i, h in enumerate(H)) + "." + skip


def ladder_line(book=None, today=None):
    """One line on the $1 -> $10k ladder (ladder.py), or None before it starts.
    An open ticket from an earlier day is marked STALE (2026-11-24: with the
    board workflow off, Nov 23's ticket read as "today stakes" with its legs
    "live 3:49 - 1st" from the night before)."""
    try:
        import ladder
        r = _report(book)
    except Exception:
        return None
    if not r.get("runs"):
        return None
    t = r.get("today")
    if r.get("ended"):
        e = r["ended"]
        return (f"Ladder: run {r['runs']} ended (peak ${e['peak']:.2f}, lost on {', '.join(e['lost_on']) or 'a leg'});"
                f" the next ticket starts again at $1 with the 8 AM card ({rule_text()}); best ever ${r['best']:.2f}.")
    mark = {"won": "won", "lost": "LOST", "void": "void", "push": "void"}
    legs = ("; legs: " + ", ".join(leg_text(L, mark) for L in t["legs"])) if t else ""
    legs += now_text(t["legs"]) if t else ""
    return (f"Ladder: run {r['runs']}, bank ${r['bank']:.2f}, {r['streak']} win(s) in a row, best ${r['best']:.2f}"
            + (f"; today stakes ${t['stake']:.2f} at {t['pays']:.2f}x ({100 * t['prob']:.0f}% est.)" if t else "")
            + (f", the best-chance 2x-5x combination ({len(t['legs'])} legs) against {100 * t['vs_top4']['prob']:.0f}%"
               f" at {t['vs_top4']['pays']:.2f}x for the plain top 4" if t and t.get("vs_top4") else "")
            + (f"; without props it would be {t['no_props']['n']} legs at {t['no_props']['pays']:.2f}x"
               f" ({100 * t['no_props']['prob']:.0f}%)" if t and t.get("no_props")
               and any(L.get("kind") == "prop" for L in t.get("legs") or []) else "")
            + f"; {r['wins_needed']} wins to ${r['target']:,.0f}" + legs + "."
            + _ladder_stale(t, today))


def _ladder_stale(t, today=None):
    day = (t or {}).get("day")
    today = today or dt.datetime.now(ET).date().isoformat()
    if not day or day >= today:
        return ""
    return (f" STALE: that open ticket is from {day}, not {today} -- the board has not graded it or built"
            " today's (is the board workflow running?); its leg states above are from the last build.")


BIG_MB = 60     # GitHub refuses any file over 100 MB, and every build then fails


def big_files(root=None, limit_mb=BIG_MB):
    """[(name, MB)] for the bot's data files grown past limit_mb: a warning
    well before the push limit (ledger.json reached 100.09 MB on 2026-10-30
    and stopped the board)."""
    root = root or os.path.join(HERE, "..")
    out = []
    for name in sorted(os.listdir(root)):
        if name.endswith(".json"):
            mb = os.path.getsize(os.path.join(root, name)) / 1e6
            if mb > limit_mb:
                out.append((name, round(mb, 1)))
    return out


GRADER_HOURS = 2.0


HEAVY = -2500


def heavy_props_line(props):
    """Props priced HEAVY or shorter: record vs stated chance by date half.
    2026-11-24: the board caps every prop at ~87% (props_ledger.cap), but these
    went 180/196 (91.8%) then 162/168 (96.4%) vs ~87% stated split at Nov 4 (z about +1.8 /
    +3.6) -- understated, past the bar in one half only, so the cap stays and
    this line watches it."""
    rows = []
    for e in (props or {}).values():
        if not isinstance(e, dict) or e.get("status") not in ("won", "lost") or not e.get("p"):
            continue
        try:
            v = float(str(e.get("price")).replace("+", ""))
        except (TypeError, ValueError):
            continue
        if v <= HEAVY:
            rows.append(e)
    if len(rows) < 40:
        return None
    rows.sort(key=lambda e: e.get("date") or "")
    H = [rows[:len(rows) // 2], rows[len(rows) // 2:]]
    bits = []
    for h in H:
        w = sum(e["status"] == "won" for e in h)
        p = sum(e["p"] for e in h)
        sd = (sum(e["p"] * (1 - e["p"]) for e in h)) ** 0.5 or 1
        bits.append(f"{w}/{len(h)} ({100 * w / len(h):.1f}% vs {100 * p / len(h):.1f}% stated, z {(w - p) / sd:+.1f})")
    return (f"Props priced {HEAVY} or shorter, by half: " + " then ".join(bits)
            + " -- the board's ~87% cap understates them; on watch, cap unchanged until both halves pass z 2.8.")


def preview_losses_line(preview_fn=None):
    """While the grader is stale: what the board's own grader would settle now
    (tools/grade_preview.py, nothing saved), every would-be loss with its score
    and diagnosis -- so the "why it lost" log keeps going while the board is off."""
    try:
        import grade_preview as GP
        S = (preview_fn or GP.preview)()
    except Exception:
        return None
    if not S:
        return None
    lost = [GP.line(k, e) for k, e in S if e.get("status") == "lost"]
    return ("Not yet graded by the board, from ESPN: " + GP.summary(S)
            + "; by day played: " + GP.by_day(S)
            + "".join("\n- " + x for x in lost))


def grader_stale_line(now=None, last_fn=None, oldest_fn=None):
    """STALE GRADER when the board's last "Grade the ledger" commit is more
    than GRADER_HOURS old. 2026-11-24: every GitHub workflow was switched off
    at 8 PM ET; nothing graded for six hours and the review said nothing,
    because STUCK only fires a week after a game."""
    import subprocess
    import time
    now = now if now is not None else time.time()
    if last_fn is None:
        def last_fn():
            out = subprocess.run(["git", "log", "-1", "--grep=Grade the ledger", "--format=%ct"],
                                 cwd=ROOT, capture_output=True, text=True, timeout=30).stdout.strip()
            return int(out) if out.isdigit() else None
    try:
        last = last_fn()
    except Exception:
        return None
    if last is None:
        # 2026-11-24: in a shallow clone the last grade fell out of the fetched
        # history after a day of commits; the oldest fetched commit still bounds
        # how long ago it was
        if oldest_fn is None:
            def oldest_fn():
                out = subprocess.run(["git", "log", "--reverse", "--format=%ct"], cwd=ROOT, capture_output=True,
                                     text=True, timeout=30).stdout.split()
                return int(out[0]) if out and out[0].isdigit() else None
        try:
            oldest = oldest_fn()
        except Exception:
            oldest = None
        if oldest is not None and (now - oldest) / 3600 > GRADER_HOURS:
            return (f"STALE GRADER: the board has not graded in the fetched history (over {(now - oldest) / 3600:.1f} "
                    "hours) -- check that the board workflow is enabled and its runs succeed (GitHub Actions).")
        return "STALE GRADER: no 'Grade the ledger' commit in the fetched history -- is the board workflow running?"
    hours = (now - last) / 3600
    if hours <= GRADER_HOURS:
        return None
    return (f"STALE GRADER: the board last graded {hours:.1f} hours ago -- check that the board workflow "
            f"is enabled and its runs succeed (GitHub Actions).")


def stuck(ledger, props, locks, lottery, today):
    """Records still open a week after their game: by then every grader has
    settled or voided them, so anything left means grading broke somewhere
    (2026-10-18: a UFC prop waited on a result line ESPN never posted)."""
    def old(d, n=None):
        try:
            return (today - dt.date.fromisoformat(str(d)[:10])).days >= (n or STUCK_DAYS)
        except ValueError:
            return False
    out = [("picks", k) for k, e in ledger.items()
           if e.get("status") == "open" and old(e.get("played") or e.get("date") or "", PICK_STUCK_DAYS)]
    # a prop reopened for one more try counts from its retry (date_retry)
    out += [("props", k) for k, e in props.items() if e.get("status") == "open"
            and old(e.get("date_retry") or e.get("date") or "")]
    for name, book in (("locks", locks), ("safe locks", load("safe_locks.json", {"legs": {}}))):
        out += [(name, k) for k, e in (book.get("legs") or {}).items()
                if e.get("status") == "open" and old(e.get("date") or "")]
    for d, v in (lottery.get("days") or {}).items():
        out += [("lottery", f'{d} {L.get("label")}') for t in v.get("tickets") or []
                for L in t["legs"] if L.get("status") == "open" and old(d)]
    return out


def audit(graded, props, locks):
    """Running checks on every split that can drift: each line is hit vs
    stated, flagged when it trails by more than two standard errors."""
    out = []

    def line(name, rs, p_of, won_of):
        rs = [r for r in rs if p_of(r) is not None]
        if len(rs) < 10:
            return
        n = len(rs)
        hit = sum(won_of(r) for r in rs) / n
        said = sum(p_of(r) for r in rs) / n
        se = math.sqrt(max(said * (1 - said), 1e-6) / n)
        flag = " <- trailing" if hit < said - 2 * se else ""
        # both date halves, so a short slump reads apart from a split that is
        # short throughout
        # value bets carry `start` (an ISO time), not `date`: read either, or
        # their TRAILING line never showed which half the shortfall is in
        day = lambda r: r.get("date") or str(r.get("start") or "")[:10] or None
        ds = sorted({day(r) for r in rs if day(r)})
        halves = None
        if len(ds) >= 2:
            mid = ds[len(ds) // 2]
            halves = []
            for h in (False, True):
                X = [r for r in rs if day(r) and (day(r) >= mid) == h]
                if X:
                    halves.append([sum(won_of(r) for r in X), len(X), round(100 * sum(p_of(r) for r in X) / len(X), 1)])
        out.append(dict(name=name, n=n, hit=round(100 * hit, 1), said=round(100 * said, 1),
                        flag=bool(flag), halves=halves))

    tennis = [e for e in graded if e.get("league") in ("atp", "wta")]
    for src, f in (("Kalshi-priced", lambda e: "Kalshi" in (e.get("why") or "")),
                   ("no market", lambda e: "no market" in (e.get("why") or ""))):
        line(f"tennis {src}", [e for e in tennis if f(e)], lambda e: (e.get("conf") or 0) / 100,
             lambda e: e["status"] == "won")
    # only markets still offered: a market already taken off (soccer shots)
    # is a closed case, and a permanent alarm for it would hide new ones
    import props_ledger as _pl
    # props stated before the ceiling (props_ledger.CAP_SINCE) are a closed
    # case too: the alarm tests the rule now in force, not the one replaced
    pg = [e for e in props.values() if isinstance(e, dict) and e.get("status") in ("won", "lost")
          and _pl.offered(e.get("league"), e.get("market") or "")
          and (e.get("date") or "") >= _pl.CAP_SINCE]
    for key in sorted({(e["league"], e["market"]) for e in pg}):
        rs_k = [e for e in pg if (e["league"], e["market"]) == key]
        # Dec 8 audit B: UFC "Goes the distance" was only ever the "No" side; without the side the
        # alarm read as a verdict on the "Yes" plays the UFC research makes
        sides = {str(e.get("line")) for e in rs_k}
        tag = f" ({sides.pop()} side only)" if len(sides) == 1 and next(iter(sides)) in ("Yes", "No") else ""
        line(f"props {key[0]} {key[1]}{tag}", rs_k, lambda e: e.get("p"), lambda e: e["status"] == "won")
    lg = [v for v in (locks.get("legs") or {}).values() if v.get("status") in ("won", "lost")
          and not (v.get("kind") == "prop" and (v.get("date") or "") < _pl.CAP_SINCE)]
    kinds = {}
    for v in lg:
        t = (v.get("spec") or {}).get("t") or ""
        k = "prop" if v.get("kind") == "prop" else "under" if "under" in t else "over" if "over" in t else "side"
        kinds.setdefault(f'locks {v.get("league")} {k}', []).append(v)
    for k, vs in sorted(kinds.items()):
        line(k, vs, lambda v: v.get("p"), lambda v: v["status"] == "won")
    # every other product with a stated (or sportsbook-fair) chance, so no
    # card can drift unseen: Safe Locks by league and kind, the daily calls,
    # Prop Locks, value bets and the Kalshi maker bids that would have filled
    def _load(name):
        try:
            with open(os.path.join(HERE, "..", name)) as fh:
                return json.load(fh)
        except (OSError, ValueError):
            return {}
    safe = {}
    for v in (_load("safe_locks.json").get("legs") or {}).values():
        if v.get("status") not in ("won", "lost"):
            continue
        if v.get("kind") == "prop" and (v.get("date") or "") < _pl.CAP_SINCE:
            continue
        t = (v.get("spec") or {}).get("t") or ""
        k = "prop" if v.get("kind") == "prop" else "under" if "under" in t else "over" if "over" in t else "side"
        safe.setdefault(f'safe locks {v.get("league")} {k}', []).append(v)
    for k, vs in sorted(safe.items()):
        line(k, vs, lambda v: v.get("p"), lambda v: v["status"] == "won")
    line("daily calls", [e for e in graded if e.get("call") and not e.get("call_pulled")],
         lambda e: (e.get("call_conf") or e.get("conf") or 0) / 100, lambda e: e["status"] == "won")
    line("prop locks", [e for e in props.values() if isinstance(e, dict) and e.get("prop_lock")
                        and e.get("status") in ("won", "lost")],
         lambda e: e.get("p"), lambda e: e["status"] == "won")
    line("value bets", [f for f in (_load("value.json").get("finds") or {}).values()
                        if f.get("kind") == "value" and f.get("status") in ("won", "lost")],
         lambda f: f.get("fair"), lambda f: f["status"] == "won")
    line("kalshi maker bids (filled)", [b for b in (_load("maker.json").get("bids") or {}).values()
                                         if b.get("status") == "graded" and b.get("fill") in ("strict", "queue")],
         lambda b: b.get("fair"), lambda b: bool(b.get("won")))
    return out


def _date_split(g):
    """Older / newer halves on a date boundary, so one day's games never sit
    on both sides."""
    h = len(g) // 2
    if not g:
        return [], []
    d = day_of(g[h]) or ""
    k = next((i for i, e in enumerate(g) if (day_of(e) or "") >= d), h)
    return g[:k], g[k:]


def holdout(graded):
    """The strong-call record the board shows, tested honestly: cut-offs
    fitted on the older half by date, scored on the newer half's picks AS
    PUBLISHED -- the side and chance actually shown, no re-scoring. Until
    2026-10-18 this re-scored old picks as the market favourite (flipping
    104 results in the newer half), which measured a different policy; that
    simulation is kept apart under `simulated`. Each row counts a pick;
    `days` says how many separate days they came from."""
    g = sorted(graded, key=lambda e: day_of(e) or "")
    old, new = _date_split(g)
    if len(old) < 100 or not new:
        return None
    cuts, _ = fit_calls(old)
    strong = alln = sw = aw = 0
    days = set()
    for e in new:
        x = published(e)
        if not x:
            continue
        alln += 1
        aw += x[1]
        c = cuts.get(call_group(e["league"]))
        if c is not None and x[0] >= c:
            strong += 1
            sw += x[1]
            days.add(day_of(e))
    if not strong:
        return None
    sim = [chance_and_result(e) for e in new]
    sim = [x for x in sim if x]
    return dict(n=strong, hit=round(100 * sw / strong, 1), all_n=alln, days=len(days),
                all_hit=round(100 * aw / alln, 1), since=day_of(new[0]), until=day_of(new[-1]),
                basis="as published",
                simulated=dict(what="old picks re-scored as the market favourite", n=len(sim),
                               hit=round(100 * sum(w for _, w in sim) / len(sim), 1) if sim else None))


def clv(rs):
    """Closing line value: how much better the first price was than the
    close, in percentage points of win chance (positive = we beat the close)."""
    xs = []
    for e in rs:
        a, b = implied(e.get("first_price")), implied(e.get("price"))
        if a and b:
            xs.append(100 * (b - a))
    return dict(n=len(xs), avg=round(sum(xs) / len(xs), 2) if xs else None,
                beat=round(100 * sum(x > 0 for x in xs) / len(xs), 1) if xs else None)


def summarize(rs):
    n = len(rs)
    if not n:
        return dict(n=0)
    w = sum(e["status"] == "won" for e in rs)
    pr = [e for e in rs if dec(e.get("price"))]
    roi = (sum((dec(e["price"]) - 1) if e["status"] == "won" else -1 for e in pr) / len(pr) * 100
           if pr else None)
    return dict(n=n, won=w, lost=n - w, hit=round(100 * w / n, 1),
                said=round(sum(e.get("conf") or 0 for e in rs) / n, 1),
                roi=round(roi, 1) if roi is not None else None)


def review_day(day, ledger, locks, lottery, props):
    graded = [e for e in ledger.values() if e.get("status") in ("won", "lost") and record_priced(e)]
    todays = [e for e in graded if day_of(e) == day]
    leagues = defaultdict(list)
    for e in todays:
        leagues[e["league"]].append(e)
    import sys
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    from ledger import loss_tags, day_rarity
    lost_e = sorted((e for e in todays if e["status"] == "lost"), key=lambda e: e.get("settled") or "")
    losses = [dict(league=e["league"], pick=e["pick"] + (" or draw" if e.get("dc") else ""), said=e.get("conf"), price=e.get("price"),
                   match=e.get("matchup"), score=e.get("scores") or {},
                   against_market=e.get("market_agrees") is False, why=e.get("diagnosis") or "",
                   tags=loss_tags(e), like=like_record(ledger, e))
              for e in lost_e]
    # the whole board as one ticket: clean, or broken by its first loss
    n_open = sum(1 for e in ledger.values() if record_priced(e) and e.get("status") == "open"
                 and (e.get("date") or "") == day)
    sweep = dict(won=sum(e["status"] == "won" for e in todays), lost=len(lost_e), open=n_open,
                 broke_on=(f'{lost_e[0]["league"]} {lost_e[0]["pick"]}{" or draw" if lost_e[0].get("dc") else ""} at {lost_e[0].get("conf")}%'
                           if lost_e else None))
    sweep.update(day_rarity(todays))     # losses expected so far, how unusual
    sweep["coin_flips"] = sum((e.get("conf") or 0) < 60 for e in lost_e)   # losses called under 60%
    # Dec 11: the user bets American games only; a board broken by soccer said nothing about them
    am = [e for e in todays if e.get("league") in NOT_SOCCER]
    sweep["american"] = dict(won=sum(e["status"] == "won" for e in am), lost=sum(e["status"] == "lost" for e in am),
                             open=sum(1 for e in ledger.values() if record_priced(e) and e.get("status") == "open"
                                      and (e.get("date") or "") == day and e.get("league") in NOT_SOCCER))
    # the last 14 days, to tell a bad night from a leak
    since = (dt.date.fromisoformat(day) - dt.timedelta(days=14)).isoformat()
    recent = [e for e in graded if since <= day_of(e) <= day and not exhibition(e) and record_priced(e)]
    by_lg = defaultdict(list)
    for e in recent:
        by_lg[e["league"]].append(e)
    leaks = []
    for lg, rs in by_lg.items():
        s = summarize(rs)
        # a leak: 20+ calls hitting 8+ points under what they claimed
        if s["n"] >= 20 and s["hit"] < s["said"] - 8:
            leaks.append(dict(league=lg, **s))
    # why the last 14 days' losses happened, counted (ledger.loss_tags)
    reasons = defaultdict(int)
    for e in recent:
        if e["status"] == "lost":
            for t in loss_tags(e):
                reasons[t.split(" (")[0]] += 1
    vs_mkt = dict(agree=summarize([e for e in recent if e.get("market_agrees") is True]),
                  against=summarize([e for e in recent if e.get("market_agrees") is False]))

    import sys
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)

    def card(book):
        keys = (book.get("days") or {}).get(day, [])
        legs = [book["legs"][k] for k in keys if k in book.get("legs", {})]
        import locks as _lk
        return dict(plays={k: list(v) for k, v in _lk.plays(legs).items()},
                    n=len(legs), won=sum(L["status"] == "won" for L in legs),
                    lost=[f'{L["label"]} ({L["match"]}) {L.get("score", "")}'.strip()
                          for L in legs if L["status"] == "lost"],
                    open=sum(L["status"] == "open" for L in legs))
    lk_view = card(locks)
    sk_view = card(load("safe_locks.json", {"days": {}, "legs": {}}))
    lt = ((lottery.get("days") or {}).get(day) or {}).get("tickets", [])
    lt_view = [dict(tier=t.get("tier") or "10k", status=t.get("status", "open"),
                    legs=len(t["legs"]), won=sum(L["status"] == "won" for L in t["legs"]),
                    lost=sum(L["status"] == "lost" for L in t["legs"]),
                    killed_by=[L["label"] for L in t["legs"] if L["status"] == "lost"])
               for t in lt]
    pr = [e for e in props.values() if e.get("date") == day and e.get("status") in ("won", "lost")]
    # the ladder-consistency idea, all time: do rungs the main line says are
    # cheap win more often than their price says?
    fair_view = props_fair_view(props)
    pr_view = dict(fair=fair_view, n=len(pr), won=sum(e["status"] == "won" for e in pr),
                   said=round(100 * sum(e.get("p") or 0 for e in pr) / len(pr), 1) if pr else None)
    import sys
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    import calls
    from ledger import _strong
    strong = [e for e in todays if _strong(e)]
    return dict(day=day, picks=summarize(todays), strong=summarize(strong), clv=clv([e for e in todays if e.get("first_price")]),
                picks_by_league={k: summarize(v) for k, v in leagues.items()},
                losses=losses, sweep=sweep, loss_reasons_14d=dict(sorted(reasons.items(), key=lambda x: -x[1])),
                leaks_14d=leaks, vs_market_14d=vs_mkt,
                locks=lk_view, safe_locks=sk_view, lottery=lt_view, props=pr_view)


def like_record(book, e, band=5):
    """ledger.like_record: graded picks like a lost one (same league, same
    bet, within `band` points), or None under 10."""
    import ledger
    return ledger.like_record(book, e, band)


def loss_line(L):
    """One lost pick and why, for the review and the hourly report."""
    sc = L.get("score") or {}
    score = " - ".join(f"{k} {v}" for k, v in sc.items()) if sc else ""
    return (f"- LOST {L['league']} {L['pick']} at {L['said']}%" + (f" ({L['price']})" if L.get("price") else "")
            + (f", {score}" if score else "") + (" (against the market)" if L.get("against_market") else "")
            + f": {L.get('why') or ''}" + (lambda t: f" [{', '.join(t)}]" if t else "")(
                [t for t in L.get("tags") or [] if t not in (L.get("why") or "")])
            + (lambda k: f"; {'soccer ' if k.get('scope') == 'soccer' else ''}picks like it: {k['won']} of {k['n']} ({round(100 * k['won'] / k['n'])}% vs {k['said']}% stated)"
               if k else "")(L.get("like")))


def picks_line(day, root=None, record_fn=None):
    """'Your picks (<day>): ...' -- the legs on the final tickets the user was sent that day, judged one
    by one against their prices (tools/picks_record.py). User, Dec 6: "view as individual picks" and
    "Track it daily". '' when there is no slate folder or nothing has settled."""
    import datetime as dt
    try:
        d = dt.date.fromisoformat(str(day))
        folder = os.path.join(root or os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work",
                              f"slate_{d.strftime('%b').lower()}{d.day:02d}")
        if not os.path.isdir(folder):
            return ""
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import picks_record as PR
        rows = (record_fn or PR.record)(folder)
        if not rows:
            return ""
        lost = [lab for lab, _, res in rows if res == "lost"]
        return (f"Your picks ({day}): {PR.summary(rows)}"
                + (f"; lost: {'; '.join(lost)}" if lost else ""))
    except Exception as e:                        # a dead feed must not stop the review
        return f"Your picks ({day}): not read ({type(e).__name__})"


def yesterday_line(y):
    """Yesterday's board in one line, with the losses its chances expected."""
    ys = y.get("sweep") or {}
    return (f"Yesterday ({y['day']}): board {ys.get('won', 0)}-{ys.get('lost', 0)}"
            # 2026-11-24: with the grader off, "board 7-5" read as the day's result
            # while 41 of its picks were still ungraded
            + (f" so far, {ys['open']} still ungraded" if ys.get("open") else "")
            + (f", sweep broken by {ys['broke_on']}" if ys.get("broke_on") else ", clean sweep" if ys.get("won") else "")
            + (f"; {ys['expected_losses']:g} losses expected, {ys.get('lost', 0)} came in"
               f" ({pct_text(ys['as_bad_pct'])} chance of that many or more)"
               if ys.get("expected_losses") is not None and ys.get("lost") else "")
            + (f" -- an unusually good day: only {pct_text(ys['as_good_pct'])} of days go this well"
               if ys.get("as_good_pct") is not None and ys["as_good_pct"] < 10 and (ys.get("won") or 0) + (ys.get("lost") or 0) >= 10
               else "") + (tickets_text(y["day"]) if y.get("tickets") else "") + ".")


def tickets_text(day, ladder_days=None, ten_days=None, alt_days=None):
    """'; tickets: ladder lost, 10-leg cashed, 2x every-game lost' for one
    graded day -- the three ways to play the card side by side, from the
    same replays the review already uses. '' when none is graded."""
    try:
        import locks
        import ten_leg
        if ladder_days is None:
            import ladder
            ladder_days = {e["day"]: e["result"] for r in ladder.replay() for e in r["days"]}
        if alt_days is None:
            alt_days = ten_leg.to_target_days(locks.SAFE_LEDGER)
        if ten_days is None:
            ten_days = {}
            import ledger
            pool = (locks.load(locks.SAFE_LEDGER).get("pools") or {}).get(day)
            if pool:
                eg = locks.every_game(pool.get("legs"), ledger.load())
                for g in eg:
                    g["_st"], g["status"] = g["status"], "open"
                T = ten_leg.build(eg)
                if T and all(g["_st"] in ("won", "lost", "void") for g in T["legs"]):
                    ten_days[day] = all(g["_st"] != "lost" for g in T["legs"])
    except Exception:
        return ""
    word = lambda v: "cashed" if v is True or v == "won" else "lost" if v is False or v == "lost" else None
    parts = [f"{name} {word(src.get(day))}" for name, src in (("ladder", ladder_days), ("10-leg", ten_days), ("2x every-game", alt_days))
             if word(src.get(day))]
    return ("; tickets: " + ", ".join(parts)) if parts else ""


def pool_props(league, props=None):
    """Every saved prop line in a league, graded: (won, n, stated%) or None.
    The context for a short Locks prop split: Locks take a handful of these,
    so a pool on par says the split is a small-sample slump, a pool short
    says the props themselves are off."""
    if props is None:
        props = load("props.json", {})
    R = [v for v in props.values() if isinstance(v, dict) and v.get("league") == league
         and v.get("status") in ("won", "lost") and v.get("p") is not None]
    if not R:
        return None
    return (sum(v["status"] == "won" for v in R), len(R), round(100 * sum(v["p"] for v in R) / len(R)))


def trailing_line(a, props=None):
    """A trailing split, with its two date halves when known, and for a
    Locks prop split the record of every saved prop line in that league."""
    s = f"TRAILING {a['name']}: {a['hit']}% hit vs {a['said']}% stated on {a['n']}"
    H = a.get("halves") or []
    if len(H) == 2 and all(h[1] for h in H):
        both = all(100 * h[0] / h[1] < h[2] for h in H)
        s += (f" (by half {H[0][0]}/{H[0][1]} then {H[1][0]}/{H[1][1]}, "
              f"{round(100 * H[0][0] / H[0][1])}% / {round(100 * H[1][0] / H[1][1])}% vs {round(H[0][2])}% / {round(H[1][2])}% stated; "
              + ("short in both halves" if both else "short in one half only -- a slump, not yet a pattern") + ")")
    bits = str(a.get("name") or "").split()
    if len(bits) == 3 and bits[0] == "locks" and bits[2] == "prop":
        P = pool_props(bits[1], props)
        if P and P[1] >= 100:
            w, n, said = P
            par = 100 * w / n >= said - 2
            s += (f"; all {n} saved {bits[1].upper()} prop lines {w}/{n} ({round(100 * w / n)}% vs {said}% stated) -- "
                  + ("the pool is on par, so this looks like a small-sample slump on the few Locks take"
                     if par else "the pool is short too"))
    if a.get("name") == "value bets":
        s += value_longshot_clause()
    return s


def value_longshot_clause(finds=None):
    """'; longshots claiming 3%+ (fair under 25%): 0/34 against 4.4 expected
    (README 2026-11-27)' -- where the value-bet shortfall sits. None-safe."""
    if finds is None:
        try:
            finds = (load("value.json", {"finds": {}}).get("finds") or {}).values()
        except Exception:
            return ""
    s = [f for f in finds if f.get("kind") == "value" and f.get("status") in ("won", "lost")
         and (f.get("fair") or 1) < 0.25 and (f.get("ev") or 0) >= 0.03]
    if len(s) < 10:
        return ""
    w = sum(f["status"] == "won" for f in s)
    return (f"; longshots claiming a 3%+ edge (fair under 25%): {w}/{len(s)} against "
            f"{sum(f['fair'] for f in s):.1f} expected (README 2026-11-27, caution)")


def pct_text(x):
    """A small percentage in words: 'under 0.1%' rather than a rounded 0%."""
    return "under 0.1%" if x is not None and x < 0.1 else f"{x:g}%"


def props_fair_view(props):
    """The ladder-consistency idea, all time: graded props that carry the main
    line's fair chance -- won, n, and the average fair, price and stated
    chance. Stated is what the board shows (props_ledger.cap holds heavy props
    down), so it is the honest comparison; fair and price are inputs."""
    fair = [e for e in (props or {}).values() if isinstance(e, dict) and e.get("p_fair")
            and e.get("status") in ("won", "lost")]
    avg = lambda f: round(100 * sum(f(e) for e in fair) / len(fair), 1) if fair else None
    return dict(n=len(fair), won=sum(e["status"] == "won" for e in fair),
                said_fair=avg(lambda e: e["p_fair"]), said_price=avg(lambda e: e.get("imp") or 0),
                said_stated=avg(lambda e: e["p"]) if fair and all(isinstance(e.get("p"), (int, float)) for e in fair) else None)


def props_fair_line(fv):
    """One review line from props_fair_view(); None without graded props."""
    if not (fv or {}).get("n"):
        return None
    return (f"Ladder-consistency props (all time): {fv['won']}/{fv['n']} won "
            f"({100 * fv['won'] / fv['n']:.1f}%) vs {fv['said_fair']}% fair, {fv['said_price']}% price"
            + (f", {fv['said_stated']}% stated on the board (heavy props capped)" if fv.get("said_stated") is not None else "")
            + ".")


def sweep_line(sw):
    """Today's board as one ticket: record, clean or the pick that broke it,
    and once broken how unusual that many losses is from the chances."""
    if not (sw.get("won") or sw.get("lost") or sw.get("open")):
        return None
    return (f"Board sweep: {sw['won']}-{sw['lost']}, {sw['open']} open -- "
            + (f"broken (first loss: {sw['broke_on']})" if sw.get("lost") else "still clean")
            + (f"; {sw['expected_losses']:g} losses expected from the settled picks' chances,"
               f" so {sw['lost']} or more by now had a {pct_text(sw['as_bad_pct'])} chance"
               if sw.get("lost") and sw.get("expected_losses") is not None else "")
            + (f" -- an unusually good day: only {pct_text(sw['as_good_pct'])} of days go this well this far in"
               if sw.get("as_good_pct") is not None and sw["as_good_pct"] < 10 and sw.get("lost") is not None
               and (sw.get("won") or 0) + sw["lost"] >= 10 else "")
            + (f"; {sw['coin_flips']} of the {sw['lost']} were near coin flips (called under 60%),"
               f" {sw['lost'] - sw['coin_flips']} were real misses"
               if sw.get("lost") and sw.get("coin_flips") is not None else "")
            + ("; losses by league: " + ", ".join(f"{k} {v} ({(sw.get('expected_by_league') or {}).get(k, 0):g} expected)"
                                                  for k, v in sw["lost_by_league"].items())
               if sw.get("lost") and sw.get("lost_by_league") else "")
            + _one_sport(sw) + american_clause(sw) + ".")


def american_clause(sw):
    """'; American games 6-0, 3 open (clean)' -- the part of the board the user bets."""
    a = sw.get("american") or {}
    if not (a.get("won") or a.get("lost") or a.get("open")):
        return ""
    return (f"; American games {a.get('won', 0)}-{a.get('lost', 0)}, {a.get('open', 0)} open"
            + (" (clean)" if not a.get("lost") else ""))


def _one_sport(sw, min_lost=4):
    """'; all N losses in soccer' when every loss so far is one sport -- on a
    day like 2026-11-20 (ten soccer favourites down by mid-afternoon) the
    league list alone hides that the American card is untouched."""
    L = sw.get("lost_by_league") or {}
    if (sw.get("lost") or 0) < min_lost or not L:
        return ""
    soccer = all(k not in NOT_SOCCER for k in L)
    if soccer:
        return f"; all {sw['lost']} losses are soccer -- nothing from the American games yet"
    sports = {k for k in L}
    return f"; all {sw['lost']} losses are {next(iter(sports)).upper()}" if len(sports) == 1 else ""


def stuck_line(st, stale=None):
    """The STUCK review line. 2026-11-27: with the workflows off it read
    "grading is broken" for a Kentucky pick whose final ESPN serves fine --
    the grader had simply not run; it now says which it is."""
    why = ("the grader has not run (see STALE GRADER) -- they settle on its next run"
           if stale else "grading is broken")
    return (f"STUCK {len(st)} record(s) open a week after their game -- {why}: "
            + "; ".join(f"{a} {b}" for a, b in st[:5]))


def words(r, fit):
    p = r["picks"]
    out = [f"# Review {r['day']}", ""]
    if p.get("n"):
        out.append(f"Picks {p['won']}-{p['lost']} ({p['hit']}% vs {p['said']}% claimed"
                   + (f", ROI {p['roi']:+}%" if p.get("roi") is not None else "") + ").")
    else:
        out.append("No picks settled yet.")
    if r.get("ladder"):
        out.append(r["ladder"])
    if r.get("runs"):
        out.append(r["runs"])
    if r.get("cautions"):
        out.append(r["cautions"])
    if r.get("cold"):
        out.append(r["cold"])
    if r.get("prereg"):
        out.append(r["prereg"])
    if r.get("prereg_more"):
        out.append(r["prereg_more"])
    if r.get("value_prereg"):
        out.append(r["value_prereg"])
    if r.get("nhl_dog_prereg"):
        out.append(r["nhl_dog_prereg"])
    if r.get("prop_fair"):
        out.append(r["prop_fair"])
    if r.get("dc_side"):
        out.append(r["dc_side"])
    if r.get("nhl_b2b"):
        out.append(r["nhl_b2b"])
    if r.get("draws"):
        out.append(r["draws"])
    if r.get("lock_types"):
        out.append(r["lock_types"])
    if r.get("lock_leagues"):
        out.append(r["lock_leagues"])
    if r.get("lock_league_types"):
        out.append(r["lock_league_types"])
    if r.get("lock_soccer"):
        out.append(r["lock_soccer"])
    if r.get("lock_total_sides"):
        out.append(r["lock_total_sides"])
    if r.get("prop_locks"):
        out.append(r["prop_locks"])
    if r.get("nfl_pool_bands"):
        out.append(r["nfl_pool_bands"])
    if r.get("lock_prop_markets"):
        out.append(r["lock_prop_markets"])
    if r.get("every_game_types"):
        out.append(r["every_game_types"])
    if r.get("priced_calibration"):
        out.append(r["priced_calibration"])
    if r.get("national"):
        out.append(r["national"])
    if r.get("coin_flips"):
        out.append(r["coin_flips"])
    if r.get("price_moves"):
        out.append(r["price_moves"])
    if r.get("pool_overall"):
        out.append(r["pool_overall"])
    if r.get("ten_leg"):
        out.append(r["ten_leg"])
    if r.get("ladder_alt"):
        out.append(r["ladder_alt"])
    if r.get("ladder_alt15"):
        out.append(r["ladder_alt15"])
    if r.get("board_roi"):
        out.append(r["board_roi"])
    if r.get("research_picks"):
        out.append(r["research_picks"])
    if r.get("user_tickets"):
        out.append(r["user_tickets"])
    if r.get("both_sides"):
        out.append(r["both_sides"])
    if r.get("dc_moves"):
        out.append(r["dc_moves"])
    if r.get("switched"):
        out.append(r["switched"])
    if r.get("dc_bands"):
        out.append(r["dc_bands"])
    if r.get("board_leagues"):
        out.append(r["board_leagues"])
    if r.get("board_bands"):
        out.append(r["board_bands"])
    if r.get("soccer_weekdays"):
        out.append(r["soccer_weekdays"])
    if r.get("soccer_sides"):
        out.append(r["soccer_sides"])
    if r.get("ladder_types"):
        out.append(r["ladder_types"])
    if r.get("ladder_misses"):
        out.append(r["ladder_misses"])
    if r.get("eg_bands"):
        out.append(r["eg_bands"])
    if r.get("ticket_sizes"):
        out.append(r["ticket_sizes"])
    if r.get("value_bands"):
        out.append(r["value_bands"])
    if r.get("value_leagues"):
        out.append(r["value_leagues"])
    if r.get("value_edges"):
        out.append(r["value_edges"])
    if r.get("td_calibration"):
        out.append(r["td_calibration"])
    if r.get("home_away"):
        out.append(r["home_away"])
    if r.get("ladder_pool"):
        out.append(r["ladder_pool"])
    if r.get("inj_study"):
        out.append(r["inj_study"])
    if r.get("lessons"):
        out.append(r["lessons"])
    if r.get("teams"):
        out.append(r["teams"])
    if r.get("hi_sweep"):
        out.append(r["hi_sweep"])
    if r.get("b2b"):
        out.append(r["b2b"])
    if r.get("roster"):
        out.append(r["roster"])
    if r.get("injury"):
        out.append(r["injury"])
    if r.get("injury_ctx"):
        out.append(r["injury_ctx"])
    if r.get("ufc"):
        out.append(r["ufc"])
    if r.get("ufc_next"):
        out.append(r["ufc_next"])
    if r.get("card_missing"):
        out.append(r["card_missing"])
    for name, mb in r.get("big_files") or []:
        out.append(f"BIG FILE {name} is {mb} MB -- GitHub refuses files over 100 MB and the board stops; trim it")
    if r.get("grader_stale"):
        out.append(r["grader_stale"])
    if r.get("grader_preview"):
        out.append(r["grader_preview"])
    if r.get("heavy_props"):
        out.append(r["heavy_props"])
    st = r.get("stuck") or []
    if st:
        out.append(stuck_line(st, r.get("grader_stale")))
    for a in [a for a in (r.get("audit") or []) if a["flag"]]:
        out.append(trailing_line(a))
    sc = r.get("strong") or {}
    if sc.get("n"):
        out.append(f"Strong calls {sc['won']}-{sc['lost']} ({sc['hit']}% vs {sc['said']}% claimed).")
    c = r.get("clv") or {}
    if c.get("n"):
        out.append(f"Closing line value: {c['avg']:+} points on {c['n']} picks; beat the close on {c['beat']}%.")
    sl = sweep_line(r.get("sweep") or {})
    if sl:
        out.append(sl)
    for L in r["losses"]:
        out.append(loss_line(L))
    rs = r.get("loss_reasons_14d") or {}
    if rs:
        out.append("Why picks lost (14 days): " + ", ".join(f"{k} {v}" for k, v in rs.items()) + ".")
    ow = owed_line()
    if ow:
        out.append(ow)
    y = r.get("yesterday") or {}
    if y.get("day"):
        out.append(yesterday_line(dict(y, tickets=True)))
        pl = picks_line(y["day"])
        if pl:
            out.append(pl)
        for L in y.get("losses") or []:
            out.append(loss_line(L))
    for k in r["leaks_14d"]:
        out.append(f"LEAK {k['league']}: {k['hit']}% hit vs {k['said']}% claimed on {k['n']} calls (14 days)")
    a, b = r["vs_market_14d"]["agree"], r["vs_market_14d"]["against"]
    if a.get("n") and b.get("n"):
        out.append(f"With the market {a['hit']}% ({a['n']}); against it {b['hit']}% ({b['n']}).")
    def named(v):
        tags = (("winners", "Winners parlay"), ("best", "Best play"))
        return "".join(f"; {t} top {v['plays'][k][0]} ({round(100 * v['plays'][k][1])}%) {v['plays'][k][2]}"
                       for k, t in tags if k in (v.get("plays") or {}))
    lk = r["locks"]
    if lk["n"]:
        out.append(f"Locks {lk['won']}/{lk['n']} won, {lk['open']} open" + named(lk)
                   + ("; lost: " + "; ".join(lk["lost"]) if lk["lost"] else "") + ".")
    sk = r.get("safe_locks") or {}
    if sk.get("n"):
        out.append(f"Safe Locks {sk['won']}/{sk['n']} won, {sk['open']} open" + named(sk)
                   + ("; lost: " + "; ".join(sk["lost"]) if sk["lost"] else "") + ".")
    for t in r["lottery"]:
        out.append(f"Lottery {t['tier']}: {t['status']} ({t['won']}/{t['legs']} legs won"
                   + (", killed by " + ", ".join(t["killed_by"]) if t["killed_by"] else "") + ")")
    fv = (r["props"] or {}).get("fair") or {}
    if fv.get("n"):
        out.append(props_fair_line(fv))
    if r["props"]["n"]:
        out.append(f"Props {r['props']['won']}/{r['props']['n']} vs {r['props']['said']}% claimed.")
    out.append("")
    if r.get("calls"):
        out.append("Strong-call cut-offs (frozen; under them a call is a close call): "
                   + (", ".join(f"{k} {v['cutoff']:.1%} -> {v['hit']}% on {v['calls']} "
                                f"(Wilson {v['wilson95'][0]}-{v['wilson95'][1]}, {v['window'][0]}..{v['window'][1]})"
                                for k, v in sorted(r["calls"].items()) if v.get("cutoff") is not None)
                      or "none qualified"))
    out.append("Weights for tomorrow (model's share vs the price): "
               + ", ".join(f"{k} {v['weight']:.2f} (n={v['n']})" for k, v in sorted(fit.items())))
    return "\n".join(out) + "\n"


def owed_line(legs_path=None, lessons_path=None):
    """'POST-MORTEM OWED: 12-18 Moussa Diabate: 6+ Rebounds; ...' for lost sent-ticket legs with no LESSONS
    post-mortem (leg_log.no_postmortem), else ''. Dec 19 hourly: the hourly pass's step 0b was a by-hand check."""
    try:
        import leg_log
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        rows = json.load(open(legs_path or os.path.join(here, "data", "script_legs.json")))
        owed = leg_log.no_postmortem(rows, open(lessons_path or os.path.join(here, "LESSONS.md")).read())
    except Exception:
        return ""
    return ("POST-MORTEM OWED: " + "; ".join(owed)) if owed else ""


def main():
    global _CACHE
    _CACHE = {}
    try:
        return _main()
    finally:
        _CACHE = None


def _main():
    ledger = load("ledger.json", {})
    locks = load("locks.json", {"days": {}, "legs": {}})
    lottery = load("lottery.json", {"days": {}})
    props = load("props.json", {})
    os.makedirs(OUT, exist_ok=True)
    log_path = os.path.join(OUT, "log.json")
    try:
        with open(log_path) as fh:
            log = json.load(fh)
    except (OSError, ValueError):
        log = {}
    today = dt.datetime.now(ET).date()
    # today (games still finishing) and yesterday (late games settle overnight)
    for d in (today - dt.timedelta(days=1), today):
        log[d.isoformat()] = review_day(d.isoformat(), ledger, locks, lottery, props)
    # Fits learn from real games only. Exhibition games were picked until
    # 2026-10-15 (all 55 graded NBA picks were preseason: 47.3% vs 68.5%
    # claimed), and letting them set the NBA weight and cut-off would carry
    # starters-resting noise into the regular season.
    graded = [e for e in ledger.values() if e.get("status") in ("won", "lost")
              and not exhibition(e) and record_priced(e)]
    weights, detail = refit(graded)
    # a league with no fit of its own (NBA in its first week, college
    # basketball before November) takes what the fitted leagues chose,
    # weighted by their games -- not a guess. On 2026-10-17 that was 0.09
    # against the hand-set 0.20.
    nw = [(v["weight"], v["n"]) for v in detail.values() if v.get("weight") is not None and v.get("n")]
    w_def = round(sum(w * n for w, n in nw) / sum(n for _, n in nw), 3) if nw else W_DEFAULT
    with open(os.path.join(OUT, "anchor_weights.json"), "w") as fh:
        json.dump(dict(updated=dt.datetime.now(ET).isoformat(timespec="minutes"),
                       default=w_def, weights=weights, detail=detail), fh, indent=1,
                  sort_keys=True)
    log[today.isoformat()]["weights"] = detail
    # strong-call cut-offs: frozen for FREEZE_DAYS, never refitted daily
    cpath = os.path.join(OUT, "call_min.json")
    cfg = frozen_cutoffs(graded, today, cpath)
    with open(cpath, "w") as fh:
        json.dump(cfg, fh, indent=1, sort_keys=True)
    log[today.isoformat()]["calls"] = cfg["detail"]
    log[today.isoformat()]["audit"] = audit(graded, props, locks)
    log[today.isoformat()]["stuck"] = stuck(ledger, props, locks, lottery, today)
    log[today.isoformat()]["grader_stale"] = grader_stale_line()
    log[today.isoformat()]["heavy_props"] = heavy_props_line(props)
    log[today.isoformat()]["grader_preview"] = (preview_losses_line()
                                                if log[today.isoformat()]["grader_stale"] else None)
    log[today.isoformat()]["big_files"] = big_files()
    log[today.isoformat()]["ladder"] = ladder_line()
    log[today.isoformat()]["runs"] = runs_line()
    log[today.isoformat()]["cautions"] = caution_line()
    log[today.isoformat()]["cold"] = form_line()
    log[today.isoformat()]["prereg"] = prereg_line()
    log[today.isoformat()]["prereg_more"] = prereg_more_line()
    log[today.isoformat()]["value_prereg"] = value_prereg_line()
    log[today.isoformat()]["board_roi"] = board_roi_line(ledger)
    log[today.isoformat()]["research_picks"] = research_picks_line()
    log[today.isoformat()]["user_tickets"] = user_tickets_line()
    log[today.isoformat()]["both_sides"] = both_sides_line()
    log[today.isoformat()]["nhl_dog_prereg"] = nhl_dog_prereg_line()
    log[today.isoformat()]["prop_fair"] = prop_fair_line()
    log[today.isoformat()]["dc_side"] = dc_side_line(ledger)
    log[today.isoformat()]["nhl_b2b"] = nhl_b2b_line(today, ledger=ledger)
    log[today.isoformat()]["draws"] = draw_rate_line(ledger)
    log[today.isoformat()]["lock_types"] = locks_type_line()
    log[today.isoformat()]["lock_league_types"] = locks_league_type_line()
    log[today.isoformat()]["lock_soccer"] = locks_soccer_line()
    log[today.isoformat()]["lock_total_sides"] = locks_total_side_line()
    log[today.isoformat()]["prop_locks"] = prop_locks_line()
    log[today.isoformat()]["nfl_pool_bands"] = nfl_pool_band_line()
    log[today.isoformat()]["lock_leagues"] = locks_league_line()
    log[today.isoformat()]["lock_prop_markets"] = locks_prop_market_line()
    log[today.isoformat()]["priced_calibration"] = priced_calibration_line()
    log[today.isoformat()]["national"] = national_line()
    log[today.isoformat()]["coin_flips"] = coin_flip_line(ledger)
    log[today.isoformat()]["price_moves"] = price_move_line(ledger)
    log[today.isoformat()]["dc_moves"] = dc_move_line(ledger)
    log[today.isoformat()]["switched"] = switched_line(ledger)
    log[today.isoformat()]["dc_bands"] = dc_band_line(ledger)
    log[today.isoformat()]["board_leagues"] = board_league_line(ledger)
    log[today.isoformat()]["board_bands"] = board_band_line(ledger)
    log[today.isoformat()]["soccer_weekdays"] = soccer_weekday_line(ledger)
    log[today.isoformat()]["soccer_sides"] = soccer_side_line(ledger)
    log[today.isoformat()]["value_bands"] = value_band_line()
    log[today.isoformat()]["value_leagues"] = value_league_line()
    log[today.isoformat()]["value_edges"] = value_edge_line()
    log[today.isoformat()]["td_calibration"] = td_calibration_line()
    try:
        log[today.isoformat()]["ladder_alt"] = ladder_alt_line()
    except Exception as e:                                  # a broken pool or ladder file must not stop the review
        log[today.isoformat()]["ladder_alt"] = f"Ladder vs every-game: unavailable ({type(e).__name__})."
    try:
        # the 1.5x version led the overnight lab (11/14 vs 6.7 expected; README 2026-11-23)
        log[today.isoformat()]["ladder_alt15"] = ladder_alt_line(target=1.5)
    except Exception as e:
        log[today.isoformat()]["ladder_alt15"] = f"Ladder vs every-game to 1.5x: unavailable ({type(e).__name__})."
    try:
        log[today.isoformat()]["ladder_misses"] = ladder_misses_line()
    except Exception as e:                                  # a broken ladder file must not stop the review
        log[today.isoformat()]["ladder_misses"] = f"Ladder misses: unavailable ({type(e).__name__})."
    try:
        log[today.isoformat()]["ladder_types"] = ladder_type_line()
    except Exception as e:                                  # a broken ladder file must not stop the review
        log[today.isoformat()]["ladder_types"] = f"Ladder legs by type: unavailable ({type(e).__name__})."
    try:
        log[today.isoformat()]["eg_bands"] = every_game_band_line()
    except Exception as e:                                  # a broken pool file must not stop the review
        log[today.isoformat()]["eg_bands"] = f"Every game by chance: unavailable ({type(e).__name__})."
    try:
        log[today.isoformat()]["ticket_sizes"] = ticket_size_line()
    except Exception as e:                                  # a broken pool file must not stop the review
        log[today.isoformat()]["ticket_sizes"] = f"Ticket size: unavailable ({type(e).__name__})."
    try:
        log[today.isoformat()]["ten_leg"] = ten_leg_line()
    except Exception as e:                                  # a broken pool file must not stop the review
        log[today.isoformat()]["ten_leg"] = f"Daily 10-leg: unavailable ({type(e).__name__})."
    try:
        log[today.isoformat()]["pool_overall"] = pool_overall_line()
    except Exception as e:                                  # a broken pool file must not stop the review
        log[today.isoformat()]["pool_overall"] = f"Pool game lines: unavailable ({type(e).__name__})."
    log[today.isoformat()]["home_away"] = home_away_line()
    try:
        log[today.isoformat()]["ladder_pool"] = ladder_pool_line()
    except Exception as e:                                  # a broken pool file must not stop the review
        log[today.isoformat()]["ladder_pool"] = f"Ladder leg types: unavailable ({type(e).__name__})."
    try:
        log[today.isoformat()]["every_game_types"] = every_game_type_line()
    except Exception as e:                                  # a broken pool file must not stop the review
        log[today.isoformat()]["every_game_types"] = f"Every game's safest line by bet type: unavailable ({type(e).__name__})."
    log[today.isoformat()]["inj_study"] = injury_study_line(ledger)
    log[today.isoformat()]["lessons"] = lessons_line(ledger)
    log[today.isoformat()]["teams"] = team_line(ledger)
    log[today.isoformat()]["hi_sweep"] = hi_sweep_line(ledger, today)
    log[today.isoformat()]["b2b"] = b2b_line(ledger)
    try:                                  # ladder prop players on today's rosters and injury report
        import injuries as _injm
        _legs = with_teams(((_report().get("today") or {}).get("legs")) or [])
        _teams = _injm.fetch()            # one fetch for both injury lines
    except Exception:
        _legs, _teams = [], {}
    _bad = roster_check(_legs) if _legs else []
    log[today.isoformat()]["roster"] = (("ROSTER CHECK: not on either team's current roster -- check before betting: "
                                         + ", ".join(_bad) + ".") if _bad else None)
    _inj = injury_check(_legs, _teams) if _legs else []
    log[today.isoformat()]["injury"] = (("INJURY CHECK on today's ladder: " + "; ".join(_inj)
                                         + " -- check the status before betting.") if _inj else None)
    log[today.isoformat()]["injury_ctx"] = injury_context(_legs, _teams) if _legs else None
    log[today.isoformat()]["card_missing"] = card_check()
    log[today.isoformat()]["ufc"] = ufc_line(today)
    log[today.isoformat()]["ufc_next"] = ufc_next_line(today)
    yk = (today - dt.timedelta(days=1)).isoformat()
    log[today.isoformat()]["yesterday"] = dict(day=yk, sweep=log[yk].get("sweep"), losses=log[yk].get("losses"))
    with open(log_path, "w") as fh:
        json.dump(log, fh, indent=1, sort_keys=True)
    latest = max(k for k, v in log.items() if v["picks"].get("n") or k == today.isoformat())
    with open(os.path.join(OUT, "latest.md"), "w") as fh:
        fh.write(words(log[latest], detail))
    print(words(log[latest], detail))


if __name__ == "__main__":
    main()
