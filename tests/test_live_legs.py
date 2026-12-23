import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import live_legs as L  # noqa: E402


def summ(h, a, state="in", done=False, detail="5:00 - 2nd", pts=None):
    comp = {"status": {"type": {"state": state, "completed": done, "shortDetail": detail}},
            "competitors": [{"team": {"abbreviation": "PHI"}, "score": str(h)},
                            {"team": {"abbreviation": "ATL"}, "score": str(a)}]}
    box = {"players": [{"statistics": [{"keys": ["minutes", "points"],
                                        "athletes": [{"athlete": {"displayName": n}, "stats": s}
                                                     for n, s in (pts or {}).items()]}]}]}
    return {"header": {"competitions": [comp]}, "boxscore": box}


class LiveLegs(unittest.TestCase):
    def test_big_alt_spread_dog_and_game_under(self):
        # Dec 12 ticket shapes: Youngstown +20.5 (saved with a long label) and the SGP's game under 215.5
        dog = {"kind": "spread", "team": "ATL", "line": "20.5", "lg": "ncaaf",
               "label": "Youngstown State +20.5 alternate spread vs South Dakota State college football -230"}
        self.assertTrue(L.leg_state(dog, summ(40, 20, "post", True, "Final")).startswith("WON by 0.5"))
        self.assertTrue(L.leg_state(dog, summ(41, 20, "post", True, "Final")).startswith("LOST"))
        under = {"kind": "total", "side": "under", "line": "215.5", "lg": "nba"}
        self.assertTrue(L.leg_state(under, summ(110, 100, "post", True, "Final")).startswith("WON"))
        self.assertTrue(L.leg_state(under, summ(110, 106, "post", True, "Final")).startswith("LOST"))

    def test_nfl_props(self):
        s = summ(21, 17, state="post", done=True, detail="Final")
        s["boxscore"] = {"players": [{"statistics": [
            {"name": "rushing", "keys": ["rushingAttempts", "rushingYards", "rushingTouchdowns"],
             "athletes": [{"athlete": {"displayName": "Blake Corum"}, "stats": ["18", "107", "0"]}]},
            {"name": "receiving", "keys": ["receptions", "receivingYards", "receivingTouchdowns"],
             "athletes": [{"athlete": {"displayName": "Blake Corum"}, "stats": ["2", "11", "1"]}]}]}]}
        rush = {"kind": "prop", "lg": "nfl", "player": "Blake Corum", "market": "Rushing Yards", "line": 70.0, "line_text": "70+"}
        self.assertTrue(L.leg_state(rush, s).startswith("HIT: 107"))
        td = {"kind": "prop", "lg": "nfl", "player": "Blake Corum", "market": "Anytime Touchdown Scorer", "line": 1.0}
        self.assertTrue(L.leg_state(td, s).startswith("HIT: 1 TD"))
        both = dict(rush, market="Rushing + Receiving Yards", line=120.0)
        self.assertTrue(L.leg_state(both, s).startswith("LOST: 118"))
        nobody = dict(rush, player="Nobody")
        self.assertTrue(L.leg_state(nobody, s).startswith("CHECK: not in the final box score"))   # Dec 11: Raridon
        self.assertEqual(L.tally(["HIT", "CHECK: x", "LOST"]), "1 in, 1 out, 0 to go, 1 to check (no stat line) -- ticket is dead")

    def test_pace(self):
        s = summ(60, 50, detail="0:00 - 2nd")
        s["header"]["competitions"][0]["status"].update(period=2, displayClock="0:00")
        self.assertAlmostEqual(L.elapsed(s, "nba"), 0.5)
        o = {"kind": "over", "line": 214.5, "lg": "nba"}
        self.assertIn("(on pace for 220)", L.leg_state(o, s))
        s["header"]["competitions"][0]["status"].update(period=1, displayClock="6:00")
        self.assertAlmostEqual(L.elapsed(s, "nba"), 0.125)
        self.assertNotIn("on pace", L.leg_state(o, s))          # too early to project
        s["header"]["competitions"][0]["status"].update(period=4, displayClock="0:00")
        self.assertEqual(L.elapsed(s, "nhl"), 1.0)              # OT counts as full regulation

    def test_other_stats_and_combos(self):
        s = summ(50, 40)
        s["boxscore"]["players"][0]["statistics"][0] = {
            "keys": ["minutes", "points", "threePointFieldGoalsMade-threePointFieldGoalsAttempted", "rebounds", "assists"],
            "athletes": [{"athlete": {"displayName": "A"}, "stats": ["30", "20", "3-7", "8", "5"]}]}
        self.assertEqual(L.player_stat(s, "A", "PTS+REB+AST"), (33, "30"))
        self.assertEqual(L.player_stat(s, "A", "3PM"), (3, "30"))
        self.assertIsNone(L.player_stat(s, "A", "TD"))
        leg = {"kind": "prop", "stat": "REB+AST", "player": "A", "line": 15.0}
        self.assertTrue(L.leg_state(leg, s).startswith("needs 2: 13 REB+AST in 30 min"))
        self.assertTrue(L.leg_state(dict(leg, stat="TD"), s).startswith("not tracked"))

    def test_moneyline(self):
        ml = {"kind": "ml", "team": "PHI"}
        self.assertTrue(L.leg_state(ml, summ(31, 30)).startswith("leading 31-30"))
        self.assertTrue(L.leg_state(ml, summ(2, 3, "post", True, "Final")).startswith("LOST 2-3"))
        self.assertTrue(L.leg_state(ml, summ(0, 0, "pre", detail="8:00 PM")).startswith("not started"))

    def test_totals(self):
        u = {"kind": "under", "line": 6.5}
        self.assertTrue(L.leg_state(u, summ(4, 3)).startswith("LOST: total 7"))
        self.assertTrue(L.leg_state(u, summ(2, 1)).startswith("3.5 to spare"))
        o = {"kind": "over", "line": 214.5}
        self.assertTrue(L.leg_state(o, summ(110, 100)).startswith("needs 5 more"))
        self.assertTrue(L.leg_state(o, summ(120, 100)).startswith("WON"))
        t = {"kind": "total", "side": "over", "line": 6.5}
        self.assertTrue(L.leg_state(t, summ(2, 1)).startswith("needs 4 more"))

    def test_points_prop(self):
        p = {"kind": "prop", "stat": "PTS", "player": "Tyrese Maxey", "line": 25.0}
        s = summ(50, 40, pts={"Tyrese Maxey": ["20", "18"], "Joel Embiid": []})
        self.assertTrue(L.leg_state(p, s).startswith("needs 7: 18 pts in 20 min"))
        self.assertTrue(L.leg_state(dict(p, player="Joel Embiid"), s).startswith("needs 25: 0 pts in DNP"))
        self.assertTrue(L.leg_state(dict(p, player="Nobody"), s).startswith("not in box score"))
        fin = summ(100, 90, "post", True, "Final", pts={"Tyrese Maxey": ["36", "26"]})
        self.assertTrue(L.leg_state(p, fin).startswith("HIT"))


