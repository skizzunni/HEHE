import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import postmortem_facts as P  # noqa: E402

SUMM = {
    "header": {"competitions": [{"status": {"type": {"shortDetail": "Final", "completed": True, "state": "post"}},
                                 "competitors": [
        {"homeAway": "home", "team": {"abbreviation": "NYG"}, "score": "23",
         "linescores": [{"displayValue": "10"}, {"displayValue": "13"}]},
        {"homeAway": "away", "team": {"abbreviation": "SF"}, "score": "33",
         "linescores": [{"displayValue": "20"}, {"displayValue": "13"}]}]}]},
    "boxscore": {
        "players": [{"team": {"abbreviation": "NYG"}, "statistics": [
            {"name": "passing", "labels": ["C/ATT", "YDS", "TD"],
             "keys": ["completions/passingAttempts", "passingYards", "passingTouchdowns"],
             "athletes": [{"athlete": {"displayName": "J.J. McCarthy"}, "stats": ["19/33", "238", "2"]}]}]}],
        "teams": [{"team": {"abbreviation": "NYG"}, "statistics": [{"label": "Turnovers", "displayValue": "1"}]}]},
}


class Facts(unittest.TestCase):
    def test_score_and_player_line(self):
        self.assertEqual(P.score_line(SUMM), "NYG 23 (10-13) - SF 33 (20-13), Final")
        self.assertEqual(P.player_lines(SUMM, "J.J McCarthy"), ["passing: C/ATT 19/33, YDS 238, TD 2"])
        self.assertEqual(P.team_lines(SUMM), ["NYG: Turnovers 1"])

    def test_only_lost_legs(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ticket_script_1pm.json"), "w") as f:
                json.dump([{"label": "J.J McCarthy: Under 1.5 Passing Touchdowns -265", "lg": "nfl", "id": "9",
                            "kind": "prop", "player": "J.J McCarthy", "market": "Passing Touchdowns",
                            "line": "1.5", "line_text": "u1.5"}], f)
            orig = P.L.leg_state
            try:
                P.L.leg_state = lambda leg, s: "LOST: 2 passing touchdowns (Final)"
                out = P.facts(d, get=lambda lg, gid: SUMM)
            finally:
                P.L.leg_state = orig
        self.assertTrue(out[0].startswith("== J.J McCarthy"))
        self.assertIn("final: NYG 23", out[1])
        self.assertIn("TD 2", out[2])

    def test_nothing_lost(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(P.facts(d), ["no lost legs on this slate's tickets"])


if __name__ == "__main__":
    unittest.main()
