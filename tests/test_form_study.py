import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import form_study as F  # noqa: E402


class FormStudy(unittest.TestCase):
    def test_losses_before(self):
        res = [(f"2026-11-{d:02d}", d % 4 == 0) for d in range(1, 11)]
        self.assertIsNone(F.losses_before(res, "2026-11-05"))
        self.assertEqual(F.losses_before(res, "2026-11-10"), 6)   # last 8 = days 2..9, wins on 4 and 8

    def test_study_and_rows(self):
        book = {"a": dict(league="nhl", status="won", matchup="FLA @ DET", myside="away", p_market_away=0.66, played="2026-12-01"),
                "b": dict(league="nhl", status="lost", matchup="FLA @ DET", myside="home", p_market_away=0.40, played="2026-12-02"),
                "c": dict(league="nhl", status="won", dc=True, matchup="X @ Y", myside="away", p_market_away=0.5, played="2026-12-02")}
        rows = sorted(F.ledger_rows(book, "nhl"))
        self.assertEqual(rows, [("2026-12-01", "DET", True, 0.66), ("2026-12-02", "FLA", False, 0.6)])
        cold = [(f"2026-11-{d:02d}", False) for d in range(1, 21)]
        cut, t = F.study(rows, lambda a: cold)
        self.assertEqual(cut, "2026-12-02")
        self.assertEqual(t[("first", True)][:2], [1, 1])
        self.assertEqual(t[("second", True)][:2], [0, 1])


if __name__ == "__main__":
    unittest.main()
