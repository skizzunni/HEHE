import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import ufc_distance_study as S  # noqa: E402


def fight(date, a, b, a_won, rnd, clock="5:00", rounds=3):
    return dict(date=date, a=dict(id=a, won=a_won), b=dict(id=b, won=not a_won), round=rnd, clock=clock, rounds=rounds)


class DistanceStudyTest(unittest.TestCase):
    def test_rows_use_only_earlier_fights(self):
        hist = {"1": fight("2026-01-01", "x", "y", True, 1, "2:00"),     # y stopped
                "2": fight("2026-02-01", "y", "z", True, 3),             # decision
                "3": fight("2026-03-01", "y", "x", False, 1, "1:00")}    # the prop's own fight, y stopped again
        props = {"k": dict(league="ufc", market="Goes the distance", line="No", status="won",
                           gid="ufc:3", date="2026-03-01", p=0.8)}
        r = S.rows(props, hist)
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]["share"], 0.5)   # y: 1 of 2 earlier fights stopped; its own loss not counted

    def test_study_halves(self):
        rs = [dict(date=f"2026-0{i}-01", won=i % 2 == 0, p=0.8, share=0.3) for i in range(1, 5)]
        res = S.study(rs)
        self.assertEqual(res["first"]["stopped 20%+"][1], 2)
        self.assertEqual(res["second"]["both under 20%"], (0, 0, 0))


if __name__ == "__main__":
    unittest.main()
