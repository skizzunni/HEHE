import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import daily_review as D  # noqa: E402


class AmericanClause(unittest.TestCase):
    def test_clause(self):
        self.assertEqual(D.american_clause({}), "")
        self.assertEqual(D.american_clause({"american": dict(won=6, lost=0, open=3)}), "; American games 6-0, 3 open (clean)")
        self.assertEqual(D.american_clause({"american": dict(won=6, lost=1, open=0)}), "; American games 6-1, 0 open")

    def test_in_sweep_line(self):
        sw = dict(won=13, lost=5, open=7, broke_on="aus X or draw at 69%", american=dict(won=8, lost=0, open=4))
        self.assertIn("American games 8-0, 4 open (clean).", D.sweep_line(sw))


if __name__ == "__main__":
    unittest.main()
