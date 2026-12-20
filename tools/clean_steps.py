"""List the player-prop steps on one game that clear send_gate, so a slip B can be built from them.

    python3 tools/clean_steps.py <lg> <espn_id> "<Away full name>" "<Home full name>" [--min -8000] [--max -500] [--save sgp_long_vN.json --legs 6] [--early]

Dec 19 build: send_gate prints only the legs it flags, so finding five clean legs on one game meant
guessing leg by leg; three games were tried and the slip went out after 4:00 PM. This tool gates
every FanDuel X+ step on the game at once and prints the clean ones, one block per player.
A clean leg here has passed the same gate the send runs; it still needs its own game reason."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import prop_hits  # noqa: E402

SKIP_MARKETS = ("Threes",)


def step_legs(rows, lg, gid, lo=-8000, hi=-500):
    """FanDuel prop rows (name, market, line "10+", price) -> slip legs for the X+ steps priced lo..hi."""
    out = []
    for r in rows:
        line, price = str(r.get("line") or ""), str(r.get("price") or "")
        if not line.endswith("+") or not price.startswith("-") or any(s in r.get("market", "") for s in SKIP_MARKETS):
            continue
        try:
            n, p = int(line[:-1]), int(price)
        except ValueError:
            continue
        if not lo <= p <= hi or r.get("market") not in (prop_hits.MARKET.get(lg) or {}):
            continue
        out.append({"lg": lg, "id": gid, "kind": "prop", "player": r["name"], "market": r["market"],
                    "line": n - 0.5, "side": "over", "line_text": line, "price": price,
                    "label": f"{r['name']}: {line} {r['market']} {price}", "why": "clean_steps"})
    return out


SPORT = {"nba": "basketball/nba", "nfl": "football/nfl", "nhl": "hockey/nhl"}


def _plain(name):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c)).lower()


def team_of(summary, lg, get=prop_hits._get):
    """{plain player name: team abbreviation} from both teams' ESPN rosters -- send_gate's blowout check
    needs each leg's team, and a leg saved without it is a flag."""
    comp = ((summary.get("header") or {}).get("competitions") or [{}])[0]
    out = {}
    for c in comp.get("competitors") or []:
        t = c.get("team") or {}
        try:
            r = get(f"https://site.api.espn.com/apis/site/v2/sports/{SPORT[lg]}/teams/{t.get('id')}/roster")
        except Exception:
            continue
        groups = r.get("athletes") or []
        people = [a for g in groups for a in (g.get("items") or [g])]
        for a in people:
            if a.get("displayName"):
                out[_plain(a["displayName"])] = t.get("abbreviation")
    return out


def clean_legs(legs, flags):
    """The legs no flag line names: a log flag names '<player> <stat> over <line>'; an injury or
    status flag names the player alone (then every leg of that player is out)."""
    out = []
    for L in legs:
        stat = (prop_hits.MARKET.get(L["lg"]) or {}).get(L["market"])
        key = f"{L['player']} {stat} over {L['line']}"
        hit = False
        for f in flags:
            if f.startswith("log:"):
                hit = hit or key in f or (L["player"] in f and "not found" in f)
            elif L["player"] in f and ("rule 23" not in f and "rule 13" not in f):
                hit = True
        if not hit:
            out.append(L)
    return out


def pick_slip(legs, n=6):
    """One step per player (rule 23): each player's longest-priced clean step -- the most payout the gate
    still passes -- then the n players whose step is shortest-priced. Players are ordered by that price."""
    best = {}
    for L in legs:
        cur = best.get(L["player"])
        if cur is None or int(L["price"]) > int(cur["price"]):
            best[L["player"]] = L
    out, boards = [], set()
    for L in sorted(best.values(), key=lambda L: int(L["price"])):
        reb = "rebound" in L.get("market", "").lower()
        # Dec 19 hourly: rebound overs on both teams share one pool of boards (send_gate's opposing-boards
        # note; Dec 18 Hartenstein / Diabate) -- the draft keeps rebound legs to one team
        if reb and boards and L.get("team") not in boards:
            continue
        if reb:
            boards.add(L.get("team"))
        out.append(L)
    return out[:n]


