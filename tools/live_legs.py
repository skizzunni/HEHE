#!/usr/bin/env python3
"""Where every script-ticket leg stands right now, from the ESPN game summary.

The user asks "how we looking" during the games; this answers it from the saved
tickets instead of by hand. One line per leg (deduplicated across tickets):

  moneyline   score and who leads; WON / LOST once final
  over/under  total so far vs the line (an under that is already past it is LOST)
  points prop the player's points and minutes so far vs the milestone

    python3 tools/live_legs.py work/slate_dec04
"""
import glob
import json
import os
import sys
import urllib.request

SPORT = {"nba": "basketball/nba", "nhl": "hockey/nhl", "nfl": "football/nfl",
         "ncaab": "basketball/mens-college-basketball", "ncaaf": "football/college-football"}


def game(summ):
    """(status text, final?, {abbr: score}) from an ESPN summary."""
    comp = ((summ.get("header") or {}).get("competitions") or [{}])[0]
    st = (comp.get("status") or {}).get("type") or {}
    scores = {}
    for c in comp.get("competitors") or []:
        try:
            scores[c["team"]["abbreviation"]] = int(c.get("score") or 0)
        except (KeyError, ValueError):
            pass
    return st.get("shortDetail") or st.get("detail") or "", bool(st.get("completed")), scores, st.get("state")


def player_points(summ, name):
    """(points, minutes) for a player in an NBA/college box score, or None if not listed."""
    for t in (summ.get("boxscore") or {}).get("players") or []:
        for s in t.get("statistics") or []:
            keys = s.get("keys") or []
            if "points" not in keys:
                continue
            for a in s.get("athletes") or []:
                if (a.get("athlete") or {}).get("displayName") == name:
                    st = a.get("stats") or []
                    if not st:
                        return 0, "DNP"
                    m = st[keys.index("minutes")] if "minutes" in keys else "?"
                    return int(st[keys.index("points")] or 0), m
    return None


def leg_state(leg, summ):
    status, final, scores, state = game(summ)
    if state == "pre":
        return f"not started ({status})"
    kind = leg.get("kind")
    if kind == "ml":
        me = leg.get("team")
        opp = [s for t, s in scores.items() if t != me]
        if me not in scores or not opp:
            return f"? ({status})"
        a, b = scores[me], opp[0]
        word = ("WON" if a > b else "LOST") if final else ("leading" if a > b else "trailing" if a < b else "tied")
        return f"{word} {a}-{b} ({status})"
    if kind in ("over", "under"):
        tot, line = sum(scores.values()), float(leg["line"])
        if kind == "under":
            word = "LOST" if tot > line else "WON" if final else f"{line - tot:g} to spare"
        else:
            word = "WON" if tot > line else "LOST" if final else f"needs {line - tot + 0.5:g} more"
        return f"{word}: total {tot} vs {line:g} ({status})"
    if kind == "prop" and leg.get("stat") == "PTS":
        got = player_points(summ, leg.get("player"))
        if got is None:
            return f"not in box score ({status})"
        pts, mins = got
        need = float(leg["line"])
        word = "HIT" if pts >= need else "LOST" if final else f"needs {need - pts:g}"
        return f"{word}: {pts} pts in {mins} min ({status})"
    return f"not tracked ({status})"


def fetch(lg, gid):
    url = f"https://site.api.espn.com/apis/site/v2/sports/{SPORT[lg]}/summary?event={gid}"
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def legs(folder):
    seen, out = set(), []
    for p in sorted(glob.glob(os.path.join(folder, "ticket_script*.json"))):
        try:
            with open(p) as f:
                rows = json.load(f)
        except (OSError, ValueError):
            continue
        for L in rows:
            key = (L.get("label") or "").rsplit(" ", 1)[0]
            if key and key not in seen and L.get("lg") in SPORT:
                seen.add(key)
                out.append(L)
    return out


def main(argv, get=fetch):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cache = {}
    for L in legs(argv[1]):
        k = (L["lg"], str(L["id"]))
        try:
            cache.setdefault(k, get(*k))
            s = leg_state(L, cache[k])
        except Exception as e:                    # one dead feed: say so, keep going
            s = f"feed failed ({type(e).__name__})"
        print(f"{L['label']}: {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
