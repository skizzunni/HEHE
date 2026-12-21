"""Same-player two-leg pairs (e.g. Castle 10+ rebounds AND 4+ threes) on one NBA game: for every pair of a
player's FanDuel X+ steps in two different stats, how often he reached BOTH in the same game -- last 10 and
season -- with the unboosted price (FanDuel prices the pair itself as an SGP).

    python3 tools/pair_steps.py <espn_game_id> "<Away full name>" "<Home full name>" [--min-last10 8] [--min-odds 1.4]

Dec 20 night: the user asked for Castle-style +33000 two-leg slips "but don't build it if it ain't winning".
The pairs that hit 8+ of 10 paid about even money; the long ones hit 1-2 of 10. Information only -- it
picks nothing; send_gate and the injury report still decide."""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ST = {"Rebounds": "totalRebounds", "Threes Made": "threePointFieldGoalsMade-threePointFieldGoalsAttempted",
      "Assists": "assists", "Points": "points"}


def dec(price):
    p = int(str(price))
    return 1 + (p / 100 if p > 0 else 100 / -p)


def joint(v1, v2, x1, x2):
    """(both reached in all games, both reached in the newest 10). Values are newest first, same games."""
    pairs = list(zip(v1, v2))
    hit = [a >= x1 and b >= x2 for a, b in pairs]
    return sum(hit), sum(hit[:10]), len(pairs)


def pairs(rows, logs, min_last10=8, min_odds=1.4):
    """rows: FanDuel X+ rows for one player ({market, line '10+', price}); logs: {market: [values newest first]}.
    -> [(odds, leg1, leg2, season hits, games, last-10 hits)] meeting the floors, longest price first."""
    out = []
    for r1, r2 in itertools.combinations(rows, 2):
        if r1["market"] == r2["market"] or r1["market"] not in logs or r2["market"] not in logs:
            continue
        x1, x2 = int(str(r1["line"]).rstrip("+")), int(str(r2["line"]).rstrip("+"))
        s, l10, n = joint(logs[r1["market"]], logs[r2["market"]], x1, x2)
        o = dec(r1["price"]) * dec(r2["price"])
        if n >= 10 and l10 >= min_last10 and o >= min_odds:
            out.append((o, f"{x1}+ {r1['market']} {r1['price']}", f"{x2}+ {r2['market']} {r2['price']}", s, n, l10))
    return sorted(out, key=lambda t: -t[0])


def main(argv):
    import fanduel
    import fd_props
    import prop_hits as P
    args, opt, it = [], {}, iter(argv[1:])
    for a in it:
        if a in ("--min-last10", "--min-odds"):
            opt[a] = float(next(it, "0"))
        else:
            args.append(a)
    if len(args) < 3:
        print(__doc__)
        return 2
    gid, away, home = args[:3]
    g = fanduel.find(fanduel.load(), "nba", away, home)
    if not g:
        print(f"FanDuel has no nba game {away} @ {home}")
        return 1
    s = P._get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={gid}")
    ids = {}
    for c in s["header"]["competitions"][0]["competitors"]:
        r = P._get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{c['team']['id']}/roster")
        ids.update({a["displayName"]: a["id"] for a in r.get("athletes", [])})
    by = {}
    for r in fd_props.for_game(g, "nba"):
        if r.get("market") in ST and str(r.get("line", "")).endswith("+") and r.get("name") in ids:
            by.setdefault(r["name"], []).append(r)
    found = 0
    for name, rs in sorted(by.items()):
        log = P._get(f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{ids[name]}/gamelog")
        vals = {m: [v for _, v in P.values(log, ST[m])] for m in {r["market"] for r in rs}}
        n = min((len(v) for v in vals.values()), default=0)
        logs = {m: v[:n] for m, v in vals.items()}
        best = pairs(rs, logs, int(opt.get("--min-last10", 8)), opt.get("--min-odds", 1.4))[:1]
        for o, a, b, sh, games, l10 in best:
            found += 1
            print(f"{name}: {a} + {b} | both {l10}/10 last 10, {sh}/{games} season | ~{o:.1f}x unboosted")
    if not found:
        print("no pair meets the floors -- lower --min-last10 or --min-odds")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
