import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import draw_league_study as d                                     # noqa: E402


def p(day, lg, st, sc, dc=False, conf=70, price="-200"):
    return dict(date=day, league=lg, status=st, scores=dict(zip("ab", sc)), dc=dc, conf=conf, price=price)


class DrawLeague(unittest.TestCase):
    def test_walk_forward(self):
        L = {}
        # first half: league x draws 2 of 2 (high), y none
        L["1"] = p("2026-10-01", "x", "lost", (1, 1), dc=True)
        L["2"] = p("2026-10-01", "x", "lost", (0, 0))
        L["3"] = p("2026-10-02", "y", "won", (2, 0))
        # second half
        L["4"] = p("2026-10-03", "x", "won", (2, 1))
        L["5"] = p("2026-10-03", "y", "lost", (1, 1))
        L["6"] = p("2026-10-04", "y", "won", (3, 0), dc=True)   # or-draw: not scored
        r = d.study(L, cut=0.5, min_n=2)
        self.assertEqual(r["mid"], "2026-10-03")
        self.assertEqual(r["B"]["leagues"], ["x"])
        self.assertEqual(r["B"]["high"][:2], [1, 1])
        self.assertEqual(r["B"]["other"][:2], [0, 1])
        self.assertAlmostEqual(r["B"]["high"][3], 50.0)          # -200 win pays 0.5
        self.assertEqual(r["B"]["other"][4], 1)                  # the draw

    def test_empty(self):
        self.assertIsNone(d.study({}))

class DcBandsTest(unittest.TestCase):
    def test_bands_by_half(self):
        L = {}
        for i, (day, conf, st) in enumerate([("2026-11-01", 82, "won"), ("2026-11-01", 82, "lost"),
                                           ("2026-11-20", 85, "won"), ("2026-11-20", 70, "won")]):
            L[str(i)] = dict(dc=True, date=day, conf=conf, status=st, price="-500", league="efl1")
        L["x"] = dict(dc=False, date="2026-11-01", conf=90, status="lost", price="-500")
        r = d.dc_bands(L)
        self.assertEqual(r["mid"], "2026-11-20")
        self.assertEqual(r["80-101"]["A"][:2], [1, 2])
        self.assertEqual(r["80-101"]["B"][:2], [1, 1])
        self.assertEqual(r["0-75"]["B"][:2], [1, 1])
        self.assertIsNone(r["0-75"]["A"])

    def test_too_few_days(self):
        self.assertIsNone(d.dc_bands({}))


class DcLeaguesTest(unittest.TestCase):
    def test_by_league_both_halves(self):
        L = {}
        k = 0
        for day in ("2026-11-01", "2026-11-20"):
            for lg, n in (("efl1", 2), ("mls", 1)):
                for i in range(n):
                    k += 1
                    L[str(k)] = dict(dc=True, date=day, conf=74, status="won" if i == 0 else "lost", league=lg)
        r = d.dc_leagues(L, min_n=2)
        self.assertEqual(r["efl1"]["A"], [1, 2, 74.0])
        self.assertNotIn("mls", r)
        self.assertIsNone(d.dc_leagues({}))


class DcSidesTest(unittest.TestCase):
    def test_home_away_bands(self):
        L = {}
        for i, (day, side, conf, st) in enumerate([("2026-11-01", "away", 70, "won"), ("2026-11-01", "away", 70, "lost"),
                                                    ("2026-11-20", "home", 80, "won"), ("2026-11-20", "away", 70, "lost")]):
            L[str(i)] = dict(dc=True, date=day, myside=side, conf=conf, status=st)
        r = d.dc_sides(L)
        self.assertEqual(r["away <75"]["A"][:3], [1, 2, 70.0])
        self.assertEqual(r["away <75"]["B"][:2], [0, 1])
        self.assertEqual(r["home >=75"]["B"][:2], [1, 1])
        self.assertIsNone(r["home <75"]["A"])
        self.assertIsNone(d.dc_sides({}))


class UefaTest(unittest.TestCase):
    def test_cups_against_domestic_by_half(self):
        L = {"uel:1": dict(dc=True, date="2026-11-01", conf=75, status="won"),
             "uecl:2": dict(dc=True, date="2026-11-01", conf=75, status="lost"),
             "ucl:3": dict(dc=False, date="2026-11-20", conf=70, status="lost"),
             "epl:4": dict(dc=False, date="2026-11-20", conf=70, status="won"),
             "nba:5": dict(date="2026-11-20", conf=70, status="won")}
        r = d.uefa(L)
        self.assertEqual(r["mid"], "2026-11-20")
        self.assertEqual(r["uefa dc"]["A"][:3], [1, 2, 75.0])
        self.assertEqual(r["uefa win"]["B"][:2], [0, 1])
        self.assertEqual(r["domestic win"]["B"][:2], [1, 1])
        self.assertIsNone(r["domestic dc"]["A"])
        self.assertIsNone(d.uefa({}))


class DcNightsTest(unittest.TestCase):
    def test_clustered_night_scores_over_one(self):
        L = {}
        k = 0
        for day, results in (("2026-11-01", "WWW"), ("2026-11-02", "LLL"), ("2026-11-20", "WWW"), ("2026-11-21", "WWL")):
            for r in results:
                k += 1
                L[str(k)] = dict(dc=True, date=day, league="ucl", conf=75, status="won" if r == "W" else "lost")
        out = d.dc_nights(L)
        self.assertEqual(out["mid"], "2026-11-20")
        self.assertEqual(out["A"][0], 2)
        self.assertGreater(out["A"][1], 1)          # 0 and 3 losses on 0.75 each: clustered
        self.assertEqual(out["A"][2], 1)
        self.assertIsNone(d.dc_nights({}))

if __name__ == "__main__":
    unittest.main()
