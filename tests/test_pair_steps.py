import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import pair_steps as S  # noqa: E402


class PairStepsTest(unittest.TestCase):
    def test_joint_counts_same_game_only(self):
        self.assertEqual(S.joint([10, 2, 10], [1, 5, 5], 8, 4), (1, 1, 3))

    def test_pairs_floor_and_order(self):
        rows = [{"market": "Rebounds", "line": "4+", "price": "-400"},
                {"market": "Assists", "line": "6+", "price": "-160"},
                {"market": "Rebounds", "line": "10+", "price": "+300"}]
        logs = {"Rebounds": [5] * 9 + [3] + [6] * 10, "Assists": [7] * 12 + [2] * 8}
        got = S.pairs(rows, logs, min_last10=8, min_odds=1.4)
        self.assertEqual(len(got), 1)
        self.assertIn("4+ Rebounds", got[0][1])
        self.assertEqual(got[0][5], 9)


if __name__ == "__main__":
    unittest.main()
