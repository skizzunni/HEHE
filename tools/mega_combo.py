"""The big many-leg combo, built to cash: every NBA game on a date, each rotation player's lowest-risk
'X+' step (points / rebounds) -- the step he cleared in 10 of his last 10 AND 90%+ of the season --
with Out / Doubtful / Questionable / Day-To-Day players left off.

    python3 tools/mega_combo.py <YYYY-MM-DD> [--min-season 0.9] [--max 10] [--per-game 3] [--save combo_c.json]

Dec 16: the user's 34-leg Kalshi combo lost on Mitchell 20+ (18), Siakam 15+ (14) and Garland 15+ (10).
User: "I need u to create stuff like this but actually win ... go lower on the line". Mitchell 15+,
Siakam 10+ and Garland 10+ all cleared. Legs are the line he clears nearly every night, never his average."""
import concurrent.futures as cf
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prop_hits as P  # noqa: E402

STEPS = {"points": (5, 10, 15, 20, 25, 30), "totalRebounds": (4, 6, 8, 10, 12)}
HIT = 0.92
LABEL = {"points": "points", "totalRebounds": "rebounds"}
SKIP = ("out", "doubtful", "questionable", "day-to-day", "game-time decision", "suspended")


# README 2026-12-17: legs whose season average sat under 4 above the step cleared 20/24 then 20/24 (83%) vs
# 93% at 8+ above -- both halves; a points step needs its average 4+ above it
MIN_CUSHION = {"points": 4, "totalRebounds": 4}   # rebounds: README 2026-12-17 02:55 row


def safe_step(vals, steps, need_last=10, min_season=0.9, last=10, cushion=0):
    """(step, last-10 hits, season hits, games) for the HIGHEST step cleared in need_last of the last
    `last` games and min_season of the season, or None. vals newest first."""
    if len(vals) < max(last, 12):
        return None
    best = None
    for s in steps:
        h10 = sum(v >= s for v in vals[:last])
        hs = sum(v >= s for v in vals)
        if h10 >= need_last and hs / len(vals) >= min_season and sum(vals) / len(vals) - s >= cushion:
            best = (s, h10, hs, len(vals))
    return best


