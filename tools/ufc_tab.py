#!/usr/bin/env python3
"""The UFC tab: every bout on the next UFC cards, researched every day.

2026-12-04, user: "prepare and research every ufc matches ... fighters might be
injured leading up to fight and make last minute swaps so I need u to research
it every day leading up to the fights. Once its fight day, send winners ...
track how they train, they methods, win streaks, etc. ... Make a separate tab
just for ufc".

    python3 tools/ufc_tab.py              # next 2 cards -> data/ufc.json
    python3 tools/ufc_tab.py --cards 3

Per bout: both fighters' record, age, reach, KO / submission wins and losses,
last-5 striking and grappling numbers, knockdowns, layoff, last 5 results and
current streak, latest headlines, warning flags (ufc_card_research), and
FanDuel's fight price. Each run is compared with the last one: a fighter who
leaves a card, a new bout, or a price that moves a lot is logged under the
card's changes with the date -- the late swaps the user asked to catch.

Picks are written by hand after the research (data/ufc_picks.json:
{"<ESPN event id>": {"<fighter name>": "why"}}), never by this script; the tab
shows each pick with its reason next to the research.
"""
import datetime as dt
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "data", "ufc.json")
PICKS = os.path.join(ROOT, "data", "ufc_picks.json")
SB_RANGE = "https://site.api.espn.com/apis/site/v2/sports/mma/ufc/scoreboard?dates={}-{}"
MOVE = 40          # a price that moves this many cents (American) since the last run is logged


def norm(name):
    s = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z ]", "", s).split()


def same(a, b):
    """Same fighter across ESPN and FanDuel spellings ('JunYong Park' / 'Junyong
    Park', 'Matthieu Letho Duclos' / 'Matthieu Duclos'): same last name and
    first initial."""
    A, B = norm(a), norm(b)
    return bool(A and B) and A[-1] == B[-1] and A[0][0] == B[0][0]


def streak(results):
    """'W3' / 'L2' from the newest-first results list; '' when empty."""
    if not results:
        return ""
    first = results[0]
    n = next((i for i, r in enumerate(results) if r != first), len(results))
    return f"{first}{n}"


def fd_prices(get=None):
    """[(fighter a, fighter b, {name: American price})] from FanDuel's MMA page
    (MATCH_BETTING market); [] when it cannot be read."""
    import fanduel as F
    fetch = get or F._get
    d = fetch(f"{F.BASE}/content-managed-page?page=SPORT&eventTypeId=26420387&_ak={F.AK}"
              f"&timezone=America%2FNew_York") or {}
    att = d.get("attachments") or {}
    ev = att.get("events") or {}
    out = []
    for m in (att.get("markets") or {}).values():
        if m.get("marketType") != "MATCH_BETTING":
            continue
        e = ev.get(str(m.get("eventId"))) or {}
        px = {r.get("runnerName"): F._odds(r) for r in m.get("runners") or [] if r.get("runnerName")}
        if len(px) == 2:
            a, b = list(px)
            px["_event"] = str(m.get("eventId"))
            # FanDuel add-to-slip ids (New York), one per fighter (user, Dec 4: "have links ready on the website")
            px["_ref"] = {r.get("runnerName"): f'{m.get("marketId")}:{r.get("selectionId")}' for r in m.get("runners") or []}
            out.append((a, b, px))
    return out


# 2026-12-04, user: "If the fight is close. There is like other options for example
# like ko, decision" -- FanDuel's method / distance / rounds markets per fight
SIDE = {"HOW_FIGHT_WILL_END": "ends", "METHOD_OF_VICTORY": "method",
        "WILL_THE_FIGHT_GO_THE_DISTANCE?": "distance", "TOTAL_ROUNDS": "rounds"}


def fd_markets(event_id, get=None):
    """{ends|method|distance|rounds: [[runner, price]]} for one FanDuel fight; {} when unread."""
    import fanduel as F
    fetch = get or F._get
    out = {}
    for tab in ("popular", "method-of-victory", "round-props"):
        d = fetch(f"{F.BASE}/event-page?_ak={F.AK}&eventId={event_id}&tab={tab}") or {}
        for m in ((d.get("attachments") or {}).get("markets") or {}).values():
            k = SIDE.get(m.get("marketType"))
            if k and k not in out:
                hc = lambda r: (f" {r['handicap']:g}" if isinstance(r.get("handicap"), (int, float)) and r.get("handicap") else "")
                out[k] = [[r.get("runnerName", "") + hc(r), F._odds(r), f'{m.get("marketId")}:{r.get("selectionId")}']
                          for r in m.get("runners") or [] if r.get("runnerName")]
    return out


