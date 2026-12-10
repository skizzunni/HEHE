"""The board's UFC "Fight does not go the distance" props (props.json, graded) split by how often the
more-stopped fighter had been stopped in his earlier UFC fights (ufc_history.json, fights before the
card only), by date halves. Asks whether rule 19's durability read separates the board's losers.
Run: python3 tools/ufc_distance_study.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")


def early(f):
    """True when the fight ended before the last scheduled round's 5:00."""
    return not (f.get("round") == f.get("rounds") and f.get("clock") == "5:00")


def stopped_before(fights, fid, date):
    """(UFC fights, stopped) for fighter id before date; fights sorted by date."""
    n = s = 0
    for f in fights:
        if f["date"] >= date:
            break
        for side in "ab":
            if f[side]["id"] == fid:
                n += 1
                s += early(f) and not f[side]["won"]
    return n, s


def rows(props, hist):
    """[{date, won, p, share}] -- share is the higher stopped share of the two fighters (None if unread)."""
    fights = sorted(hist.values(), key=lambda f: f["date"])
    out = []
    for v in props.values():
        if not (isinstance(v, dict) and v.get("league") == "ufc" and v.get("market") == "Goes the distance"
                and v.get("line") == "No" and v.get("status") in ("won", "lost")):
            continue
        g = hist.get(str(v.get("gid") or "").split(":")[-1])
        if not g:
            continue
        sh = []
        for side in "ab":
            n, s = stopped_before(fights, g[side]["id"], g["date"])
            sh.append(s / n if n else None)
        known = [x for x in sh if x is not None]
        out.append(dict(date=v.get("date") or g["date"], won=v["status"] == "won",
                        p=v.get("p") or v.get("imp"), share=max(known) if known else None))
    return sorted(out, key=lambda r: r["date"])


def study(rs, cut=0.20):
    """{half: {bucket: (won, n, expected)}} with halves split at the middle date."""
    if not rs:
        return {}
    mid = rs[len(rs) // 2]["date"]
    res = {}
    for half, part in (("first", [r for r in rs if r["date"] < mid]), ("second", [r for r in rs if r["date"] >= mid])):
        res[half] = {}
        for name, f in (("stopped 20%+", lambda r: r["share"] is not None and r["share"] >= cut),
                        ("both under 20%", lambda r: r["share"] is not None and r["share"] < cut)):
            b = [r for r in part if f(r)]
            res[half][name] = (sum(r["won"] for r in b), len(b), round(sum(r["p"] or 0 for r in b), 1))
    return res


def main():
    with open(os.path.join(ROOT, "props.json")) as fh:
        props = json.load(fh)
    with open(os.path.join(ROOT, "ufc_history.json")) as fh:
        hist = json.load(fh)
    rs = rows(props, hist)
    print(f"{len(rs)} graded board 'does not go the distance' props")
    for half, b in study(rs).items():
        print(half, "; ".join(f"{k}: {w}/{n} vs {e} expected" for k, (w, n, e) in b.items()))


if __name__ == "__main__":
    main()
