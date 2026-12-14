import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import team_total_hits as T  # noqa: E402


def game(me, them, team="CAR", done=True):
    return {"competitions": [{"status": {"type": {"completed": done}}, "competitors": [
        {"team": {"abbreviation": team}, "score": {"value": me}},
        {"team": {"abbreviation": "NYI"}, "score": {"value": them}}]}]}


class TeamTotalTest(unittest.TestCase):
    def test_scores_and_report(self):
        sched = {"events": [game(5, 1), game(1, 2), game(4, 3), game(2, 2, done=False)]}
        rows = T.scores("nhl", "car", lambda u: sched)
        self.assertEqual(rows, [(5.0, 1.0), (1.0, 2.0), (4.0, 3.0)])
        self.assertEqual(T.report(rows, "over", 3.5), "over 3.5: season 2 of 3 (67%), last 10 2 of 3")
        self.assertIn("SHORT", T.report(rows, "over", 3.5, "-300"))
        self.assertNotIn("SHORT", T.report(rows, "over", 3.5, "+100"))
        self.assertTrue(T.report(rows, "allowed-under", 2.5).startswith("allowed-under 2.5: season 2 of 3"))
        self.assertTrue(T.report(rows, "game-over", 5.5).startswith("game-over 5.5: season 2 of 3"))
        self.assertEqual(T.report([], "over", 1), "no finished games")
        self.assertTrue(T.report(rows, "cover", 1.5).startswith("cover +1.5: season"))

    def test_line_note(self):
        teams = {"sports": [{"leagues": [{"teams": [{"team": {"displayName": "Carolina Hurricanes", "abbreviation": "CAR"}},
                                                    {"team": {"displayName": "New York Islanders", "abbreviation": "NYI"}}]}]}]}
        sched = {"events": [game(5, 1), game(1, 2), game(4, 3)]}
        get = lambda u: teams if "/teams?" in u else sched  # noqa: E731
        T.abbr.__defaults__[1].clear()
        n = T.line_note("nhl", "New York Islanders @ Carolina Hurricanes", "Carolina Hurricanes Alt Total Goals: Over 3.5 -196", get)
        self.assertEqual(n, " (season 2 of 3 (67%), last 10 2 of 3; price -196 implies 66%)")
        n = T.line_note("nhl", "New York Islanders @ Carolina Hurricanes", "Alternate Total Goals: Under 7.5 -300", get)
        self.assertIn("CAR games season 3 of 3", n)
        self.assertEqual(T.line_note("nfl", "x @ y", "Over 40.5 -200", get), "")
        self.assertEqual(T.line_note("nhl", "x @ y", "Rangers +1.5 -250", get), "")
        # Dec 11: puck lines / spreads -- CAR 5-1, 1-2, 4-3: +1.5 covers all 3, -1.5 only the 5-1 win
        n = T.line_note("nhl", "x @ y", "Alternate Puck Line: Carolina Hurricanes +1.5 -235", get)
        self.assertEqual(n, " (season 3 of 3 (100%), last 10 3 of 3; price -235 implies 70%)")
        n = T.line_note("nhl", "x @ y", "Carolina Hurricanes -1.5 -150", get)
        self.assertIn("season 1 of 3", n)
        self.assertIn("SHORT", n)
        self.assertIn("season 2 of 3", T.line_note("nba", "x @ y", "Alternate Spread: Carolina Hurricanes (-0.5) -200", get))
        T.abbr.__defaults__[1].clear()

    def test_school_prefix(self):
        teams = {"sports": [{"leagues": [{"teams": [
            {"team": {"displayName": "Prairie View A&M Panthers", "location": "Prairie View A&M", "abbreviation": "PV"}},
            {"team": {"displayName": "Texas Longhorns", "location": "Texas", "abbreviation": "TEX"}},
            {"team": {"displayName": "Texas Tech Red Raiders", "location": "Texas Tech", "abbreviation": "TTU"}}]}]}]}
        T.abbr.__defaults__[1].clear()
        get = lambda u: teams  # noqa: E731
        self.assertEqual(T.abbr("ncaaf", "Prairie View", get), "PV")
        self.assertEqual(T.abbr("ncaaf", "Texas", get), "TEX")       # exact beats prefix
        self.assertIsNone(T.abbr("ncaaf", "Tex", get))                # not a whole word
        T.abbr.__defaults__[1].clear()

    def test_college_school_name(self):
        # FanDuel's "Mercer Bears +27.5" and "Alternate Spread: Mercer (+27.5)" both find ESPN's MER
        teams = {"sports": [{"leagues": [{"teams": [{"team": {"displayName": "Mercer Bears", "location": "Mercer",
                                                              "abbreviation": "MER"}}]}]}]}
        rows = {"events": [game(17, 14, "MER"), game(11, 44, "MER"), game(55, 14, "MER")]}
        get = lambda u: teams if "/teams?" in u else rows  # noqa: E731
        T.abbr.__defaults__[1].clear()
        self.assertIn("season 2 of 3", T.line_note("ncaaf", "x @ y", "Mercer Bears +27.5 -320", get))
        self.assertIn("season 2 of 3", T.line_note("ncaaf", "x @ y", "Alternate Spread: Mercer (+27.5) -320", get))
        T.abbr.__defaults__[1].clear()


class ScoresCacheTest(unittest.TestCase):
    """Dec 14 hourly: one ESPN schedule pull per team per run, not one per line."""

    def test_live_pull_cached_injected_get_not(self):
        from unittest.mock import patch
        T._SCORES.clear()
        with patch.object(T, "_scores", return_value=[(3.0, 2.0)]) as f:
            T.scores("nhl", "car")
            T.scores("nhl", "CAR")
            self.assertEqual(f.call_count, 1)
            T.scores("nhl", "car", get=lambda u: {})
            T.scores("nhl", "car", get=lambda u: {})
            self.assertEqual(f.call_count, 3)       # an injected get (tests, other callers) is never cached
        T._SCORES.clear()


if __name__ == "__main__":
    unittest.main()