class Pace(unittest.TestCase):
    def test_no_pace_from_zero(self):
        self.assertEqual(L.pace(0, 0.33), "")
        self.assertEqual(L.pace(2, 0.5), " (on pace for 4)")


class Tally(unittest.TestCase):
    def test_tally(self):
        self.assertEqual(L.tally(["HIT: 1", "WON: x", "needs 2", "not started (7 PM)"]), "2 in, 0 out, 2 to go")
        self.assertEqual(L.tally(["LOST: 0", "HIT: 1"]), "1 in, 1 out, 0 to go -- ticket is dead")


class NhlProps(unittest.TestCase):
    SUMM = {"header": {"competitions": [{"status": {"period": 2, "displayClock": "10:00",
                                                    "type": {"state": "in", "shortDetail": "10:00 - 2nd"}},
                                         "competitors": []}]},
            "boxscore": {"players": [{"statistics": [
                {"keys": ["timeOnIce", "goals", "assists", "shotsTotal"],
                 "athletes": [{"athlete": {"displayName": "Quinn Hughes"}, "stats": ["15:02", "0", "1", "2"]}]}]}]}}

    def test_points_and_shots(self):
        hit = L.leg_state({"lg": "nhl", "kind": "prop", "player": "Quinn Hughes", "market": "Points", "line": 1}, self.SUMM)
        self.assertTrue(hit.startswith("HIT: 1 PTS in 15:02 TOI"), hit)
        sog = L.leg_state({"lg": "nhl", "kind": "prop", "player": "Quinn Hughes", "stat": "SOG", "line": 2.5}, self.SUMM)
        self.assertTrue(sog.startswith("needs 1: 2 SOG in 15:02 TOI (on pace for 4)"), sog)


