import json
import os
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import gambly_link as G  # noqa: E402


def slip(legs, n=None, perfect=True, sid="abc123", extra=(), live=False, start="2026-12-05T00:10:00Z"):
    """legs: [(who, price, points, side, ref)] as Gambly would put them on the FanDuel slip."""
    ab, det = [], []
    for i, (who, price, pts, side, ref) in enumerate(legs):
        m, s = (ref or "1.1:1").split(":")
        ab.append({"id": i + 1, "bookId": 2, "team": None, "player": {"firstName": who.split()[0], "lastName": who.split()[-1]},
                   "price": price, "points": pts, "overUnder": side, "isLiveBet": live,
                   "event": {"eventStart": start},
                   "dl": f"https://account.sportsbook.fanduel.com/sportsbook/addToBetslip?marketId[0]={m}&selectionId[0]={s}&fdId[0]=7"})
        det.append({"id": i + 1, "price": price, "points": pts})
    # FanDuel's main line and another book ride along in betAbstracts, not on the slip
    ab += [{"id": 99, "bookId": 2, "player": {"firstName": "X", "lastName": "Decoy"}, "price": -110}]
    ab += [{"id": 98, "bookId": 1, "team": {"name": "Someone Else"}, "price": -150}]
    for e in extra:
        ab.append(e)
    return {"sharedBetSlipId": sid, "snapshotTimestamp": "2026-12-04T12:31:05.1Z",
            "bookSlipWizard": {"2": {"requestedCount": len(legs), "matchedCount": len(legs) if n is None else n,
                                     "perfectMatch": perfect, "betDetails": det}},
            "betAbstracts": ab}


MAXEY = {"label": "Tyrese Maxey: 25+ Points -125 (55%)", "kind": "prop"}
WEMBY = {"label": "Victor Wembanyama: 20+ Points -1800", "kind": "prop"}
GOOD = [("Tyrese Maxey", -125.0, 24.5, "over", None), ("Victor Wembanyama", -1800.0, 19.5, "over", None)]


def _text():
    assert G.leg_text(MAXEY) == "Tyrese Maxey 25+ Points"
    assert G.leg_name(MAXEY) == "Tyrese Maxey"
    M = {"label": "New York Islanders ML", "kind": "ml"}
    assert G.leg_text(M) == "New York Islanders moneyline"
    assert G.leg_name(M) == "New York Islanders"
    assert G.ask_for(["A moneyline", "B moneyline"]) == "2 leg parlay on FanDuel: A moneyline and B moneyline"
    w = G.want(MAXEY)
    assert (w["points"], w["side"], w["price"]) == (24.5, "over", "-125")
    assert G.want({"label": "SEA @ ANA under 6.5 -110"})["side"] == "under"


