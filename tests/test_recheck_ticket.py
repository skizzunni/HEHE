import json
import os
import sys
import math
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import recheck_ticket as R  # noqa: E402


class RecheckTest(unittest.TestCase):
    def test_line_key_for_legs_saved_without_line_text(self):
        K = R.line_key
        self.assertEqual(K({"label": "Tyrese Maxey: 4+ Assists -320", "line": "4", "kind": "prop"}), "4+")
        self.assertEqual(K({"label": "Jalen Suggs: Under 9.5 Points -112", "line": "9.5", "side": "under"}), "u9.5")
        self.assertEqual(K({"label": "Jalen Suggs: Over 9.5 Points -128", "line": "9.5"}), "9.5")
        self.assertEqual(K({"line_text": "25+", "line": "25"}), "25+")
        legs = [{"kind": "prop", "player": "Tyrese Maxey", "market": "Assists", "line": "4", "price": "-320",
                 "label": "Tyrese Maxey: 4+ Assists -320"}]
        self.assertEqual(R.price_check(legs, {("Tyrese Maxey", "Assists", "4+"): "-330"})[0][1][:22], "FanDuel now -330 (was ")
        # a posted leg followed by a pulled one: the clock must survive the first leg
        import datetime as dt
        legs2 = legs + [{"kind": "prop", "player": "Joel Embiid", "market": "Points", "line": "22.5", "side": "under",
                         "price": "-130", "id": "9", "label": "Joel Embiid: Under 22.5 Points -130"}]
        out = R.price_check(legs2, {("Tyrese Maxey", "Assists", "4+"): "-330"}, {"9": "2026-12-13T00:40:00Z"},
                            now=dt.datetime(2026, 12, 12, 16, 0, tzinfo=dt.timezone.utc))
        self.assertEqual(len(out), 2)
        self.assertIn("not posted", out[1][1])

    def test_flags_newly_hurt_players_and_team_absences(self):
        legs = [dict(lg="nba", kind="prop", player="Paul Reed", label="Paul Reed: 4+ Rebounds"),
                dict(lg="nba", kind="prop", player="Ausar Thompson", label="Ausar Thompson: 15+ PRA"),
                dict(lg="nba", kind="ml", team="BOS", label="Celtics ML"),
                dict(lg="nhl", kind="prop", player="Mitchell Marner", label="Marner 1+ SOG")]
        st = {"Paul Reed": "Questionable", "Mitchell Marner": "Out"}
        flags = R.recheck(legs, st.get, team_out_fn=lambda t: [("Jaylen Brown", 34.1, "Out")] if t == "BOS" else [])
        self.assertEqual(flags, [("Paul Reed: 4+ Rebounds", "Paul Reed is now Questionable on the official report"),
                                 ("Celtics ML", "caution: Jaylen Brown (Out)")])
        self.assertIn("no leg affected", R.text([], "11/24/26 05:00 PM"))
        self.assertIn("Paul Reed is now Questionable", R.text(flags))

    def test_probable_and_lookup_failure_pass(self):
        legs = [dict(lg="nba", kind="prop", player="A B", label="A"), dict(lg="nba", kind="ml", team="X", label="X")]
        def boom(t):
            raise OSError
        self.assertEqual(R.recheck(legs, lambda n: "Probable", boom), [])

    def test_nfl_props_rechecked(self):
        legs = [dict(lg="nfl", kind="prop", player="Josh Jacobs", label="Jacobs 50+ Rush Yds"),
                dict(lg="nfl", kind="prop", player="Jordan Love", label="Love 200+")]
        nfl = {"Josh Jacobs": "Out"}
        self.assertEqual(R.recheck(legs, lambda n: None, nfl_status_fn=nfl.get),
                         [("Jacobs 50+ Rush Yds", "Josh Jacobs is now Out on ESPN's NFL injury report")])
        self.assertEqual(R.recheck(legs, lambda n: "Out"), [])     # the NBA report never judges an NFL leg

    def test_nfl_status_through_the_real_name_lookup(self):
        """2026-11-26: main() wraps the NFL dict in key_absences.status_of, which
        read only 'Last, First' keys; ESPN's 'First Last' never matched. This test
        goes through the same wrapper (the one above used dict.get directly)."""
        import key_absences as K
        legs = [dict(lg="nfl", kind="prop", player="Dalton Kincaid", label="Kincaid 10+ Rec Yds")]
        nfl = {"Dalton Kincaid": "Questionable"}
        self.assertEqual(R.recheck(legs, lambda n: None, nfl_status_fn=lambda n: K.status_of(n, nfl)),
                         [("Kincaid 10+ Rec Yds", "Dalton Kincaid is now Questionable on ESPN's NFL injury report")])


class PriceCheckTest(unittest.TestCase):
    def test_moved_and_gone(self):
        legs = [dict(kind="prop", player="Trae Young", market="Pts + Ast", line_text="15+", price="-1500", label="Trae"),
                dict(kind="prop", player="Paul Reed", market="Rebounds", line_text="4+", price="-1200", label="Reed"),
                dict(kind="prop", player="Gone Guy", market="Points", line_text="5+", price="-900", label="Gone"),
                dict(kind="ml", team="BOS", price="-453", label="BOS")]
        cur = {("Trae Young", "Pts + Ast", "15+"): "-1250", ("Paul Reed", "Rebounds", "4+"): "-1200"}
        got = R.price_check(legs, cur)
        self.assertEqual(got[0], ("Trae", "FanDuel now -1250 (was -1500), the market rates it less likely (93.8% -> 92.6%)"))
        self.assertTrue(got[1][1].startswith("this line is no longer posted at FanDuel"))


class PulledOffReportTest(unittest.TestCase):
    def test_pulled_line_for_a_player_off_the_report_is_a_caution(self):
        # Dec 12: Embiid's under came down 25 min before tip, no report entry, and he started
        legs = [dict(kind="prop", lg="nba", player="Joel Embiid", market="Points", line_text="u20.5", price="+102",
                     label="Embiid"),
                dict(kind="prop", lg="nba", player="Hurt Guy", market="Points", line_text="9.5", price="-110",
                     label="Hurt")]
        got = dict(R.price_check(legs, {}, status_of={"Hurt Guy": "Out"}.get))
        self.assertIn("NOT on the injury report", got["Embiid"])
        self.assertNotIn("no longer posted", got["Embiid"])        # so the --final verdict is not DROP
        self.assertTrue(got["Hurt"].startswith("this line is no longer posted"))
        # no report read: the old drop note stands
        self.assertTrue(dict(R.price_check(legs, {}))["Embiid"].startswith("this line is no longer posted"))


