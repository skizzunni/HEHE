import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import open_close as O  # noqa: E402


def side(o, c):
    return {"open": {"moneyLine": {"american": o}}, "close": {"moneyLine": {"american": c}}}


class OpenCloseTest(unittest.TestCase):
    def test_reads_draftkings_open_and_close(self):
        asked = []
        feed = {"items": [{"provider": {"id": "58"}, "homeTeamOdds": side("-100", "-100")},
                          {"provider": {"id": "100"}, "homeTeamOdds": side("-315", "-275"),
                           "awayTeamOdds": side("+250", "+225")}]}
        got = O.open_close("ncaab", "1", get=lambda u: asked.append(u) or feed)
        self.assertEqual(got, {"home": (-315, -275), "away": (250, 225)})
        self.assertIn("mens-college-basketball/events/1/competitions/1/odds", asked[0])

    def test_missing_provider(self):
        self.assertEqual(O.open_close("nhl", "2", get=lambda u: {"items": []}),
                         {"home": (None, None), "away": (None, None)})


if __name__ == "__main__":
    unittest.main()
