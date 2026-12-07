import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import candidates as C  # noqa: E402


class WindowTest(unittest.TestCase):
    def test_price_and_market(self):
        self.assertTrue(C.in_window("nba", {"price": "-250", "market": "Points"}))
        self.assertFalse(C.in_window("nba", {"price": "-150", "market": "Points"}))      # rule 32
        self.assertFalse(C.in_window("nba", {"price": "-500", "market": "Points"}))      # rule 15
        self.assertFalse(C.in_window("nba", {"price": "+120", "market": "Points"}))
        self.assertFalse(C.in_window("nhl", {"price": "-250", "market": "Shots on Goal", "line": "2+"}))  # rule 31
        self.assertTrue(C.in_window("nhl", {"price": "-250", "market": "Shots on Goal", "line": "u2.5"}))


class MainTest(unittest.TestCase):
    def test_only_clean_props_listed(self):
        g = [{"id": "nba:1", "match": "GS @ NO", "props": [
            {"name": "Stephen Curry", "market": "Points", "line": "20+", "price": "-265"},
            {"name": "Zion Williamson", "market": "Points", "line": "20+", "price": "-300"},
            {"name": "Saddiq Bey", "market": "Points", "line": "15+", "price": "-250"},
            {"name": "Trey Murphy III", "market": "Points", "line": "15+", "price": "-150"}]}]

        def report(lg, name, stat, line, price, under):
            return f"{name} points: last 10 5/10 -- SHORT: last 10 below the price" if name == "Saddiq Bey" else f"{name} ok"
        inj = {"injuries": [{"injuries": [{"athlete": {"displayName": "Stephen Curry"}, "status": "Out"}]}]}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C.main(["candidates.py", "2026-12-07"], lambda d: g, report, lambda lg, gid: inj)
        out = buf.getvalue()
        self.assertIn("Zion Williamson: 20+ Points -300", out)
        self.assertNotIn("Curry", out)
        self.assertNotIn("Bey", out)
        self.assertNotIn("Murphy", out)
        self.assertIn("1 of 3 props", out)


if __name__ == "__main__":
    unittest.main()