class MlCheckTest(unittest.TestCase):
    def test_moneyline_move(self):
        legs = [dict(kind="ml", id="8", team="BOS", price="-453", label="BOS ML"),
                dict(kind="ml", id="9", team="DEN", price="-324", label="DEN ML")]
        rows = [dict(id="8", home="WSH", away="BOS", home_ml=400, away_ml=-550, market_home=0.17),
                dict(id="9", home="DEN", away="DAL", home_ml=-324, away_ml=260, market_home=0.73)]
        self.assertEqual(R.ml_check(legs, rows), [("BOS ML", "DraftKings now -550 (was -453), 83% no-vig, the market rates it more likely (81.9% -> 84.6%)")])

    def test_started_game_not_told_to_come_off(self):
        import datetime as dt
        legs = [dict(kind="ml", id="8", team="SA", price="-370", label="SA ML")]
        rows = [dict(id="8", home="SA", away="MEM", home_ml=-410, away_ml=320, market_home=0.8, start="2026-12-09T00:30Z")]
        now = dt.datetime(2026, 12, 10, 8, 0, tzinfo=dt.timezone.utc)
        self.assertEqual(R.ml_check(legs, rows, now), [("SA ML", "game under way or final -- price moves no longer apply")])
        early = dt.datetime(2026, 12, 8, 20, 0, tzinfo=dt.timezone.utc)
        self.assertNotIn("take it off", R.ml_check(legs, rows, early)[0][1])   # price rules retired Dec 14


class UnsubmittedTest(unittest.TestCase):
    def test_pending_teams_are_named(self):
        rep = {"not_submitted": [("11/24/2026", "BOS@WAS", "Boston Celtics"), ("11/24/2026", "MIA@PHI", "Miami Heat"),
                                 ("11/25/2026", "BOS@WAS", "Washington Wizards")]}
        legs = [dict(lg="nba", id="8", kind="ml", team="BOS", label="BOS")]
        rows = [dict(id="8", home_name="Washington Wizards", away_name="Boston Celtics")]
        self.assertEqual(R.unsubmitted(rep, "11/24/2026", legs, rows), ["Boston Celtics"])
        out = R.text([], "05:00 PM", ["Boston Celtics"])
        self.assertIn("Boston Celtics: report NOT YET SUBMITTED", out)
        self.assertIn("no leg affected among the teams that have reported", out)
        self.assertTrue(R.text([], "05:00 PM").endswith("no leg affected."))


class PriceLogTest(unittest.TestCase):
    def test_appends_a_snapshot(self):
        import datetime as dt
        import json
        import tempfile
        d = tempfile.mkdtemp()
        path = os.path.join(d, "ticket.json")
        legs = [dict(kind="prop", player="Tomas Hertl", market="Shots on Goal", line_text="1+", label="Hertl"),
                dict(kind="ml", id="8", team="BOS", label="BOS")]
        cur = {("Tomas Hertl", "Shots on Goal", "1+"): "-950"}
        rows = [dict(id="8", home="WSH", away="BOS", home_ml=351, away_ml=-453)]
        now = dt.datetime(2026, 11, 24, 18, 45, tzinfo=dt.timezone.utc)
        out = R.log_prices(path, legs, cur, rows, now)
        R.log_prices(path, legs, cur, rows, now)
        lines = [json.loads(x) for x in open(out)]
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[0], {"t": "2026-11-24T18:45:00", "prices": {"Hertl": "-950", "BOS": -453}})


class MainEndToEndTest(unittest.TestCase):
    """main() with every network source faked: the glue between the injury
    report, NHL lines, FanDuel / DraftKings prices and the final view."""
    def test_main_final(self):
        import io
        import json
        import tempfile
        from unittest import mock
        import build_ticket as B
        import key_absences as K
        import nba_injury_report as NR
        import nhl_goalies as NG
        import slate_sheet
        d = tempfile.mkdtemp()
        path = os.path.join(d, "ticket.json")
        legs = [dict(lg="nba", id="8", kind="ml", team="BOS", price="-453", label="BOS ML"),
                dict(lg="nba", id="8", kind="prop", player="Cam Johnson", market="Points", line_text="10+", line=10.0,
                     price="-1000", label="Cam 10+"),
                dict(lg="nba", id="8", kind="prop", player="Steady Guy", market="Points", line_text="5+", line=5.0,
                     price="-1000", label="Steady 5+"),
                dict(lg="nhl", id="5", kind="prop", player="Mitchell Marner", market="Shots on Goal", line_text="1+",
                     line=1.0, price="-2000", label="Marner 1+")]
        json.dump(legs, open(path, "w"))
        rep = {"asof": "11/24/26 05:30 PM", "rows": [dict(date="11/24/2026", matchup="BOS@WAS", team="Boston Celtics",
                                                           player="Johnson, Cameron", status="Out")],
               "not_submitted": [("11/24/2026", "BOS@WAS", "Washington Wizards")]}
        rows = [dict(lg="nba", id="8", game="BOS @ WSH", home="WSH", away="BOS", home_name="Washington Wizards",
                     away_name="Boston Celtics", home_ml=400, away_ml=-550, market_home=0.17),
                dict(lg="nhl", id="5", game="VGK @ EDM", home="EDM", away="VGK", home_name="Edmonton Oilers",
                     away_name="Vegas Golden Knights", home_ml=-102, away_ml=-118, market_home=0.48)]
        fd = [{"id": "nba:8", "props": [dict(name="Cam Johnson", market="Points", line="10+", price="-1000"),
                                        dict(name="Steady Guy", market="Points", line="5+", price="-1000")]},
              {"id": "nhl:5", "props": [dict(name="Mitchell Marner", market="Shots on Goal", line="1+", price="-1800")]}]
        summary = {"header": {"competitions": [{"competitors": [{"team": {"displayName": "Edmonton Oilers"}},
                                                                {"team": {"displayName": "Vegas Golden Knights"}}]}]}}
        with mock.patch.object(NR, "latest", lambda: ("u", "txt")), mock.patch.object(NR, "parse", lambda t: rep), \
                mock.patch.object(K, "recent_minutes", lambda a, d: {}), \
                mock.patch.object(NG, "fetch_lineup", lambda team: {"Mitch Marner": ""} if "Vegas" in team else {"X Y": ""}), \
                mock.patch("urllib.request.urlopen", lambda *a, **k: io.StringIO(json.dumps(summary))), \
                mock.patch.object(slate_sheet, "main", lambda day: rows), mock.patch.object(B, "_fd_props", lambda r: fd):
            out = R.main(path, "2026-11-24", final=True)
        self.assertIn("NOTE: Washington Wizards has NOT YET SUBMITTED", out)
        self.assertIn("  BOS @ WSH", out)
        self.assertIn("DROP    Cam 10+ -- Cam Johnson is now Out", out)        # nickname matched to 'Johnson, Cameron'
        self.assertIn("KEEP    Steady 5+", out)
        self.assertIn("KEEP    BOS ML -- DraftKings now -550 (was -453), 83% no-vig, the market rates it more likely", out)
        self.assertIn("KEEP    Marner 1+ -- FanDuel now -1800 (was -2000), the market rates it less likely", out)   # Mitch / Mitchell: in the lines
        self.assertIn("3 of 4 legs stay.", out)
        self.assertIn("All 3 kept legs win: about", out)                        # the dropped Cam leg is left out
        self.assertTrue(os.path.exists(os.path.join(d, "price_log.jsonl")))


