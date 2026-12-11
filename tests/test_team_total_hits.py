import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import team_total_hits as T  # noqa: E402


def game(me, them, done=True):
    return {"competitions": [{"status": {"type": {"completed": done}}, "competitors": [
        {"team": {"abbreviation": "CAR"}, "score": {"value": me}},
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


if __name__ == "__main__":
    unittest.main()