def price_for(name, opp, prices):
    for a, b, px in prices:
        for me, them in ((a, b), (b, a)):
            if same(me, name) and same(them, opp):
                return px.get(me)
    return None


def ref_for(name, opp, prices):
    for a, b, px in prices:
        for me, them in ((a, b), (b, a)):
            if same(me, name) and same(them, opp):
                return (px.get("_ref") or {}).get(me)
    return None


def event_for(name, opp, prices):
    for a, b, px in prices:
        if (same(a, name) and same(b, opp)) or (same(b, name) and same(a, opp)):
            return px.get("_event")
    return None


def cards(today, n, fetch):
    # Dec 12: UFC 335 started 22:00 UTC; at 00:00 UTC the range began on Dec 13 and the live card fell off
    # the tab, so the main-card link rebuild had no prices. Start a day back; the 'post' filter drops
    # finished cards.
    start, end = today - dt.timedelta(days=1), today + dt.timedelta(days=60)
    d = fetch(SB_RANGE.format(start.strftime("%Y%m%d"), end.strftime("%Y%m%d"))) or {}
    evs = sorted(d.get("events") or [], key=lambda e: e.get("date") or "")
    return [e for e in evs if (e.get("status") or {}).get("type", {}).get("state") != "post"][:n]


def fighter(aid, today, fetch):
    import ufc_card_research as R
    p = fetch(R.ATH + str(aid))
    s = R.summarize(p, fetch(R.ATH + str(aid) + "/stats"), today=today)
    try:
        news = (fetch(R.ATH + str(aid) + "/overview").get("news") or [])[:3]
    except Exception:
        news = []
    s["news"] = [dict(h=x.get("headline"), d=(x.get("lastModified") or "")[:10]) for x in news if x.get("headline")]
    s["streak"] = streak(s.get("results"))
    return s


def bout(c, today, fetch, prices, market_get=None):
    import ufc_card_research as R
    cs = c.get("competitors") or []
    names = [(x.get("athlete") or {}).get("displayName") for x in cs]
    side = []
    for x, nm in zip(cs, names):
        aid = x.get("id") or (x.get("athlete") or {}).get("id")
        try:
            s = fighter(aid, today, fetch)
        except Exception as ex:
            s = dict(name=nm, error=type(ex).__name__)
        s["name"] = s.get("name") or nm
        side.append(s)
    for me, them in ((0, 1), (1, 0)):
        if "error" not in side[me]:
            side[me]["flags"] = R.flags(side[me], side[them] if "error" not in side[them] else None)
        side[me]["price"] = price_for(names[me], names[them], prices)
        side[me]["ref"] = ref_for(names[me], names[them], prices)
    eid = event_for(names[0], names[1], prices)
    try:
        markets = fd_markets(eid, market_get) if eid else {}
    except Exception:
        markets = {}
    st = (c.get("status") or {}).get("type") or {}
    winner = next((x.get("athlete", {}).get("displayName") for x in cs if x.get("winner")), None)
    return dict(id=str(c.get("id")), wc=(c.get("type") or {}).get("abbreviation", ""), start=c.get("date") or c.get("startDate"),
                state=st.get("state"), winner=winner, a=side[0], b=side[1], markets=markets)


def split_pick(text):
    """'Lean: close fight, both chins hold | Play: Goes the distance -150' ->
    {grade: 'Lean', why: 'close fight, both chins hold', play: 'Goes the distance -150'}.
    2026-12-04, user: "If the fight is close. There is like other options for
    example like ko, decision ... Need something for all fights tho" -- the tab
    shows the play for a close fight on its own line, not buried in the reason."""
    out = {}
    m = re.match(r"\s*(Strong|Lean)\s*:\s*(.*)$", text, re.S)
    if m:
        out["grade"], text = m.group(1), m.group(2)
    why, _, play = text.partition("| Play:")
    out["why"] = why.strip()
    if play.strip():
        out["play"] = play.strip()
    return out