class PriceCheckFailureTest(unittest.TestCase):
    def test_a_crash_is_said_not_hidden(self):
        import tempfile
        from unittest import mock
        import key_absences as K
        import nba_injury_report as NR
        import slate_sheet
        d = tempfile.mkdtemp()
        path = os.path.join(d, "ticket_script.json")
        json.dump([dict(lg="nba", id="8", kind="prop", player="A", market="Points", line="10", price="-300",
                        label="A: 10+ Points -300")], open(path, "w"))

        def boom(day):
            raise TypeError("bad clock")
        with mock.patch.object(NR, "latest", lambda: ("u", "txt")), \
                mock.patch.object(NR, "parse", lambda t: {"asof": "x", "rows": []}), \
                mock.patch.object(K, "recent_minutes", lambda a, d: {}), \
                mock.patch.object(slate_sheet, "main", boom):
            out = R.main(path, "2026-12-12")
        self.assertIn("PRICE CHECK DID NOT RUN", out)
        self.assertNotIn("no leg affected", out)


class MlRecheckTest(unittest.TestCase):
    def test_two_moneylines_and_unpriced_college_game(self):
        import datetime as dt
        rows = [dict(id="1", home="BOS", away="NYK", home_ml=-200, away_ml=170, start="2026-12-13T00:00:00Z"),
                dict(id="2", home="MIA", away="ATL", home_ml=-250, away_ml=200, start="2026-12-13T00:30:00Z")]
        legs = [dict(kind="ml", id="1", team="BOS", price="-190", label="BOS ML -190"),
                dict(kind="ml", id="2", team="MIA", price="-240", label="MIA ML -240"),
                dict(kind="ml", id="3", team="UNCW", price="-295", label="UNCW ML -295")]
        out = R.ml_check(legs, rows, now=dt.datetime(2026, 12, 12, 17, 0, tzinfo=dt.timezone.utc))
        self.assertEqual([o[0] for o in out], ["BOS ML -190", "MIA ML -240"])
        self.assertNotIn("UNCW ML -295", R.snapshot(legs, {}, rows))


class TotalCheckTest(unittest.TestCase):
    def test_main_total_moved(self):
        rows = [{"game": "Orlando Magic @ Philadelphia 76ers", "total": {"under": [213.5, "-112", "r"], "over": [213.5, "-108", "r"]}}]
        legs = [{"kind": "total", "side": "under", "line": "215.5", "label": "Orlando Magic @ Philadelphia 76ers Under 215.5 -112"}]
        out = R.total_check(legs, rows)
        self.assertIn("now 213.5", out[0][1])
        legs[0]["line"] = "213.5"
        self.assertEqual(R.total_check(legs, rows), [])


class AllWinTest(unittest.TestCase):
    def test_current_price_bands(self):
        kept = [dict(kind="prop", lg="nhl", label="Hertl", price="-1300"), dict(kind="ml", label="BOS", price="-453")]
        rec = {("nhl", (-1000, -500)): (80, 100), ("nhl", (-1500, -1000)): (87, 100)}
        line = R.all_win_line(kept, {"Hertl": "-950", "BOS": -453}, {"BOS": 0.79}, rec)
        self.assertEqual(line, "All 2 kept legs win: about 63% -- pays about 1.35x at current prices. "
                               "Each leg stands on its own; the size is your call.")      # 0.80 * 0.79, (1+100/950)(1+100/453)
        self.assertIn("unavailable", R.all_win_line([dict(kind="prop", label="X", price=None)], {}, {}, {}))


class Best2xTest(unittest.TestCase):
    def test_smallest_risk_reaching_2x(self):
        odds = [("a", 1.10, 0.86), ("b", 1.10, 0.86), ("c", 1.25, 0.79), ("d", 1.05, 0.90), ("e", 1.50, 0.60)]
        b = R.best_2x(odds)
        self.assertGreaterEqual(b["pays"], 2.0)
        # brute-force check: no subset reaching 2x is more likely
        import itertools
        bestp = max(math.prod(x[2] for x in c) for k in range(1, 6) for c in itertools.combinations(odds, k)
                    if math.prod(x[1] for x in c) >= 2.0)
        self.assertAlmostEqual(b["chance"], bestp)
        self.assertIsNone(R.best_2x([("a", 1.1, 0.9)]))


class GameNewsTest(unittest.TestCase):
    def test_either_team(self):
        legs = [dict(lg="nba", id="14", kind="prop", player="Jalen Suggs", label="Suggs")]
        rows = [dict(lg="nba", id="14", game="DET @ ORL", away="DET", home="ORL", away_name="Detroit Pistons",
                     home_name="Orlando Magic")]
        news = R.game_news(legs, rows, lambda a: [("Cade Cunningham", 34.1, "Out")] if a == "DET" else [])
        self.assertEqual(news, ["DET @ ORL: Detroit Pistons without Cade Cunningham (34.1 min, Out)"])
        self.assertEqual(R.game_news(legs, rows, lambda a: []), [])
        rep = [dict(date="11/24/2026", team="Orlando Magic", player="Banchero, Paolo", status="Out"),
               dict(date="11/24/2026", team="Orlando Magic", player="Isaac, Jonathan", status="Out"),
               dict(date="11/24/2026", team="Orlando Magic", player="Jones, Tre", status="Probable")]
        news = R.game_news(legs, rows, lambda a: [], rep, "11/24/2026")
        self.assertEqual(news, ["DET @ ORL: Orlando Magic has 2 Out on the report -- Jonathan Isaac, Paolo Banchero"])


    def test_under_at_risk_when_teammate_questionable(self):
        legs = [dict(lg="nba", id="7", kind="prop", player="Sidy Cissoko", team="POR", side="under",
                     label="Sidy Cissoko: Under 8.5 Points -136"),
                dict(lg="nba", id="7", kind="prop", player="Jokic", team="DEN", side="under", label="Jokic u")]
        rows = [dict(lg="nba", id="7", game="DEN @ POR", away="DEN", home="POR", away_name="Denver Nuggets",
                     home_name="Portland Trail Blazers")]
        news = R.game_news(legs, rows, lambda a: [("Toumani Camara", 33.7, "Questionable")] if a == "POR" else [])
        risk = [n for n in news if n.startswith("UNDER AT RISK")]
        self.assertEqual(len(risk), 1)
        self.assertIn("Cissoko", risk[0])
        self.assertIn("Toumani Camara", risk[0])
        news = R.game_news(legs, rows, lambda a: [("Toumani Camara", 33.7, "Out")] if a == "POR" else [])
        self.assertFalse(any(n.startswith("UNDER AT RISK") for n in news))   # already out: in the price
        news = R.game_news(legs, rows, lambda a: [("Damian Lillard", 32, "Doubtful")] if a == "POR" else [])
        self.assertFalse(any(n.startswith("UNDER AT RISK") for n in news))   # doubtful: priced as out

class FinalViewTest(unittest.TestCase):
    def test_keep_caution_drop(self):
        legs = [dict(id="1", label="A"), dict(id="1", label="B"), dict(id="2", label="C"), dict(id="2", label="D")]
        flags = [("A", "A Guy is now Out on the official report"), ("B", "FanDuel now -900 (was -1100), the market rates it less likely (91.7% -> 90.0%)"),
                 ("C", "C Guy: a game-time decision"), ("C", "FanDuel now -1300 (was -1200)")]
        out = R.final_text(legs, flags, {"1": "DET @ ORL", "2": "VGK @ EDM"}, "05:30 PM")
        self.assertIn("  DET @ ORL", out)
        self.assertIn("DROP    A -- A Guy is now Out", out)
        self.assertIn("KEEP    B -- FanDuel now -900", out)
        self.assertIn("CAUTION C -- C Guy: a game-time decision; FanDuel now -1300", out)
        self.assertIn("KEEP    D", out)
        self.assertTrue(out.endswith("3 of 4 legs stay."))
        self.assertEqual(R.verdict(["this line is no longer posted at FanDuel"])[0], "DROP")


