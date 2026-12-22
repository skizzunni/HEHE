import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import hcap_groups as H  # noqa: E402


class GroupsTest(unittest.TestCase):
    def test_kinds(self):
        lines = [
            "## Calgary Flames @ Dallas Stars (nhl): Dallas Stars ML -240 (RULE 48: NHL favourites ... (Dec 21)) (WAITS for goalies: x)",
            "## Delaware @ Miami Ohio (ncaaf): Delaware ML -134 (RULE 48 group, but college football ROAD favourites here split: 3/6) (peers)",
            "## Toronto Maple Leafs @ Detroit Red Wings (nhl): OFF: Detroit Red Wings ML -152 -- Detroit starts Postava: rule 21, off the ticket",
            "## A @ B (ncaab): B ML -300 (not a rule-48 group: ...)",
        ]
        out = H.groups(lines)
        self.assertEqual([k for k, _ in out], ["group", "split", "off"])
        self.assertIn("Dallas Stars ML -240 -- Calgary Flames @ Dallas Stars [WAITS for goalies]", out[0][1])
        self.assertIn("Detroit Red Wings ML -152", out[2][1])


if __name__ == "__main__":
    unittest.main()
