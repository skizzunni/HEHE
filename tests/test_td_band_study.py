import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

import td_band_study as T  # noqa: E402


def e(date, imp, price, status):
    return {"date": date, "imp": imp, "price": price, "status": status}


class TdBandStudy(unittest.TestCase):
    def test_payout(self):
        self.assertAlmostEqual(T.payout("-150"), 100 / 150)
        self.assertAlmostEqual(T.payout("+120"), 1.2)

    def test_band_stats_and_verdict(self):
        rows = [e("2026-10-01", 0.6, "-150", "won"), e("2026-10-01", 0.6, "-150", "lost")]
        w, n, exp, ret = T.band_stats(rows, 0.55, 0.65)
        self.assertEqual((w, n), (1, 2))
        self.assertAlmostEqual(exp, 1.2)
        self.assertEqual(T.verdict((0, 2, 1.2, 0), (1, 3, 1.8, 0)), "SHORT BOTH")
        self.assertEqual(T.verdict((2, 2, 1.2, 0), (3, 3, 1.8, 0)), "AHEAD BOTH")
        self.assertEqual(T.verdict((2, 2, 1.2, 0), (0, 3, 1.8, 0)), "SPLIT")
        self.assertEqual(T.verdict((0, 0, 0, 0), (0, 3, 1.8, 0)), "SPLIT")

    def test_report_skips_ungraded(self):
        book = {"a": e("2026-10-01", 0.6, "-150", "won"),
                "b": e("2026-10-08", 0.6, "-150", "lost"),
                "c": {"date": "2026-10-09", "status": "open"}}
        out = T.report(book)
        self.assertIn("2 graded lines", out[0])
        self.assertIn("split at 2026-10-08", out[0])


if __name__ == "__main__":
    unittest.main()