def _check():
    assert G.check(slip(GOOD), [MAXEY, WEMBY]) == ""
    # Dec 6: FanDuel spells the name with accents; the ticket without them is the same player
    luka = {"label": "Luka Doncic: 35+ Pts + Ast -360", "kind": "prop"}
    assert G.check(slip([("Luka Dončić", -360.0, 34.5, "over", None)]), [luka]) == ""
    assert G._last("Alperen Şengün") == "sengun"
    assert "matched 1 of 2" in G.check(slip(GOOD, n=1), [MAXEY, WEMBY])
    assert "matched" in G.check(slip(GOOD, perfect=False), [MAXEY, WEMBY])
    # wrong line: Gambly put Maxey over 25.5 on the slip, the ticket says 25+ (24.5)
    bad = [("Tyrese Maxey", -102.0, 25.5, "over", None), GOOD[1]]
    assert "Maxey: not on the slip" in G.check(slip(bad), [MAXEY, WEMBY])
    # the price ran since the ticket was saved (timing)
    ran = [("Tyrese Maxey", -170.0, 24.5, "over", None), GOOD[1]]
    assert "Maxey: price -125 -> -170" in G.check(slip(ran), [MAXEY, WEMBY])
    # a game already started
    assert "started" in G.check(slip(GOOD, live=True), [MAXEY, WEMBY])
    # the next meeting, not tonight's game (teams on back-to-backs)
    assert "not within 30h" in G.check(slip(GOOD, start="2026-12-06T00:10:00Z"), [MAXEY, WEMBY])
    assert "not within" in G.check(slip(GOOD, start="2026-12-04T10:00:00Z"), [MAXEY, WEMBY])
    # a UFC card built the day before (main card 31h after the slip)
    assert G.check(slip(GOOD, start="2026-12-05T19:40:00Z"), [MAXEY, WEMBY], within=G.UFC_WITHIN_H) == ""
    # with FanDuel ids on the ticket, the slip must hold that exact selection
    a = dict(MAXEY, fd="42.1:7")
    assert G.check(slip([("Tyrese Maxey", -125.0, 24.5, "over", "42.1:7"), GOOD[1]]), [a, WEMBY]) == ""
    assert "not on the slip" in G.check(slip([("Tyrese Maxey", -125.0, 24.5, "over", "42.1:8"), GOOD[1]]), [a, WEMBY])
    # Gambly's link carries another market id for the same selection (Dec 4): the
    # selection id, the name and the line must still agree
    ml = {"label": "Buffalo Sabres ML -210", "kind": "ml", "fd": "736.200719950:25597"}
    tot = {"label": "Chicago Blackhawks @ St. Louis Blues Under 6.5 -134", "kind": "under", "fd": "736.200719897:7017912"}
    ok = [("Buffalo Sabres", -210.0, None, "n/a", "42.630870794:25597"), ("St. Louis Blues", -134.0, 6.5, "under", "42.630870697:7017912")]
    assert G.check(slip(ok), [ml, tot]) == ""
    wrong_line = [ok[0], ("St. Louis Blues", -110.0, 5.5, "under", "42.630870697:7017912")]
    assert "not on the slip" in G.check(slip(wrong_line), [ml, tot])
    wrong_game = [ok[0], ("Seattle Kraken", -134.0, 6.5, "under", "42.630870660:7017912")]
    assert "not on the slip" in G.check(slip(wrong_game), [ml, tot])
    # a total written with NHL abbreviations matches the slip's team name (Dec 5)
    ab = {"label": "WPG @ VGK Over 6.5 +100", "kind": "over", "fd": "736.200882560:7017911"}
    assert G.check(slip([("Vegas Golden Knights", 100.0, 6.5, "over", "42.1:7017911")]), [ab]) == ""
    assert "not on the slip" in G.check(slip([("Seattle Kraken", 100.0, 6.5, "over", "42.1:7017911")]), [ab])


def _ticket(tmp_path):
    p = tmp_path / "ticket_script.json"
    p.write_text(json.dumps([MAXEY, WEMBY]))
    asked = []
    url, why = G.ticket(str(p), run=lambda a: asked.append(a) or slip(GOOD))
    assert url == "https://gambly.com/share-bet/abc123" and why == ""
    assert (tmp_path / "ticket_script.json.gambly").read_text().split("\n")[:2] == [url, "2026-12-04 12:31 UTC"]
    assert asked[0] == "2 leg parlay on FanDuel: Tyrese Maxey 25+ Points and Victor Wembanyama 20+ Points"
    # a rebuild that fails takes the stale link down
    url, why = G.refresh(str(tmp_path), run=lambda a: slip(GOOD[:1] + [("Victor Wembanyama", -1800.0, 29.5, "over", None)]))["ticket_script.json"]
    assert url is None and "Wembanyama" in why and not os.path.exists(str(p) + ".gambly")
    import publish_scripts as P
    off = P.gambly_off(str(p))
    assert off and "Wembanyama" in off["why"] and off["at"].endswith(" UTC")
    # a later good build clears it
    G.ticket(str(p), run=lambda a: slip(GOOD))
    assert P.gambly_off(str(p)) is None and os.path.exists(str(p) + ".gambly")


