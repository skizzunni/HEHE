import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import peer_results as P  # noqa: E402


class PeerResultsTest(unittest.TestCase):
    def test_peers_and_find(self):
        R = {"1": ("Wichita State Shockers", 10.3), "2": ("Kansas State Wildcats", 2.7),
             "3": ("Kentucky Wildcats", 15.0), "4": ("Florida A&M Rattlers", -12.0)}
        self.assertEqual(P.find(R, "Wichita State"), "1")
        self.assertIsNone(P.find(R, "State"))
        R2 = {"5": ("Oklahoma Sooners", 9.0), "6": ("Oklahoma State Cowboys", 7.0),
              "7": ("New Mexico Lobos", 8.0), "8": ("New Mexico State Aggies", -2.0)}
        self.assertEqual(P.find(R2, "Oklahoma"), "5")
        self.assertEqual(P.find(R2, "Oklahoma State"), "6")
        self.assertEqual(P.find(R2, "New Mexico"), "7")
        games = [("3", "Kentucky Wildcats", 73, 71), ("4", "Florida A&M Rattlers", 113, 60), ("9", "Unrated", 50, 40)]
        self.assertEqual(P.peers(R, games, 2.7), "1-0 vs opponents rated -0.3+ (W 73-71 Kentucky Wildcats)")
        self.assertEqual(P.peers(R, games, 20.0), "none vs opponents rated 17.0+")
        many = [("9", "A", 70, 68), ("9", "B", 60, 70), ("9", "C", 80, 79)]
        self.assertTrue(P.peers({"9": ("x", 5.0)}, many, 5.0).startswith("2-1, avg margin -2.3, 2 within 5 vs"))

    def test_record_peers_for_unrated_teams(self):
        teams = {"sports": [{"leagues": [{"teams": [{"team": {"id": 1, "displayName": "South Carolina State Bulldogs"}},
                                                    {"team": {"id": 2, "displayName": "Prairie View A&M Panthers"}},
                                                    {"team": {"id": 3, "displayName": "Good Team"}},
                                                    {"team": {"id": 4, "displayName": "Bad Team"}}]}]}]}
        rec = {"2": "8-4", "3": "9-3", "4": "1-11"}
        game = lambda oid, a, b: {"competitions": [{"status": {"type": {"completed": True}}, "competitors": [  # noqa: E731
            {"team": {"id": 1, "displayName": "SC State"}, "score": {"value": a}},
            {"team": {"id": oid, "displayName": "Good Team" if oid == 3 else "Bad Team"}, "score": {"value": b}}]}]}

        def get(u):
            if "teams?limit" in u:
                return teams
            if u.endswith("/schedule"):
                return {"events": [game(3, 21, 24), game(4, 66, 0)]}
            tid = u.rsplit("/", 1)[1]
            return {"team": {"record": {"items": [{"summary": rec.get(tid, "0-0")}]}}}
        self.assertEqual(P.record_peers("ncaaf", "South Carolina State", "Prairie View", get),
                         "0-1 vs opponents winning 57%+ (by record; L 21-24 Good Team)")

    def test_ratings(self):
        d = {"teams": [{"team": {"id": 1, "displayName": "A"}, "categories": [{"name": "bpi", "values": [5.5, 1]}]},
                       {"team": {"id": 2, "displayName": "B"}, "categories": [{"name": "bpi", "values": [None]}]}]}
        self.assertEqual(P.ratings("ncaab", lambda u: d), {"1": ("A", 5.5)})


if __name__ == "__main__":
    unittest.main()