class TeamTotalsAndUnders(unittest.TestCase):
    SUMM = {"header": {"competitions": [{"status": {"period": 3, "displayClock": "15:00",
                                                    "type": {"state": "in", "shortDetail": "15:00 - 3rd"}},
                                         "competitors": [{"team": {"abbreviation": "IU"}, "score": "17"},
                                                         {"team": {"abbreviation": "UCLA"}, "score": "3"}]}]},
            "boxscore": {"players": [{"statistics": [{"keys": ["minutes", "points"],
                                                     "athletes": [{"athlete": {"displayName": "Jayson Tatum"},
                                                                   "stats": ["30", "18"]}]}]}]}}

    def test_spread(self):
        s = L.leg_state({"lg": "ncaaf", "kind": "spread", "team": "UCLA", "line": 17.5}, self.SUMM)
        self.assertTrue(s.startswith("covering by 3.5: UCLA 3-17 with +17.5"), s)

    def test_team_under(self):
        s = L.leg_state({"lg": "ncaaf", "kind": "team_under", "team": "IU", "line": 27.5}, self.SUMM)
        self.assertTrue(s.startswith("10.5 to spare: IU has 17 vs 27.5"), s)

    def test_under_prop(self):
        s = L.leg_state({"lg": "nba", "kind": "prop", "player": "Jayson Tatum", "stat": "PTS",
                         "line_text": "u25.5", "line": 25.5}, self.SUMM)
        self.assertTrue(s.startswith("7.5 to spare: 18 pts in 30 min"), s)

    def test_under_prop_from_side_or_label(self):
        # Dec 12 audit D: Fox "under 1.5 Threes Made" (side "under", no line_text) was graded as an over
        for extra in ({"side": "under"}, {"label": "Jayson Tatum: under 25.5 Points -150"}):
            leg = dict({"lg": "nba", "kind": "prop", "player": "Jayson Tatum", "stat": "PTS", "line": 25.5}, **extra)
            s = L.leg_state(leg, self.SUMM)
            self.assertTrue(s.startswith("7.5 to spare: 18 pts in 30 min"), s)


class NameMatch(unittest.TestCase):
    def test_dots_accents_and_suffixes_do_not_decide(self):
        for a, b in (("J.J McCarthy", "J.J. McCarthy"), ("Deebo Samuel", "Deebo Samuel Sr."),
                     ("Tristan da Silva", "Tristan da Silva"), ("Luka Doncic", "Luka Dončić"),
                     ("James Cook", "James Cook III"), ("Amon-Ra St. Brown", "Amon-Ra St Brown")):
            self.assertTrue(L._same(a, b), (a, b))
        self.assertFalse(L._same("Josh Allen", "Josh Allen Jr Smith"))
        self.assertFalse(L._same("", None))

    def test_nfl_stat_finds_the_dotted_name(self):
        summ = {"boxscore": {"players": [{"statistics": [{"name": "passing", "keys": ["completions/passingAttempts",
                "passingYards", "passingTouchdowns"], "athletes": [{"athlete": {"displayName": "J.J. McCarthy"},
                "stats": ["8/13", "95", "0"]}]}]}]}}
        self.assertEqual(L.nfl_stat(summ, "J.J McCarthy", "Passing Touchdowns"), 0)


