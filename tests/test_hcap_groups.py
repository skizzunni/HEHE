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


class B2bSideTest(unittest.TestCase):
    def test_side(self):
        lines = ["## St. Louis Blues @ Tampa Bay Lightning (nhl): Tampa Bay Lightning ML -255 (RULE 48: x) (BACK-TO-BACK: St. Louis Blues played last night (Binnington started))",
                 "## Vegas Golden Knights @ Anaheim Ducks (nhl): Vegas Golden Knights ML -122 (RULE 48 road group: x) (BACK-TO-BACK: Vegas Golden Knights played last night (Adin Hill started))"]
        out = H.groups(lines)
        self.assertIn("[B2B opponent: St. Louis Blues]", out[0][1])
        self.assertIn("[B2B pick: Vegas Golden Knights]", out[1][1])


class FolderArgTest(unittest.TestCase):
    def test_folder_and_missing(self):
        import io, tempfile, contextlib
        d = tempfile.mkdtemp()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(H.main(["x", d]), 1)
            self.assertEqual(H.main(["x", os.path.join(d, "nope.txt")]), 1)
        with open(os.path.join(d, "ml_0900.txt"), "w") as f:
            f.write("## A @ B (nhl): B ML -250 (RULE 48: x)\n")
        with contextlib.redirect_stdout(buf):
            self.assertEqual(H.main(["x", d]), 0)
        self.assertIn("B ML -250", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
