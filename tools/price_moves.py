#!/usr/bin/env python3
"""Each saved script leg's price now on FanDuel against the price it was saved at.

2026-12-04: the pregame run tells the user of any script leg whose price moved
20+ cents since the morning build ("Gambly is based on timing so check
thoroughly"). Legs are looked up by their own FanDuel selection (the leg's
"fd" ref), never by name, so a moved line is never mistaken for a moved price.

    python3 tools/price_moves.py work/slate_dec04          # every script ticket
    python3 tools/price_moves.py work/slate_dec04 --min 20 # only moves of 20+ cents
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from gambly_link import MOVE as WARN, TICKETS, _cents  # noqa: E402,F401  (20 cents: Gambly's own limit)


def now_prices(book=None, props=None, leagues=("nba", "nhl", "nfl", "ncaaf", "ncaab")):
    """{fd ref: current price} from FanDuel's game lines, plus player props when
    props(game, league) is given (fd_props.for_game)."""
    import fanduel as F
    book = F.load() if book is None else book
    out = {}
    for lg in leagues:
        for g in book.get(lg) or []:
            out.update({k: v for k, v in (g.get("px") or {}).items() if v})
            for p in (props(g, lg) if props else []):
                if p.get("fd") and p.get("price"):
                    out[p["fd"]] = p["price"]
    return out


def moves(legs, px):
    """[(label, saved, now, cents)] for each leg with an fd ref; now is None when
    FanDuel no longer lists that selection (market pulled or line changed)."""
    out = []
    for L in legs:
        ref = L.get("fd")
        if not ref:
            continue
        was, now = L.get("price"), px.get(ref)
        a, b = _cents(was), _cents(now)
        out.append((L.get("label"), was, now, None if a is None or b is None else b - a))
    return out


def read_market(ref, px):
    """Was the leg's FanDuel market read at all? A ref is "marketId:selectionId"; when no
    read price shares the market id, the market (NHL points, college team totals, alt
    lines) is simply not one this tool loads -- not proof the line is gone. Dec 5: eight
    live legs were reported "no longer on FanDuel" while Gambly placed every one of them."""
    m = str(ref).split(":")[0]
    return any(str(k).split(":")[0] == m for k in px)


def _names(folder):
    """The newest version of each ticket (publish_scripts.current), slip C left out; TICKETS if that fails.
    Dec 19 hourly: the fixed TICKETS list read ticket_script.json / sgp_long.json -- the Dec 18 drafts --
    while the sent ticket was ticket_script_v3 and the sent slip sgp_long_v14."""
    try:
        import publish_scripts
        return [n for n in publish_scripts.current(folder) if not n.startswith("combo_c")]
    except Exception:
        return list(TICKETS)


def report(folder, px, least=0):
    lines = []
    for name in _names(folder):
        p = os.path.join(folder, name)
        if not os.path.exists(p):
            continue
        with open(p) as f:
            legs = json.load(f)
        refs = {L.get("label"): L.get("fd") for L in legs}
        for label, was, now, c in moves(legs, px):
            if now is None and not read_market(refs.get(label), px):
                continue                          # market not loaded here; the Gambly link check covers it
            if now is None:
                lines.append(f"{name}: {label}: no longer on FanDuel at that line")
            elif c is not None and abs(c) >= least:
                lines.append(f"{name}: {label}: {was} -> {now}" + (f" ({c:+d} cents)" if c else ""))
    return lines


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    least = int(argv[argv.index("--min") + 1]) if "--min" in argv else 0   # --min 20 = the pregame warning (WARN)
    import fd_props
    for line in report(argv[1], now_prices(props=fd_props.for_game), least) or ["no moves"]:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
