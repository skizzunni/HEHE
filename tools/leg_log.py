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
    lost = [f"  {r.get('day')} {r.get('label')}" for r in rows if r["result"] == "lost"]
    return out + (["lost:"] + lost if lost else [])


def main(argv, path=PATH):
    try:
        rows = json.load(open(path))
    except (OSError, ValueError):
        rows = []
    since = argv[argv.index("--since") + 1] if "--since" in argv else None
    return "\n".join(summary(rows, since))


if __name__ == "__main__":
    print(main(sys.argv))