def legs_for_game(gid, min_season=0.9, get=P._get):
    d = get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={gid}")
    hurt = {i["athlete"]["displayName"]: str(i.get("status")).lower()
            for t in d.get("injuries", []) for i in t.get("injuries", [])}
    comp = d["header"]["competitions"][0]
    teams = [(c["team"]["id"], c["team"]["abbreviation"]) for c in comp["competitors"]]
    game = " @ ".join(ab for _, ab in sorted(teams, key=lambda t: t[1] != teams[1][1]))
    people = []
    for tid, ab in teams:
        r = get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{tid}/roster")
        people += [(ab, a["id"], a["displayName"]) for a in r.get("athletes", [])
                   if hurt.get(a["displayName"], "") not in SKIP]

    def one(p):
        ab, pid, name = p
        try:
            log = get(f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{pid}/gamelog")
        except Exception:
            return []
        out = []
        for st, steps in STEPS.items():
            try:
                vals = [v for _, v in P.values(log, st)]
            except KeyError:
                continue
            b = safe_step(vals, steps, min_season=min_season, cushion=MIN_CUSHION.get(st, 0))
            if b and b[0] >= (10 if st == "points" else 6):     # a 5+ points leg adds nothing to a combo
                leg = {"lg": "nba", "id": str(gid), "kind": "prop", "player": name, "team": ab,
                       "market": "Points" if st == "points" else "Rebounds", "line": b[0] - 0.5,
                       "side": "over", "line_text": f"{b[0]}+", "label": f"{name}: {b[0]}+ {LABEL[st].title()}"}
                out.append((b[2] / b[3], f"{name} ({ab}): {b[0]}+ {LABEL[st]} -- last 10: {b[1]}/10, "
                                         f"season {b[2]}/{b[3]}", leg))
        return out
    with cf.ThreadPoolExecutor(12) as ex:
        rows = [x for r in ex.map(one, people) for x in r]
    return game, sorted(rows, key=lambda r: (r[0], r[1]), reverse=True)


PER_GAME = 3


def _reb6(r):
    """README 2026-12-17 08:55: rebounds 6+ legs cleared 32/32 then 46/47 (98-100%) against points 10+ 142/153
    then 145/158 (92-93%), both halves -- they go first when the cap trims the list."""
    leg = r[3] if len(r) > 3 and isinstance(r[3], dict) else {}
    return leg.get("market") == "Rebounds" and leg.get("line") == 5.5


def pick(rows, cap, per=PER_GAME):
    """The top `cap` (rate, line, game) rows by season rate, at most `per` from one game. Dec 16 post-mortem:
    four of the user's five misses came from one low-total game (LAC@CHA 109-86) whose blowout sat the starters."""
    out, n = [], {}
    for r in sorted(rows, key=lambda r: (_reb6(r), r[0], r[1]), reverse=True):
        if n.get(r[2], 0) >= per:
            continue
        n[r[2]] = n.get(r[2], 0) + 1
        out.append(r)
        if len(out) >= cap:
            break
    return out


def kalshi_lines(best):
    """'Tyrese Maxey 10+ points (DAL @ PHI)' per leg, grouped by game -- the form the user taps into Kalshi's
    Combo screen (rule 53: send slip C as a list)."""
    rows = sorted(best, key=lambda r: r[2])
    out = []
    for r in rows:
        leg = r[3] if len(r) > 3 and isinstance(r[3], dict) else {}
        step = int(float(leg.get("line", 0)) + 0.5) if leg.get("line") is not None else None
        what = f"{step}+ {str(leg.get('market', '')).lower()}" if step is not None else r[1]
        out.append(f"{leg.get('player', '?')} {what} ({r[2]})")
    return out


def board_notes(legs):
    """send_gate's opposing-rebounds note on the combo as picked, printed before anything is saved or sent.
    Dec 19 hourly: Dec 18's slip C carried Hartenstein 6+ (OKC) and Diabate 6+ (CHA); both lost."""
    try:
        import send_gate
        return send_gate.opposing_boards_notes(legs)
    except Exception:
        return []


def gate_saved(path, gate=None):
    """Dec 17 hourly: run send_gate on the saved slip C right away (injuries, blowout, low total, 3 a game)
    -- the build used to save it and send without the gate. send_gate knows slip C only by its name."""
    out = []
    if not os.path.basename(path).startswith("combo_c"):
        out.append(f"note: name it combo_c*.json -- send_gate gates slip C by that name ({os.path.basename(path)})")
    if gate is None:
        try:
            import send_gate
            gate = send_gate.gate
        except Exception as e:  # never lose the saved file to a gate import error
            return out + [f"send_gate not run ({e}) -- run it by hand"]
    try:
        flags = gate(path)
    except Exception as e:
        return out + [f"send_gate not run ({e}) -- run it by hand"]
    return out + ([f"send_gate: {f}" for f in flags] or ["send_gate: clears every coded check"])


def drop_flagged(legs, flags):
    """(kept, dropped): legs whose label a send_gate flag names ('kind: <label> -- why'). Dec 21 build: 10 of 22
    saved legs were flagged (one Out, nine blowout) and were taken off by hand into combo_c_v2."""
    named = lambda L: any(f" {L.get('label')} -- " in f" {str(f).split(': ', 1)[-1]}" for f in flags)
    return [L for L in legs if not named(L)], [L for L in legs if named(L)]


def main(argv):
    # Dec 18 hourly: '--help' was read as the date and sent to ESPN (HTTP 400 traceback)
    import re
    if len(argv) < 2 or not re.fullmatch(r"\d{4}-?\d{2}-?\d{2}", argv[1]):
        print(__doc__)
        return 2
    ms = float(argv[argv.index("--min-season") + 1]) if "--min-season" in argv else 0.9
    cap = int(argv[argv.index("--max") + 1]) if "--max" in argv else 10
    day = argv[1].replace("-", "")
    sb = P._get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={day}")
    allrows = []
    for e in sb.get("events", []):
        game, rows = legs_for_game(e["id"], ms)
        print(f"## {game} ({e['date'][11:16]}Z)")
        for r, line, _ in rows:
            print("   " + line)
        allrows += [(r, line, game, leg) for r, line, leg in rows]
    per = int(argv[argv.index("--per-game") + 1]) if "--per-game" in argv else PER_GAME
    best = pick(allrows, cap, per)
    print(f"\nTop {len(best)} legs by season rate (one combo): ")
    # README 2026-12-16: these steps cleared 92% next game, both halves (points 205/223, 209/227; rebounds
    # 50/54, 57/62) -- so the combo's length is what sets its chance
    # Dec 18 hourly: the user asked for no percentages unless asked ("Yo did I ask u ab the percentage?"); this
    # header was copied toward the send -- it now gives the walk-forward count, not a chance
    print(f"   (steps like these cleared about 9 of every 10 next games walk-forward, README 2026-12-16; "
          f"{len(best)} legs -- the length is the risk)")
    for r in best:
        print("   " + r[1])
    print("\nKalshi Combo list (tap in this order):")
    for x in kalshi_lines(best):
        print("   " + x)
    for x in board_notes([r[3] for r in best]):
        print(x)
    if "--save" in argv:
        # Dec 17 audit D: the build saves slip C as work/slate_X/combo_c.json, but the tool only printed
        # -- nothing for grade_picks / the leg log to grade
        import json
        path = argv[argv.index("--save") + 1]
        with open(path, "w") as f:
            json.dump([r[3] for r in best], f, indent=1)
        print(f"saved {len(best)} legs to {path}")
        notes = gate_saved(path)
        flags = [x.split("send_gate: ", 1)[1] for x in notes if x.startswith("send_gate: ")
                 and "clears every coded check" not in x]
        kept, dropped = drop_flagged([r[3] for r in best], flags)
        if dropped:
            with open(path, "w") as f:
                json.dump(kept, f, indent=1)
            for x in flags:
                print("   off: " + x)
            print(f"dropped {len(dropped)} gate-flagged legs -- {len(kept)} saved to {path}")
            byleg = {id(r[3]): r for r in best}
            print("Kalshi Combo list after the gate (tap in this order):")
            for x in kalshi_lines([byleg[id(L)] for L in kept]):
                print("   " + x)
            notes = gate_saved(path)
        for x in notes:
            print(x)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
