"""Record of every settled leg on the sent tickets, from data/script_legs.json (publish_scripts.log_legs).

    python3 tools/leg_log.py            # by league / kind / side, then the lost legs
    python3 tools/leg_log.py --since 12-14

2026-12-16: the overnight loss-pattern audit (A) had no lost legs to read -- lost tickets come off the Scripts tab
and work/ is wiped with each container. This reads the durable log the publish step now keeps.
"""
import collections
import json
import os
import sys

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "script_legs.json")


def _side(r):
    lab = str(r.get("label") or "")
    if r.get("side") == "under" or str(r.get("line_text") or "").lower().startswith("u") or " Under " in lab:
        return "under"
    if r.get("kind") in ("ml", "spread"):
        return "side"
    return "over"


# Dec 20 hourly: the early ticket (rule 57) starts with "ticket_script" too, so it comes first or its legs
# would be counted under ticket A.
SLIP = (("combo_c", "slip C (Kalshi combo)"), ("sgp_", "slip B (long same-game)"),
        ("ticket_script_early", "early ticket"), ("ticket_script", "ticket A"))


def _slip(name):
    """'ticket A' / 'slip B (...)' / 'slip C (...)' for a sent file name; the name itself otherwise."""
    return next((lab for pre, lab in SLIP if str(name or "").startswith(pre)), str(name or "?"))


def by_slip(rows):
    """['  slip C (Kalshi combo): 7/7 legs, 1 of 1 slips cashed', ...]. Dec 18 hourly: the log grouped by league /
    kind only, so which of the three daily formats wins was not in one place."""
    legs, slips = collections.defaultdict(lambda: [0, 0]), collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = _slip(r.get("file"))
        legs[k][0] += r["result"] == "won"
        legs[k][1] += 1
        slips[k][(r.get("day"), r.get("file"))].append(r["result"] == "won")
    kinds = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    for r in rows:
        c = kinds[_slip(r.get("file"))][r.get("kind") or "?"]
        c[0] += r["result"] == "won"
        c[1] += 1
    # Dec 19: the README slip-B ML-anchor watch (ML 2/4 vs props 17/23) reads off this split each day
    return [f"  {k}: {w}/{n} legs, {sum(all(v) for v in slips[k].values())} of {len(slips[k])} slips cashed"
            + (" (" + ", ".join(f"{t} {a}/{b}" for t, (a, b) in sorted(kinds[k].items())) + ")" if len(kinds[k]) > 1 else "")
            for k, (w, n) in sorted(legs.items())]


def summary(rows, since=None):
    rows = [r for r in rows if r.get("result") in ("won", "lost") and (not since or str(r.get("day", "")) >= since)]
    if not rows:
        return ["no settled legs in the log" + (f" since {since}" if since else "")]
    groups = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        g = groups[(r.get("lg") or "?", r.get("kind") or "?", _side(r))]
        g[0] += r["result"] == "won"
        g[1] += 1
    won = sum(r["result"] == "won" for r in rows)
    out = [f"{won} of {len(rows)} legs won, {min(r.get('day', '') for r in rows)} to {max(r.get('day', '') for r in rows)}"]
    out += [f"  {lg} {kind} {side}: {w}/{n}" for (lg, kind, side), (w, n) in sorted(groups.items())]
    out += ["by slip:"] + by_slip(rows)
    lost = [f"  {r.get('day')} {r.get('label')}" for r in rows if r["result"] == "lost"]
    return out + (["lost:"] + lost if lost else [])


def no_postmortem(rows, lessons):
    """['12-16 Miami Heat ML -122', ...]: lost legs with no '### 2026-<day>' post-mortem block in LESSONS.md
    that names them (any word of 4+ letters from the player or team). Dec 19 audit E: whether every loss
    had its post-mortem was checked by hand each pass; this lists the ones still owed."""
    import re
    pm = lessons[lessons.find("## Post-mortems"):] if "## Post-mortems" in lessons else ""
    blocks = re.split(r"\n(?=### )", pm)
    out = []
    for r in rows:
        if r.get("result") != "lost":
            continue
        name = re.split(r":| ML\b| Under\b| Over\b| [+-]?\d", str(r.get("label") or ""))[0]
        words = [w.lower() for w in re.findall(r"[A-Za-z]{4,}", name)]
        day = [b for b in blocks if b.startswith(f"### 2026-{r.get('day')}")]
        team = str(r.get("team") or "")        # 2026-12-21 audit D: blocks headed 'NJ ML -170' were missed
        abbr = team and any(re.search(rf"\b{re.escape(team)}\b", b.split("\n")[0]) for b in day)
        if not abbr and not any(w in b.lower() for b in day for w in words):
            out.append(f"{r.get('day')} {r.get('label')}")
    return out