def _ufc(tmp_path):
    f = tmp_path / "ufc_picks.json"
    f.write_text(json.dumps({"600": {"Israel Adesanya": "Strong: why"}}))
    card = tmp_path / "ufc.json"
    card.write_text(json.dumps({"cards": [{"id": "600", "bouts": [
        {"a": {"name": "Israel Adesanya", "price": "-188", "ref": "736.1:2"}, "b": {"name": "Roman Kopylov"}}]}]}))
    asked = []
    run = lambda a: asked.append(a) or slip([("Israel Adesanya", -190.0, None, None, "736.1:2")])
    url, _ = G.ufc("600", "Strong parlay", ["Israel Adesanya"], run=run, picks_path=str(f), card_path=str(card))
    assert asked[0] == "Single bet on FanDuel: Israel Adesanya to win vs Roman Kopylov"
    d = json.loads(f.read_text())
    assert d["600"]["_links"]["Strong parlay"] == url and d["600"]["Israel Adesanya"] == "Strong: why"
    assert d["600"]["_link_at"]["Strong parlay"] == "2026-12-04 12:31 UTC"
    # a whole-fight distance leg: the slip names the bout, not a fighter
    card.write_text(json.dumps({"cards": [{"id": "600", "bouts": [
        {"a": {"name": "Israel Adesanya", "price": "-188", "ref": "736.1:2"}, "b": {"name": "Roman Kopylov"},
         "markets": {"distance": [["Yes", "+122", "736.5:7156226"], ["No", "-156", "736.5:7675406"]]}}]}]}))
    def fight(sel):
        s = slip([("Israel Adesanya", -156.0, None, "under", f"42.9:{sel}")])
        s["betAbstracts"][0]["player"] = None
        s["betAbstracts"][0]["event"]["name"] = "Israel Adesanya vs Roman Kopylov"
        return s
    asked.clear()
    url2, why2 = G.ufc("600", "KO", ["Israel Adesanya:no-distance"], run=lambda a: asked.append(a) or fight(7675406),
                       picks_path=str(f), card_path=str(card))
    assert asked[0] == "Single bet on FanDuel: Israel Adesanya vs Roman Kopylov fight does not go the distance"
    assert url2 and why2 == ""
    url3, why3 = G.ufc("600", "KO", ["Israel Adesanya:no-distance"], run=lambda a: fight(7156226),
                       picks_path=str(f), card_path=str(card))
    assert url3 is None and "not on the slip" in why3
    # total rounds: "Fighter:under-1.5" asks for the bout's rounds market
    c = json.loads(card.read_text())
    c["cards"][0]["bouts"][0]["markets"]["rounds"] = [["Over 1.5", "+128", "736.6:10968684"], ["Under 1.5", "-156", "736.6:10968685"]]
    card.write_text(json.dumps(c))
    asked.clear()
    url4, why4 = G.ufc("600", "R", ["Israel Adesanya:under-1.5"], run=lambda a: asked.append(a) or fight(10968685),
                       picks_path=str(f), card_path=str(card))
    assert asked[0] == "Single bet on FanDuel: Israel Adesanya vs Roman Kopylov fight total rounds under 1.5"
    assert url4 and why4 == ""
    # refresh with a different selection: link comes down
    run2 = lambda a: slip([("Israel Adesanya", -190.0, None, None, "736.1:3")])
    G.ufc_refresh("600", run=run2, picks_path=str(f), card_path=str(card))
    assert "Strong parlay" not in json.loads(f.read_text())["600"]["_links"]


def _links(tmp_path):
    import publish_scripts as P
    import ufc_tab as U
    t = tmp_path / "t.json"
    (tmp_path / "t.json.gambly").write_text("https://gambly.com/share-bet/abc123\n2026-12-04 12:31 UTC\n")
    assert P.gambly(str(t)) == ("https://gambly.com/share-bet/abc123", "2026-12-04 12:31 UTC")
    (tmp_path / "t.json.gambly").write_text("javascript:alert(1)")
    assert P.gambly(str(t)) == (None, None)
    ev = {"id": "600", "name": "Card", "date": "2026-12-05T18:00Z", "status": {"type": {"state": "pre"}},
          "competitions": []}
    fetch = lambda url: {"events": [ev]}
    d = U.build(fetch=fetch, prices=[], picks={"600": {"_links": {"Strong parlay": "https://gambly.com/share-bet/x1",
                                                                 "bad": "http://evil"},
                                                      "_link_at": {"Strong parlay": "2026-12-04 12:31 UTC"}}})
    assert d["cards"][0]["links"] == {"Strong parlay": "https://gambly.com/share-bet/x1"}
    assert d["cards"][0]["links_at"] == {"Strong parlay": "2026-12-04 12:31 UTC"}


