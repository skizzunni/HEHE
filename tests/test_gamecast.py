import os
import re
import shutil
import subprocess
import unittest

BOARD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "board.html")


@unittest.skipUnless(shutil.which("node"), "node not installed")
class GamecastTest(unittest.TestCase):
    """board.html gamecastURL: ESPN's free live page for an open leg, from its gid."""

    def run_js(self, expr):
        s = open(BOARD).read()
        a = s.index("const GC_PATH")
        b = s.index("function gamecastLink")
        js = s[a:b] + f"\nprocess.stdout.write(JSON.stringify({expr}));"
        return subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout

    def test_known_leagues(self):
        self.assertEqual(self.run_js('gamecastURL({gid: "nba:401937079"})'),
                         '"https://www.espn.com/nba/game?gameId=401937079"')
        self.assertEqual(self.run_js('gamecastURL({gid: "ncaab:401921884"})'),
                         '"https://www.espn.com/mens-college-basketball/game?gameId=401921884"')

    def test_unknown_or_bad_ids(self):
        for g in ("ufc:600012345", "nba:abc", "nba:1 onclick=x", "", "401937079"):
            self.assertEqual(self.run_js(f"gamecastURL({{gid: {g!r}}})".replace("'", '"')), '""', g)


if __name__ == "__main__":
    unittest.main()
