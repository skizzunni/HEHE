import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import picks_record as P  # noqa: E402


class PicksRecord(unittest.TestCase):
    def test_outcome(self):
        self.assertEqual(P.outcome("HIT: 30 receiving yards"), "won")
        self.assertEqual(P.outcome("WON 20-12 (Final)"), "won")
        self.assertEqual(P.outcome("LOST: 2 passing touchdowns"), "lost")
        self.assertIsNone(P.outcome("needs 2: 0 SOG"))

    def test_summary_against_prices(self):
        rows = [("a", "-300", "won"), ("b", "-300", "won"), ("c", "-300", "won"), ("d", "-300", "lost")]
        self.assertEqual(P.summary(rows), "3 won, 1 lost of 4 settled; the prices said about 3.0 wins -- "
                                          "level with their prices")
        self.assertIn("behind", P.summary([("a", "-300", "lost"), ("b", "-300", "lost")]))
        self.assertEqual(P.summary([]), "no settled picks yet")

    def test_unpriced_legs_not_counted_as_zero(self):
        s = P.summary([("a", "-300", "won"), ("b", None, "won"), ("c", "", "lost")])
        self.assertIn("the 1 with a price won 1, about 0.8 expected", s)
        self.assertIn("2 saved without a price (1 won) not judged", s)
        self.assertIn("nothing to judge", P.summary([("b", None, "won")]))


class Pulled(unittest.TestCase):
    def test_replaced_only_legs_are_kept_apart(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            for name, legs in (("ticket_script_1pm.json", ["A ML -300", "B ML -300"]),
                               ("ticket_script_1pm_v2.json", ["A ML -300"])):
                with open(os.path.join(d, name), "w") as f:
                    json.dump([{"label": x, "lg": "nfl", "id": "1", "price": "-300"} for x in legs], f)
            orig = P.L.leg_state
            try:
                P.L.leg_state = lambda leg, s: "LOST 1-2" if leg["label"].startswith("B") else "WON 2-1"
                self.assertEqual(P.record(d, get=lambda lg, gid: {}), [("A ML -300", "-300", "won")])
                self.assertEqual(P.record(d, get=lambda lg, gid: {}, pulled=True), [("B ML -300", "-300", "lost")])
            finally:
                P.L.leg_state = orig


if __name__ == "__main__":
    unittest.main()
