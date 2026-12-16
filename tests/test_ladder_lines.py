import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import ladder_lines as L  # noqa: E402


class BestStepTest(unittest.TestCase):
    def test_highest_step_cleared(self):
        # Dec 16: Dillon Brooks' last 10 -- 10+ every game, 15+ in 7
        v = [16, 28, 33, 32, 20, 25, 13, 12, 12, 16, 9, 30]
        self.assertEqual(L.best_step(v, L.STEPS["PTS"], 9), (10, 10, 11, 12))
        self.assertEqual(L.best_step(v, L.STEPS["PTS"], 7), (15, 7, 8, 12))

    def test_short_log_or_no_step(self):
        self.assertIsNone(L.best_step([20, 20], L.STEPS["PTS"]))
        self.assertIsNone(L.best_step([0] * 10, L.STEPS["PTS"]))


if __name__ == "__main__":
    unittest.main()