def slip_b_anchors(rows):
    """Slip B (sgp_long*) by day, split into slips with a moneyline / spread anchor and props-only slips:
    ['anchored: 1 of 5 slips cashed, anchors 3 of 5', 'props-only: 2 of 2 slips cashed', ...]. Dec 18
    post-mortem asked for this count (the NY ML anchor lost while its four props cleared)."""
    by = {}
    for r in rows:
        if str(r.get("file") or "").startswith("sgp_long") and r.get("result") in ("won", "lost"):
            by.setdefault(r.get("day"), []).append(r)
    anch, plain, out = [], [], []
    for day, legs in sorted(by.items()):
        a = [r for r in legs if r.get("kind") in ("ml", "spread")]
        cashed = all(r["result"] == "won" for r in legs)
        (anch if a else plain).append((cashed, a))
        # Dec 22: the leg count and the legs that lost, so a props-only loss names its leg too (Dec 21 Diabate)
        bad = [str(r.get("label")) for r in legs if r["result"] == "lost" and r not in a]
        out.append(f"  {day}: {'anchored' if a else 'props-only'} {'cashed' if cashed else 'lost'} "
                   f"{sum(r['result'] == 'won' for r in legs)}/{len(legs)}"
                   + (" (" + ", ".join(f"{r.get('label')} {r['result']}" for r in a) + ")" if a else "")
                   + (" -- lost: " + ", ".join(bad) if bad else ""))
    won_a = sum(r["result"] == "won" for _, a in anch for r in a)
    n_a = sum(len(a) for _, a in anch)
    return ([f"anchored: {sum(c for c, _ in anch)} of {len(anch)} slips cashed, anchors {won_a} of {n_a}",
             f"props-only: {sum(c for c, _ in plain)} of {len(plain)} slips cashed"] + out)


def slip_c_days(rows):
    """Slip C (combo_c*) by day: ['slip C: 4 of 6 days cashed, legs 40 of 44', '  12-20: cashed 5/5', ...]."""
    by = {}
    for r in rows:
        if str(r.get("file") or "").startswith("combo_c") and r.get("result") in ("won", "lost"):
            by.setdefault(r.get("day"), []).append(r)
    out = [f"  {d}: {'cashed' if all(r['result'] == 'won' for r in ls) else 'lost'} "
           f"{sum(r['result'] == 'won' for r in ls)}/{len(ls)}" for d, ls in sorted(by.items())]
    cashed = sum(all(r["result"] == "won" for r in ls) for ls in by.values())
    legs = [r for ls in by.values() for r in ls]
    # Dec 22: the Dec 21 post-mortem asked whether 8-10 legs cash more often than 12 -- count by size
    sizes = {}
    for ls in by.values():
        k = "<=7" if len(ls) <= 7 else "8-10" if len(ls) <= 10 else "11+"
        c = sizes.setdefault(k, [0, 0])
        c[0] += all(r["result"] == "won" for r in ls)
        c[1] += 1
    size_line = "  by size: " + ", ".join(f"{k} legs {c[0]}/{c[1]}" for k, c in sorted(sizes.items()))
    return ([f"slip C: {cashed} of {len(by)} days cashed, legs {sum(r['result'] == 'won' for r in legs)} of {len(legs)}"]
            + ([size_line] if sizes else []) + out)


def main(argv, path=PATH):
    try:
        rows = json.load(open(path))
    except (OSError, ValueError):
        rows = []
    since = argv[argv.index("--since") + 1] if "--since" in argv else None
    if "--owed" in argv:                       # lost legs still owed a post-mortem
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        owed = no_postmortem(rows, open(os.path.join(here, "LESSONS.md")).read())
        return "\n".join(["post-mortem owed: " + x for x in owed] or ["every lost leg has its post-mortem"])
    if "--slips" in argv:                      # slip B: moneyline-anchored vs props-only
        return "\n".join(slip_b_anchors(rows) + slip_c_days(rows))
    return "\n".join(summary(rows, since))


if __name__ == "__main__":
    print(main(sys.argv))