class TicketOrder(unittest.TestCase):
    def test_newest_first_and_replaced_marked(self):
        import json as _j
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            for n in ("ticket_script_1pm.json", "ticket_script_1pm_v2.json"):
                with open(os.path.join(d, n), "w") as f:
                    _j.dump([{"label": "A ML -300"}], f)
            out = L.ticket_lines(d, {"A ML": "WON 3-1"})
        self.assertEqual(out, ["ticket_script_1pm_v2.json: 1 in, 0 out, 0 to go",
                               "ticket_script_1pm.json (replaced): 1 in, 0 out, 0 to go"])


class ComboCodes(unittest.TestCase):
    def test_pa_and_pra_expand(self):
        self.assertEqual(L.COMBO["PA"], "PTS+AST")
        self.assertTrue(all(p in L.KEYS for p in L.COMBO["PRA"].split("+")))


class MarketOnlyNbaLegs(unittest.TestCase):
    """Dec 8: the Dec 7 NBA legs were saved with "market" and no "stat" and graded "not tracked"."""

    def test_market_maps_to_stat(self):
        sm = summ(110, 100, state="post", done=True, detail="Final")
        sm["boxscore"]["players"][0]["statistics"][0]["keys"] = ["minutes", "points", "assists"]
        sm["boxscore"]["players"][0]["statistics"][0]["athletes"] = [
            {"athlete": {"displayName": "Derik Queen"}, "stats": ["15", "7", "2"]}]
        leg = dict(lg="nba", kind="prop", player="Derik Queen", market="Pts + Ast", line_text="10+", line=10.0)
        out = L.leg_state(leg, sm)
        self.assertIn("LOST", out)
        self.assertIn("9", out)
        self.assertTrue(all(L.NBA_MARKET[m].split("+")[0] in L.KEYS for m in L.NBA_MARKET))


class WomensCollegeTest(unittest.TestCase):
    """Dec 8: a women's college leg (lg "ncaaw") could not be graded, so Rutgers (W) came off the ticket."""

    def test_ncaaw_known(self):
        self.assertEqual(L.SPORT["ncaaw"], "basketball/womens-college-basketball")
        self.assertIn("ncaaw", L.LENGTH)

    def test_ncaaw_ml_graded(self):
        sm = summ(70, 60, state="post", done=True, detail="Final")
        self.assertTrue(L.leg_state(dict(lg="ncaaw", kind="ml", team="PHI"), sm).startswith("WON"))


class LegKeyTest(unittest.TestCase):
    """Dec 8: the same moneyline relabelled for Gambly in _v2 was listed twice."""

    def test_same_bet_new_label(self):
        a = dict(label="Nebraska Cornhuskers ML -345", lg="ncaab", id="1", kind="ml", team="NEB")
        b = dict(label="Nebraska ML -345", lg="ncaab", id="1", kind="ml", team="NEB")
        self.assertEqual(L.leg_key(a), L.leg_key(b))
        p1 = dict(label="X: 20+ Points -300", lg="nba", id="2", kind="prop", player="X", market="Points", line_text="20+")
        p2 = dict(p1, line_text="25+")
        self.assertNotEqual(L.leg_key(p1), L.leg_key(p2))
        self.assertEqual(L.leg_key({"label": "Odd leg -200"}), "Odd leg")


class MainPaths(unittest.TestCase):
    def test_ticket_file_reads_its_folder_and_empty_folder_says_so(self):
        import io, json, tempfile, contextlib
        with tempfile.TemporaryDirectory() as d:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(L.main(["x", d], get=lambda *a: {}), 1)
            self.assertIn("no ticket_script", out.getvalue())
            p = os.path.join(d, "ticket_script.json")
            with open(p, "w") as f:
                json.dump([{"lg": "nba", "id": "1", "label": "PHI ML -200", "kind": "ml", "team": "PHI"}], f)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(L.main(["x", p], get=lambda *a: summ(100, 90, state="post", done=True)), 0)
            self.assertIn("PHI ML -200", out.getvalue())

