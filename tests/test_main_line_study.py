import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import main_line_study as M  # noqa: E402


def row(date, side, status, price="-110", market="Points"):
    return dict(league="nba", date=date, side=side, status=status, price=price, imp=0.5238, market=market)


class StudyTest(unittest.TestCase):
    ROWS = [row("2026-11-27", "over", "won"), row("2026-11-27", "over", "lost"),
            row("2026-12-01", "over", "lost"), row("2026-12-02", "under", "won", "+120"),
            dict(row("2026-12-02", "over", "open"))]

    def test_market_rows(self):
        out = M.study(self.ROWS, "nba")
        self.assertEqual(out[0], "nba: 4 graded lines, 2026-11-27 to 2026-12-02, split 2026-12-01")
        self.assertIn("1/2 vs 1.0 (-0.1u) | 0/1 vs 0.5 (-1.0u)", out[1])
        self.assertIn("0/0 vs 0.0 (+0.0u) | 1/1 vs 0.5 (+1.2u)", out[2])

    def test_bands_and_empty(self):
        out = M.study(self.ROWS, "nba", bands=True)
        self.assertTrue(any(x.strip().startswith("-101..-139") and "over" in x for x in out))
        self.assertEqual(M.study(self.ROWS, "nhl"), ["nhl: no graded main lines"])


if __name__ == "__main__":
    unittest.main()