class NhlLineupTest(unittest.TestCase):
    def test_lineup_page_and_flags(self):
        import json
        import nhl_goalies as NG
        data = {"props": {"pageProps": {"combinations": {"sourceName": "Last Game (2026-11-21)", "players": [
            dict(name="Mitch Marner", categoryIdentifier="ev", groupIdentifier="f1", injuryStatus=None, gameTimeDecision=False),
            dict(name="Mitch Marner", categoryIdentifier="pp", groupIdentifier="pp1", injuryStatus=None, gameTimeDecision=False),
            dict(name="Hurt Guy", categoryIdentifier="oi", groupIdentifier="ir", injuryStatus="ir", gameTimeDecision=False),
            dict(name="Maybe Guy", categoryIdentifier="ev", groupIdentifier="f4", injuryStatus=None, gameTimeDecision=True)]}}}}
        html = '<script id="__NEXT_DATA__" type="application/json">' + json.dumps(data) + "</script>"
        pg = NG.lineup(html)
        self.assertEqual(pg["Mitch Marner"], "")
        self.assertTrue(R._same("Mitch Marner", "Mitchell Marner"))
        self.assertFalse(R._same("Matt Boldy", "Mike Boldy"))
        self.assertTrue(R._same("Juraj Slafkovsky", "Juraj Slafkovský"))                   # accents
        self.assertTrue(R._same("Sebastian Aho (CAR)", "Sebastian Aho"))                   # FanDuel team tag
        self.assertIn("injured list", pg["Hurt Guy"])
        self.assertEqual(pg["Maybe Guy"], "a game-time decision")
        self.assertEqual(NG.lineup("<html></html>"), {})
        self.assertEqual(NG.slug("Montréal Canadiens"), "montreal-canadiens")
        self.assertEqual(NG.slug("St. Louis Blues"), "st-louis-blues")
        legs = [dict(lg="nhl", kind="prop", id="5", player=n, label=n) for n in
                ("Mitchell Marner", "Hurt Guy", "Maybe Guy", "Scratched Guy")]
        flags = dict(R.recheck_nhl(legs, lambda gid: [pg, {}]))
        self.assertNotIn("Mitchell Marner", flags)
        self.assertIn("injured list", flags["Hurt Guy"])
        self.assertIn("game-time decision", flags["Maybe Guy"])
        self.assertIn("not in either team's projected lines (Last Game (2026-11-21))", flags["Scratched Guy"])
        self.assertEqual(R.recheck_nhl(legs, lambda gid: [{}, {}]), [])       # unreachable: silent


class BestCoverTest(unittest.TestCase):
    def test_large_ticket_matches_exhaustive_and_has_an_answer(self):
        """2026-11-25: past 16 legs best_2x returned None, so a 70-leg ticket
        printed no 2x line; the search past the cap must equal exhaustive."""
        import random
        rnd = random.Random(11)
        for _ in range(80):
            odds = [(i, 1 + rnd.choice([.06, .1, .15, .25, .33, 1.1]), round(rnd.uniform(.5, .95), 3))
                    for i in range(rnd.randint(1, 12))]
            a, b = R.best_2x(odds), R._best_cover(odds, 2.0)
            self.assertEqual(a is None, b is None)
            if a:
                self.assertAlmostEqual(a["chance"], b["chance"], places=9)
                self.assertGreaterEqual(b["pays"], 2.0 - 1e-9)
        big = [(i, 1.1, 0.86) for i in range(70)]
        got = R.best_2x(big)
        self.assertEqual(len(got["legs"]), 8)                   # 1.1^8 = 2.14x, fewest legs, best chance
        mixed = R.best_2x([(0, 1.1, 0.9)] * 3 + [(1, 1.05, 0.9)] * 14)              # 17 legs: past the cap
        self.assertGreaterEqual(mixed["pays"], 2.0)
        self.assertEqual(len(mixed["legs"]), 12)                 # all three 1.1s, then 1.05^8 = 1.97x, ^9 = 2.06x


class NoteDroppedTest(unittest.TestCase):
    def test_drops_recorded_beside_ticket_and_grader_skips_them(self):
        import json
        import tempfile
        import grade_picks as G
        path = os.path.join(tempfile.mkdtemp(), "ticket.json")
        legs = [dict(label="Malkin 1+ SOG"), dict(label="Karlsson 1+ SOG")]
        json.dump(legs, open(path, "w"))
        flags = [("Malkin 1+ SOG", "Evgeni Malkin: on the injured list (dtd)"), ("Karlsson 1+ SOG", "FanDuel now -2100")]
        self.assertEqual(R.note_dropped(path, legs, flags), ["Malkin 1+ SOG"])
        self.assertEqual(R.note_dropped(path, legs, []), ["Malkin 1+ SOG"])           # earlier drops kept
        self.assertEqual(R.note_dropped(path, legs, [], fresh=lambda L: False), ["Malkin 1+ SOG"])  # source not read
        self.assertEqual(R.note_dropped(path, legs, [], fresh=True), [])              # upgraded since: back on
        self.assertEqual([L["label"] for L in G.load(path)], ["Malkin 1+ SOG", "Karlsson 1+ SOG"])
        R.note_dropped(path, legs, flags)
        self.assertEqual([L["label"] for L in G.load(path)], ["Karlsson 1+ SOG"])
        self.assertEqual(len(json.load(open(path))), 2)                                # the ticket is untouched
        self.assertEqual(G.dropped_count(path), 1)
        lad = os.path.join(os.path.dirname(path), "ticket_ladder.json")
        json.dump([legs[0]], open(lad, "w"))
        self.assertEqual(G.load(lad), [])                                              # the stand-in follows


class SavedLineTest(unittest.TestCase):
    def test_morning_combo_at_current_prices_and_drops(self):
        legs = [dict(label="A", kind="ml", price="-400", lg="nba"), dict(label="B", kind="ml", price="-400", lg="nba")]
        out = R.final_text(legs, [], now_prices={"A": "-300"}, now_chance={"A": 0.74, "B": 0.79}, record={},
                           saved={"2x": ["A", "B"]})
        self.assertIn("Your morning 2x: 2 legs, now about 58% all win, pays 1.67x at current prices.", out)
        out = R.final_text(legs, [("B", "B is now Out on the official report")], now_prices={}, now_chance={}, record={},
                           saved={"2x": ["A", "B"]})
        self.assertIn("Your morning 2x: 1 of its 2 legs now DROP", out)