class GamblyLink(unittest.TestCase):
    def _tmp(self, f):
        with tempfile.TemporaryDirectory() as d:
            f(pathlib.Path(d))

    def test_college_game_leg_names_its_sport(self):
        self.assertEqual(G.leg_text({"label": "Youngstown State +20.5 -230", "lg": "ncaaf", "kind": "spread"}),
                         "Youngstown State +20.5 (college football)")
        self.assertEqual(G.leg_text({"label": "UNC Wilmington ML -295", "lg": "ncaab", "kind": "ml"}),
                         "UNC Wilmington moneyline (college basketball)")
        self.assertEqual(G.leg_text({"label": "Celtics ML -200", "lg": "nba", "kind": "ml"}), "Celtics moneyline")

    def test_leg_text_and_name(self):
        _text()

    def test_check_refuses_wrong_line_price_or_live(self):
        _check()

    def test_ticket_link_stamped_and_refreshed(self):
        self._tmp(_ticket)

    def test_ufc_link_stored_per_card(self):
        self._tmp(_ufc)

    def test_links_reach_the_tabs(self):
        self._tmp(_links)

    def test_spread_number_is_checked(self):
        # Dec 9 audit D: the team's selection id is the same on every spread line, so the number decides
        sj = {"label": "San Jose Sharks +1.5 -220", "kind": "spread", "line": 1.5, "price": "-220",
              "fd": "736.200941467:25615"}
        w = G.want(sj)
        self.assertEqual((w["points"], w["side"]), (1.5, "spread"))
        ok = slip([("San Jose Sharks", -220.0, 1.5, "n/a", "42.631:25615")])
        self.assertEqual(G.check(ok, [sj]), "")
        alt = slip([("San Jose Sharks", -205.0, 2.5, "n/a", "42.631:25615")])
        self.assertIn("not on the slip", G.check(alt, [sj]))
        fav = {"label": "East Carolina -3.5 -250", "kind": "spread", "price": "-250"}
        self.assertEqual(G.want(fav)["points"], 3.5)

    def test_college_nickname_matches_school_on_slip(self):
        # Dec 11: FanDuel names "Wichita State" / "Mercer"; the ticket says "... Shockers ML" / "Mercer Bears +27.5"
        wich = {"label": "Wichita State Shockers ML -275", "kind": "ml", "price": "-275"}
        mer = {"label": "Mercer Bears +27.5 -320", "kind": "spread", "line": "27.5", "price": "-320"}
        ok = slip([("Wichita State", -275.0, None, None, None), ("Mercer", -320.0, 27.5, "n/a", None)])
        self.assertEqual(G.check(ok, [wich, mer]), "")
        other = slip([("Kansas State", -275.0, None, None, None), ("Mercer", -320.0, 27.5, "n/a", None)])
        self.assertIn("Wichita State Shockers: not on the slip", G.check(other, [wich, mer]))

    def test_ufc_method_play(self):
        def go(d):
            card = d / "ufc.json"
            bout = {"a": {"name": "Chris Ewert", "price": "+600", "ref": "1:1"},
                    "b": {"name": "Damian Pinas", "price": "-1000", "ref": "1:2"},
                    "markets": {"method": [["Damian Pinas by KO/TKO", "-340", "736.201454089:89322107"],
                                           ["Damian Pinas by Points", "+1100", "736.201454089:89322098"]]}}
            card.write_text(json.dumps({"cards": [{"id": "9", "bouts": [bout]}]}))
            asked = []

            def run(ask, legs):
                asked.append((ask, legs))
                return None, "test", {}
            orig = G.link
            G.link = lambda ask, legs, run=None, within=None: run_(ask, legs)
            run_ = run
            try:
                G.ufc("9", "Core", ["Damian Pinas:ko", "Damian Pinas:points"], picks_path=str(d / "p.json"),
                      card_path=str(card))
            finally:
                G.link = orig
            ask, legs = asked[0]
            self.assertIn("Damian Pinas to win by KO/TKO vs Chris Ewert", ask)
            self.assertIn("Damian Pinas to win by decision vs Chris Ewert", ask)
            self.assertEqual([(L["ref"], L["price"]) for L in legs],
                             [("736.201454089:89322107", "-340"), ("736.201454089:89322098", "+1100")])
        self._tmp(go)


class GateFirstTest(unittest.TestCase):
    """Dec 10: a ticket link was built without send_gate running."""

    def _run(self, flags, argv):
        made = []
        old_gate, old_ticket = G.gate_flags, G.ticket
        G.gate_flags = lambda path: flags
        G.ticket = lambda path: made.append(path) or ("https://gambly.com/share-bet/x", "")
        try:
            return G.main(argv), made
        finally:
            G.gate_flags, G.ticket = old_gate, old_ticket

    def test_flagged_ticket_gets_no_link(self):
        rc, made = self._run(["rule 13: 4 legs from one nfl game"], ["g", "ticket", "t.json"])
        self.assertEqual((rc, made), (1, []))

    def test_force_builds_and_clear_builds(self):
        self.assertEqual(self._run(["rule 13"], ["g", "ticket", "t.json", "--force"]), (0, ["t.json"]))
        self.assertEqual(self._run([], ["g", "ticket", "t.json"]), (0, ["t.json"]))

    def test_gate_flags_uses_gate(self):
        self.assertEqual(G.gate_flags("t.json", gate=lambda p: iter(["x " + p])), ["x t.json"])


