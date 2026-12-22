#!/usr/bin/env python3
"""A college team's results against opponents at least as strong as tonight's (ESPN BPI / FPI rating).

Dec 11: Wichita State ML -275 and Mercer +27.5 both lost on cases built from results against weaker
opponents (Wichita's 85+ point games came against low-major schools; Mercer's only game against an
opponent of Montana State's level was a 33-point loss). LESSONS rule 37/41 addendum: a college favourite
or spread needs its results against opponents of the same level -- this lists them.

    python3 tools/peer_results.py ncaab "Wichita State" "Kansas State"
"""
import json
import os
import sys
import urllib.request

PATH = {"ncaab": "basketball/mens-college-basketball", "ncaaf": "football/college-football"}
SLACK = 3.0   # opponents rated within 3 points below tonight's count as the same level


def _get(u):
    with urllib.request.urlopen(u, timeout=30) as r:
        return json.load(r)


def ratings(lg, get=_get):
    """{team id: (display name, rating)} from ESPN's power index (FBS only for football)."""
    d = get(f"https://site.web.api.espn.com/apis/fitt/v3/sports/{PATH[lg]}/powerindex?region=us&lang=en&limit=400")
    out = {}
    for t in d.get("teams") or []:
        vals = [c.get("values") for c in t.get("categories") or [] if c.get("name") in ("bpi", "fpi")]
        if vals and vals[0] and isinstance(vals[0][0], (int, float)):
            out[str(t["team"]["id"])] = (t["team"].get("displayName", ""), float(vals[0][0]))
    return out


def find(R, name):
    n = name.lower()
    hit = [i for i, (dn, _) in R.items() if dn.lower() == n]
    if hit:
        return hit[0]
    # "Oklahoma" starts both "Oklahoma Sooners" and "Oklahoma State Cowboys" (Dec 12 audit C: Oklahoma,
    # Missouri and New Mexico read "not rated"); the school is the name plus the fewest extra words
    pre = [(len(dn.split()) - len(n.split()), i) for i, (dn, _) in R.items() if dn.lower().startswith(n + " ")]
    if not pre:
        return None
    least = min(k for k, _ in pre)
    best = [i for k, i in pre if k == least]
    return best[0] if len(best) == 1 else None


def results(lg, tid, get=_get):
    """[(opponent id, opponent name, my score, their score)] for finished games."""
    d = get(f"https://site.api.espn.com/apis/site/v2/sports/{PATH[lg]}/teams/{tid}/schedule")
    out = []
    for e in d.get("events") or []:
        c = (e.get("competitions") or [{}])[0]
        if not ((c.get("status") or {}).get("type") or {}).get("completed"):
            continue
        me = [x for x in c.get("competitors") or [] if str((x.get("team") or {}).get("id")) == str(tid)]
        op = [x for x in c.get("competitors") or [] if x not in me]
        if me and op:
            s = lambda x: float((x.get("score") or {}).get("value", 0)) if isinstance(x.get("score"), dict) else float(x.get("score") or 0)  # noqa: E731
            out.append((str(op[0]["team"]["id"]), op[0]["team"].get("displayName", ""), s(me[0]), s(op[0])))
    return out


def peers(R, games, opp_rating, slack=SLACK):
    """'2-2 vs opponents rated 20.2+ (L 86-93 USC, W 73-71 Kentucky, ...)' or 'none'."""
    cut = opp_rating - slack
    got = [(n, a, b) for oid, n, a, b in games if oid in R and R[oid][1] >= cut]
    if not got:
        return f"none vs opponents rated {cut:.1f}+"
    w = sum(1 for _, a, b in got if a > b)
    # Dec 22: Rice (7-4 here, but 5 of the 11 within 3 points) lost 79-83 OT at -900 -- show how close
    close = sum(1 for _, a, b in got if abs(a - b) <= 5)
    tail = (f", avg margin {sum(a - b for _, a, b in got) / len(got):+.1f}, {close} within 5"
            if len(got) >= 3 else "")
    return f"{w}-{len(got) - w}{tail} vs opponents rated {cut:.1f}+ (" + ", ".join(
        f"{'W' if a > b else 'L'} {a:g}-{b:g} {n}" for n, a, b in got) + ")"


def team_ids(lg, get=_get):
    """{display name: id} for every ESPN team in the sport (FCS and low-majors included)."""
    d = get(f"https://site.api.espn.com/apis/site/v2/sports/{PATH[lg]}/teams?limit=1000")
    teams = [t.get("team") or {} for s in d.get("sports") or [] for L in s.get("leagues") or [] for t in L.get("teams") or []]
    return {t.get("displayName", ""): str(t.get("id")) for t in teams if t.get("id")}


def win_pct(lg, tid, get=_get):
    try:
        t = get(f"https://site.api.espn.com/apis/site/v2/sports/{PATH[lg]}/teams/{tid}").get("team") or {}
        w, l = (int(x) for x in str(((t.get("record") or {}).get("items") or [{}])[0].get("summary", "")).split("-")[:2])
        return w / (w + l) if w + l else None
    except (ValueError, TypeError, AttributeError):
        return None


def record_peers(lg, team, opp, get=_get, slack=0.10):
    """For teams ESPN does not rate (FCS): results vs opponents whose win % now is within 10 points of
    tonight's opponent's or better. Dec 12 audit: South Carolina State, Tarleton State and SFA read 'not rated'."""
    ids = team_ids(lg, get)
    R = {i: (n, 0.0) for n, i in ids.items()}
    t, o = find(R, team), find(R, opp)
    if not t or not o:
        return "not found"
    cut = win_pct(lg, o, get)
    if cut is None:
        return "no record for the opponent"
    games = results(lg, t, get)
    got = []
    for oid, n, a, b in games:
        p = win_pct(lg, oid, get)
        if p is not None and p >= cut - slack:
            got.append((n, a, b))
    if not got:
        return f"none vs opponents winning {cut - slack:.0%}+ (by record)"
    w = sum(1 for _, a, b in got if a > b)
    return f"{w}-{len(got) - w} vs opponents winning {cut - slack:.0%}+ (by record; " + ", ".join(
        f"{'W' if a > b else 'L'} {a:g}-{b:g} {n}" for n, a, b in got) + ")"


def main(argv, get=_get):
    if len(argv) < 4 or argv[1] not in PATH:
        print(__doc__)
        return 2
    lg, team, opp = argv[1:4]
    R = ratings(lg, get)
    t, o = find(R, team), find(R, opp)
    if not t or not o:
        print(f"{team} vs {opp}: {record_peers(lg, team, opp, get)}")
        return 0
    print(f"{R[t][0]} ({R[t][1]:.1f}) vs {R[o][0]} ({R[o][1]:.1f}): {peers(R, results(lg, t, get), R[o][1])}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