class LabelOnlyProps(unittest.TestCase):
    """Dec 10: label-only prop legs read "not tracked" live."""

    def test_label_fills_fields(self):
        g = L.with_label_fields(dict(lg="nba", kind="prop", label="Tyrese Maxey: 15+ Points"))
        self.assertEqual((g["player"], g["market"], g["line"]), ("Tyrese Maxey", "Points", "15"))
        ml = dict(lg="nba", kind="ml", label="Philadelphia 76ers ML -194")
        self.assertIs(L.with_label_fields(ml), ml)
        full = dict(lg="nba", kind="prop", label="x", player="A B", market="Points", line=10)
        self.assertIs(L.with_label_fields(full), full)

    def test_legs_reads_label_only_ticket(self):
        import json, tempfile
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "ticket_script.json"), "w") as f:
            json.dump([dict(lg="nfl", kind="prop", id="1", label="Hunter Henry: 20+ Receiving Yards")], f)
        (g,) = L.legs(d)
        self.assertEqual((g["player"], g["market"], g["line"]), ("Hunter Henry", "Receiving Yards", "20"))

class UserSlips(unittest.TestCase):
    """Dec 10: the user's own SGP was saved but never tracked."""

    def test_slip_leg_forms(self):
        sl = dict(espn_id="9", lg="nfl")
        self.assertEqual(L.slip_leg("Rhamondre Stevenson anytime TD", sl)["market"], "Anytime Touchdown Scorer")
        g = L.slip_leg("Eli Raridon 2+ receptions", sl)
        self.assertEqual((g["player"], g["market"], g["line"], g["id"]), ("Eli Raridon", "Receptions", "2", "9"))
        self.assertEqual(L.slip_leg("Jordan Addison 30+ rec yds", sl)["market"], "Receiving Yards")
        self.assertEqual(L.slip_leg("MIN ML", sl)["team"], "MIN")
        self.assertIsNone(L.slip_leg("something odd", sl))

    def test_slips_read_into_legs(self):
        import json, tempfile
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "user_slip_x.json"), "w") as f:
            json.dump(dict(espn_id="9", lg="nfl", legs=["MIN ML", "Tommy DeVito 15+ rush yds"]), f)
        self.assertEqual(len(L.slips(d)["user_slip_x.json"]), 2)
        self.assertEqual([x["kind"] for x in L.legs(d)], ["ml", "prop"])


class SlipLegsReadTest(unittest.TestCase):
    def test_current_slip_legs_are_tracked_and_old_versions_are_not(self):
        # Dec 12: the slip always read '0 in, 0 out, 4 to go' -- legs() never loaded sgp_long*
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            json.dump([dict(label="UNCW ML", lg="ncaab", id="1", kind="ml", team="UNCW")],
                      open(os.path.join(d, "ticket_script.json"), "w"))
            json.dump([dict(label="Joel Embiid: Under 20.5 Points", lg="nba", id="2", kind="prop",
                            player="Joel Embiid", market="Points", side="under", line="20.5")],
                      open(os.path.join(d, "sgp_long_v4.json"), "w"))
            json.dump([dict(label="Jalen Suggs: Under 9.5 Points", lg="nba", id="2", kind="prop",
                            player="Jalen Suggs", market="Points", side="under", line="9.5")],
                      open(os.path.join(d, "sgp_long_v5.json"), "w"))
            labels = [x["label"] for x in L.legs(d)]
        self.assertIn("Jalen Suggs: Under 9.5 Points", labels)
        self.assertNotIn("Joel Embiid: Under 20.5 Points", labels)
        self.assertIn("UNCW ML", labels)


class ExtraTicketTest(unittest.TestCase):
    def test_other_ticket_files_are_tracked(self):
        # Dec 13 audit D: the user's ticket_td8.json printed 'no legs found'
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            json.dump([dict(label="James Cook: anytime TD -150", lg="nfl", id="9", kind="prop", player="James Cook",
                            stat="TD", market="Anytime Touchdown Scorer", line=1.0, line_text="1+", price="-150")],
                      open(os.path.join(d, "ticket_td8.json"), "w"))
            labels = [x["label"] for x in L.legs(d)]
        self.assertEqual(labels, ["James Cook: anytime TD -150"])


