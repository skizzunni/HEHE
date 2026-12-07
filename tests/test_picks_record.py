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


if __name__ == "__main__":
    unittest.main()
