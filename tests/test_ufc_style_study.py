import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

import ufc_style_study as S  # noqa: E402


def fight(date, a, b, a_won, result):
    return {"date": date, "a": {"id": a, "won": a_won}, "b": {"id": b, "won": not a_won}, "result": result}


class StyleStudy(unittest.TestCase):
    def test_walk_uses_only_earlier_fights(self):
        book = {"1": fight("2024-01-01", "x", "y", True, "KO/TKO"),
                "2": fight("2024-02-01", "y", "z", False, "KO/TKO"),
                "3": fight("2024-03-01", "y", "x", False, "Decision")}
        rows = S.walk(book)
        self.assertEqual(rows[0][1], [])                 # x had nothing before fight 1
        v, pa, pb = rows[2]                               # fight 3: y vs x
        self.assertEqual(S.ko_losses(pa), 2)              # y lost by KO twice before
        self.assertEqual(S.ko_wins(pb), 1)                # x's KO win from fight 1
        self.assertEqual(len(pb), 1)                      # fight 3 itself not counted

    def test_no_contest_is_not_counted(self):
        book = {"1": fight("2024-01-01", "x", "y", True, "NC")}
        self.assertIsNone(S.method(book["1"]))
        rows = S.walk(book)
        self.assertEqual(rows[0][1], [])

    def test_dec_share(self):
        P = [{"won": True, "method": "Decision"}, {"won": False, "method": "KO/TKO"}]
        self.assertEqual(S.dec_share(P), 0.5)
        self.assertIsNone(S.dec_share([]))

    def test_study_runs_and_splits(self):
        book = {}
        for i in range(12):
            book[str(i)] = fight(f"2024-{i + 1:02d}-01", "x", f"o{i}", i % 2 == 0,
                                 "KO/TKO" if i % 3 else "Decision")
        out = S.study(book)
        self.assertIn("12 fights with a method", out[0])
        self.assertEqual(len(out), 1 + len(S.questions()))

    def test_empty(self):
        self.assertIn("no fights", S.study({})[0])


if __name__ == "__main__":
    unittest.main()
