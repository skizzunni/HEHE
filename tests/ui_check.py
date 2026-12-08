"""Browser checks of the published page, run in headless Chrome.

    python3 tests/ui_check.py            # CHROME=/path/to/chrome to override

board.html is filled with fixed data (a Safe Locks card shaped like a real
one), loaded in a real browser, clicked through, and the rendered text is
read back. Checks:

  1. a copy 20+ minutes old shows the stale banner on every tab;
  2. a fresh copy shows no banner;
  3. Locks -> Safe Locks renders the card, the Winners parlay (top N at 80%+)
     and the Best play (50%+), with the numbers the card's own sizes imply;
  4. the record lists the Winners parlay's own hit rate and each day's result;
  5. a price older than 15 minutes on the viewer's clock reads stale;
  6. the Safe Locks 7-day tile totals the record's graded days;
  7. the ladder tile shows the bank and streak, and the Locks tab's ladder
     card shows today's 5 legs, the stake, the wins needed and the odds.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANDIDATES = [os.environ.get("CHROME"), "/opt/pw-browsers/chromium-1194/chrome-linux/chrome",
              shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chromium-browser")]


def chrome():
    for c in CANDIDATES:
        if c and os.path.exists(c):
            return c
    sys.exit("no Chrome/Chromium found; set CHROME")


def safe_card():
    p = [.952, .952, .94, .94, .94, .94, .94, .935, .935, .935, .915]
    pr = ["-2000"] * 7 + ["-1800"] * 3 + ["-1500"]
    legs = [dict(gid=f"ncaaf:{i}", label=f"Leg {i + 1}", match=f"Game {i + 1}", lg="NCAA FB",
                 league="ncaaf", p=p[i], price=pr[i], status="open", spec=dict(t="under", line=60.5))
            for i in range(11)]
    sizes, P, D = [], 1.0, 1.0
    for i, L in enumerate(legs, 1):
        P *= L["p"]
        D *= 1 + 100 / -int(L["price"])
        if i >= 2:
            sizes.append(dict(n=i, pays=round(D, 2), prob=round(P, 4), american=f"+{round((D - 1) * 100)}"))
    extra = dict(legs[0], label="Same-game idea", extra=True, gid="ncaaf:0")
    return dict(today=dict(locks=legs, available=11, prob=round(P, 4), sizes=sizes, preview=True,
                           extras=[extra]),
                tomorrow=dict(locks=[]))


RECORD = dict(legs=11, won=11, said=94.0, by_rank=[dict(ranks="1-3", won=53, n=64, said=79.0), dict(ranks="4-5", won=37, n=43, said=77.5)], plays=dict(winners=dict(days=3, hit=3, said=81.0),
                                                     best=dict(days=3, hit=2, said=55.0)),
              days=[dict(day="2026-10-17", n=11, won=11, lost=0, void=0, open=0, all_hit=True,
                         plays=dict(winners=dict(n=4, prob=0.81, result="won")))])

PAIRED = dict(run="2026-10-19", rule="promote only if the 95% range is above zero", studies=[dict(
    name="Model weight off (market-only) vs the published picks", baseline="published", proposal="market",
    same="one pick per game", promoted=[], result=dict(all=dict(picks=476, old_won=305, new_won=320, diff=15,
    ci95_diff=[-6, 42], new_won_old_missed=53, old_won_new_missed=38, promote=False)))])

def frontier_fixture():
    def leg(i, p, price):
        return dict(gid=f"nfl:{i}", label=f"Under {40 + i}.5 points", p=p, price=price,
                    match=f"Game {i}", lg="NFL", league="nfl", kind="game", spec=dict(t="under"))
    rows = [dict(target=2.0, standard=0.80, legs=[leg(1, 0.84, "-300"), leg(2, 0.82, "-260"), leg(3, 0.81, "-250")],
                 prob=0.558, total=2.04, n=3, ev=-0.06, exact=True, payout_basis="estimated: product"),
            dict(target=3.0, standard=0.80, legs=[leg(i, 0.81, "-250") for i in range(4, 9)],
                 prob=0.349, total=3.05, n=5, ev=-0.07, exact=True, payout_basis="estimated: product"),
            dict(target=5.0, standard=0.80, legs=None, ceiling=2.74, exact=True),
            dict(target=5.0, standard=0.75, legs=[leg(i, 0.76, "-320") for i in range(9, 15)],
                 prob=0.19, total=5.02, n=6, ev=-0.05, exact=True)]
    ev = dict(sources=[dict(name="Kalshi mid-prices", rows=[dict(band="80-85%", n=1151, games=237, said=82.5,
              hit=83.3, ci95=[80.9, 85.8], first="2026-08-29", last="2026-10-18", verdict="supported")])])
    return dict(today={"0": dict(rows=rows, candidates=120, games=30, excluded=4, excluded_why={"game has started": 4},
                                 settlement="full game", max_legs=6, kind_cap=3)},
                evidence=ev, record=[], backtest=None)


def call_targets_fixture(ms):
    import datetime as dt
    at=dt.datetime.fromtimestamp(ms/1000,dt.timezone.utc)
    legs=[dict(id=f"nhl:{i}",pick=f"Team {i}",price=price,conf=conf,price_at=at.isoformat(),
               prob_at=at.isoformat(),start=(at+dt.timedelta(hours=2)).isoformat(),
               gate=dict(ok=True,what="both goalies confirmed"))
          for i,price,conf in ((1,"-250",84),(2,"-200",82))]
    return dict(as_of=at.isoformat(),standard=.75,max_legs=3,excluded=[],targets=[dict(target=2.,
                ticket=dict(legs=legs,book="DraftKings",joint=.6764016,payout=2.1,value=.42044))])


PROBE = """<script>setTimeout(function(){
  var out = {banner: !!document.getElementById("stalebar")};
  out.firstSlot = typeof slot !== "undefined" ? slot : null;   // the page opens on Scripts (Dec 8)
  var cb = document.querySelector('.days [data-slot="calls"]'); if (cb) cb.click();
  var cl = [].slice.call(document.querySelectorAll("#panel button.copylegs"));
  out.copyCalls = cl.length;
  if (cl[0]) { var t = COPIES[+cl[0].getAttribute("data-copyid")] || ""; out.copyText = t.split("\\n").length; }
  var iso = function(m){ return new Date(Date.now() - m * 60000).toISOString(); };
  out.staleNow = [staleNow({pa: iso(20)}), staleNow({pa: iso(5)}), staleNow({st: true}), staleNow({})];
  out.moreHidden = [].slice.call(document.querySelectorAll("#days .more")).filter(function(x){return !x.hidden}).length;
  var mt = document.getElementById("moreToggle"); if (mt) mt.click();
  out.moreShown = [].slice.call(document.querySelectorAll("#days .more")).filter(function(x){return !x.hidden}).length;
  if (mt) mt.click();
  out.odds = callOdds([{conf: 80}, {conf: 80}]);
  out.band = [bandNote({bv: {band: "50-60", roi: -6.24, roi95: [-9.15, -3.23], n: 3153, skip: true}}),
              bandNote({bv: {band: "90-100", roi: 0.49, roi95: [-1.01, 1.88], n: 485, skip: false}}), bandNote({})];
  var sk = {band: "50-60", roi: -6.24, roi95: [-9.15, -3.23], n: 3153, skip: true};
  out.skipBar = [skipBar([{bv: sk, p: "-120"}, {bv: sk, p: "-118"}, {bv: {band: "90-100", roi: 0.49, n: 485, skip: false}, p: "-900"}]),
                 skipBar([{p: "-900"}])];
  out.venue = [venueNote({p: "-160", vn: [{venue: "FanDuel", price: "-140", dec: 1.7143}, {venue: "DraftKings", price: "-160", dec: 1.625}]}),
               venueNote({p: "-160", vn: [{venue: "DraftKings", price: "-160", dec: 1.625}, {venue: "Kalshi", price: "62\u00a2", dec: 1.6}]}),
               venueNote({p: "-160", vn: []})];
  out.be = [breakEvenBoost(0.08, 10), breakEvenBoost(0.12, 10), breakEvenBoost(0, 10)];
  out.ladderTile = [].slice.call(document.querySelectorAll('#glance [data-goto="locks"]')).map(function(e){return e.textContent})
    .filter(function(t){return /Ladder/.test(t)}).join("");
  out.sweepTile = [].slice.call(document.querySelectorAll('#glance [data-goto="results"]')).map(function(e){return e.textContent}).join("|");
  out.oneIn = [oneIn(0.71), oneIn(4.22e-8)];
  out.ownDog = ownHTML({n: 557, own: 355, market: 396, since: "2026-10-10", splits: [{league: "nhl", mine: 13, n: 29, roi: 4.2}], today: [], dog_n: 111, dog_roi: -20.9});
  out.own = ownHTML({n: 382, own: 232, market: 260, since: "2026-10-05", splits: [{league: "ncaaf", mine: 8, n: 25}, {league: "nba", mine: 5, n: 23}], today: [{league: "nba", match: "MIA @ LAC", own: "LAC", own_p: 60, market: "MIA", market_p: 65}]});
  out.inj = [injNote({inj: {mine: ["Giannis Antetokounmpo (Day-To-Day)"], opp: ["Brandon Ingram (Out)", "Bradley Beal (Out)", "A (Out)", "B (Out)", "C (Out)"]}}), injNote({}), injNote({inj: {mine: [], opp: []}})];
  out.mv = [moveNote({mv: 5}), moveNote({mv: -4}), moveNote({mv: null}), moveNote({})];
  out.yday = [yesterdayHTML({day: "2026-11-03", won: 34, lost: 1, losses: [{league: "efl1", pick: "Charlton Athletic", conf: 70, price: "-310", score: {"Bolton Wanderers": 1, "Charlton Athletic": 0}, tags: ["favourite lost", "close game"], why: "margin 1 · favourite lost · close game", like: {won: 23, n: 27, said: 70}}], expected_losses: 4.2, as_bad_pct: 98.6, lost_by_league: {efl1: 1}, expected_by_league: {efl1: 0.3}}), yesterdayHTML({day: "x", won: 0, lost: 0}), yesterdayHTML({day: "y", won: 5, lost: 4, losses: [], expected_losses: 0.8, as_bad_pct: 0.3, lost_by_league: {uel: 3, nhl: 1}}),
              yesterdayHTML({day: "z", won: 91, lost: 19, losses: [], expected_losses: 29.7, as_bad_pct: 99.5, as_good_pct: 1.2})];
  out.ownTile = [].slice.call(document.querySelectorAll('#glance .k')).map(function(e){return e.textContent}).filter(function(t){return /vs market/.test(t)}).join("|");
  out.kind = [kindLine([{kind: "player props", won: 33, n: 41, said: 79.1}, {kind: "game lines", won: 136, n: 165, said: 77.3}]), kindLine([]),
              kindLine([{kind: "player props", won: 38, n: 47, said: 79, halves: [[13, 15, 79.1], [25, 32, 79.0]]},
                        {kind: "game lines", won: 158, n: 191, said: 76.6, halves: [[82, 99, 78.0], [76, 92, 75.2]]}])];
  out.nextTile = [].slice.call(document.querySelectorAll('#glance .k')).map(function(e){return e.textContent}).filter(function(t){return /Next up/i.test(t)}).join("|");
  var plSave = D.prop_locks;
  D.prop_locks = {standard: 0.7, hour: 12, record: {n: 148, won: 136, hit: 91.9, wilson95: [86.4, 95.3], stated: 87.8, roi: 3.1,
                   by_rank: [{ranks: "1-5", won: 71, n: 73}, {ranks: "6-10", won: 63, n: 69}]}, today: {legs: [{label: "Luka Doncic: 6+ Assists", price: "-400", p: 0.79, match: "LAL @ SAC", status: "open", live: "3rd 4:10", live_score: "LAL 88 - SAC 80", prop_rec: {won: 40, n: 50, said: 80}}]}};
  try { out.plLive = propLocksHTML(); } catch(e) { out.plLive = "ERR " + e; }
  D.prop_locks = plSave;
  out.ladderFirst = [ladderFirst([{tip: "9:30 PM"}, {tip: "7:00 PM"}, {tip: "12:45 PM"}, {tip: "10:00 PM"}]), ladderFirst([{}, {}])];
  out.reasons = [reasonsHTML({since: "2026-10-21", n: 237, tags: [{tag: "favourite lost", n: 130}, {tag: "close game", n: 110}]}), reasonsHTML({n: 0, tags: []})];
  var lrSave = D.locks_record; D.locks_record = Object.assign({}, lrSave, {watch: [{league: "nba", t: "over", won: 10, n: 18, said: 75}]});
  var wpSave = D.watch_pool; D.watch_pool = [{league: "nfl", t: "teamunder", won: 299, n: 388, said: 82}];
  var pfSave = D.pool_form; D.pool_form = [{league: "nfl", t: "teamunder", won: 145, n: 197, said: 81.7}, {league: "mlb", t: "over", won: 90, n: 100, said: 80}, {league: "nhl", t: "spread", won: 136, n: 158, said: 82.5}];
  var ppSave = D.prop_form; D.prop_form = [{league: "nba", market: "Assists", won: 62, n: 76, said: 82.7}];
  out.form = [watchNote({league: "mlb", t: "over"}), watchNote({league: "nhl", t: "spread"}), watchNote({league: "nhl", t: "under"}),
              watchNote({league: "nba", kind: "prop", market: "Assists"}), watchNote({league: "nba", kind: "prop", market: "Points"})];
  D.prop_form = ppSave;
  var rsC = D.results; D.results = Object.assign({}, rsC, {call_cautions: [{league: "ncaaf", band: 70, won: 28, n: 47, said: 75}], draw_losses: {n: 234, lost: 38, drawn: 21}, dc_sides: {home: [310, 402, 74.2], away: [147, 199, 72.6]}, band_records: {"ncaaf|0|55": [21, 30, 57.2], "epl|1|65": [10, 15, 67.0]}});
  var ubS = D.ufc_bands; D.ufc_bands = {"50-60": {won: 482, n: 859, roi: -3.6}, "70-80": {won: 507, n: 650, roi: -0.4}};
  out.ufcN = [ufcNote("ufc", {mc: 55}), ufcNote("ufc", {mc: 74}), ufcNote("nba", {mc: 55})];
  D.ufc_bands = ubS;
  var lkS = D.locks, ldS = D.ladder;
  D.ladder = {bank: 1, target: 10000};
  D.locks = {today: {preview: true, locks: [{label: "A", price: "-200", p: 0.95, match: "X @ Y"}, {label: "B", price: "-200", p: 0.95, match: "Z @ W"},
                                             {label: "C", price: "-200", p: 0.95, match: "Q @ R"}]}};
  out.lprev = ladderPreview();
  D.ladder = {bank: 1, target: 10000, skip: [["nfl", "prop"]]};
  D.locks = {today: {preview: true, locks: [{label: "PropA", price: "+110", p: 0.9, match: "A", league: "nfl", kind: "prop", market: "Receiving Yards"},
                                             {label: "G1", price: "-200", p: 0.8, match: "B", league: "nfl", spec: {t: "over"}},
                                             {label: "G2", price: "-200", p: 0.8, match: "C", league: "nba", spec: {t: "under"}}]}};
  out.lprevSkip = ladderPreview();
  D.ladder = {bank: 1, target: 10000};
  D.locks = {today: {locks: []}, tomorrow: {locks: [{label: "T1", price: "-200", p: 0.8, match: "A"}, {label: "T2", price: "-200", p: 0.8, match: "B"}]}};
  out.lprevTmw = ladderPreview();
  out.lbest = [ladderBest([{p: 0.8, price: "-400", gid: "a"}, {p: 0.8, price: "-400", gid: "b"}, {p: 0.8, price: "-400", gid: "c"},
                           {p: 0.8, price: "-400", gid: "d"}, {p: 0.6, price: "-150", gid: "e"}, {p: 0.95, price: "-5000", gid: "a"}]).map(x => x.gid).sort().join(""),
               ladderBest([{p: 0.97, price: "-2000", gid: "a"}]).length];
  D.locks = lkS; D.ladder = ldS;
  out.likeN = [likeNote("ncaaf", {mc: 57, mp: "Purdue"}), likeNote("epl", {mc: 66, mp: "Tottenham Hotspur or draw"}),
               likeNote("epl", {mc: 66, mp: "Tottenham Hotspur"}), likeNote("ncaaf", {mp: "X"})];
  var pcA = parlayCheck([{p: 0.5, g: "a"}, {p: 0.5, g: "b"}], 5, 25), pcW = parlayCheck([{p: 0.19, g: "w", label: "Washington Wizards"}, {p: 0.8, g: "k", label: "Kincaid 20+"}], 5, 50), pcB = parlayCheck([{p: 0.5, g: "a"}, {p: 0.8, g: "a"}], 0, 0);
  var lkP = D.locks; D.locks = {today: {locks: [{label: "Dalton Kincaid: 20+ Receiving Yards", price: "-417", p: 0.8, match: "BUF @ MIN", league: "nfl"}, {label: "x"}]}};
  out.pcLocks = parlayLegs().filter(x => x.id.startsWith("L:")).map(x => x.label + "|" + x.p + "|" + x.lg);
  var slP = D.slots; D.slots = {today: {nba: {rows: [{mp: "Atlanta Hawks", mc: 52, t: "7:00 PM", lg: "NBA"}]}}};
  D.locks = {today: {locks: [{label: "Over 222.5 points", p: 0.75, match: "Los Angeles Lakers at Atlanta Hawks"}]}};
  var pl = parlayLegs();
  out.pcLink = String(parlayCheck([pl.find(x => x.id === "nba:0:o"), pl.find(x => x.id === "L:0")], 5, 50).same);
  D.slots = slP;
  D.locks = lkP;
  out.pcWeak = parlayText(pcW, 5);
  out.pcheck = [parlayText(pcA, 5), parlayText(pcB, 0), parlayText(null, 5), String(parlayLegs().every(x => typeof x.p === "number"))];
  out.hiS = JSON.stringify(hiSweepParts({cut: 70, today: [8, 0, 2], swept: 3, days: 27, last: "2026-11-11"}));
  out.hiS0 = hiSweepParts({cut: 70, today: [0, 0, 0], swept: 3, days: 27, last: null});
  var lkQ = D.locks, ldQ = D.ladder;
  D.locks = {today: {locks: [{label: "Over 214.5 points", price: "-400", p: 0.75, match: "A at B"}, {label: "K: 2+ Assists", price: "-390", p: 0.78, match: "C @ D"}]}};
  D.ladder = {today: {legs: [{label: "K: 2+ Assists"}], stake: 2.47, pays: 2.4}};
  out.lids = ladderLegIds(parlayLegs()).join(",");
  out.pctS = [pctShown(99.8), pctShown(100), pctShown(99.4), pctShown(67.2), pctShown(undefined)];
  var vS = D.value; D.value = {bets: [], record: {n: 10, won: 4, roi: -5, est_ev: 2, dates: ["2026-10-22", "2026-11-12"],
    by_side: [{side: "home", halves: [{n: 58, won: 23, fair: 46.5, roi: -16.9}, {n: 58, won: 16, fair: 48.4, roi: -57.3}]}],
    prereg: {name: "home-side value bets", since: "2026-11-15", won: 0, n: 0, fair: null, need: 60, verdict: "waiting"}}};
  out.vSide = valueBets(); D.value = vS;
  var psN = D.paths; D.paths = Object.assign({}, psN, {epl: "soccer/eng.1"});
  out.needs = [needLine({label: "Franz Wagner: 6+ Assists"}), needLine({label: "Houston Cougars to win", league: "ncaaf"}),
               needLine({label: "Arsenal to win", league: "epl"}), needLine({label: "Under 241.5 points"}), needLine({label: "Something else"})];
  D.paths = psN;
  out.pcal = [pricedCalHTML({mid: "2026-11-01", rows: [{group: "soccer win", halves: [[104, 127, 72.6], [88, 105, 74.4]]},
                                                        {group: "nhl", halves: [[45, 73, 58], [45, 83, 59]]}]}),
              pricedCalHTML(null), pricedCalHTML({rows: []})];
  out.reach = [JSON.stringify(ladderReach(0.5, 2.42, 10000)), JSON.stringify(ladderReach(20 / 27, 1.55, 10000)),
               ladderReach(0.5, 1, 10000), ladderReach(0, 2, 10000), JSON.stringify(ladderReach(1, 10, 100))];
  out.vCau = [valueCaution({n: 448, won: 180, roi: -11.47, halves: [{n: 252, won: 104, fair: 44.1, roi: -5.0}, {n: 196, won: 76, fair: 45.1, roi: -19.7}]}),
              valueCaution({n: 448, won: 180, roi: 1, halves: [{n: 252, won: 104, fair: 44.1, roi: 5.0}, {n: 196, won: 76, fair: 45.1, roi: -19.7}]}),
              valueCaution({}), valueCaution(null)];
  out.goalCh = [liveGoalChance("nhl", 7.5, false, 5, 2 / 3, 0.7455), liveGoalChance("nhl", 7.5, false, 0, 0, 0.7455),
                liveGoalChance("nhl", 5.5, true, 6, 0.5, 0.6), liveGoalChance("nba", 220.5, false, 100, 0.5, 0.75),
                liveGoalChance("nhl", 7.5, false, 5, 2 / 3, null),
                paceNote({label: "Under 7.5 goals", league: "nhl", p: 0.7455, live: "End of 2nd", live_score: "Los Angeles Kings 2 - New York Islanders 3"})];
  var psS = D.paths; D.paths = Object.assign({}, psS, {epl: "soccer/eng.1"});
  out.socCh = [paceNote({label: "Under 3.5 goals", league: "epl", p: 0.7, live: "HT", live_score: "Arsenal 1 - Chelsea 1"}),
               paceNote({label: "Under 3.5 goals", league: "epl", p: 0.7, live: "90'+4'", live_score: "Arsenal 2 - Chelsea 1"}),
               paceNote({label: "Under 3.5 goals", league: "epl", p: 0.7, live: "Postponed", live_score: "Arsenal 0 - Chelsea 0"}),
               liveGoalChance("epl", 2.5, true, 0, 0, 0.55)];
  D.paths = psS;
  var evL = function (state, done, det) { return {competitions: [{status: {type: {state: state, completed: done, shortDetail: det}},
    competitors: [{homeAway: "away", score: "52", team: {displayName: "Toronto Raptors"}}, {homeAway: "home", score: "54", team: {displayName: "Philadelphia 76ers"}}]}]}; };
  out.legLive = [JSON.stringify(legLive(evL("in", false, "2:23 - 2nd"))), JSON.stringify(legLive(evL("post", true, "Final"))),
                 legLive(evL("pre", false, "7:00 PM")), legLive({}), legLive(null)];
  D.locks = lkQ; D.ladder = ldQ;
  out.outsN = [outsNote({outs: {"New York Knicks": ["Josh Hart"], "Cleveland Cavaliers": ["Sam Merrill", "Jaylon Tyson"]}}), outsNote({}), outsNote(null)];
  out.noprops = [noPropsNote({legs: [{kind: "prop"}, {kind: "game"}], no_props: {n: 3, pays: 2.05, prob: 0.43, labels: ["Over 1.5", "A +3.5", "B to win"]}}),
                 noPropsNote({legs: [{kind: "game"}], no_props: {n: 3, pays: 2.05, prob: 0.43, labels: ["x"]}}), noPropsNote({})];
  out.lskip = [ladderSkip({all: [12, 24, 2.22], without: [13, 24, 2.32]}), ladderSkip(null)];
  out.ltypes = [ladderTypes({win: {won: 6, n: 6}, prop: {won: 9, n: 12}, total: {won: 8, n: 9}}), ladderTypes({}),
    ladderTypes({win: {won: 7, n: 12, said: 76}, total: {won: 19, n: 22, said: 75.5}})];
  out.lkinds = [ladderKinds({game: {won: 16, n: 18, said: 75.7}, prop: {won: 7, n: 10, said: 79.3}}), ladderKinds({}), ladderKinds(undefined)];
  var rsB = D.results; D.results = Object.assign({}, rsB, {b2b: {mine: [3, 9, 56.4], theirs: [17, 25, 61.1]}});
  out.b2bN = [b2bNote({b2b: "mine"}), b2bNote({b2b: "theirs"}), b2bNote({})];
  D.results = rsB;
  out.drawn = [drawNote({sw: true}), drawNote({sw: false}), drawNote({}), drawNote({sd: "a"}), drawNote({sd: "h"})];
  out.bandc = [bandCaution("ncaaf", 72.5), bandCaution("ncaaf", 81), bandCaution("nfl", 72), bandCaution("ncaaf", undefined)];
  D.results = rsC;
  var bpSave = D.bright_pool; D.bright_pool = [{league: "nhl", t: "over", won: 131, n: 149, said: 84}];
  out.bright = [watchNote({league: "nhl", t: "over"}), watchNote({league: "nhl", t: "under"})];
  D.bright_pool = [{league: "nhl", t: "over", won: 131, n: 149, said: 84, games: 40}];
  out.brightG = watchNote({league: "nhl", t: "over"});
  var tlSave = D.ten_leg;
  D.ten_leg = {today: {n: 1, chance: 0.93, pays: 1.05, us_only: true,
                       legs: [{label: "Over 200.5 points", price: "-2000", p: 0.93, match: "A at B", league: "nba", status: "open"}]},
               record: {days: 14, cashed: 12, stated: 0.41, pays: 1.64},
               sizes: [{n: 6, days: 14, cashed: 13, pays: 1.34}, {n: 10, days: 14, cashed: 12, pays: 1.64}],
               alt2x: {n: 14, chance: 0.27, pays: 2.02, cashed: 8, days: 13, vs: {days: 14, alt: 9, ladder: 4}}};
  out.tenLeg = tenLegHTML();
  D.ten_leg = tlSave;
  out.tdAll = [tdEveryone({everyone: [{name: "A. Runner", p: 0.45, p2: 0.12, pfirst: 0.11, price: "-110"}]}),
               tdEveryone({everyone: [{name: "Old", p: 0.4}]})];
  D.bright_pool = bpSave;
  var ssSave = D.spread_sides; D.spread_sides = [{league: "nhl", side: "getting", all: [277, 322, 82.6], halves: [[141, 164, 82.6], [136, 158, 82.5]]},
                                                 {league: "nfl", side: "getting", all: [400, 502, 82.2], halves: [[214, 260, 82.0], [186, 242, 82.4]]}];
  var sbSave = D.spread_band_watch; D.spread_band_watch = [{league: "ncaaf", band: "getting 7-13.5", won: 247, n: 336, said: 82}];
  out.sband = [watchNote({league: "ncaaf", spec: {t: "spread", line: 10.5}}), watchNote({league: "ncaaf", spec: {t: "spread", line: 15.5}})];
  D.spread_band_watch = sbSave;
  out.sides = [watchNote({league: "nhl", spec: {t: "spread", line: 1.5}}), watchNote({league: "nfl", spec: {t: "spread", line: 7.5}}),
               watchNote({league: "nhl", spec: {t: "spread", line: -1.5}})];
  D.spread_sides = ssSave;
  out.watch = [watchNote({league: "nba", spec: {t: "over"}}), watchNote({league: "nba", t: "under"}), watchNote({league: "nba", kind: "prop", t: "over"}),
               watchNote({league: "nfl", t: "teamunder"})];
  D.watch_pool = wpSave; D.pool_form = pfSave;
  D.locks_record = lrSave;
  out.pace = [paceNote({label: "Over 205.5 points", league: "nba", live: "9:23 - 2nd", live_score: "Detroit Pistons 25 - Philadelphia 76ers 33"}),
              paceNote({label: "Under 5.5 goals", league: "nhl", live: "End of 2nd", live_score: "A 1 - B 2"}),
              paceNote({label: "Luka Doncic: 6+ Assists", league: "nba", live: "1st", live_score: "A 1 - B 2"}),
              paceNote({label: "Over 205.5 points", league: "nba", live: "20.2 - 4th", live_score: "Detroit Pistons 104 - Philadelphia 76ers 109"}),
              paceNote({label: "Over 220.5 points", league: "nba", live: "30.5 - 4th", live_score: "A 100 - B 100"}),
              paceNote({label: "Utah Mammoth under 4.5 goals", league: "nhl", live: "0:39 - 1st", live_score: "Montreal Canadiens 2 - Utah Mammoth 2"}),
              paceNote({label: "Florida Atlantic Owls under 41.5 points", league: "ncaaf", live: "9:59 - 1st", live_score: "Florida Atlantic Owls 7 - UTSA Roadrunners 0"})];
  out.soFar = [soFar({so_far: 2, line: "4+", market: "Assists"}), soFar({so_far: 3, line: "2+", market: "Assists"}), soFar({line: "2+"}), soFar({so_far: 0, line: "5+", market: "Receiving Yards"}),
                soFar({so_far: 8, line: "25+", market: "Receiving Yards", league: "nfl", live: "3:19 - 2nd"}),
                soFar({so_far: 8, line: "25+", market: "Receiving Yards", league: "nfl", live: "10:00 - 1st"})];
  out.safe = [safeNote({mc: 54, safe: {label: "Ottawa Senators under 5.5 goals", price: "-1450", p: 0.89}}), safeNote({mc: 80, safe: {label: "Over 204.5 points", price: "-2000", p: 0.9}}), safeNote({mc: 54})];
  out.upset = upsetHTML({min: 40, record: {n: 797, won: 295, said: 45.4, beating: false, halves: [{n: 685, won: 252, said: 45.5}, {n: 112, won: 43, said: 45.1}]},
                         today: [{league: "nhl", match: "OTT @ BUF", favourite: "Buffalo Sabres", dog: "OTT", chance: 46, tip: "7:30 PM", signals: ["my model picks them", "price moving their way"], result: "won"},
                                 {league: "nba", match: "PHI @ DET", favourite: "Detroit Pistons", dog: "PHI", chance: 45, result: "won"},
                                 {league: "nba", match: "CLE @ OKC", favourite: "Oklahoma City Thunder", dog: "CLE", chance: 45, result: "lost"}]});
  out.met = [ladderProgress([{status: "won"}, {status: "won"}, {status: "won"}, {status: "open", so_far: 4, line: "2+", live: "4th"}, {status: "open", so_far: 3, line: "6+", live: "2nd"}]),
             ladderProgress([{status: "won"}, {status: "open", label: "Over 205.5 points", live_score: "A 110 - B 100"}]),
             ladderProgress([{status: "won"}, {status: "won"}, {status: "won"}, {status: "won"}, {status: "open", label: "Austin Reaves: 4+ Assists", p: 0.78, so_far: 1, line: "4+", live: "3rd"}]),
             ladderProgress([{status: "won"}, {status: "lost", label: "X"}, {status: "open", label: "Y", p: 0.8}])];
  out.lbar = [ladderBar(9.57, 10000, function(v){return "$" + v.toFixed(2)}), ladderBar(100, 10000, function(v){return "$" + v.toFixed(2)})];
  var kl = function(n, p, pr){ var a = []; for (var i = 0; i < n; i++) a.push({p: p, price: pr}); return a; };
  out.ladderK = [ladderK(kl(5, 0.8, "-200"), 1, 10000).length, ladderK(kl(2, 0.8, "-200"), 1, 10000).length,
                 ladderK(kl(10, 0.97, "-1000"), 1, 10000).length];
  out.lflex = [ladderFlex(kl(10, 0.95, "-200"), 1, 10000).length, ladderFlex(kl(10, 0.6, "+150"), 1, 10000).length,
               ladderFlex(kl(10, 0.97, "-2000"), 1, 10000).length, ladderFlex([], 1, 10000).length];
  out.lopts2 = ladderOptions({legs: [1, 2, 3], options: [{legs: 1, prob: 0.9, pays: 1.5, need: 23, reach: 0.09, in_band: false}, {legs: 3, prob: 0.5, pays: 3.0, need: 9, reach: 0.002, in_band: true}]});
  out.lcounts = [ladderCounts([{legs: 2, won: 15, n: 20, pays: 1.55}, {legs: 4, won: 10, n: 20, pays: 2.41}], [{legs: 4, won: 11, n: 22, pays: 2.39}]), ladderCounts([])];
  out.llog = ladderLog([{day: "2026-11-06", stake: 1, pays: 3.101, result: "lost", n: 5, lost_on: ["Austin Reaves: 4+ Assists"]},
                        {day: "2026-11-05", stake: 3.1, pays: 3.05, result: "won", n: 3, lost_on: []}], function(v){ return "$" + v.toFixed(2); });
  out.lopts = ladderOptions({legs: [1, 2, 3], options: [{legs: 3, prob: 0.5, pays: 1.9, need: 12, reach: 0.000244}, {legs: 5, prob: 0.3, pays: 3.0, need: 8, reach: 0.0000656}]});
  out.teamTag = [teamTag({t: "teamunder"}), teamTag({spec: {t: "teamover"}}), teamTag({t: "under"}), teamTag({})];
  out.egOrder = [egOrder([{p: 0.9, tip: "10:00 PM"}, {p: 0.95, tip: "7:00 PM"}, {p: 0.92, tip: "12:45 PM"}], "time").map(function(x){return x.tip}).join(","),
                 egOrder([{p: 0.9, tip: "10:00 PM"}, {p: 0.95, tip: "7:00 PM"}], "chance").map(function(x){return x.p}).join(",")];
  out.need = ["Utah Mammoth under 4.5 goals", "Florida Atlantic Owls under 41.5 points", "James Madison Dukes -3.5", "Sacramento State Hornets +35.5",
              "Ja'Kobi Lane: 5+ Receiving Yards", "Over 205.5 points", "Real Madrid or draw", "Barcelona to win"].map(function(l){return needLine({label: l})});
  var ldS = D.ladder; D.ladder = {start: "2026-11-03", target: 10000, bank: 1, runs: 1, streak: 0, best: 9.57, history: [],
                                    ended: {start: "2026-11-03", peak: 9.57, lost_on: ["Florida Atlantic Owls under 41.5 points"]}};
  try { out.ladEnded = ladderHTML(); } catch(e) { out.ladEnded = "ERR " + e; }
  D.ladder = {start: "2026-11-03", target: 10000, bank: 1, runs: 5, streak: 0, best: 9.57, history: [], wins_needed: 14,
              today: {legs: [], stake: 1, pays: 2.08, prob: 0.48, vs_top4: {prob: 0.41, pays: 2.44},
                     options: [{legs: 3, prob: 0.5, pays: 1.9, need: 12, reach: 0.0002, in_band: false}, {legs: 4, prob: 0.41, pays: 2.44, need: 10, reach: 0.0001, in_band: true}]}};
  try { out.ladBest = ladderHTML(); } catch(e) { out.ladBest = "ERR " + e; }
  D.ladder = ldS;
  out.caution = [cautionLine({flagged: {won: 3, n: 7, said: 75.3}, other: {won: 75, n: 90, said: 75.4}}), cautionLine({flagged: {won: 0, n: 0}})];
  var wpS2 = D.watch_pool; D.watch_pool = [{league: "nba", t: "over", won: 882, n: 1120, said: 82}];
  out.cautions = cautionsHTML(); D.watch_pool = wpS2;
  var pfS3 = D.pool_form, ccS3 = D.cold_check, wpS3 = D.watch_pool, lrS3 = D.locks_record, slS3 = D.safe_locks_record;
  D.watch_pool = []; D.locks_record = {}; D.safe_locks_record = {};
  D.pool_form = [{league: "ncaaf", t: "spread", won: 185, n: 252, said: 82}, {league: "nhl", t: "over", won: 60, n: 69, said: 84}];
  D.cold_check = {cold: [1261, 1524, 81.7], rest: [4856, 5850, 81.7]};
  D.prereg = {name: "college + NFL spreads getting 7-13.5 points", won: 30, n: 40, said: 82, need: 100, verdict: "waiting"};
  out.cautionsCold = cautionsHTML();
  out.prereg = [preregNote({name: "x", won: 0, n: 0, said: null, need: 100, verdict: "waiting"}),
                preregNote({name: "x", won: 70, n: 100, said: 82, need: 100, verdict: "short"}), preregNote(null),
                preregNote({name: "NFL 14+", won: 0, n: 0, said: null, need: 100, verdict: "waiting", since: "2026-11-14"})];
  D.prereg = undefined;
  D.pool_form = []; out.cautionsNone = cautionsHTML();
  D.pool_form = pfS3; D.cold_check = ccS3; D.watch_pool = wpS3; D.locks_record = lrS3; D.safe_locks_record = slS3;
  var vS = D.value; D.value = {bets: [], sure: [], record: {n: 328, won: 137, roi: -5.6, est_ev: 3.1, dates: ["2026-10-22", "2026-11-06"], halves: [{n: 234, won: 99, fair: 44.0, roi: -2.3}, {n: 137, won: 52, fair: 45.0, roi: -19.3}],
                                                              recent: {n: 98, won: 40, fair: 46.3, roi: -14.2, since: "2026-10-31"},
                                                              by_edge: [{band: "2-4%", n: 128, won: 53, roi: 4.2}, {band: "4%+", n: 37, won: 11, roi: -37.3}]}};
  try { out.valueRec = valueBets(); } catch(e) { out.valueRec = "ERR " + e; }
  D.value = vS;
  var lrK = D.locks_record, srK = D.safe_locks_record;
  D.locks_record = Object.assign({}, lrK, {kinds: {"nhl|teamunder": [8, 11]}}); D.safe_locks_record = Object.assign({}, srK, {kinds: {"nhl|teamunder": [26, 29], "nba|prop:Assists": [5, 5]}});
  out.kindRec = [kindRec({league: "nhl", spec: {t: "teamunder"}}), kindRec({league: "nba", kind: "prop", market: "Assists"}), kindRec({league: "nfl", t: "spread"})];
  D.locks_record = lrK; D.safe_locks_record = srK;
  out.lockMeaning = [lockMeaning({legs: 227, won: 187}, false), lockMeaning({legs: 190, won: 172}, true), lockMeaning({}, false)];
  out.lchart = [ladderChart([{day: "2026-11-03", run: 1, bank: 3.07}, {day: "2026-11-04", run: 1, bank: 9.57}, {day: "2026-11-05", run: 1, bank: 0}]), ladderChart([])];
  out.tileGoto = [].slice.call(document.querySelectorAll('#glance .k')).map(function(e){return e.getAttribute("data-goto") || ""});
  out.tiles7 = [].slice.call(document.querySelectorAll("#glance .k")).map(function(e){return e.textContent})
    .filter(function(t){return /7 days/.test(t)});
  var b = [].slice.call(document.querySelectorAll("button")).filter(function(x){return /^Locks/.test(x.textContent)})[0];
  if (b) b.click();
  setTimeout(function(){
    var s = document.querySelector('[data-lkmode="safe"]'); if (s) s.click();
    setTimeout(function(){
      out.bannerOnLocks = !!document.getElementById("stalebar");
      out.everyGame = [].slice.call(document.querySelectorAll("#panel .sweep")).map(function(e){return e.textContent}).filter(function(t){return /Every game/.test(t)}).join(" | ");
      out.ladderCard = [].slice.call(document.querySelectorAll("#panel .sweep")).map(function(e){return e.textContent})
        .filter(function(t){return /Ladder challenge/.test(t)}).join(" | ");
      try { out.ladderLast = ladderLast({day: "2026-11-03", result: "lost", stake: 3.07, after: 0, legs: [{label: "Leg X", status: "lost", score: "A 1 - B 2"}]}, function(v){return "$" + v.toFixed(2)}); } catch(e) { out.ladderLast = "ERR " + e; }
      out.betFirst = /Ticket to bet: doubles your stake/.test((document.getElementById("panel") || {}).textContent || "");
      out.heading = (document.querySelector(".parlays h3") || {}).textContent || "";
      out.legs = ((document.querySelector(".parlays ul.legs") || {}).children || []).length;
      out.record = [].slice.call(document.querySelectorAll(".parlays details")).map(function(e){return e.textContent}).join(" | ");
      out.bars = [].slice.call(document.querySelectorAll(".coinbar")).map(function(e){return e.textContent});
      var r = [].slice.call(document.querySelectorAll("button")).filter(function(x){return /^Results/.test(x.textContent)})[0];
      if (r) r.click();
      setTimeout(function(){
        out.health = ((document.getElementById("health") || {}).textContent || "");
        out.results = ((document.getElementById("panel") || {}).textContent || "");
        var tg = [].slice.call(document.querySelectorAll("button")).filter(function(x){return /^Targets/.test(x.textContent)})[0];
        if (tg) tg.click();
        setTimeout(function(){
          var st = document.querySelector('[data-tgstd="0.8"]'); if (st) st.click();
          setTimeout(function(){
            out.targets = ((document.getElementById("panel") || {}).textContent || "");
            out.current = liveCallTargets(D.call_targets);
            var oldNow = Date.now;
            Date.now = function(){ return oldNow() + 20*60000; };
            out.expiredCurrent = liveCallTargets(D.call_targets);
            Date.now = oldNow;
            document.title = "UICHECK " + JSON.stringify(out);
          }, 300);
        }, 300);
      }, 300);
    }, 300);
  }, 300);
}, 500);</script>"""


EVERY = dict(preview=False, record=dict(n=427, won=386, hit=90.4, stated=88.5, roi=-3.0, days=14, since="2026-10-21", swept=0, last=dict(day="2026-11-04", won=27, n=30),
                                             by_league=[dict(league="NCAAF", won=86, n=91), dict(league="NBA", won=82, n=89)],
                                             by_type=[dict(type="game totals", won=137, n=149), dict(type="underdog +points", won=53, n=58)],
                                             by_start=[dict(when="before 5 PM", won=164, n=189), dict(when="8 PM or later", won=100, n=107)],
                                             by_group={"US leagues": [[134, 145, 90.0], [153, 167, 90.2]], "soccer and other": [[51, 56, 84.0], [57, 74, 84.0]]}),
             today=[dict(gid="nhl:1", label="Winnipeg Jets +4.5", price="-2000", p=0.917, match="WPG at MTL", league="nhl",
                         tip="7:00 PM", status="won", score="WPG 5 - MTL 4"),
                    dict(gid="nba:2", label="Over 200.5 points", price="-900", p=0.9, match="A at B", league="nba",
                         tip="7:30 PM", status="open", score=None, alt=dict(venue="Kalshi", ask=0.88, dec=1.125, american="-800", gain=0.0125)),
                    dict(gid="nhl:3", label="Under 9.5 goals", price="-1500", p=0.9, match="C at D", league="nhl",
                         tip="7:00 PM", status="open", score=None, live="2nd 5:12", live_score="C 1 - D 1")])
LADDER = dict(start="2026-11-03", target=10000.0, bank=3.05, runs=1, streak=1, best=3.05, wins_needed=8,
              log=[dict(day="2026-11-02", stake=1.0, result="won", pays=3.05)],
              legs_record=dict(won=13, n=14, said=76.4), tickets=dict(won=2, n=3),
              chance_to_target=0.0000656, history=[dict(start="2026-10-20", status="lost", days=2, peak=3.1, lost_on=["Under 9.5 goals"]),
                                                    dict(start="2026-11-03", status="live", days=1, peak=3.05)],
              today=dict(stake=3.05, pays=3.06, prob=0.30, result="open",
                         legs=[dict(label=f"Ladder leg {i + 1}", price="-300", p=0.79, match=f"Game {i + 1}",
                                    status="won" if i == 0 else "open", score="A 3 - B 2" if i == 0 else None,
                                    tip="7:30 PM", lg="NHL", **(dict(live="2nd 10:00", live_score="A 1 - B 0") if i == 1 else {}),
                                    **(dict(kind_rec=dict(won=13, n=17)) if i == 2 else {}),
                                    **(dict(kind_rec=dict(won=8, n=12), prop_rec=dict(won=126, n=148, said=85), league="nfl", market="Receiving Yards") if i == 3 else {}))
                               for i in range(5)]))


def render(captured_ms, health=None, skipped=None):
    s = open(os.path.join(ROOT, "board.html")).read()
    s = re.sub(r'"captured":\d+', f'"captured":{captured_ms}', s, count=1)
    s = s.replace("const D = {", 'const D = {"safe_locks":' + json.dumps(safe_card())
                  + ',"safe_locks_record":' + json.dumps(RECORD) + ',"paired":' + json.dumps(PAIRED) + ',"frontier":' + json.dumps(frontier_fixture()) + ',"call_targets":' + json.dumps(call_targets_fixture(captured_ms)) + ',"health":' + json.dumps(health) + (',"skipped_parts":' + json.dumps(skipped) if skipped else '') + ',"ladder":' + json.dumps(LADDER) + ',"every_game":' + json.dumps(EVERY) + ',', 1)
    s = s.replace('"live":[],"feed":', '"live":[{"pick":"X","winning":false},{"pick":"Y","winning":true}],"feed":', 1)
    s = s.replace('"results":{', '"results":{"roi_types":[{"group":"Soccer win-or-draw","n":793,"halves":[-1.9,-8.7]},{"group":"NFL","n":83,"halves":[3.3,8.4]}],"today_losses_by":[{"league":"uel","n":6},{"league":"uecl","n":4}],"today_expected":5.4,"today_rarity":{"expected_losses":4.8,"as_bad_pct":18.1},"broke_on":{"pick":"Trabzonspor","conf":67},"moves":{"against":{"n":81,"won":48,"price":71.9}},"moves_halves":{"for":[[72,88,77.0],[116,146,77.0]],"against":[[39,50,70.0],[37,64,72.0]]},"own":{"n":382,"own":232,"market":260,"today":[{},{}]},"next_up":[{"tip":"12:45 PM","league":"ucl","match":"RMA @ AEK","conf":78,"pick":"Real Madrid","price":"-450"}],', 1)
    i = s.rfind("</body>")
    s = s[:i] + PROBE + s[i:]
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as fh:
        fh.write(s)
    dom = subprocess.run([chrome(), "--headless=new", "--no-sandbox", "--disable-gpu",
                          "--window-size=485,1000", "--virtual-time-budget=5000", "--dump-dom",
                          "file://" + fh.name], capture_output=True, text=True, timeout=60).stdout
    os.unlink(fh.name)
    m = re.search(r"<title>UICHECK (.*?)</title>", dom)
    if not m:
        sys.exit("page did not finish rendering (no UICHECK title)")
    import html
    return json.loads(html.unescape(m.group(1)))


def main():
    fails = []
    now = int(time.time() * 1000)
    sick = dict(day="2026-10-18", checked=5, stuck=["props mlb:1|x|RBIs|1+"],
                trailing=[dict(name="props uel Shots", hit=40.0, said=84.3, n=20, flag=True)],
                integrity=[["D.locks.today.locks[0].p", "chance outside 0-1", "1.3"]],
                stale_inputs=[["football/nfl", 95]])
    old = render(now - 45 * 60000, sick, ["pool_form: KeyError"])
    new = render(now, dict(day="2026-10-18", checked=5, stuck=[], trailing=[]))
    print("stale copy:", old)
    print("fresh copy:", new)
    if not (old["banner"] and old["bannerOnLocks"]):
        fails.append("stale copy must show the banner on every tab")
    if new["banner"] or new["bannerOnLocks"]:
        fails.append("fresh copy must not show the banner")
    if new["heading"].strip() != "Safe Locks" or new["legs"] != 11:
        fails.append(f"Safe Locks card not rendered: {new['heading']!r}, {new['legs']} legs")
    bars = " | ".join(new["bars"])
    if "Winners parlay: the top 4 legs" not in bars or "est. 80% to all hit" not in bars:
        fails.append("Winners parlay line missing or wrong: " + bars)
    if "Best play: the top 10 legs" not in bars or "est. 54% to all hit" not in bars:
        fails.append("Best play line missing or wrong: " + bars)
    if "By place on the card: #1-3 53 of 64 (83% vs 79%) · #4-5 37 of 43 (86% vs 77.5%)." not in new["record"]:
        fails.append("Locks record by place on the card missing: " + new["record"][-400:])
    if "Winners parlay hit 3 of 3 days (81% promised)" not in new["record"] \
            or "top 4 (81%): hit" not in new["record"]:
        fails.append("Safe Locks record must show the Winners parlay's own record: " + new["record"][-300:])
    if "Same-game ideas (1)" not in new["record"] or new["legs"] != 11:
        fails.append("same-game ideas must be listed apart from the card's 11 legs: " + new["record"][:200])
    if "5 problems found" not in old["health"] or "Old input: football/nfl" not in old["health"] or "props uel Shots" not in old["health"] \
            or "Never settled" not in old["health"] or "Bad data: chance outside 0-1" not in old["health"]:
        fails.append("health box must list the trailing split and the stuck record: " + old["health"])
    if "2 losses against about 4.8 expected · within normal swings (18% of days this far in have as many or more)" not in new["results"]:
        fails.append("today rarity line missing: " + new["results"][:600])
    if "Winning often vs winning money" not in new["results"] or "Soccer win-or-draw-1.9%-8.7%793" not in new["results"] \
            or "NFL+3.3%+8.4%83" not in new["results"]:
        fails.append("Results must show the money-at-taken-price table: " + new["results"][-800:])
    if "every loss so far is soccer" in new["results"]:
        fails.append("the all-soccer note needs 4+ losses (the fixture has 2)")
    if "their chances said about 5.4 wins" not in new["results"] or "Losses by competition: UEL 6, UECL 4" not in new["results"]:
        fails.append("Results header must give the expected wins: " + new["results"][:200])
    if "Changes tested" not in new["results"] or "New right, old wrong" not in new["results"] \
            or "-6 to 42" not in new["results"]:
        fails.append("Results must list each tested change with both directions: " + new["results"][-300:])
    tg = new["targets"]
    for want in ("cash chance (est.)", "55.8%", "Unavailable at 80%+ legs", "most a ticket of those legs can pay today is 2.74x",
                 "at a lower standard (75%+ legs)", "What 80%+ legs have done", "1151", "supported",
                 "Bankroll challenge", "wins in a row", "chance of losing"):
        if want not in tg:
            fails.append("Targets tab missing: " + want + " | " + tg[:300])
            break
    if new.get("firstSlot") != "scripts":
        fails.append(f"the page must open on Scripts, not {new.get('firstSlot')}")
    if not new.get("copyCalls") or new.get("copyText", 0) < 2:
        fails.append(f"Calls must have a Copy legs button holding the legs: {new.get('copyCalls')} buttons, {new.get('copyText')} lines")
    if (new.get("moreHidden"), new.get("moreShown")) != (0, 7):   # 8 until the Lottery was retired Dec 8
        fails.append(f"secondary sections must sit behind More: {new.get('moreHidden')} shown, {new.get('moreShown')} after opening")
    if "64%" not in (new.get("odds") or "") or "1.6 of 2" not in (new.get("odds") or ""):
        fails.append("outcome odds: two 80% calls must read 64% all win, 1.6 expected: " + (new.get("odds") or "")[:200])
    be = new.get("be") or []
    if len(be) != 3 or abs(be[0] - (1 / 0.08 - 1) / 9 + 1) > 1e-9 or be[1] != 0 or be[2] is not None:
        fails.append(f"break-even boost: 8% at 10x needs +27.8%, 12% needs none: {be}")
    vn = new.get("venue") or ["", "", "x"]
    if "FanDuel -140" not in vn[0] or "+5.5%" not in vn[0] or "best price here" not in vn[1] or vn[2] != "":
        fails.append(f"venue note must name the better venue and its gain: {vn}")
    if new.get("oneIn") != ["71%", "1 in 23,696,682"]:
        fails.append("oneIn wrong: " + repr(new.get("oneIn")))
    eg = new.get("everyGame", "")
    if not all(x in eg for x in ("Every game: its safest bet (3 games, 1–0 so far)", "Live: 2nd 5:12 · C 1 - D 1", "Needs: Both teams together: 201 or more points", "Pays more at Kalshi: 88¢ (-800 after fee), $10 wins $1.25 vs $1.11 at FanDuel", "386 of 427", "90.4%",
                                   "Winnipeg Jets +4.5", "WPG 5 - MTL 4", "By league: NCAAF 86/91, NBA 82/89.", "By type: game totals 137/149, underdog +points 53/58.", "By start time: before 5 PM 164/189, 8 PM or later 100/107.", "US leagues by half: 92% vs 90%, then 92% vs 90% (on or ahead both times).",
                                   "Soccer and other by half: 91% vs 84%, then 77% vs 84% (mixed).", "Sweep odds: all 3 win 74%; the top 3 win 74%. The whole list has swept on 0 of 14 days. Last graded list (2026-11-04): 27 of 30.", "$10 on each (3 bets, $30 staked): +$2.28 if every one wins; expected −$0.77 from the stated chances.", "set at 8 AM", "By start time")):
        fails.append("every game section wrong: " + eg)
    ow = new.get("own", "")
    if not all(x in ow for x in ("mine 232 right (60.7%)", "260 (68.1%)", "The market is ahead", "I take LAC</b> (60%)", "Where we disagreed, I was right: NCAAF 8 of 25, NBA 5 of 23.")):
        fails.append("own picks section wrong: " + ow)
    ij = new.get("inj") or ["", "x", "x"]
    if not ("my side: Giannis Antetokounmpo (Day-To-Day)" in ij[0] and "their side: Brandon Ingram (Out), Bradley Beal (Out), A (Out), B (Out) +1" in ij[0]) or ij[1] or ij[2]:
        fails.append("injury note wrong: " + repr(ij))
    mv = new.get("mv") or ["", "", "x", "x"]
    if not ("Money moving my way</b> (+5 pts" in mv[0] and "Price moved against it</b> (-4 pts" in mv[1]
            and "won 48 of 81 (59%) against 71.9% priced" in mv[1]) or mv[2] or mv[3]:
        fails.append("move note wrong: " + repr(mv))
    if not ("All time, by half: 82% vs 77%, then 79% vs 77% at the closing price (ahead both times)." in mv[0]
            and "All time, by half: 78% vs 70%, then 58% vs 72% at the closing price (mixed)." in mv[1]):
        fails.append("move halves wrong: " + repr(mv))
    yd = new.get("yday") or ["", "x"]
    if not all(x in yd[0] for x in ("Yesterday (2026-11-03): 34&ndash;1", "EFL1 Charlton Athletic at 70% (-310)",
                                    "Bolton Wanderers 1 &ndash; Charlton Athletic 0", "favourite lost, close game", "margin 1")) or yd[1]:
        fails.append("yesterday section wrong: " + repr(yd))
    if not ("expect about <b>4.2 losses</b>; 1 came in" in yd[0] and "about <b>99%</b> of the time, so it was within normal swings" in yd[0]
            and "Losses by league: EFL1 1 (0.3 expected)." in yd[0] and len(yd) > 2 and "about <b>0%</b> of the time &ndash; unusually bad" in yd[2]
            and "UEL 3, NHL 1" in yd[2]):
        fails.append("yesterday rarity wrong: " + repr(yd))
    if not (len(yd) > 3 and "an unusually good day: only 1% of days go this well." in yd[3]):
        fails.append("yesterday good-day note wrong: " + repr(yd[3:] if len(yd) > 3 else yd))
    if "Picks like it: 23 of 27 (85% vs 70% stated) &ndash; a bad beat on a sound kind of pick" not in yd[0]:
        fails.append("yesterday like-record wrong: " + yd[0][:600])
    if "margin 1 · favourite lost" in (yd[0] if yd else ""):
        fails.append("yesterday section repeats its tags: " + yd[0])
    ot = new.get("ownTile", "")
    if not ("My picks vs market" in ot and "232–260" in ot and "same 382 games, prices hidden · 2 splits today" in ot):
        fails.append("own tile wrong: " + ot)
    kd = new.get("kind") or ["", "x"]
    if "By type: player props 33 of 41 (80% vs 79.1% stated) &middot; game lines 136 of 165 (82% vs 77.3% stated)." not in kd[0] or kd[1]:
        fails.append("kind line wrong: " + repr(kd))
    if not (len(kd) > 2 and "player props 38 of 47 (81% vs 79% stated; halves 87% vs 79%, 78% vs 79%, mixed across halves)" in kd[2]
            and "game lines 158 of 191 (83% vs 76.6% stated; halves 83% vs 78%, 83% vs 75%, ahead in both halves)" in kd[2]):
        fails.append("kind halves wrong: " + repr(kd))
    nt = new.get("nextTile", "")
    if not ("12:45 PM" in nt and "Real Madrid 78% (-450) · RMA @ AEK" in nt):
        fails.append("next tile wrong: " + nt)
    pl = new.get("plLive", "")
    if "<b>Live:</b> 3rd 4:10 &middot; LAL 88 - SAC 80" not in pl or "Props like this: 40 of 50 (80% vs 80% stated)" not in pl \
            or "By place on the card: #1-5 71/73, #6-10 63/69." not in pl:
        fails.append("prop locks live line wrong: " + pl[-400:])
    if new.get("ladderFirst") != ["4 to play, first at 12:45 PM", "2 to play"]:
        fails.append("ladder first-leg line wrong: " + repr(new.get("ladderFirst")))
    rz = new.get("reasons") or ["", "x"]
    if not ("Why picks lost, last 14 days</b> (237 losses)" in rz[0] and "favourite lost</td><td class=\"num\">130" in rz[0] and "width:85%" in rz[0]) or rz[1]:
        fails.append("loss reasons wrong: " + repr(rz)[:300])
    wn = new.get("watch") or ["", "x", "x"]
    if "Caution:</b> NBA overs on Locks have won 10 of 18 against 75% stated" not in wn[0] or wn[1] or wn[2] \
            or "NFL team unders at 70-95% across every saved FanDuel line have won 299 of 388 against 82% stated" not in (wn[3] if len(wn) > 3 else ""):
        fails.append("watch note wrong: " + repr(wn))
    cc = new.get("cautionsCold", "")
    if not ("running cold (1)" in cc and "<b>Running cold, last 7 days</b> (every saved line at 70-95%): NCAAF spreads 185 of 252 (73% vs 82%)." in cc
            and "won 82.7% the next day against 83.0% for the rest" in cc and "NHL" not in cc and not new.get("cautionsNone")):
        fails.append("running-cold block wrong: " + cc[:500] + " | " + repr(new.get("cautionsNone", ""))[:100])
    un = new.get("ufcN") or ["", "", "x"]
    if not ("<b>Close fight:</b> near a coin flip" in un[0] and "UFC favourites at 50-60% since 2021: 482 of 859 won (56%), -3.6% a bet" in un[0]
            and "Close fight" not in un[1] and "UFC favourites at 70-80% since 2021: 507 of 650 won (78%), -0.4% a bet" in un[1] and not un[2]):
        fails.append("ufc note wrong: " + repr(un))
    lp = new.get("lprev", "")
    if not ("the combination paying 2&ndash;5&times; with the best chance of all winning: about" in lp and "Preview, if the card were set now" in lp):
        fails.append("ladder preview wrong: " + lp[:400])
    if "What the plain top 1 to 8 Locks would give instead" in new.get("lopts", ""):
        fails.append("options label changed for a non-combination ticket")
    if "the best chance of all winning: 48% at 2.08&times;, against 41% at 2.44&times; for the plain top 4." not in new.get("ladBest", ""):
        fails.append("ladder vs top-4 line wrong: " + new.get("ladBest", "")[:300])
    if "What the plain top 1 to 8 Locks would give instead" not in new.get("ladBest", ""):
        fails.append("options label for combination ticket wrong")
    lt = new.get("lprevTmw", "")
    if not ("Tomorrow&rsquo;s ladder ticket is set with the 8 AM" in lt and "Early look at tomorrow" in lt and "T1" in lt):
        fails.append("tomorrow preview wrong: " + lt[:400])
    ls = new.get("lprevSkip", "")
    if "PropA" in ls or "G1" not in ls:
        fails.append("ladder preview ignores skip: " + ls[:400])
    lb = new.get("lbest") or []
    if lb != ["ae", 0]:
        fails.append("ladder best combination wrong: " + repr(lb))
    ln = new.get("likeN") or ["", "", "x", "x"]
    if not ("Calls like this: 21 of 30 (70% vs 57% stated)" in ln[0] and "Calls like this: 10 of 15 (67% vs 67% stated)" in ln[1]
            and not ln[2] and not ln[3]):
        fails.append("calls-like-this note wrong: " + repr(ln))
    if "on legs saved from Nov 14" not in ((new.get("prereg") or [""] * 4)[3] or ""):
        fails.append("prereg note must date each test from its own start: " + repr((new.get("prereg") or [None] * 4)[3]))
    pr = new.get("prereg") or ["", "", "x"]
    if not ("<b>Pre-registered test:</b> college + NFL spreads getting 7-13.5 points, on legs saved from Nov 8: 30 of 40 (75% vs 82% stated) &middot; waiting for 100 legs."
            in new.get("cautionsCold", "") and "no legs graded yet &middot; waiting for 100 legs" in pr[0]
            and "70 of 100 (70% vs 82% stated) &middot; short again &ndash; proposing to drop this band" in pr[1] and not pr[2]):
        fails.append("prereg note wrong: " + repr(pr))
    dn = new.get("drawn") or ["", "x", "x"]
    if not ("Straight win: a draw loses it. 21 of the 38 losses on 234 straight-win soccer picks were draws" in dn[0] and not dn[1] and not dn[2]):
        fails.append("draw note wrong: " + repr(dn))
    if "Most likely to sink it: <b>Washington Wizards</b> (19%); without it the rest hit 80.0% of the time." not in (new.get("pcWeak") or ""):
        fails.append("parlay weakest leg wrong: " + repr(new.get("pcWeak")))
    pc = new.get("pcheck") or ["", "", "", ""]
    if not ("Board chance all hit: <b>25.0%</b> (about 1 in 4; fair odds +300). The payout needs 20.0% to break even" in pc[0]
            and "+$1.25 on $5.00" in pc[0] and "fair odds +150" in pc[1] and "Two legs share a game" in pc[1] and "break even" not in pc[1]
            and pc[2] == "Tick some legs." and pc[3] == "true"):
        fails.append("parlay check wrong: " + repr(pc))
    if new.get("pcLocks") != ["Dalton Kincaid: 20+ Receiving Yards (-417)|0.8|Lock NFL"]:
        fails.append("parlay check locks wrong: " + repr(new.get("pcLocks")))
    if new.get("pcLink") != "true":
        fails.append("parlay check same-game link wrong: " + repr(new.get("pcLink")))
    od = new.get("ownDog") or ""
    if "$1 on each of the 111 at the no-vig price would be \u221220.9% a bet" not in od or "NHL 13 of 29 (+4.2% a bet)" not in od:
        fails.append("own-view underdog ROI wrong: " + repr(od[-300:]))
    hs = new.get("hiS") or ""
    if not ("70%+ sweep" in hs and "8&ndash;0" in hs and "still clean, 2 to go &middot; swept 3 of 27 days (last 11-11)" in hs) or new.get("hiS0"):
        fails.append("70%+ sweep tile wrong: " + repr(hs) + " / " + repr(new.get("hiS0")))
    if new.get("lids") != "L:1":
        fails.append("ladder leg ids wrong: " + repr(new.get("lids")))
    on = new.get("outsN") or ["", "x", "x"]
    if not ("Out tonight: New York Knicks &mdash; Josh Hart; Cleveland Cavaliers &mdash; Sam Merrill, Jaylon Tyson" in on[0]
            and on[1] == "" and on[2] == ""):
        fails.append("ladder outs note wrong: " + repr(on))
    npn = new.get("noprops") or ["", "x", "x"]
    if not ("Without player props the best ticket would be 3 legs at 2.05&times;, 43% to all win: Over 1.5, A +3.5, B to win." in npn[0]
            and npn[1] == "" and npn[2] == ""):
        fails.append("no-props note wrong: " + repr(npn))
    ls = new.get("lskip") or ["", "x"]
    if not (ls[0] == " Replayed on every saved card: as ranked 12 of 24 cashed at 2.22x; without player props 13 of 24 cashed at 2.32x." and ls[1] == ""):
        fails.append("ladder skip replay wrong: " + repr(ls))
    lt = new.get("ltypes") or ["", "x"]
    if not (lt[0] == " By bet: wins 6/6, totals 8/9, props 9/12." and lt[1] == ""
            and lt[2] == " By bet: wins 7/12, totals 19/22. Weak spot: wins (58% vs 76% stated) &mdash; too few legs to cut yet."):
        fails.append("ladder types wrong: " + repr(lt))
    bn = new.get("b2bN") or ["", "", "x"]
    if not ("<b>Back-to-back:</b> this pick played last night" in bn[0] and "so far: 3 of 9 (33% vs 56% stated)" in bn[0]
            and "<b>Rested edge:</b>" in bn[1] and "17 of 25 (68% vs 61% stated)" in bn[1] and bn[2] == ""):
        fails.append("b2b note wrong: " + repr(bn))
    lk = new.get("lkinds") or ["", "x", "x"]
    if not (lk[0] == " By kind: game lines 16 of 18 (89% vs 76%), player props 7 of 10 (70% vs 79%)." and not lk[1] and not lk[2]):
        fails.append("ladder kinds wrong: " + repr(lk))
    if not (len(dn) == 5 and "picks on the away side: 147 of 199 won (74% vs 73% stated)" in dn[3]
            and "home side: 310 of 402 won (77% vs 74% stated)" in dn[4]):
        fails.append("or-draw side note wrong: " + repr(dn))
    bc = new.get("bandc") or ["", "x"]
    if not ("<b>Caution:</b> NCAAF calls at 70-80% have won 28 of 47 against 75% stated, short in both halves" in bc[0] and not any(bc[1:])):
        fails.append("band caution wrong: " + repr(bc))
    br = new.get("bright") or ["", "x"]
    if not ("<b>Running ahead:</b> NHL overs at 70-95% across every saved FanDuel line have won 131 of 149 against 84% stated, ahead in both halves" in br[0]
            and "Running ahead" not in br[1]):
        fails.append("running-ahead note wrong: " + repr(br))
    ta = new.get("tdAll") or ["", "x"]
    if not ("Every player (1)" in ta[0] and "<td>A. Runner</td><td class=\"num\">45%</td><td class=\"num\">12%</td><td class=\"num\">11%</td>" in ta[0]
            and "42 players scored 2+ against 35.6 expected" in ta[0] and ta[1] == ""):
        fails.append("every-player TD table wrong: " + repr([x[:300] for x in ta]))
    tl = new.get("tenLeg") or ""
    if not ("cashed 12 of 14 days" in tl and "6 legs cashed 13 of 14" in tl
            and "<b>The same lines to 2x</b>" in tl and "14 legs today, 27% stated all win, pays 2.02x; replayed, cashed 8 of the last 13 days" in tl
            and "Replayed on the last 14 saved 8 AM cards (older ones drop off)" in tl
            and "on the 14 days both were graded this cashed 9, the ladder 4" in tl):
        fails.append("10-leg box wrong: " + repr(tl[:400]))
    if "have won 131 of 149 lines (40 games) against 84% stated" not in (new.get("brightG") or ""):
        fails.append("running-ahead game count missing: " + repr(new.get("brightG")))
    sb = new.get("sband") or ["", "x"]
    if not ("<b>Caution:</b> NCAAF spreads getting 7&ndash;13.5 points at 70-95% have won 247 of 336 against 82% stated" in sb[0]
            and "getting 7&ndash;13.5" not in sb[1]):
        fails.append("spread band caution wrong: " + repr(sb))
    sd = new.get("sides") or ["", "", "x"]
    if not ("NHL spreads getting points at 70-95%: 277 of 322 (86% vs 83% stated) &ndash; ahead of their chance in both halves." in sd[0]
            and "NFL spreads getting points at 70-95%: 400 of 502 (80% vs 82% stated) &ndash; mixed across the two halves." in sd[1]
            and "spreads giving" not in sd[2]):
        fails.append("spread side note wrong: " + repr(sd))
    fm = new.get("form") or ["", "", "x", "", "x"]
    if not ("Last 7 days, NFL team unders at 70-95% on every saved line: 145 of 197 (74% vs 82% stated) &ndash; running cold lately (so far a cold week has not carried into the next day)." in (wn[3] if len(wn) > 3 else "")
            and "MLB overs at 70-95% on every saved line: 90 of 100 (90% vs 80% stated) &ndash; running hot lately." in fm[0]
            and "NHL spreads at 70-95% on every saved line: 136 of 158 (86% vs 83% stated) &ndash; on par." in fm[1] and not fm[2]
            and len(fm) > 4 and "Last 7 days, NBA Assists props at 70-95%: 62 of 76 (82% vs 83% stated) &ndash; on par." in fm[3] and not fm[4]):
        fails.append("form note wrong: " + repr(fm) + repr(wn))
    pc = new.get("pace") or ["", "", "x", "", "", "", ""]
    if not ("On pace for <b>190</b> (58 so far, line 205.5) &middot; behind the pace it needs" in pc[0]
            and "On pace for <b>5</b> (3 so far, line 5.5) &middot; on track" in pc[1]
            and "Already over</b> (213, line 205.5)" in pc[3] and "On pace for <b>202</b>" in pc[4]
            and "On pace for <b>6</b> (2 so far, line 4.5) &middot; behind the pace it needs" in pc[5]
            and "7 so far, line 41.5 &middot; too early to project" in pc[6]) or pc[2]:
        fails.append("pace note wrong: " + repr(pc))
    sf = new.get("soFar") or ["", "", "x"]
    if not ("Assists so far: 2</b>, needs 4 (2 to go)" in sf[0] and "Assists so far: 3</b>, needs 2 &middot; already there" in sf[1]
            and "Receiving Yards so far: 0</b> (none yet), needs 5 (5 to go)" in (sf[3] if len(sf) > 3 else "")) or sf[2]:
        fails.append("so-far line wrong: " + repr(sf))
    sf2 = new.get("soFar") or []
    if not (len(sf2) > 5 and "(17 to go) &middot; on pace for 18, behind the pace it needs" in sf2[4] and "on pace" not in sf2[5]):
        fails.append("prop pace on board wrong: " + repr(sf2[4:]))
    sn = new.get("safe") or ["", "", "x"]
    if not ("Safest bet in this game:</b> Ottawa Senators under 5.5 goals -1450 (89%) &mdash; for a sweep" in sn[0]
            and "Over 204.5 points -2000 (90%)</div>" in sn[1]) or sn[2]:
        fails.append("safe note wrong: " + repr(sn))
    up = new.get("upset", "")
    if not all(x in up for x in ("Upset watch", "won <b>37.0% of 797 (price said 45.4%)</b>", "first half 36.8% of 685",
                                 "Under their price", "<b>OTT</b> 46% &middot; NHL OTT @ BUF", "my model picks them &middot; price moving their way", "Today: 2 of 3 upsets came in</b> (their chances said about 1.4)", "UPSET</span>")):
        fails.append("upset watch wrong: " + up[:400])
    mt = new.get("met") or ["", ""]
    if not ("3 of 5 won, 1 cleared waiting on the final, 1 to play (2 live now)" in mt[0] and "1 of 2 won, 1 cleared waiting on the final</b>" in mt[1]):
        fails.append("cleared legs wrong: " + repr(mt))
    if not (len(mt) > 3 and "4 of 5 won, 1 to play (1 live now)</b>" in mt[2] and "Rests on Austin Reaves: 4+ Assists &middot; 78% before play" in mt[2]
            and "Rests on" not in mt[0] and "Rests on" not in mt[1] and "Rests on" not in mt[3]):
        fails.append("rests-on line wrong: " + repr(mt))
    lb = new.get("lbar") or ["", ""]
    if not ("width:24.5%" in lb[0] and "$9.57 of $10000.00 &middot; 25% of the way, counted in doublings (3.3 of 13.3)" in lb[0] and "width:50.0%" in lb[1]):
        fails.append("ladder bar wrong: " + repr(lb)[:300])
    lk = new.get("ladderK") or []
    if lk[:2] != [3, 0] or not (3 <= (lk[2] if len(lk) > 2 else 0) <= 8):
        fails.append("ladder leg count chooser wrong (want 3 legs, none under 3, and 3..8): " + repr(lk))
    lf = new.get("lflex") or []
    if not (len(lf) == 4 and lf[0] in (2, 3) and lf[1:] == [1, 8, 0]):
        fails.append("ladder 2x-5x chooser wrong: " + repr(lf))
    l2 = new.get("lopts2", "")
    if not ("(outside 2&ndash;5&times;)" in l2 and '<tr style="font-weight:700"><td>3</td>' in l2
            and "Best overall on the stated chances: 1 leg at 1.50&times;" in l2 and "left out because it pays outside 2&ndash;5&times;" in l2
            and "Best overall" not in new.get("lopts", "")):
        fails.append("ladder options band wrong: " + l2[:400])
    lc = new.get("lcounts") or ["", "x"]
    if not ("<td>2</td><td class=\"num\">15 of 20 (75%)</td><td class=\"num\">1.55&times; <span class=\"sbn\">(outside 2&ndash;5&times;)</span>" in lc[0]
            and "10 of 20 (50%)</td><td class=\"num\">2.41&times;</td>" in lc[0] and not lc[1]):
        fails.append("ladder counts table wrong: " + repr(lc)[:400])
    if not ("<th class=\"num\">Game lines only</th>" in lc[0] and "<td class=\"num\">11 of 22</td>" in lc[0] and "<td class=\"num\">&ndash;</td>" in lc[0]):
        fails.append("ladder games-only column wrong: " + lc[0][:600])
    ll = new.get("llog", "")
    if not ("<th>Legs</th>" in ll and "<td>2026-11-06</td><td>5</td><td>$1.00</td><td>3.10&times;</td>" in ll
            and "on Austin Reaves: 4+ Assists" in ll and "<td>2026-11-05</td><td>3</td>" in ll and ll.count("on Austin") == 1):
        fails.append("ladder log wrong: " + ll[:500])
    lo = new.get("lopts", "")
    if not ("3 legs, and what other counts would give" in lo and '<tr style="font-weight:700"><td>3</td><td class="num">50%</td><td class="num">1.90&times;</td><td class="num">12</td><td class="num">1 in 4,098</td>' in lo):
        fails.append("ladder options wrong: " + lo[:400])
    tt = new.get("teamTag") or ["", "", "x", "x"]
    if not ("team total</span>" in tt[0] and "team total</span>" in tt[1]) or tt[2] or tt[3]:
        fails.append("team total tag wrong: " + repr(tt))
    if new.get("egOrder") != ["12:45 PM,7:00 PM,10:00 PM", "0.95,0.9"]:
        fails.append("every game sort wrong: " + repr(new.get("egOrder")))
    nd = new.get("need") or []
    want = ["Utah Mammoth must score 4 or fewer goals", "Florida Atlantic Owls must score 41 or fewer points",
            "James Madison Dukes must win by 4 or more", "Sacramento State Hornets must win, or lose by 35 or fewer",
            "Ja'Kobi Lane: 5 or more receiving yards", "Both teams together: 206 or more points", "Real Madrid must win or draw",
            "Barcelona must win outright"]
    if nd != want:
        fails.append("need lines wrong: " + repr(nd))
    le = new.get("ladEnded", "")
    if "Run 1 ended at its peak of $9.57 (lost on Florida Atlantic Owls under 41.5 points); the next ticket starts a new run at $1. Run 2, bank <b>$1.00</b>" not in le:
        fails.append("ended ladder run wrong: " + le[:400])
    cl = new.get("caution") or ["", "x"]
    if "Legs that carried a caution when the card was set: <b>3 of 7</b> (43% vs 75.3% stated); the rest 75 of 90 (83% vs 75.4%)." not in cl[0] or cl[1]:
        fails.append("caution line wrong: " + repr(cl))
    if "Cautions in force</b> (1)" not in new.get("cautions", "") or "NBA overs across every saved FanDuel line at 70-95%: 882 of 1120 (79% vs 82% stated)" not in new.get("cautions", ""):
        fails.append("cautions list wrong: " + new.get("cautions", "")[:300])
    if "Last 7 days: 40 of 98 (41% vs 46.3% fair), ROI -14.2%." not in new.get("valueRec", "") \
            or "By stated edge: 2-4% 53 of 128 (ROI +4.2%), 4%+ 11 of 37 (ROI -37.3%)." not in new.get("valueRec", ""):
        fails.append("value last-7 line wrong: " + new.get("valueRec", "")[:300])
    if "By half of the record: 99 of 234 (42% vs 44% fair, ROI -2.3%), then 52 of 137 (38% vs 45% fair, ROI -19.3%) &ndash; behind in both halves" not in new.get("valueRec", ""):
        fails.append("value halves wrong: " + new.get("valueRec", "")[-400:])
    kr = new.get("kindRec") or ["", "", "x"]
    if not ("Like this before: Locks 8 of 11 &middot; Safe Locks 26 of 29" in kr[0] and "Like this before: Safe Locks 5 of 5" in kr[1]) or kr[2]:
        fails.append("kind record line wrong: " + repr(kr))
    lm = new.get("lockMeaning") or ["", "", "x"]
    if not ("What a Lock is:</b> the likeliest bets on FanDuel today, not sure things. They have won <b>187 of 227</b> (82%), so about 1 in 6 loses, and several" in lm[0]
            and "What a Safe Lock is:" in lm[1] and "about 1 in 11 loses." in lm[1]) or lm[2]:
        fails.append("lock meaning wrong: " + repr(lm))
    if "At that rate, all of them win: 2 together about 68%, 3 about 56%, 4 about 46%." not in lm[0]:
        fails.append("lock parlay odds wrong: " + lm[0][-200:])
    lc2 = new.get("lchart") or ["", "x"]
    if not ("<svg" in lc2[0] and lc2[0].count("<circle") == 4 and "Run 1 starts: $1" in lc2[0] and "2026-11-04: $9.57" in lc2[0]) or lc2[1]:
        fails.append("ladder chart wrong: " + repr(lc2)[:300])
    st = new.get("sweepTile", "")
    if not ("Board sweep" in st and "5–2" in st and "sweep broken by Trabzonspor, 17 to go (2 live, 1 not winning now)" in st):
        fails.append("board sweep tile wrong: " + st)
    sb = new.get("skipBar") or ["", "x"]
    if not ("2 of 3 picks here are marked" in sb[0] and "50-60%: -6.2% per $1 over 3,153 games" in sb[0]
            and "Bet the day" in sb[0]) or sb[1]:
        fails.append("skip bar wrong: " + repr(sb))
    bn = new.get("band") or ["", "", "x"]
    if "-6.2% per $1" not in bn[0] or "skip" not in bn[0] or "+0.5%" not in bn[1] or "skip" in bn[1] or bn[2] != "":
        fails.append(f"band note must state the band's historical return and mark skips: {bn}")
    if not new.get("betFirst"):
        fails.append("Locks must lead with the likeliest 2x ticket (betFirst)")
    if new.get("staleNow") != [True, False, True, False]:
        fails.append(f"a price 20 minutes old at viewing time must read stale: {new.get('staleNow')}")
    if "Left out of this build: pool_form: KeyError" not in old.get("health", ""):
        fails.append("a skipped build part must show under Checks: " + old.get("health", "")[:300])
    if "Left out of this build" in new["health"]:
        fails.append("a clean build must not list skipped parts")
    if "All checks passing" not in new["health"]:
        fails.append("clean review must read 'All checks passing': " + new["health"])
    if not all(x in new.get("current", "") for x in ("Current parlay choices", "67.6%", "2.10x", "DraftKings")):
        fails.append("Current calls must show the same-book payout-target ticket")
    if "quote expired" not in new.get("expiredCurrent", "") or "67.6%" in new.get("expiredCurrent", ""):
        fails.append("Expired call-ticket quotes must not remain actionable")
    if (new.get("tileGoto") or [""])[0] != "calls" or "" in (new.get("tileGoto") or [""]):
        fails.append(f"every summary tile must open its section: {new.get('tileGoto')}")
    t7 = " | ".join(new.get("tiles7") or [])
    if "Safe Locks, 7 days11 of 11100.0% hit, 1 cards" not in t7:
        fails.append("Safe Locks 7-day tile must total the record's graded days: " + t7)
    lt, lc = new.get("ladderTile", ""), new.get("ladderCard", "")
    ll = new.get("ladderLast", "")
    if not all(x in ll for x in ("Last ticket (2026-11-03): LOST", "$3.07 lost", "Lost on Leg X (A 1 - B 2)")):
        fails.append("ladder last ticket wrong: " + ll)
    if "$3.05" not in lt or "1 of 5 won today, 1 live" not in lt:
        fails.append("ladder tile must show the bank and streak: " + lt)
    if not all(x in lc for x in ("Ladder challenge: $1", "Ladder leg 5", "NHL · 7:30 PM", "1 of 5 won, 4 to play (1 live now)", "Live: 2nd 10:00 · A 1 - B 0", "A 3 - B 2", "stake $3.05", "8 straight wins", "1 in 15,244", "This run, day by day (1)", "Ladder legs so far: 13 of 14 (93% vs 76.4% stated); tickets 2 of 3.", "Past runs (1) · 1 of 1 lost on a single leg", "on Under 9.5 goals", "would take 37 wins in a row", "Locks like this have won 13 of 17 (76%, this leg ", "Locks like this have won 8 of 12 (67%, this leg ", "; every NFL Receiving Yards prop at a similar chance: 126 of 148 (85% vs 85% stated)")):
        fails.append("ladder card must show today's 5 legs, stake, wins needed and odds: " + lc[:300])
    if "under this leg" in lc:
        fails.append("the under-chance note needs 30+ Locks like it (the fixture has 17 and 12)")
    gc = new.get("goalCh") or [None] * 6
    if not (gc[0] is not None and abs(gc[0] - 0.677) < 0.01 and abs(gc[1] - 0.7455) < 0.001 and gc[2] == 1
            and gc[3] is None and gc[4] is None and "about <b>68%</b> to win from here" in (gc[5] or "")):
        fails.append("live goal-total chance wrong: " + repr(gc))
    sc = new.get("socCh") or ["", "", "x", None]
    if not ("2 so far, line 3.5" in sc[0] and "</b> to win from here" in sc[0] and re.search(r"about <b>9\d%</b>", sc[1])
            and sc[2] == "" and sc[3] is not None and abs(sc[3] - 0.55) < 0.001):
        fails.append("soccer live goal-total chance wrong: " + repr(sc))
    rc = new.get("reach") or []
    if not (len(rc) == 5 and rc[0] == '{"wins":11,"odds":0.00048828125}' and rc[1].startswith('{"wins":22,')
            and rc[2] is None and rc[3] is None and rc[4] == '{"wins":2,"odds":1}'):
        fails.append("ladder reach-by-leg-count wrong: " + repr(rc))
    pc_ = new.get("pcal") or ["", "x", "x"]
    if not ("Soccer straight wins" in pc_[0] and "104 of 127 (82% vs 73%)" in pc_[0] and "at or ahead of stated in both halves" in pc_[0]
            and "NHL" in pc_[0] and "mixed" in pc_[0] and pc_[1] == "" and pc_[2] == ""):
        fails.append("priced calibration table wrong: " + repr(pc_)[:300])
    nd = new.get("needs") or []
    if nd != ["Franz Wagner: 6 or more assists", "Houston Cougars must win outright", "Arsenal must win outright (a draw loses)",
              "Both teams together: 241 or fewer points", ""]:
        fails.append("needs lines wrong: " + repr(nd))
    if "By side: home 23 of 58 (40% vs 46.5% fair, ROI -16.9%) then 16 of 58 (28% vs 48.4% fair, ROI -57.3%)." not in new.get("vSide", ""):
        fails.append("value bets by side missing: " + new.get("vSide", "")[:200])
    if "Pre-registered test, home-side value bets from 2026-11-15: none graded yet &middot; waiting for 60." not in new.get("vSide", ""):
        fails.append("value prereg line missing: " + new.get("vSide", "")[:300])
    if new.get("pctS") != ["99%+", "99%+", "99%", "67%", "&mdash;"]:
        fails.append("chance display must never read 100%: " + repr(new.get("pctS")))
    vc = new.get("vCau") or ["", "x", "x", "x"]
    if not ("180 of 448 won (40% vs 45% fair), ROI -11.47%" in vc[0] and "both halves" in vc[0]) or any(vc[1:]):
        fails.append("value-bet caution wrong: " + repr(vc))
    ll2 = new.get("legLive") or []
    if ll2 != ['{"live":"2:23 - 2nd","live_score":"Philadelphia 76ers 54 - Toronto Raptors 52"}',
               '{"live":"Final (grading soon)","live_score":"Philadelphia 76ers 54 - Toronto Raptors 52"}', None, None, None]:
        fails.append("ladder legs' browser live score wrong: " + repr(ll2))
    for f in fails:
        print("FAIL:", f)
    print("OK" if not fails else f"{len(fails)} failure(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
