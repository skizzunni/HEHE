import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import resample as RS  # noqa: E402


class RoiCiTest(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(RS.roi_ci([], cost=lambda r: 1), dict(n=0, games=0, roi=None, ci95=None))

    def test_groups_by_game_and_weights_by_stake(self):
        # "won" is the amount returned; game a: staked 2, back 3; game b: staked 1, back 0
        rows = [{"game": "a", "won": 1.5}, {"game": "a", "won": 1.5}, {"game": "b", "won": 0}]
        out = RS.roi_ci(rows, cost=lambda r: 1)
        self.assertEqual((out["n"], out["games"], out["roi"]), (3, 2, 0.0))
        lo, hi = out["ci95"]
        self.assertLessEqual(lo, 0.0)
        self.assertGreaterEqual(hi, 0.0)

    def test_same_seed_same_interval(self):
        rows = [{"game": i, "won": 2 if i % 3 else 0} for i in range(30)]
        self.assertEqual(RS.roi_ci(rows, cost=lambda r: 1)["ci95"], RS.roi_ci(rows, cost=lambda r: 1)["ci95"])


if __name__ == "__main__":
    unittest.main()
