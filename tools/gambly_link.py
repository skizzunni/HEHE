#!/usr/bin/env python3
"""Shareable Gambly bet-slip links for the script tickets and the UFC picks.

2026-12-04, user: "put the picks into like gambly.com and have the links already
on my site ... U do not need an account for gambly ... As long as there r lines
available. Gambly can build shareable links".

    python3 tools/gambly_link.py ticket work/slate_dec04/ticket_script.json
        -> writes the link next to the ticket (ticket_script.json.gambly);
           publish_scripts puts it on the Scripts tab
    python3 tools/gambly_link.py ufc <ESPN event id> "<label>" "Fighter A" "Fighter B" ...
        -> asks for those fighters to win (vs their opponent on data/ufc.json) on FanDuel and stores the link in
           data/ufc_picks.json under "_links" for that card (UFC tab)
    python3 tools/gambly_link.py ask "<request>" <legs> [name ...]
        -> prints the link for any request

tools/gambly_share.js does the browser part (gambly.com/chat, no login, Share
Slip). A link is only kept when Gambly matched every leg on FanDuel (its
bookSlipWizard for FanDuel says requested == matched, perfect match) and every
player / team asked for is among the matched legs -- a slip with a wrong or
missing leg is never posted.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PICKS = os.path.join(ROOT, "data", "ufc_picks.json")
UFC = os.path.join(ROOT, "data", "ufc.json")
FANDUEL = "2"                     # Gambly's book id for FanDuel
SHARE = "https://gambly.com/share-bet/{}"


def leg_text(L):
    """'Luka Doncic: 30+ Points -215 (46%)' -> 'Luka Doncic 30+ Points'."""
    s = str(L.get("label") or "")
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s)              # trailing (46%)
    s = re.sub(r"\s+[+-]\d{3,4}\s*$", "", s)            # trailing price
    s = s.replace(":", "")
    if L.get("kind") == "ml" and "moneyline" not in s.lower():
        s = re.sub(r"\s+ML$", "", s) + " moneyline"
    return s.strip()


def leg_name(L):
    """Who the leg is on: the player before ':' or the team of a moneyline."""
    s = str(L.get("label") or "")
    return s.split(":")[0].strip() if ":" in s else re.sub(r"\s+(ML|moneyline).*$", "", s, flags=re.I).strip()


def ask_for(texts):
    n = len(texts)
    body = ", ".join(texts[:-1]) + (" and " + texts[-1] if n > 1 else texts[0])
    return (f"{n} leg parlay on FanDuel: " if n > 1 else "Single bet on FanDuel: ") + body


def matched(saved):
    """[(name, price)] of the legs Gambly matched on FanDuel."""
    out = []
    for b in saved.get("betAbstracts") or []:
        if str(b.get("bookId")) != FANDUEL:
            continue
        pl = b.get("player") or {}
        # props carry player.name; UFC carries firstName / lastName ("Machado" / "Garry, Ian")
        who = " ".join(str(x) for x in (pl.get("name"), pl.get("preferredName"), pl.get("firstName"),
                                         pl.get("lastName"), (b.get("team") or {}).get("name")) if x)
        out.append((who, b.get("price")))
    return out


def _last(name):
    w = re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", str(name).lower())
    w = re.findall(r"[a-z]+", w)
    return w[-1] if w else ""


def check(saved, n, names=()):
    """'' when the slip is right, else why it is not."""
    wiz = (saved.get("bookSlipWizard") or {}).get(FANDUEL) or {}
    if not saved.get("sharedBetSlipId"):
        return "no share id"
    if wiz.get("requestedCount") != n or wiz.get("matchedCount") != n or not wiz.get("perfectMatch"):
        return f"FanDuel matched {wiz.get('matchedCount')} of {n}"
    got = {x for w, _ in matched(saved) for x in re.findall(r"[a-z]+", w.lower())}
    miss = [x for x in names if _last(x) not in got]
    return ("not matched: " + ", ".join(miss)) if miss else ""


def share(ask, run=None):
    """Gambly's saved-slip JSON for one request (None when it failed)."""
    if run:
        return run(ask)
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "slip.json")
        r = subprocess.run(["node", os.path.join(HERE, "gambly_share.js"), ask, out],
                           capture_output=True, text=True, timeout=180)
        if r.returncode or not os.path.exists(out):
            print((r.stderr or r.stdout).strip()[-300:], file=sys.stderr)
            return None
        with open(out) as f:
            return json.load(f)


def link(ask, n, names=(), run=None, tries=2):
    """(url, '') or (None, why)."""
    why = "no slip"
    for _ in range(tries):
        saved = share(ask, run)
        if not saved:
            continue
        why = check(saved, n, names)
        if not why:
            return SHARE.format(saved["sharedBetSlipId"]), ""
    return None, why


def ticket(path, run=None):
    with open(path) as f:
        legs = json.load(f)
    texts = [leg_text(L) for L in legs]
    url, why = link(ask_for(texts), len(legs), [leg_name(L) for L in legs], run)
    if url:
        with open(path + ".gambly", "w") as f:
            f.write(url + "\n")
    return url, why


def opponent(event, name, card_path=UFC):
    """The fighter's opponent on that card in data/ufc.json, or ''."""
    import ufc_tab as U
    try:
        with open(card_path) as f:
            cards = json.load(f).get("cards") or []
    except (OSError, ValueError):
        return ""
    for c in cards:
        if str(c.get("id")) == str(event):
            for b in c.get("bouts") or []:
                for me, them in (("a", "b"), ("b", "a")):
                    if U.same(b[me]["name"], name):
                        return b[them]["name"]
    return ""


def ufc(event, label, fighters, run=None, picks_path=PICKS, card_path=None):
    # "Adesanya to win vs Kopylov" -- Gambly dropped a bare "Israel Adesanya
    # moneyline" from a 2-leg UFC slip on Dec 4 and matched both this way
    texts = []
    for f in fighters:
        o = opponent(event, f, card_path or UFC)
        texts.append(f"{f} to win vs {o}" if o else f"{f} to win")
    url, why = link(ask_for(texts), len(fighters), fighters, run)
    if url:
        P = {}
        if os.path.exists(picks_path):
            with open(picks_path) as f:
                P = json.load(f)
        P.setdefault(str(event), {}).setdefault("_links", {})[label] = url
        with open(picks_path, "w") as f:
            json.dump(P, f, indent=1)
    return url, why


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "ticket":
        url, why = ticket(argv[2])
    elif cmd == "ufc":
        url, why = ufc(argv[2], argv[3], argv[4:])
    elif cmd == "ask":
        url, why = link(argv[2], int(argv[3]), argv[4:])
    else:
        print(__doc__)
        return 2
    print(url or "no link: " + why)
    return 0 if url else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
