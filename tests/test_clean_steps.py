import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

import clean_steps  # noqa: E402

ROWS = [
    {"name": "Deni Avdija", "market": "Pts + Reb + Ast", "line": "30+", "price": "-700"},
    {"name": "Deni Avdija", "market": "Points", "line": "20+", "price": "-300"},       # outside window
    {"name": "Ja Morant", "market": "Pts + Reb", "line": "15+", "price": "-1400"},
    {"name": "Ja Morant", "market": "Threes Made", "line": "1+", "price": "-900"},     # skipped market
    {"name": "Ja Morant", "market": "Points", "line": "24.5", "price": "-113"},        # not a step
]


class StepLegsTest(unittest.TestCase):
    def test_window_and_steps(self):
        legs = clean_steps.step_legs(ROWS, "nba", "1")
        self.assertEqual([L["label"] for L in legs],
                         ["Deni Avdija: 30+ Pts + Reb + Ast -700", "Ja Morant: 15+ Pts + Reb -1400"])
        self.assertEqual(legs[0]["line"], 29.5)


class CleanLegsTest(unittest.TestCase):
    def setUp(self):
        self.legs = clean_steps.step_legs(ROWS, "nba", "1")

    def test_log_flag_names_one_leg(self):
        flags = ["log: Ja Morant points+totalRebounds over 14.5: season 9/10 -- SHORT"]
        self.assertEqual([L["player"] for L in clean_steps.clean_legs(self.legs, flags)], ["Deni Avdija"])

    def test_status_flag_drops_player(self):
        flags = ["status: Deni Avdija is Questionable"]
        self.assertEqual([L["player"] for L in clean_steps.clean_legs(self.legs, flags)], ["Ja Morant"])

    def test_one_line_rule_does_not_drop(self):
        flags = ["rule 23: 2 lines on one player (Deni Avdija) -- keep only the lower one"]
        self.assertEqual(len(clean_steps.clean_legs(self.legs, flags)), 2)


class PickSlipTest(unittest.TestCase):
    def test_one_per_player_longest_clean_step(self):
        legs = [{"player": "A", "price": "-5000"}, {"player": "A", "price": "-700"},
                {"player": "B", "price": "-1400"}, {"player": "C", "price": "-3000"}]
        got = clean_steps.pick_slip(legs, n=2)
        self.assertEqual([(L["player"], L["price"]) for L in got], [("C", "-3000"), ("B", "-1400")])


class PickSlipBoardsTest(unittest.TestCase):
    def test_rebounds_kept_to_one_team(self):
        legs = [{"player": "A", "team": "POR", "market": "Rebounds", "price": "-3000"},
                {"player": "B", "team": "CHA", "market": "Rebounds", "price": "-2000"},
                {"player": "C", "team": "CHA", "market": "Points", "price": "-1000"}]
        self.assertEqual([L["player"] for L in clean_steps.pick_slip(legs)], ["A", "C"])


class ParseArgsTest(unittest.TestCase):
    def test_options_anywhere(self):
        args, opts = clean_steps.parse_args(["x", "--legs", "5", "nba", "1", "A B", "C D", "--early", "--min", "-3000"])
        self.assertEqual(args, ["nba", "1", "A B", "C D"])
        self.assertEqual(opts, {"--legs": "5", "--early": True, "--min": "-3000"})


class WhyNoneTest(unittest.TestCase):
    def test_counts_flag_kinds(self):
        flags = ["blowout: A -- SA is favoured by 10.5", "blowout: B -- dog", "log: C points over 9.5 -- SHORT: x",
                 "rule 23: 2 lines on one player (C)", "slip size: 70 legs"]
        self.assertEqual(clean_steps.why_none(flags), "blowout 2, SHORT 1")


class TeamOfTest(unittest.TestCase):
    def test_roster_names_plain(self):
        summary = {"header": {"competitions": [{"competitors": [{"team": {"id": "30", "abbreviation": "CHA"}}]}]}}
        roster = {"athletes": [{"displayName": "Moussa Diabaté"}, {"displayName": "Grayson Allen"}]}
        got = clean_steps.team_of(summary, "nba", get=lambda url: roster)
        self.assertEqual(got[clean_steps._plain("Moussa Diabaté")], "CHA")
        self.assertEqual(got["grayson allen"], "CHA")


class SavePathTest(unittest.TestCase):
    def test_bare_name_goes_to_slate_folder(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(clean_steps.save_path("sgp_long.json", d), os.path.join(d, "sgp_long.json"))
        self.assertEqual(clean_steps.save_path("work/x/sgp_long_v2.json"), "work/x/sgp_long_v2.json")


if __name__ == "__main__":
    unittest.main()
