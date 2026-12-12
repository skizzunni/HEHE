import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import script_split as S  # noqa: E402


def log():
    ev, games = {}, []
    for i, (h, a, pts, ast) in enumerate([(94, 84, 15, 6), (120, 115, 30, 8), (100, 99, 20, 4), (130, 125, 25, 9)]):
        ev[str(i)] = {"gameDate": f"2026-12-0{i + 1}", "homeTeamScore": str(h), "awayTeamScore": str(a)}
        games.append({"eventId": str(i), "stats": [str(pts), str(ast)]})
    return {"names": ["points", "assists"], "events": ev,
            "seasonTypes": [{"displayName": "2026-27 Regular Season", "categories": [{"events": games}]}]}


class ScriptSplitTest(unittest.TestCase):
    def test_split(self):
        data = S.rows(log(), "points+assists")
        self.assertEqual(len(data), 4)
        # slow games (178, 199): 21, 24 -> over 22.5 hits 1 of 2; fast (235, 255): 38, 34 -> 2 of 2
        self.assertEqual(S.split(data, 22.5, 213.5), "slow (under 213.5): 1 of 2; fast: 2 of 2")
        self.assertEqual(S.split(data, 22.5, 213.5, under=True), "slow (under 213.5): 1 of 2; fast: 0 of 2")
        self.assertEqual(S.split([], 1, 2), "slow (under 2): no games; fast: no games")


if __name__ == "__main__":
    unittest.main()