class LadderNowTest(unittest.TestCase):
    def test_one_per_game_at_current_prices(self):
        legs = [dict(label=f"G{i}", kind="ml", price="-400", lg="nba", id=str(i)) for i in range(4)]
        legs.append(dict(label="G0b", kind="ml", price="-400", lg="nba", id="0"))
        out = R.ladder_now(legs, {}, {L["label"]: 0.8 for L in legs}, {})
        self.assertTrue(out.startswith("Ladder stand-in now (one leg per game, 2x-5x): 4 legs, about 41% all win, pays 2.44x"), out)
        self.assertEqual(R.ladder_now(legs[:2], {}, {"G0": 0.8, "G1": 0.8}, {}), "")

    def test_started_games_left_out_of_fresh_suggestions(self):
        legs = [dict(label=f"G{i}", kind="ml", price="-400", lg="nba", id=str(i)) for i in range(5)]
        ch = {L["label"]: 0.8 for L in legs}
        out = R.final_text(legs, [], now_prices={}, now_chance=ch, record={}, started={"0", "1"})
        lad = [x for x in out.splitlines() if x.startswith("Ladder stand-in now")]
        self.assertEqual(lad, [])                                   # 3 open games at 1.25x cannot reach 2x
        out = R.final_text(legs, [], now_prices={}, now_chance=ch, record={}, started={"0"})
        self.assertIn("Ladder stand-in now (one leg per game, 2x-5x): 4 legs", out)
        self.assertNotIn("G0", out.split("Ladder stand-in now")[1])


class StartedPriceTest(unittest.TestCase):
    def test_started_leg_keeps_its_saved_price_in_the_payout(self):
        """2026-11-26 8 PM: in-play prices on games under way read '3.73x'."""
        legs = [dict(label="A", id="1", kind="ml", price="-500"), dict(label="B", id="2", kind="ml", price="-500")]
        out = R.final_text(legs, [], now_prices={"A": "+400", "B": "-500"}, now_chance={"A": 0.8, "B": 0.8},
                           record={}, started={"1"})
        self.assertIn("pays about 1.44x", out)                                     # 1.2 x 1.2, not 5.0 x 1.2

class FreshFnTest(unittest.TestCase):
    def test_undo_only_when_the_legs_own_sources_were_read(self):
        nba, nhl, nfl = dict(lg="nba", id="1"), dict(lg="nhl", id="7"), dict(lg="nfl", id="9")
        f = R.fresh_fn(True, True, {"7": [{"lines": 1}, {"lines": 2}]})
        self.assertTrue(f(nba) and f(nhl))
        self.assertFalse(f(nfl))                                              # NFL drops are kept
        self.assertFalse(R.fresh_fn(True, False, {"7": [1, 1]})(nba))         # prices not read
        self.assertFalse(R.fresh_fn(False, True, {})(nba))                    # report not read
        self.assertFalse(R.fresh_fn(True, True, {"7": [{"lines": 1}, None]})(nhl))   # one team's lines failed
        self.assertFalse(R.fresh_fn(True, True, {})(nhl))
        nfl = dict(lg="nfl", id="9")
        self.assertFalse(R.fresh_fn(True, True, {})(nfl))                       # NFL report not read
        self.assertTrue(R.fresh_fn(True, True, {}, nfl_ok=True)(nfl))           # both read: drop can be undone
        self.assertFalse(R.fresh_fn(True, False, {}, nfl_ok=True)(nfl))         # prices not read


class StartedNeverDroppedTest(unittest.TestCase):
    def test_a_leg_in_a_started_game_is_not_dropped_and_old_drops_stand(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "ticket.json")
        legs = [dict(label="Klay 5+", id="7"), dict(label="Malkin 1+", id="8")]
        json.dump(legs, open(path, "w"))
        R.note_dropped(path, legs, [("Malkin 1+", "Evgeni Malkin: on the injured list (dtd)")])
        pulled = [("Klay 5+", "this line is no longer posted at FanDuel (pulled)"),
                  ("Malkin 1+", "Evgeni Malkin: on the injured list (dtd)")]
        got = R.note_dropped(path, legs, pulled, fresh=True, started={"7", "8"})
        self.assertEqual(got, ["Malkin 1+"])       # Klay's game began: not dropped; Malkin's earlier drop stands

    def test_pull_history(self):
        import tempfile
        d = tempfile.mkdtemp()
        path = os.path.join(d, "ticket_safe.json")
        recs = [{"t": "2026-11-27T15:53:48", "prices": {"Kuminga: 5+ Points": None, "Shead: 2+ Assists": "-7000"}},
                {"t": "2026-11-27T15:55:08", "prices": {"Kuminga: 5+ Points": None, "Shead: 2+ Assists": "-7000"}},
                {"t": "2026-11-27T16:13:47", "prices": {"Kuminga: 5+ Points": "-10000", "Shead: 2+ Assists": None}}]
        open(os.path.join(d, "price_log.jsonl"), "w").write("\n".join(json.dumps(r) for r in recs) + "\n")
        self.assertEqual(R.pull_history(path), "Pulled earlier and posted again: Kuminga (down 15:53-15:55 UTC)")
        recs.append({"t": "2026-11-27T16:40:00", "prices": {"Kuminga: 5+ Points": "-10000", "Shead: 2+ Assists": None}})
        open(os.path.join(d, "price_log.jsonl"), "w").write("\n".join(json.dumps(r) for r in recs) + "\n")
        self.assertIn("Still not posted across checks: Shead (down since 16:13 UTC, 2 checks)", R.pull_history(path))
        self.assertEqual(R.pull_history(os.path.join(tempfile.mkdtemp(), "t.json")), "")

    def test_injured_list_needs_a_second_source(self):
        leg = [dict(label="Kirill Marchenko: 1+ Shots on Goal -1500", lg="nhl", kind="prop",
                    player="Kirill Marchenko", id="1")]
        pages = lambda gid: [{"Kirill Marchenko": "on the injured list (ir)"}, {"x": ""}]
        alone = R.recheck_nhl(leg, pages, espn_injured={"Max Domi"})
        self.assertEqual(R.verdict([alone[0][1]])[0], "CAUTION")
        self.assertIn("DailyFaceoff only", alone[0][1])
        both = R.recheck_nhl(leg, pages, espn_injured={"Kirill Marchenko"})
        self.assertEqual(R.verdict([both[0][1]])[0], "DROP")
        unread = R.recheck_nhl(leg, pages)                 # ESPN not read: DailyFaceoff stands
        self.assertEqual(R.verdict([unread[0][1]])[0], "DROP")
        feed = {"injuries": [{"injuries": [{"athlete": {"displayName": "Max Domi"}}]}]}
        self.assertEqual(R.espn_nhl_injured(lambda u: feed), {"Max Domi"})
        self.assertIsNone(R.espn_nhl_injured(lambda u: 1 / 0))

    def test_pulled_hours_before_is_a_caution(self):
        import datetime as dt
        legs = [dict(label="Shead: 2+ Assists", kind="prop", player="Jamal Shead", market="Assists",
                     line_text="2+", price="-7000", id="9")]
        now = dt.datetime(2026, 11, 27, 16, 0, tzinfo=dt.timezone.utc)
        early = R.price_check(legs, {("x", "y", "z"): "-100"}, {"9": "2026-11-28T00:30Z"}, now)
        self.assertIn("not posted at FanDuel right now", early[0][1])
        self.assertEqual(R.verdict([early[0][1]])[0], "CAUTION")
        late = R.price_check(legs, {("x", "y", "z"): "-100"}, {"9": "2026-11-27T17:00Z"}, now)
        self.assertEqual(R.verdict([late[0][1]])[0], "DROP")
        self.assertEqual(R.verdict([R.price_check(legs, {("x", "y", "z"): "-100"})[0][1]])[0], "DROP")   # start unknown

    def test_text_one_line_per_leg_drop_first(self):
        """2026-11-27: Marchenko's injured-list note and his price move printed
        on separate lines; now one line, the drop reason first."""
        flags = [("K M: 1+ Shots on Goal -1500", "FanDuel now -1600 (was -1500)"),
                 ("X: 5+ Points -4000", "FanDuel now -3500 (was -4000)"),
                 ("K M: 1+ Shots on Goal -1500", "K M: on the injured list (ir)")]
        out = R.text(flags).split("\n")
        self.assertEqual(out[1], "  DROP: K M: 1+ Shots on Goal -1500 -- K M: on the injured list (ir); "
                                 "FanDuel now -1600 (was -1500)")
        self.assertEqual(out[2], "  X: 5+ Points -4000 -- FanDuel now -3500 (was -4000)")
        self.assertEqual(len(out), 3)

    def test_final_text_shows_started_legs_live_not_dropped(self):
        legs = [dict(label="Klay 5+", kind="ml", price="-400", lg="nba", id="7"),
                dict(label="Other", kind="ml", price="-400", lg="nba", id="9")]
        out = R.final_text(legs, [("Klay 5+", "this line is no longer posted at FanDuel")], now_prices={},
                           now_chance={"Klay 5+": 0.8, "Other": 0.8}, record={}, saved={"ladder": ["Klay 5+", "Other"]},
                           started={"7"})
        self.assertIn("LIVE    Klay 5+", out)
        self.assertIn("2 of 2 legs stay.", out)
        self.assertNotIn("now DROP", out)


