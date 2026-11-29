import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import cfb_study as C  # noqa: E402


class CfbStudyTest(unittest.TestCase):
    def test_both_layouts_and_checks(self):
        lab = [dict(season=2024, day="2024-11-30", home=dict(score=20), away=dict(score=17),
                    odds=dict(h_ml=-300, a_ml=250, h_sp=-7, total=40.5, under=-110))]
        hist = {"1": dict(day="2025-11-29", home=dict(score=30), away=dict(score=24),
                          odds=dict(home=-200, away=170, home_spread=-4.5, total=44.5, under=-110)),
                "2": dict(day="2025-10-04", home=dict(score=10), away=dict(score=14),
                          odds=dict(home=-150, away=130, home_spread=-3, total=60, under=-110)),
                "3": dict(day="2025-10-04", home=dict(score=None), away=dict(score=None), odds={})}
        rows = C.games(lab) + C.games(hist)
        self.assertEqual(len(rows), 3)                          # no-score game left out
        lt = C.low_total_unders(rows)
        self.assertEqual(lt["2024"][:2], (1, 100.0))           # 37 < 40.5
        self.assertEqual(lt["2025"][:2], (1, 0.0))             # 54 > 44.5
        riv = C.favourites(rows, lambda r: C.rivalry(r["day"]))
        self.assertEqual(riv["2025"][:2], (1, 1))               # home fav won on Nov 29
        other = C.favourites(rows, lambda r: not C.rivalry(r["day"]))
        self.assertEqual(other["2025"][:2], (1, 0))             # home fav lost on Oct 4
        self.assertEqual(C.season_of("2026-01-05"), "2025")

    def test_merge_dedupes_by_id(self):
        g = dict(id="9", day="2025-11-29", home=dict(score=30), away=dict(score=24),
                 odds=dict(home=-200, away=170, total=44.5, under=-110))
        self.assertEqual(len(C.merge([{"9": g}, [dict(g)]])), 1)

    def test_main_prints_the_verdict(self):
        import io
        import json
        import os
        import tempfile
        from contextlib import redirect_stdout
        g = lambda i, day, h, a, tot: dict(id=str(i), day=day, home=dict(score=h), away=dict(score=a),
                                           odds=dict(home=-200, away=170, total=tot, under=-110))
        games = {"1": g(1, "2024-10-05", 10, 14, 40.5), "2": g(2, "2025-10-04", 30, 24, 44.5)}
        path = os.path.join(tempfile.mkdtemp(), "h.json")
        json.dump(games, open(path, "w"))
        out = io.StringIO()
        with redirect_stdout(out):
            C.main([path])
        text = out.getvalue()
        self.assertIn("2 games, seasons 2024, 2025", text)
        self.assertIn("-- not ahead in every season", text)      # 2024 under won, 2025 under lost
        out = io.StringIO()
        with redirect_stdout(out):
            C.main(["--below", "42", path])
        self.assertIn("unders at totals under 42: 2024 100.0% on 1", out.getvalue())   # 44.5 now left out
        self.assertNotIn("2025", out.getvalue().split("\n")[1])


if __name__ == "__main__":
    unittest.main()
