import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import band_halves as B  # noqa: E402


class BandHalvesTest(unittest.TestCase):
    def test_split_and_short_flag(self):
        book = {}
        for i in range(20):
            book[f"nhl:{i}"] = dict(date=f"2026-11-{i + 1:02d}", conf=57, status="lost" if i % 2 else "won")
        r = B.halves(book, "nhl")[(55, 60)]
        self.assertEqual(r["split"], "2026-11-11")
        self.assertEqual(r["A"], [5, 10, 57.0])
        self.assertTrue(r["short_both"])
        self.assertIn("SHORT BOTH HALVES", B.lines(book, ["nhl"])[0])
        self.assertEqual(B.halves(book, "nba"), {})


if __name__ == "__main__":
    unittest.main()