class SavedFilesTest(unittest.TestCase):
    def test_each_ticket_reads_its_own_2x_and_ladder(self):
        import recheck_ticket as RT
        self.assertEqual(RT.saved_files("w/ticket.json"), [("ticket_2x.json", "2x"), ("ticket_ladder.json", "ladder stand-in")])
        self.assertEqual(RT.saved_files("w/ticket_safe.json"),
                         [("ticket_safe_2x.json", "2x"), ("ticket_safe_ladder.json", "ladder stand-in")])



class LegsWordTest(unittest.TestCase):
    def test_one_leg_singular(self):
        self.assertEqual(R._legs(1), "1 leg")
        self.assertEqual(R._legs(3), "3 legs")


class PropChanceTest(unittest.TestCase):
    def test_script_leg_outside_every_band_uses_its_price(self):
        L = dict(kind="prop", lg="nba", label="Saddiq Bey: 15+ Points +106", price="+106")
        self.assertAlmostEqual(R.prop_chance(L, "+106", {}), 100 / 206, places=4)
        self.assertAlmostEqual(R.prop_chance(L, "-150", {}), 0.6, places=4)
        line = R.all_win_line([L, dict(L, price="-150")], {}, {}, {})
        self.assertIn("pays about 3.43x", line)
        self.assertNotIn("39%", line)

    def test_heavy_prop_keeps_the_board_cap(self):
        import build_ticket as B
        L = dict(kind="prop", lg="nba", price="-3000")
        self.assertEqual(R.prop_chance(L, "-3000", {}), B.PROP_CAP)

class NflQb(unittest.TestCase):
    def test_qb_questionable_flags_both_sides(self):
        S = {"injuries": [{"team": {"abbreviation": "CIN"}, "injuries": [
                {"athlete": {"displayName": "Joe Burrow", "position": {"abbreviation": "QB"}}, "status": "Questionable"},
                {"athlete": {"displayName": "Tee Higgins", "position": {"abbreviation": "WR"}}, "status": "Questionable"}]}]}
        legs = [{"label": "Cincinnati Bengals moneyline -355", "lg": "nfl", "kind": "ml", "team": "CIN", "id": "9"},
                {"label": "Browns +7", "lg": "nfl", "kind": "spread", "team": "CLE", "id": "9"},
                {"label": "Other game", "lg": "nfl", "kind": "ml", "team": "DET", "id": "8"}]
        out = R.nfl_qb_flags(legs, lambda gid: S if gid == "9" else {})
        self.assertEqual([x[0] for x in out], ["Cincinnati Bengals moneyline -355", "Browns +7"])
        self.assertIn("its own QB Joe Burrow (CIN) is Questionable", out[0][1])
        self.assertIn("the other side's QB", out[1][1])

    def test_off_slate_ticket_says_so(self):
        """Dec 16 audit D: the Dec 15 slip re-checked on Dec 16 read every prop as 'pulled at FanDuel'."""
        legs = [dict(lg="nba", id="401910116", label="Ja Morant: Under 3.5 Rebounds")]
        today = [dict(id="401910200", home_name="Orlando Magic", away_name="Cleveland Cavaliers")]
        self.assertIn("nothing to re-check", R.off_slate(legs, today, "2026-12-16"))
        self.assertEqual(R.off_slate(legs, today + [dict(id="401910116")], "2026-12-15"), "")
        self.assertEqual(R.off_slate(legs, [], "2026-12-16"), "")          # no slate read: say nothing
        rep = {"not_submitted": [("12/16/2026", "x", "Cleveland Cavaliers")]}
        self.assertEqual(R.unsubmitted(rep, "12/16/2026", legs, today), [])
        self.assertEqual(R.unsubmitted(rep, "12/16/2026", [dict(lg="nba", id="401910200")], today), ["Cleveland Cavaliers"])

    def test_final_game_not_flagged(self):
        # Dec 15 audit D: after MNF it still said 'wait for the inactive list'
        S = {"header": {"competitions": [{"status": {"type": {"state": "post"}}}]},
             "injuries": [{"team": {"abbreviation": "JAX"}, "injuries": [
                {"athlete": {"displayName": "Trevor Lawrence", "position": {"abbreviation": "QB"}}, "status": "Questionable"}]}]}
        legs = [{"label": "Jaguars -3.5", "lg": "nfl", "kind": "spread", "team": "JAX", "id": "9"}]
        self.assertEqual(R.nfl_qb_flags(legs, lambda gid: S), [])
        S["header"]["competitions"][0]["status"]["type"]["state"] = "pre"
        self.assertEqual(len(R.nfl_qb_flags(legs, lambda gid: S)), 1)


