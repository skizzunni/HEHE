import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import nfl_ladder as N  # noqa: E402


class BestTest(unittest.TestCase):
    def test_highest_step_cleared_every_recent_game(self):
        purdy = [262, 301, 188, 240, 275, 219, 310, 199, 280, 250, 230, 290]
        self.assertEqual(N.best(purdy, N.STEPS["passingYards"])[0], 175)

    def test_short_log_or_miss(self):
        self.assertIsNone(N.best([3, 4, 5], N.STEPS["receptions"]))
        self.assertIsNone(N.best([1] + [5] * 10, N.STEPS["receptions"]))


class LegTest(unittest.TestCase):
    def test_leg_shape(self):
        L = N.leg(401873124, "SF", "Brock Purdy", "passingYards", 175)
        self.assertEqual((L["market"], L["line"], L["line_text"], L["side"]), ("Passing Yards", 174.5, "175+", "over"))
        self.assertEqual(L["id"], "401873124")


if __name__ == "__main__":
    unittest.main()