class ListSlipTest(unittest.TestCase):
    def test_plain_list_slip_is_read_not_crashed(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "user_slip_combo.json"), "w") as f:
                json.dump([{"lg": "nfl", "id": "1", "kind": "spread", "team": "JAX", "line": 6.5, "label": "JAX +6.5"}], f)
            got = L.slips(d)
        self.assertEqual([x["label"] for x in got["user_slip_combo.json"]], ["JAX +6.5"])


class ComboSlipListedTest(unittest.TestCase):
    def test_combo_c_file_is_listed(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "combo_c_v3.json"), "w") as f:
                json.dump([], f)
            self.assertEqual([os.path.basename(p) for p in L._slip_files(d)], ["combo_c_v3.json"])


class BriefFlagTest(unittest.TestCase):
    def test_brief_prints_only_tallies(self):
        import io, json, tempfile, contextlib
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "ticket_script.json"), "w") as f:
            json.dump([{"lg": "nba", "id": "1", "label": "LAL ML -405", "team": "LAL", "market": "ml"}], f)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            L.main(["x", d, "--brief"], get=lambda lg, gid: {})
        out = buf.getvalue()
        self.assertNotIn("LAL ML -405:", out)
        self.assertIn("ticket_script.json:", out)


class TeamAbbrTest(unittest.TestCase):
    def test_school_name_resolves(self):
        summ = {"header": {"competitions": [{"status": {"type": {"state": "in", "shortDetail": "3:05 - 1st"}},
                "competitors": [{"team": {"abbreviation": "RICE", "location": "Rice", "displayName": "Rice Owls"}, "score": "30"},
                                {"team": {"abbreviation": "TXSO", "location": "Texas Southern", "displayName": "Texas Southern Tigers"}, "score": "27"}]}]}}
        self.assertEqual(L.team_abbr("Rice", summ), "RICE")
        self.assertTrue(L.leg_state({"lg": "ncaab", "kind": "ml", "team": "Rice"}, summ).startswith("leading 30-27"))


class WholeNeedTest(unittest.TestCase):
    def test_half_line_needs_whole_points(self):
        from unittest import mock
        summ = {"header": {"competitions": [{"status": {"type": {"state": "in", "shortDetail": "9:17 - 2nd"}}, "competitors": []}]}}
        leg = {"lg": "nba", "kind": "prop", "player": "AD", "market": "Points", "line": 9.5, "label": "AD 10+"}
        with mock.patch.object(L, "player_stat", return_value=(8, "9")), mock.patch.object(L, "pace", return_value=""):
            self.assertTrue(L.leg_state(leg, summ).startswith("needs 2: 8 pts"))


class BehindTallyTest(unittest.TestCase):
    def test_behind_count(self):
        self.assertEqual(L.tally(["trailing 1-3 (End of 2nd)", "leading 2-1", "WON"]), "1 in, 0 out, 2 to go (1 behind)")


class FeedFailedTallyTest(unittest.TestCase):
    def test_dead_feed_not_counted_to_go(self):
        self.assertEqual(L.tally(["WON", "feed failed (URLError)", ""]),
                         "1 in, 0 out, 1 to go, 1 unknown (feed failed -- re-run)")


class LostNamesTest(unittest.TestCase):
    def test_names(self):
        rows = [{"label": "Zion Williamson: 15+ Points"}, {"label": "Moussa Diabate: 5+ Points -820"}, {"label": "X"}]
        self.assertEqual(L.lost_names(rows, ["LOST: 8 pts", "LOST: 3 pts", "HIT"]),
                         " (lost: Zion Williamson: 15+ Points, Moussa Diabate: 5+ Points)")
        self.assertEqual(L.lost_names(rows, ["HIT", "", ""]), "")


if __name__ == "__main__":
    unittest.main()