class UfcUnpricedLegTest(unittest.TestCase):
    def test_leg_with_no_saved_price_gets_no_link(self):
        # rule 47 (Dec 12): Dyer went on the card link with price null
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            card = d / "ufc.json"
            card.write_text(json.dumps({"cards": [{"id": "9", "bouts": [
                {"a": {"name": "Angela Hill", "price": None}, "b": {"name": "Shanelle Dyer", "price": None, "ref": None}},
                {"a": {"name": "Charles Oliveira", "price": "-162", "ref": "1:1"}, "b": {"name": "Diego Lopes"}}]}]}))
            asked = []
            url, why = G.ufc("9", "UFC card", ["Charles Oliveira", "Shanelle Dyer"], run=lambda a: asked.append(a),
                             picks_path=str(d / "p.json"), card_path=str(card))
            self.assertIsNone(url)
            self.assertIn("Shanelle Dyer", why)
            self.assertIn("rule 47", why)
            self.assertEqual(asked, [])


class UfcRefreshDropsBegunFightsTest(unittest.TestCase):
    def test_finished_and_walkout_fights_leave_the_slip(self):
        def comp(state, a, b):
            return {"status": {"type": {"state": state}},
                    "competitors": [{"athlete": {"displayName": a}}, {"athlete": {"displayName": b}}]}
        sb = {"events": [{"id": "600061401", "competitions": [
            comp("post", "Angela Hill", "Shanelle Dyer"), comp("post", "Roque Concei\u00e7\u00e3o", "Nilson Rojas"),
            comp("in", "John Yannis", "Malcolm Wellmaker"), comp("pre", "Charles Oliveira", "Diego Lopes")]}]}
        begun = G.begun_fighters("600061401", get=lambda u: sb)
        legs = ["Charles Oliveira", "Malcolm Wellmaker:no-distance", "Shanelle Dyer", "Roque Conceicao"]
        self.assertEqual(G.live_legs(legs, begun), ["Charles Oliveira"])

    def test_unreadable_scoreboard_keeps_every_leg(self):
        def boom(u):
            raise OSError("down")
        self.assertEqual(G.live_legs(["A", "B:distance"], G.begun_fighters("1", get=boom)),
                         ["A", "B:distance"])


class AnytimeTdNotSpreadTest(unittest.TestCase):
    """Dec 13: an anytime-TD prop saved with line 1.0 read as a spread and missed every slip leg."""

    def test_team_total_ask_text_from_fields(self):
        L = {"label": "GB Packers Under 27.5 Team Total -186", "kind": "team_under",
             "team": "Green Bay Packers", "line": 27.5, "price": "-186"}
        self.assertEqual(G.leg_text(L), "Green Bay Packers Team Total Under 27.5")
        L2 = dict(L, kind="team_over", line=21)
        self.assertEqual(G.leg_text(L2), "Green Bay Packers Team Total Over 21")
        self.assertEqual(G.want(L)["side"], "under")
        self.assertEqual(G.want(L)["points"], 27.5)

    def test_prop_line_is_not_a_spread(self):
        w = G.want(dict(label="James Cook: anytime TD -150", kind="prop", line=1.0, price="-150"))
        self.assertNotEqual(w.get("side"), "spread")
        self.assertIsNone(w.get("points"))

    def test_spread_still_reads_its_number(self):
        w = G.want(dict(label="San Jose Sharks +1.5 -220", kind="spread", line=1.5, price="-220"))
        self.assertEqual((w["points"], w["side"]), (1.5, "spread"))



class UnmatchedNamedTest(unittest.TestCase):
    """Dec 14 build: 'matched 4 of 5' named no leg; five rebuilds found the ML + spread pair."""

    def test_missing_leg_named(self):
        r = G.check(slip([GOOD[0]]), [MAXEY, WEMBY])
        self.assertIn("matched 1 of 2", r)
        self.assertIn("not matched -- Victor Wembanyama", r)

    def test_ml_and_spread_in_one_game_noted(self):
        ml = {"label": "Jacksonville Jaguars ML -275", "kind": "ml", "team": "JAX", "id": "1"}
        sp = {"label": "Jacksonville Jaguars -3.5 -156", "kind": "spread", "team": "Jacksonville Jaguars", "line": -3.5, "id": "1"}
        r = G.check(slip([GOOD[0]], n=1), [ml, sp])
        self.assertIn("will not pair them", r)


