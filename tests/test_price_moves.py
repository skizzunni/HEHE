import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import price_moves as M  # noqa: E402

BOOK = {"nhl": [{"px": {"1.1:1": "-210", "1.3:2": "-160", "1.9:9": None}}], "nba": [{"px": {"2.1:1": "-118"}}]}
LEGS = [{"label": "Buffalo Sabres ML -210", "price": "-210", "fd": "1.1:1"},
        {"label": "CHI @ STL Under 6.5 -134", "price": "-134", "fd": "1.3:2"},
        {"label": "Gone leg", "price": "-150", "fd": "1.3:9"},
        {"label": "no ref", "price": "-110"}]


class PriceMoves(unittest.TestCase):
    def test_prices_by_selection(self):
        props = lambda g, lg: [{"fd": "3.1:5", "price": "-125"}] if lg == "nba" else []
        px = M.now_prices(book=BOOK, props=props)
        self.assertEqual(px, {"1.1:1": "-210", "1.3:2": "-160", "2.1:1": "-118", "3.1:5": "-125"})

    def test_moves_and_report(self):
        px = M.now_prices(book=BOOK)
        got = M.moves(LEGS, px)
        self.assertEqual(got[0], ("Buffalo Sabres ML -210", "-210", "-210", 0))
        self.assertEqual(got[1], ("CHI @ STL Under 6.5 -134", "-134", "-160", -26))
        self.assertEqual(got[2], ("Gone leg", "-150", None, None))
        self.assertEqual(len(got), 3)               # the leg without a ref is not guessed
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ticket_script.json"), "w") as f:
                json.dump(LEGS, f)
            lines = M.report(d, px, least=20)
        self.assertEqual(lines, ["ticket_script.json: CHI @ STL Under 6.5 -134: -134 -> -160 (-26 cents)",
                                 "ticket_script.json: Gone leg: no longer on FanDuel at that line"])


class UnreadMarket(unittest.TestCase):
    def test_unread_market_not_reported_gone(self):
        import json, tempfile
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ticket_script.json"), "w") as f:
                json.dump([{"label": "Quinn Hughes: 1+ Points -260", "fd": "736.1:5", "price": "-260"},
                           {"label": "Tatum: Under 25.5 Points -114", "fd": "736.2:7", "price": "-114"}], f)
            lines = M.report(d, {"736.2:8": "-110"})
        self.assertEqual(lines, ["ticket_script.json: Tatum: Under 25.5 Points -114: no longer on FanDuel at that line"])


class NamesTest(unittest.TestCase):
    def test_newest_version_read(self):
        import json
        import tempfile
        d = tempfile.mkdtemp()
        for n in ("ticket_script.json", "ticket_script_v3.json", "combo_c.json"):
            json.dump([], open(os.path.join(d, n), "w"))
        self.assertEqual(M._names(d), ["ticket_script_v3.json"])


if __name__ == "__main__":
    unittest.main()
