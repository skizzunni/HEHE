import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import paired as P  # noqa: E402


def row(g, won):
    return {"gid": g, "label": f"pick {g}", "won": won}


class CompareTest(unittest.TestCase):
    def setUp(self):
        # each day: a loser and a winner; "old" takes the first, "new" the last
        self.days = {f"2026-12-{d:02d}": [row(f"{d}a", 0), row(f"{d}b", 1)] for d in range(1, 11)}
        self.first = lambda rs, k: rs[:k]
        self.last = lambda rs, k: rs[-k:]

    def test_new_better_is_promoted(self):
        out = P.compare(self.days, self.first, self.last, 1)
        self.assertEqual((out["days"], out["old_won"], out["new_won"], out["diff"]), (10, 0, 10, 10))
        self.assertEqual(out["new_won_old_missed"], 10)
        self.assertTrue(out["promote"])

    def test_same_chooser_not_promoted(self):
        out = P.compare(self.days, self.first, self.first, 1)
        self.assertEqual(out["diff"], 0)
        self.assertFalse(out["promote"])

    def test_unequal_pick_counts_skip_the_day(self):
        out = P.compare(self.days, self.first, lambda rs, k: rs, 1)
        self.assertEqual(out["days"], 0)
        self.assertIsNone(out["ci95_diff"])

    def test_split_dates_halves(self):
        early, late, cut = P.split_dates(self.days)
        self.assertEqual(cut, "2026-12-06")
        self.assertEqual((len(early), len(late)), (5, 5))


if __name__ == "__main__":
    unittest.main()