class RepriceTest(unittest.TestCase):
    def test_next_version(self):
        self.assertEqual(G.next_version("w/ticket_script.json"), "w/ticket_script_v2.json")
        self.assertEqual(G.next_version("w/ticket_script_v2.json"), "w/ticket_script_v3.json")

    def test_repriced_applies_the_move(self):
        legs = [{"label": "Houston Rockets ML -920", "price": "-920"}, {"label": "Philadelphia Flyers ML -156", "price": "-156"}]
        new = G.repriced(legs, "Houston Rockets: price -920 -> -950")
        self.assertEqual(new[0]["price"], "-950")
        self.assertEqual(new[0]["label"], "Houston Rockets ML -950")
        self.assertEqual(new[1], legs[1])
        self.assertEqual(legs[0]["price"], "-920")                 # the saved ticket is untouched
        self.assertIsNone(G.repriced(legs, "Houston Rockets: not on the slip"))


class TeamNameTest(unittest.TestCase):
    def test_team_total_asks_with_full_name(self):
        L = {"kind": "team_under", "team": "LAC", "team_name": "Los Angeles Chargers", "line": 26.5}
        self.assertEqual(G.leg_text(L), "Los Angeles Chargers Team Total Under 26.5")
        self.assertEqual(G.leg_text(dict(L, team_name=None)), "LAC Team Total Under 26.5")

class RepriceHintTest(unittest.TestCase):
    """Dec 18: a slip failed three times on price moves alone; the failure now points at --reprice."""
    def test_hint_only_for_price_moves(self):
        import gambly_link as G
        self.assertIn("--reprice", G.reprice_hint("OG Anunoby: price -4000 -> -3000; Trae Young: price -5000 -> -6000"))
        self.assertEqual(G.reprice_hint("OG Anunoby: price -4000 -> -3000; AJ Dybantsa: not on the slip"), "")
        self.assertEqual(G.reprice_hint(""), "")


class RefreshCurrentTest(unittest.TestCase):
    """Dec 19 audit D: refresh rebuilds the newest version of each ticket, not a fixed list of names."""
    def test_newest_only(self):
        import json
        import tempfile
        from unittest import mock
        import gambly_link as G
        d = tempfile.mkdtemp()
        for n in ("ticket_script.json", "ticket_script_v3.json", "sgp_long.json", "sgp_long_v14.json", "combo_c_v3.json"):
            json.dump([{"lg": "nba", "kind": "ml", "team": "X", "label": n}], open(os.path.join(d, n), "w"))
        seen = []
        with mock.patch.object(G, "ticket", lambda p, run=None: seen.append(os.path.basename(p)) or ("u", "")):
            G.refresh(d)
        self.assertEqual(sorted(seen), ["sgp_long_v14.json", "ticket_script_v3.json"])



def test_ticket_on_a_folder_names_files_instead_of_crashing(capsys):
    # Dec 21 audit D: `ticket <folder>` died with IsADirectoryError inside send_gate
    d = tempfile.mkdtemp()
    open(os.path.join(d, "ticket_script.json"), "w").write("[]")
    assert G.main(["gambly_link.py", "ticket", d]) == 2
    assert "ticket_script.json" in capsys.readouterr().out


if __name__ == "__main__":
    unittest.main()


def test_qb_note_is_not_covered_by_force(monkeypatch, capsys):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "ticket_script.json")
    with open(p, "w") as f:
        json.dump([{"lg": "nfl", "id": "1", "kind": "ml", "label": "KC ML -770",
                    "why": "NE without starting QB Drake Maye (Out)"}], f)
    monkeypatch.setattr(G, "gate_flags", lambda path: [])
    monkeypatch.setattr(G, "ticket", lambda path: (_ for _ in ()).throw(AssertionError("built a link")))
    assert G.main(["x", "ticket", p, "--force"]) == 1
    assert "--force does not cover it" in capsys.readouterr().out
    assert G.qb_unanswered(p)


def test_no_slip_why_names_dead_site():
    err = "TimeoutError: page.waitForSelector: Timeout 60000ms exceeded. waiting for locator('textarea[aria-label=\"Ask Gambly\"]')"
    assert "never showed its chat box" in G.no_slip_why(err)
    assert G.no_slip_why("other") == "no slip"
