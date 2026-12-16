import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import leg_log as L  # noqa: E402


class SummaryTest(unittest.TestCase):
    ROWS = [dict(day="12-14", lg="nhl", kind="ml", label="NJ ML -250", result="won"),
            dict(day="12-15", lg="nhl", kind="ml", label="NJ ML -250", result="lost"),
            dict(day="12-15", lg="nba", kind="prop", label="Ja Morant: Under 3.5 Rebounds", side="under", result="lost"),
            dict(day="12-15", lg="nba", kind="prop", label="X: 25+ Points", result="push")]

    def test_groups_and_lost(self):
        out = L.summary(self.ROWS)
        self.assertEqual(out[0], "1 of 3 legs won, 12-14 to 12-15")
        self.assertIn("  nhl ml side: 1/2", out)
        self.assertIn("  nba prop under: 0/1", out)
        self.assertEqual(out[-1], "  12-15 Ja Morant: Under 3.5 Rebounds")

    def test_since_and_empty(self):
        self.assertEqual(L.summary(self.ROWS, since="12-15")[0], "0 of 2 legs won, 12-15 to 12-15")
        self.assertEqual(L.summary([]), ["no settled legs in the log"])


if __name__ == "__main__":
    unittest.main()
