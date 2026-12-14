import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

import goal_line as G  # noqa: E402


def play(y, kind, text):
    return {"start": {"yardsToEndzone": y}, "type": {"text": kind}, "text": text}


SUMMARY = {"drives": {"previous": [
    {"team": {"abbreviation": "CIN"}, "plays": [
        play(4, "Pass Incompletion", "(Shotgun) J.Burrow pass incomplete short middle to T.Higgins (N.Williams)."),
        play(1, "Rush", "J.Rivers reported in as eligible.  S.Perine right guard to KC 1 for no gain (D.Tranquill)."),
        play(1, "Rushing Touchdown", "J.Burrow up the middle for 1 yard, TOUCHDOWN."),
        play(0, "Official Timeout", "Official Timeout at 10:06."),
        play(12, "Rush", "C.Brown left end to KC 6 for 6 yards."),
        play(3, "Passing Touchdown", "J.Burrow pass short right to J.Chase for 3 yards, TOUCHDOWN."),
    ]},
    {"team": {"abbreviation": "KC"}, "plays": [play(2, "Rush", "K.Walker up the middle to CIN 1 for 1 yard.")]},
]}}


class GoalLine(unittest.TestCase):
    def test_names(self):
        self.assertEqual(G.rusher("J.Rivers reported in as eligible.  S.Perine right guard to KC 1 for no gain"), "S.Perine")
        self.assertEqual(G.rusher("(Shotgun) J.Allen scrambles up the middle for 3 yards"), "J.Allen")
        self.assertEqual(G.target("(Shotgun) J.Burrow pass incomplete short middle to T.Higgins (N.Williams)."), "T.Higgins")

    def test_plays_inside_five_for_one_team(self):
        rows = G.plays_inside(SUMMARY, "CIN")
        self.assertEqual(rows, [("pass", "T.Higgins", False), ("rush", "S.Perine", False),
                                ("rush", "J.Burrow", True), ("pass", "J.Chase", True)])
        by, (rtd, ptd, n) = G.tally(rows)
        self.assertEqual((rtd, ptd, n), (1, 1, 4))
        self.assertEqual(by["J.Burrow"], [1, 0, 1])
        self.assertEqual(G.plays_inside(SUMMARY, "KC"), [("rush", "K.Walker", False)])

    def test_game_ids_completed_only_in_date_order(self):
        sched = {"events": [
            {"id": "2", "date": "2026-12-07", "competitions": [{"status": {"type": {"completed": True}}}]},
            {"id": "1", "date": "2026-11-30", "competitions": [{"status": {"type": {"completed": True}}}]},
            {"id": "3", "date": "2026-12-14", "competitions": [{"status": {"type": {"completed": False}}}]}]}
        self.assertEqual(G.game_ids("CIN", sched), ["1", "2"])


class TicketMode(unittest.TestCase):
    def test_short(self):
        self.assertEqual(G.short("Kenneth Walker III"), "K.Walker")
        self.assertEqual(G.short("Jaxon Smith-Njigba"), "J.Smith-Njigba")
        self.assertEqual(G.short("A.J. Brown"), "A.Brown")

    def test_ticket_lines(self):
        import json, tempfile
        legs = [{"label": "Kenneth Walker III: anytime TD -185", "player": "Kenneth Walker III", "id": "g1",
                 "market": "Anytime Touchdown Scorer"},
                {"label": "SF ML -245", "kind": "ml", "id": "g2"},
                {"label": "Nobody Here: anytime TD +300", "player": "Nobody Here", "id": "g1"}]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(legs, fh)
        tallies = {"KC": ({"K.Walker": [15, 2, 6]}, (7, 6, 34)), "CIN": ({}, (0, 0, 0))}
        out = G.ticket(fh.name, fetch_team=lambda t: tallies[t], fetch_teams=lambda g: ["KC", "CIN"])
        os.unlink(fh.name)
        self.assertEqual(len(out), 2)
        self.assertIn("15 carries + 2 targets inside the 5 of 34 team plays (50%)", out[0])
        self.assertIn("7 rushing / 6 passing", out[0])
        self.assertIn("not a goal-line player", out[1])


class Cache(unittest.TestCase):
    def test_final_games_cached_live_games_not(self):
        import tempfile
        d = tempfile.mkdtemp()
        calls = []

        def fetch(url, done=True):
            calls.append(url)
            return {"header": {"competitions": [{"status": {"type": {"completed": done}}}]}, "drives": {"previous": []}}
        G.summary("g1", fetch=fetch, cache=d)
        G.summary("g1", fetch=fetch, cache=d)
        self.assertEqual(len(calls), 1)
        G.summary("g2", fetch=lambda u: fetch(u, done=False), cache=d)
        G.summary("g2", fetch=lambda u: fetch(u, done=False), cache=d)
        self.assertEqual(len(calls), 3)


class MainTest(unittest.TestCase):
    def test_every_team_reported(self):
        got = G.main(["goal_line.py", "PIT", "JAX", "--last", "6"], report_fn=lambda t, n: [f"{t} {n}"])
        self.assertEqual(got, ["PIT 6", "", "JAX 6"])


if __name__ == "__main__":
    unittest.main()