class RuleBreaks(unittest.TestCase):
    def test_a_prop_moved_past_minus_400_comes_off(self):
        legs = [dict(kind="prop", label="SGA 25+ -400", player="SGA", market="Points", line_text="25+", price="-400")]
        out = R.price_check(legs, {("SGA", "Points", "25+"): "-430"})
        self.assertNotIn("now breaks", out[0][1])   # rule 15 retired Dec 14

    def test_a_small_move_names_no_rule(self):
        legs = [dict(kind="prop", label="AD 20+ -350", player="AD", market="P+A", line_text="20+", price="-350")]
        self.assertNotIn("rule", R.price_check(legs, {("AD", "P+A", "20+"): "-320"})[0][1])

    def test_a_moneyline_drifted_closer_than_minus_150(self):
        # Dec 14: price rules retired -- a drift names no rule
        self.assertEqual(R.rule_breaks("x", "ml", -140), "")
        self.assertEqual(R.rule_breaks("x", "prop", 105), "")

    def test_a_leg_drifted_longer_than_minus_186(self):
        legs = [dict(kind="prop", label="Maxey 25+ -200", player="Maxey", market="Points", line_text="25+", price="-200")]
        self.assertNotIn("now breaks", R.price_check(legs, {("Maxey", "Points", "25+"): "-175"})[0][1])
        self.assertEqual(R.rule_breaks("x", "ml", -170), "")

    def test_a_user_asked_list_gets_the_move_not_the_order(self):
        # Dec 13: ticket_td8.json (the user's own 8 anytime TDs) -- no "take it off" for a 5-cent drift
        legs = [dict(kind="prop", label="Maxey 25+ -200", player="Maxey", market="Points", line_text="25+", price="-200")]
        note = R.price_check(legs, {("Maxey", "Points", "25+"): "-175"}, rules=False)[0][1]
        self.assertIn("FanDuel now -175", note)
        self.assertNotIn("rule 32", note)
        self.assertEqual(R.rule_breaks("Ryan Flournoy: 20+ Receiving Yards -188", "prop", -182), "")
        self.assertNotIn("candidates.py", R.rule_breaks("x", "ml", -170))
        self.assertEqual(R.rule_breaks("x", "prop", -186), "")
        self.assertEqual(R.rule_breaks("x", "prop", -170, "-160"), "")   # saved there already: not news

    def test_saved_past_the_line_is_not_news(self):
        self.assertEqual(R.rule_breaks("x", "ml", -600, "-500"), "")


class NflInactive(unittest.TestCase):
    def test_game_day_inactive_on_own_team(self):
        S = {"injuries": [{"team": {"abbreviation": "CIN"}, "injuries": [
            {"athlete": {"displayName": "Tee Higgins", "position": {"abbreviation": "WR"}}, "status": "Out",
             "details": {"fantasyStatus": {"description": "INACTIVE"}}},
            {"athlete": {"displayName": "Known Out", "position": {"abbreviation": "WR"}}, "status": "Out",
             "details": {"fantasyStatus": {"description": "OUT"}}}]},
            {"team": {"abbreviation": "CLE"}, "injuries": [
            {"athlete": {"displayName": "Taylen Green", "position": {"abbreviation": "QB"}}, "status": "Out",
             "details": {"fantasyStatus": {"description": "INACTIVE"}}}]}]}
        legs = [dict(lg="nfl", id="9", team="CIN", label="CIN ML -355"), dict(lg="nba", id="9", team="CIN", label="x")]
        out = R.nfl_inactive_flags(legs, lambda gid: S)
        self.assertEqual(len(out), 1)
        self.assertIn("Tee Higgins", out[0][1])
        self.assertIn("rule 11", out[0][1])


class ScriptFlags(unittest.TestCase):
    ROWS = [dict(id="9", home="NYG", away="SF", home_ml=260, away_ml=-330),
            dict(id="8", home="NE", away="BUF", home_ml=-120, away_ml=100)]

    def test_dog_qb_under_and_rush_over_without_a_lead(self):
        legs = [dict(lg="nfl", kind="prop", id="9", team="NYG", market="Passing Touchdowns", line_text="u1.5",
                     label="McCarthy U1.5"),
                dict(lg="nfl", kind="prop", id="8", team="BUF", market="Rushing Yards", line_text="70+",
                     label="Cook 70+"),
                dict(lg="nfl", kind="prop", id="9", team="SF", market="Rushing Yards", line_text="60+",
                     label="CMC 60+")]
        out = dict(R.script_flags(legs, self.ROWS))
        self.assertIn("expected to trail", out["McCarthy U1.5"])
        self.assertIn("not a clear favourite", out["Cook 70+"])
        self.assertNotIn("CMC 60+", out)


class CatchQb(unittest.TestCase):
    def test_receiver_with_his_qb_out_comes_off(self):
        S = {"injuries": [{"team": {"abbreviation": "ARI"}, "injuries": [
            {"athlete": {"displayName": "Carson Beck", "position": {"abbreviation": "QB"}}, "status": "Out"}]}]}
        legs = [dict(lg="nfl", id="9", team="ARI", kind="prop", market="Receptions", label="McBride 5+"),
                dict(lg="nfl", id="9", team="PHI", kind="prop", market="Receptions", label="Brown 5+")]
        out = dict(R.nfl_qb_flags(legs, lambda gid: S))
        self.assertIn("take it off", out["McBride 5+"])
        self.assertIn("wait for the inactive list", out["Brown 5+"])


class BackupQbTest(unittest.TestCase):
    """Dec 7: SEA's backup Mullens inactive flagged JSN while starter Darnold played."""
    S = {"leaders": [{"team": {"abbreviation": "SEA"}, "leaders": [
            {"name": "passingYards", "leaders": [{"athlete": {"displayName": "Sam Darnold"}}]}]}],
         "injuries": [{"team": {"abbreviation": "SEA"}, "injuries": [
             {"athlete": {"displayName": "Nick Mullens", "position": {"abbreviation": "QB"}}, "status": "Out",
              "details": {"fantasyStatus": {"description": "INACTIVE"}}}]}]}
    LEG = [{"lg": "nfl", "id": "1", "team": "SEA", "kind": "prop", "market": "Receiving Yards",
            "label": "Jaxon Smith-Njigba: 100+ Receiving Yards -188"}]

    def test_backup_qb_out_is_not_flagged(self):
        self.assertEqual(R.nfl_qb_flags(self.LEG, lambda g: self.S), [])
        self.assertEqual(R.nfl_inactive_flags(self.LEG, lambda g: self.S), [])

    def test_starter_out_is_flagged(self):
        import copy
        s = copy.deepcopy(self.S)
        s["injuries"][0]["injuries"][0]["athlete"]["displayName"] = "Sam Darnold"
        self.assertIn("take it off", R.nfl_qb_flags(self.LEG, lambda g: s)[0][1])
        self.assertTrue(R.nfl_inactive_flags(self.LEG, lambda g: s))

    def test_absence_named_in_the_reason_is_not_news(self):
        import copy
        s = copy.deepcopy(self.S)
        s["injuries"][0]["injuries"][0]["athlete"] = {"displayName": "Jadarian Price", "position": {"abbreviation": "RB"}}
        leg = [dict(self.LEG[0], why="SEA run game thin with RB Price out")]
        self.assertEqual(R.nfl_inactive_flags(leg, lambda g: s), [])
        self.assertTrue(R.nfl_inactive_flags(self.LEG, lambda g: s))

    def test_no_leaders_keeps_old_behaviour(self):
        import copy
        s = copy.deepcopy(self.S)
        s["leaders"] = []
        self.assertTrue(R.nfl_qb_flags(self.LEG, lambda g: s))