def _cents(p):
    try:
        v = int(str(p).replace("+", ""))
        return v if v > 0 else 200 + v       # +150 -> 150, -150 -> 50: one scale through even money
    except (TypeError, ValueError):
        return None


def changes(old_card, new_card, when):
    """Swaps and big price moves between two runs of the same card."""
    if not old_card:
        return []
    out = []
    key = lambda b: frozenset((b["a"]["name"], b["b"]["name"]))
    old = {key(b): b for b in old_card.get("bouts", [])}
    new = {key(b): b for b in new_card.get("bouts", [])}
    old_names = {n for k in old for n in k}
    new_names = {n for k in new for n in k}
    for n in sorted(old_names - new_names):
        out.append(dict(at=when, what=f"{n} is off the card"))
    for k in new:
        if k not in old:
            out.append(dict(at=when, what="new bout: " + " vs ".join(sorted(k))))
    for k, b in new.items():
        if k in old:
            for s in ("a", "b"):
                nm = b[s]["name"]
                was = next((o.get("price") for o in (old[k]["a"], old[k]["b"]) if o["name"] == nm), None)
                c0, c1 = _cents(was), _cents(b[s].get("price"))
                if c0 is not None and c1 is not None and abs(c1 - c0) >= MOVE:
                    # Dec 11: "Pinas price -1600 -> -900" read as news; say which way the money went
                    way = "shortened: money on him" if c1 < c0 else "drifted: money on his opponent"
                    out.append(dict(at=when, what=f"{nm} price {was} -> {b[s]['price']} ({way})"))
    return out


def ticket_legs(card, names):
    """A Gambly ticket's legs as the site shows them: [{text, price}] and the payout.
    names are gambly_link's: "Fighter" (to win) or "Fighter:distance" / "Fighter:no-distance"
    (that bout's whole-fight distance bet) or "Fighter:under-1.5" / "Fighter:over-2.5" (total rounds). A leg not found on the card is shown without a price."""
    legs, pay = [], 1.0
    for n in names:
        name, _, play = str(n).partition(":")
        text, price = name + " to win", None
        for b in card.get("bouts") or []:
            for me, them in (("a", "b"), ("b", "a")):
                if not same(b[me]["name"], name):
                    continue
                if play in ("distance", "no-distance"):
                    row = "Yes" if play == "distance" else "No"
                    hit = next((r for r in (b.get("markets") or {}).get("distance") or [] if r[0] == row), None)
                    text = f'{b["a"]["name"]} vs {b["b"]["name"]}: ' + ("goes the distance" if row == "Yes" else "doesn't go the distance")
                    price = hit[1] if hit else None
                elif play.startswith(("under-", "over-")):
                    side, _, num = play.partition("-")
                    row = f"{side.title()} {num}"
                    hit = next((r for r in (b.get("markets") or {}).get("rounds") or [] if r[0] == row), None)
                    text = f'{b["a"]["name"]} vs {b["b"]["name"]}: {side} {num} rounds'
                    price = hit[1] if hit else None
                else:
                    text, price = f'{b[me]["name"]} to win vs {b[them]["name"]}', b[me].get("price")
        legs.append(dict(text=text, price=price))
        try:
            v = int(str(price).replace("+", ""))
            pay = pay and pay * (1 + (v / 100 if v > 0 else 100 / -v))
        except (TypeError, ValueError):
            pay = None                          # one unpriced leg: no payout shown
    return legs, (round(pay, 1) if pay else None)


