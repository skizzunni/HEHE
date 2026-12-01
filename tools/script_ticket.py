"""One-game script ticket: correlated overs from one game, like the user's
Dec 1 CAR @ TB combo (7 legs, both teams' backs, QB and receivers all over
their numbers -- it cashed 111x when the game went 14.5 over its total).

User, 2026-12-01: "I need stuff like this to hit ... Get it done".

How the game is picked: per league, the game where our price-blind total
(slate_sheet's blind_total) sits furthest ABOVE the posted total -- the game
our own number expects to score more than the book does. NFL first, then
NBA, then NHL.

How the legs are picked: the game's main players (ranked by their biggest
milestone line in the league's main market), one leg each, in that market,
at the FanDuel milestone priced closest to -150 (between -300 and +120). All
legs need the same thing -- points, yards, shots -- so they win together when
the game runs hot. Information only; the stake is the user's call.

  python3 tools/script_ticket.py [today|YYYY-MM-DD] [--legs 7] [--save work/slate_x/ticket_script.json]
"""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]

MAIN = {"nba": ("Points",), "nhl": ("Shots on Goal",),
        "nfl": ("Passing Yards", "Rushing Yards", "Receiving Yards")}
ORDER = ("nfl", "nba", "nhl")
TARGET, LO, HI = -150, -300, 120
MIN_LEGS = 5


def _price(p):
    try:
        return int(str(p.get("price")).replace("+", ""))
    except (TypeError, ValueError):
        return None


def _num(line):
    try:
        return float(str(line).rstrip("+"))
    except ValueError:
        return None


def hot_game(rows):
    """The slate row whose blind_total is furthest above its posted total,
    by league in ORDER; None when no row has both."""
    for lg in ORDER:
        cand = [r for r in rows if r.get("lg") == lg and r.get("total") is not None and r.get("blind_total") is not None]
        if cand:
            return max(cand, key=lambda r: float(r["blind_total"]) - float(r["total"]))
    return None


def legs_for(game, lg, n=7):
    """[prop] -- one milestone over per main player, nearest -150."""
    props = [p for p in game.get("props") or [] if p.get("market") in MAIN.get(lg, ())
             and str(p.get("line", "")).endswith("+") and _price(p) is not None]
    size = {}
    for p in props:
        size[p["name"]] = max(size.get(p["name"], 0), _num(p["line"]) or 0)
    out = []
    for name in sorted(size, key=lambda k: -size[k]):
        mine = [p for p in props if p["name"] == name and LO <= _price(p) <= HI]
        if not mine:
            continue
        # one market per player: the market of his biggest line (a QB's passing, a back's rushing)
        mk = max(mine, key=lambda p: _num(p["line"]) or 0)["market"]
        best = min((p for p in mine if p["market"] == mk), key=lambda p: abs(_price(p) - TARGET))
        out.append(best)
        if len(out) >= n:
            break
    return out


def _dec(price):
    a = float(price)
    return 1 + (a / 100 if a > 0 else 100 / -a)


def ticket(game_row, game, n=7):
    lg = game_row["lg"]
    legs = legs_for(game, lg, n)
    pays = 1.0
    for p in legs:
        pays *= _dec(_price(p))
    return dict(lg=lg, match=game_row.get("game"), total=game_row.get("total"),
                blind_total=game_row.get("blind_total"), start=game_row.get("start"), legs=legs, pays=pays)


def text(t):
    if not t or not t["legs"]:
        return "Script ticket: no game with enough priced milestones today."
    gap = float(t["blind_total"]) - float(t["total"])
    out = [f"Script ticket -- {t['match']} ({t['lg'].upper()}): our number {t['blind_total']} vs the posted "
           f"total {t['total']} ({gap:+.1f}); every leg needs this game to run hot:"]
    out += [f"  {p['label']} {p['price']}" for p in t["legs"]]
    out.append(f"{len(t['legs'])} legs, pays about {t['pays']:.1f}x as one ticket.")
    return "\n".join(out)


def saved_legs(t, gid):
    """grade_picks' file format."""
    import build_ticket
    return [dict(label=f"{p['label']} {p['price']}", id=str(gid).split(":")[-1], lg=t["lg"], kind="prop",
                 player=p["name"], stat=build_ticket.STAT.get(p["market"], p["market"]), market=p["market"],
                 line_text=str(p["line"]), line=_num(p["line"]), price=p["price"]) for p in t["legs"]]


def main(argv):
    import build_ticket
    import both_sides
    import slate_sheet
    args = [a for a in argv[1:] if not a.startswith("--")]
    day = dt.date.today().isoformat() if not args or args[0] == "today" else args[0]
    n = int(argv[argv.index("--legs") + 1]) if "--legs" in argv else 7
    rows = both_sides.not_started(slate_sheet.main(day))
    games = {str(g["id"]).split(":")[-1]: g for g in build_ticket._fd_props(rows)}
    # only games FanDuel has priced (Dec 1: LAC @ PHX had the biggest gap but no props yet)
    priced = [r for r in rows if len(legs_for(games.get(str(r.get("id")).split(":")[-1]) or {}, r.get("lg"), n)) >= MIN_LEGS]
    row = hot_game(priced)
    if not row:
        print("Script ticket: no priced game on the slate with a posted and a price-blind total.")
        return None
    game = games[str(row["id"]).split(":")[-1]]
    t = ticket(row, game, n)
    print(text(t))
    if "--save" in argv and t["legs"]:
        path = argv[argv.index("--save") + 1]
        if os.path.exists(path):
            print(f"not saved: {path} already exists (saved tickets are never overwritten)")
        else:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            json.dump(saved_legs(t, game.get("id", row["id"])), open(path, "w"), indent=1)
            print(f"saved: {path}")
    return t


if __name__ == "__main__":
    main(sys.argv)
