import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import ticket_rules as R  # noqa: E402


class TicketRules(unittest.TestCase):
    def test_close_moneyline(self):
        b = R.broken([{"label": "Philadelphia 76ers ML -118", "kind": "ml", "price": "-118", "id": "1", "lg": "nba"},
                      {"label": "Buffalo Sabres ML -210", "kind": "ml", "price": "-210", "id": "2", "lg": "nhl"}])
        self.assertEqual(b, ["rule 12: close moneyline Philadelphia 76ers ML -118"])
        self.assertTrue(R.broken([{"label": "Dog ML +120", "kind": "ml", "price": "+120", "id": "3"}]))

    def test_per_game_cap(self):
        legs = [{"label": f"P{i}: 20+ Points", "kind": "prop", "id": "9", "lg": "nba"} for i in range(3)]
        self.assertEqual(len(R.broken(legs[:2])), 0)
        self.assertTrue(R.broken(legs)[0].startswith("rule 13: 3 legs from one nba game"))

    def test_folder_skips_one_game_scripts(self):
        with tempfile.TemporaryDirectory() as d:
            three = [{"label": f"P{i}", "kind": "prop", "id": "9", "lg": "nba"} for i in range(3)]
            for n in ("ticket_script.json", "ticket_script_game.json"):
                with open(os.path.join(d, n), "w") as f:
                    json.dump(three, f)
            self.assertEqual(list(R.check(d)), ["ticket_script.json"])


if __name__ == "__main__":
    unittest.main()