def build(today=None, n=2, fetch=None, prices=None, prev=None, picks=None, now=None, market_get=None):
    import ufc_card_research as R
    fetch = fetch or R.get
    today = today or dt.date.today()
    prices = fd_prices() if prices is None else prices
    prev = prev or {}
    picks = picks or {}
    when = (now or dt.datetime.now(dt.timezone.utc)).strftime("%Y-%m-%d %H:%M UTC")
    old = {c["id"]: c for c in prev.get("cards", [])}
    out = []
    for e in cards(today, n, fetch):
        comps = e.get("competitions") or []
        venue = (comps[0].get("venue") or {}) if comps else {}
        place = ", ".join(x for x in ((venue.get("address") or {}).get("city"), (venue.get("address") or {}).get("country")) if x)
        card = dict(id=str(e.get("id")), name=e.get("name"), date=e.get("date"),
                    venue=", ".join(x for x in (venue.get("fullName"), place) if x),
                    bouts=[bout(c, today, fetch, prices, market_get) for c in comps if len(c.get("competitors") or []) == 2])
        card["bouts"].reverse()                 # ESPN lists prelims first; main event on top
        P = picks.get(card["id"]) or {}
        # checked Gambly share links (tools/gambly_link.py ufc ...): label -> url
        links = {str(k): v for k, v in (P.get("_links") or {}).items()
                 if re.fullmatch(r"https://gambly\.com/share-bet/[A-Za-z0-9_-]+", str(v))}
        if links:
            card["links"] = links
            card["links_at"] = {k: str(v) for k, v in (P.get("_link_at") or {}).items() if k in links}
            # what is on each ticket and what it pays, so the link is not a blind click
            card["link_legs"] = {}
            for k, names in (P.get("_link_legs") or {}).items():
                if k in links:
                    legs, pay = ticket_legs(card, names)
                    card["link_legs"][k] = dict(legs=legs, pays=pay)
        for b in card["bouts"]:
            for s in ("a", "b"):
                if b[s]["name"] in P:
                    b["pick"], b["why"] = b[s]["name"], str(P[b[s]["name"]])
                    b.update(split_pick(b["why"]))
        card["changes"] = (old.get(card["id"], {}).get("changes") or []) + changes(old.get(card["id"]), card, when)
        out.append(card)
    return dict(built=when, cards=out)


def should_write(new, prev):
    """False when the new build read no bouts but the saved file has some."""
    def bouts(d):
        return sum(len(c.get("bouts") or []) for c in (d or {}).get("cards") or [])
    return bouts(new) > 0 or bouts(prev) == 0


MARKETS = os.path.join(ROOT, "data", "ufc_markets.json")


def archive_markets(d, book):
    """Keep the latest pre-fight FanDuel prices of every bout (moneyline and
    the method / distance / rounds markets) in book, keyed by ESPN bout id.
    Each build overwrites a bout's entry while it is still 'pre', so what is
    left after the fight is the last price before it -- the price a method or
    distance edge must beat (README 2026-12-13, UFC style study). A bout that
    has started is never overwritten. Returns how many entries were written."""
    n = 0
    for c in (d or {}).get("cards") or []:
        for b in c.get("bouts") or []:
            if b.get("state") != "pre" or not (b.get("markets") or b["a"].get("price")):
                continue
            book[str(b["id"])] = dict(
                card=c.get("name"), date=(c.get("date") or "")[:10], start=b.get("start"),
                a=b["a"].get("name"), b=b["b"].get("name"),
                ml={b["a"].get("name"): b["a"].get("price"), b["b"].get("name"): b["b"].get("price")},
                markets={k: [r[:2] for r in v] for k, v in (b.get("markets") or {}).items()},
                at=d.get("built"))
            n += 1
    return n


def main(argv):
    n = int(argv[argv.index("--cards") + 1]) if "--cards" in argv else 2
    prev = json.load(open(OUT)) if os.path.exists(OUT) else {}
    picks = json.load(open(PICKS)) if os.path.exists(PICKS) else {}
    d = build(n=n, prev=prev, picks=picks)
    if not should_write(d, prev):
        # Dec 8: the board workflow now runs this every build; a dead ESPN read must not blank the tab
        print(f"no cards read (ESPN down?) -- kept {OUT} as built {prev.get('built')}")
        return prev
    json.dump(d, open(OUT, "w"), indent=1)
    try:
        book = json.load(open(MARKETS)) if os.path.exists(MARKETS) else {}
        if archive_markets(d, book):
            json.dump(book, open(MARKETS, "w"), indent=0, sort_keys=True)
    except (OSError, ValueError) as ex:
        print(f"ufc market archive skipped: {type(ex).__name__}")
    for c in d["cards"]:
        print(f"{c['name']} ({c['date']}, {c['venue']}): {len(c['bouts'])} bouts, "
              f"{sum(1 for b in c['bouts'] if b['a'].get('price'))} priced, {sum(1 for b in c['bouts'] if b.get('pick'))} picked")
        for ch in c["changes"]:
            if ch["at"] == d["built"]:
                print("  CHANGE: " + ch["what"])
    print(f"wrote {OUT}")
    return d


if __name__ == "__main__":
    main(sys.argv)