class StarOutTest(unittest.TestCase):
    def test_new_absence_on_own_team_is_named(self):
        legs = [{"lg": "nba", "team": "MIA", "line_text": "20+", "label": "Davion Mitchell: 20+ Pts + Ast -330",
                 "why": "IND missing three guards"},
                {"lg": "nba", "team": "MIA", "line_text": "u5.5", "label": "X: u5.5 Rebounds", "why": ""},
                {"lg": "nba", "team": "TOR", "line_text": "6+", "label": "Q: 6+ Assists", "why": "TOR without Kawhi"}]
        out = {"MIA": [("Giannis Antetokounmpo", 32.1, "Out")], "TOR": [("Kawhi Leonard", 33.0, "Out")]}
        f = R.star_out_flags(legs, lambda t: out.get(t))
        self.assertEqual([lab for lab, _ in f], ["Davion Mitchell: 20+ Pts + Ast -330"])
        self.assertIn("Giannis Antetokounmpo (32.1 min)", f[0][1])
        self.assertIn("CURRENT spread", f[0][1])


class HeadLeagueTest(unittest.TestCase):
    def test_nfl_only_ticket_does_not_name_the_nba_report(self):
        self.assertNotIn("NBA", R.text([], "x", (), {"nfl"}))
        self.assertIn("NBA injury report", R.text([], "x", (), {"nba", "nfl"}))
        self.assertIn("NBA injury report", R.text([], "x"))


class NflStartersTest(unittest.TestCase):
    """Dec 18 audit D: depth-chart starters decide whether a game-day inactive is flagged."""
    CHART = {"items": [{"positions": {"lde": {"athletes": []}}},
                       {"positions": {"qb": {"athletes": [{"slot": 9, "athlete": {"$ref": "x/athletes/1?l"}},
                                                          {"slot": 9, "athlete": {"$ref": "x/athletes/2?l"}}]},
                                      "wr": {"athletes": [{"slot": 1, "athlete": {"$ref": "x/athletes/10?l"}},
                                                          {"slot": 1, "athlete": {"$ref": "x/athletes/11?l"}},
                                                          {"slot": 2, "athlete": {"$ref": "x/athletes/12?l"}}]}}}]}

    def setUp(self):
        R._STARTERS.clear()

    def summary(self, aid, name="Depth Guy"):
        return lambda gid: {"injuries": [{"team": {"abbreviation": "SF", "id": "25"}, "injuries": [
            {"athlete": {"id": aid, "displayName": name, "position": {"abbreviation": "WR"}},
             "details": {"fantasyStatus": {"description": "INACTIVE"}}}]}]}

    def test_starters_first_in_each_slot(self):
        self.assertEqual(R.starters("25", fetch=lambda u: self.CHART), {"1", "10", "12"})
        R._STARTERS.clear()
        self.assertIsNone(R.starters("9", fetch=lambda u: {}))

    def test_depth_skipped_starter_named(self):
        R._STARTERS["25"] = {"1", "10", "12"}
        leg = [{"lg": "nfl", "id": "7", "team": "SF", "label": "SF ML"}]
        self.assertEqual(R.nfl_inactive_flags(leg, self.summary("11")), [])
        out = R.nfl_inactive_flags(leg, self.summary("10", "Top Guy"))
        self.assertEqual(len(out), 1)
        self.assertIn("a starter on ESPN's depth chart", out[0][1])

    def test_under_on_his_team_not_flagged(self):
        R._STARTERS["25"] = {"10"}
        leg = [{"lg": "nfl", "id": "7", "team": "SF", "kind": "team_under", "label": "SF Team Total Under 26.5"}]
        self.assertEqual(R.nfl_inactive_flags(leg, self.summary("10", "Top Guy")), [])

    def test_unreadable_chart_keeps_old_note(self):
        R._STARTERS["25"] = None
        leg = [{"lg": "nfl", "id": "7", "team": "SF", "label": "SF ML"}]
        out = R.nfl_inactive_flags(leg, self.summary("11"))
        self.assertIn("if he is one of SF's starters", out[0][1])


class StarOutMlTest(unittest.TestCase):
    """Dec 19: an ML leg whose own team lost a rotation player since the build is told to rebuild (LESSONS 56)."""
    def test_ml_note(self):
        import recheck_ticket as R
        legs = [{"lg": "nba", "kind": "ml", "team": "NY", "label": "NY ML", "why": "record"},
                {"lg": "nba", "kind": "prop", "team": "NY", "label": "KAT 8+ reb", "line": 7.5, "side": "over",
                 "why": "boards"}]
        out = dict(R.star_out_flags(legs, lambda t: [("Landry Shamet", 31.0, "Out")]))
        self.assertIn("LESSONS 56", out["NY ML"])
        self.assertIn("Dec 7 Mitchell", out["KAT 8+ reb"])


class NoNbaLegsUnsubmittedTest(unittest.TestCase):
    def test_nfl_only_ticket_lists_no_nba_team(self):
        rep = {"not_submitted": [("12/20/2026", "x", "Atlanta Hawks")]}
        legs = [dict(lg="nfl", id="401873127")]
        self.assertEqual(R.unsubmitted(rep, "12/20/2026", legs, [dict(id="401873127")]), [])


class FolderArgTest(unittest.TestCase):
    def test_folder_lists_current_tickets(self):
        import tempfile, os, json
        d = tempfile.mkdtemp()
        for n in ("ticket_script.json", "ticket_script_v2.json", "notes.md"):
            open(os.path.join(d, n), "w").write("[]")
        self.assertEqual([os.path.basename(f) for f in R.ticket_files(d)], ["ticket_script_v2.json"])
        self.assertEqual(R.ticket_files(os.path.join(d, "notes.md")), [os.path.join(d, "notes.md")])
        self.assertEqual(R.ticket_files(tempfile.mkdtemp()), [])


class OppOutTest(unittest.TestCase):
    def test_opponent_short_handed(self):
        rows = [{"lg": "nba", "id": "9", "away": "POR", "home": "BKN"}]
        legs = [{"lg": "nba", "id": "9", "team": "BKN", "kind": "prop", "side": "over", "label": "Randle 15+"},
                {"lg": "nba", "id": "9", "team": "POR", "kind": "prop", "side": "over", "label": "Avdija 15+"}]
        outs = {"POR": [("A", 30.0, "Out"), ("B", 28.0, "Out"), ("C", 25.0, "Out")], "BKN": [("D", 30.0, "Out")]}
        f = dict(R.opp_out_flags(legs, rows, lambda t: outs.get(t)))
        self.assertIn("Randle 15+", f)
        self.assertIn("opponent (POR) without 3", f["Randle 15+"])
        self.assertNotIn("Avdija 15+", f)


class SameTeamTest(unittest.TestCase):
    def test_home_leg_reads_home_price(self):
        rows = [{"id": "1", "home": "MIN", "away": "LA", "home_name": "Minnesota Wild",
                 "away_name": "Los Angeles Kings", "home_ml": -215, "away_ml": 176}]
        legs = [{"kind": "ml", "id": "1", "team": "Minnesota Wild", "price": "-215", "label": "MIN ML -215"}]
        self.assertEqual(R.ml_check(legs, rows), [])
        self.assertFalse(R._same_team("New York Rangers", "New York Islanders"))


if __name__ == "__main__":
    unittest.main()
