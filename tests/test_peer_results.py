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

    def test_ratings(self):
        d = {"teams": [{"team": {"id": 1, "displayName": "A"}, "categories": [{"name": "bpi", "values": [5.5, 1]}]},
                       {"team": {"id": 2, "displayName": "B"}, "categories": [{"name": "bpi", "values": [None]}]}]}
        self.assertEqual(P.ratings("ncaab", lambda u: d), {"1": ("A", 5.5)})


if __name__ == "__main__":
    unittest.main()