VALUED = ("--min", "--max", "--save", "--legs")


def save_path(name, folder=None):
    """A bare --save name goes into today's slate folder. Dec 20 build: `--save sgp_long.json` wrote the
    slip into the repo root, where publish_scripts and gambly_link never look."""
    if os.path.dirname(name):
        return name
    if folder is None:
        import publish_scripts
        folder = publish_scripts.today_folder()
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, name)


def why_none(flags):
    """'blowout 70, SHORT 31, ...' -- the flag kinds that knocked the game's steps out, most first.
    Dec 20 audit D: SA@NO printed '0 of 70 steps clear' and saved an empty slip; every step was off
    because SA is a 10.5-point favourite (item 4 / rule 38), which the output never said."""
    import collections
    c = collections.Counter()
    for f in flags:
        if f.startswith("log:"):
            k = next((w for w in ("SHORT", "THIN", "NO CUSHION", "AT THE EDGE", "not found") if w in f), "log")
        else:
            k = f.split(":")[0]
        if k not in ("rule 23", "slip size"):
            c[k] += 1
    return ", ".join(f"{k} {n}" for k, n in c.most_common()) or "no flags read"


def parse_args(argv):
    """(positionals, {option: value}). Dec 20 hourly: values of --save / --legs / --min were read as
    positionals, so options written before the game ('--legs 5 nba ...') shifted the league and id."""
    args, opts, i = [], {}, 1
    while i < len(argv):
        a = argv[i]
        if a in VALUED and i + 1 < len(argv):
            opts[a] = argv[i + 1]
            i += 2
            continue
        if a.startswith("--"):
            opts[a] = True
        else:
            args.append(a)
        i += 1
    return args, opts


def main(argv):
    args, opts = parse_args(argv)
    if len(args) < 4:
        print(__doc__)
        return 2
    lg, gid, away, home = args[:4]
    lo, hi = int(opts.get("--min", -8000)), int(opts.get("--max", -500))
    import fanduel
    import fd_props
    import send_gate
    g = fanduel.find(fanduel.load(), lg, away, home)
    if not g:
        print(f"FanDuel has no {lg} game {away} @ {home}")
        return 1
    legs = step_legs(fd_props.for_game(g, lg), lg, gid, lo, hi)
    teams = team_of(send_gate._summary(lg, gid), lg)
    legs = [dict(L, team=teams[_plain(L["player"])]) for L in legs if _plain(L["player"]) in teams]
    if not legs:
        print("no X+ steps in the price window")
        return 1
    with tempfile.TemporaryDirectory() as d:
        # --early: games before the 4:30 cut (the early ticket) -- send_gate then only checks they have not started
        path = os.path.join(d, "sgp_early_clean_steps.json" if "--early" in argv else "sgp_clean_steps.json")
        with open(path, "w") as f:
            json.dump(legs, f)
        flags = send_gate.gate(path)
    ok = clean_legs(legs, flags)
    print(f"{len(ok)} of {len(legs)} steps clear send_gate on {away} @ {home} (one line per player on the slip):")
    last = None
    for L in sorted(ok, key=lambda x: (x["player"], int(x["price"]))):
        if L["player"] != last:
            print(f"## {L['player']}")
            last = L["player"]
        print(f"   {L['line_text']} {L['market']} {L['price']}")
    if not ok:
        print("why none: " + why_none(flags))
        return 1
    if "--save" in opts:
        opts["--save"] = save_path(opts["--save"])
        slip = [dict(L, why="clears send_gate (clean_steps); write the game reason before sending")
                for L in pick_slip(ok, int(opts.get("--legs", 6)))]
        if os.path.exists(opts["--save"]):
            print(f"not saved: {opts['--save']} exists (never overwrite a saved slip -- use _vN)")
            return 1
        with open(opts["--save"], "w") as f:
            json.dump(slip, f, indent=1)
        print(f"saved {len(slip)} legs to {opts['--save']} -- re-run send_gate on it, then write each why")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
