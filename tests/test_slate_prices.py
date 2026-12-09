import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import slate_prices as S  # noqa: E402


BOOK = {"nhl": [
    {"away": "Chicago Blackhawks", "home": "St. Louis Blues", "start": "2026-12-05T01:10:00.000Z",
     "ml": {"Chicago Blackhawks": "1.1:1", "St. Louis Blues": "1.1:2"},
     "spread": {"St. Louis Blues": [-1.5, "1.2:2"]},
     "total": {"under": [6.5, "1.3:2"], "over": [6.5, "1.3:1"]},
     "px": {"1.1:1": "+220", "1.1:2": "-275", "1.2:2": "+120", "1.3:2": "-132", "1.3:1": "+108"}},
    {"away": "A", "home": "B", "start": "2026-12-06T00:10:00.000Z", "ml": {}, "spread": {}, "total": {}, "px": {}}]}


class SlatePrices(unittest.TestCase):
    def test_et_day_of_an_evening_game(self):
        self.assertEqual(S._et_day("2026-12-05T01:10:00.000Z"), "2026-12-04")
        self.assertEqual(S._et_day("2026-07-05T02:10:00Z"), "2026-07-04")
        self.assertIsNone(S._et_day("not a date"))

    def test_rows_carry_price_and_ref(self):
        rs = S.rows("2026-12-04", book=BOOK)
        self.assertEqual(len(rs), 1)
        r = rs[0]
        self.assertEqual(r["game"], "Chicago Blackhawks @ St. Louis Blues")
        self.assertEqual(r["ml"]["St. Louis Blues"], ["-275", "1.1:2"])
        self.assertEqual(r["total"]["under"], [6.5, "-132", "1.3:2"])
        self.assertEqual(r["spread"]["St. Louis Blues"], [-1.5, "+120", "1.2:2"])

    def test_womens_college_game_gets_its_league(self):
        book = {"ncaab": [{"away": "Louisville (W)", "home": "Kentucky (W)", "start": "2026-12-10T00:00:00.000Z",
                           "ml": {}, "spread": {}, "total": {}, "px": {}},
                          {"away": "Michigan", "home": "Rutgers", "start": "2026-12-09T23:30:00.000Z",
                           "ml": {}, "spread": {}, "total": {}, "px": {}}]}
        lgs = {r["game"]: r["lg"] for r in S.rows("2026-12-09", book=book, leagues=("ncaab",))}
        self.assertEqual(lgs, {"Louisville (W) @ Kentucky (W)": "ncaaw", "Michigan @ Rutgers": "ncaab"})


if __name__ == "__main__":
    unittest.main()
