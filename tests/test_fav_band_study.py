import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import fav_band_study as F  # noqa: E402


class StatsTest(unittest.TestCase):
    def test_empty(self):
        self.assertIsNone(F.stats([]))

    def test_numbers(self):
        rs = [{"p": 0.75, "dec": 1.4, "won": 1}] * 3 + [{"p": 0.75, "dec": 1.4, "won": 0}]
        out = F.stats(rs)
        self.assertEqual((out["n"], out["stated"], out["hit"]), (4, 75.0, 75.0))
        self.assertAlmostEqual(out["roi"], 5.0)                  # (3 x 0.4 - 1) / 4
        self.assertLessEqual(out["roi95"][0], out["roi"])
        self.assertGreaterEqual(out["roi95"][1], out["roi"])

    def test_bands_cover_half_to_one(self):
        self.assertEqual(F.BANDS[0][0], 0.5)
        self.assertEqual(F.BANDS[-1][1], 1.0)


if __name__ == "__main__":
    unittest.main()
