import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import ladder_lines as L  # noqa: E402


class BestStepTest(unittest.TestCase):
    def test_highest_step_cleared(self):
        # Dec 16: Dillon Brooks' last 10 -- 10+ every game, 15+ in 7
        v = [16, 28, 33, 32, 20, 25, 13, 12, 12, 16, 9, 30]
        self.assertEqual(L.best_step(v, L.STEPS["PTS"], 9), (10, 10, 11, 12))
        self.assertEqual(L.best_step(v, L.STEPS["PTS"], 7), (15, 7, 8, 12))

    def test_short_log_or_no_step(self):
        self.assertIsNone(L.best_step([20, 20], L.STEPS["PTS"]))
        self.assertIsNone(L.best_step([0] * 10, L.STEPS["PTS"]))


class SlipStepsTest(unittest.TestCase):
    """Dec 18 audit E: a user's X+ leg below 10-of-10 names the step to drop to (Flagg 20+, 9 of 10)."""
    def test_below_names_lower_step(self):
        import json
        import tempfile
        from unittest import mock
        legs = [{"lg": "nba", "kind": "prop", "player": "Cooper Flagg", "market": "Points", "line": 19.5,
                 "label": "Flagg 20+"},
                {"lg": "nba", "kind": "prop", "player": "Steady", "market": "Points", "line": 9.5, "label": "Steady 10+"},
                {"lg": "nba", "kind": "ml", "team": "PHI", "label": "PHI"}]
        p = tempfile.mktemp(suffix=".json")
        json.dump(legs, open(p, "w"))
        logs = {"Cooper Flagg": [22, 25, 17, 21, 20, 24, 23, 20, 26, 21, 15], "Steady": [12] * 10}
        with mock.patch.object(L.P, "find", lambda lg, n, get=None: n), \
                mock.patch.object(L.P, "values", lambda log, st: [(i, v) for i, v in enumerate(log)]):
            out = L.slip_steps(p, get=lambda u: next(v for k, v in logs.items() if k in u))
        self.assertEqual(len(out), 2)
        self.assertIn("9 of last 10 -- BELOW 10-OF-10; drop to 15+", out[0])
        self.assertIn("OK, 10 of last 10", out[1])

    def test_combo_market_checked(self):
        """Dec 18: a P+R+A leg was skipped without a word; it is now read and its lower step named."""
        import json
        import tempfile
        from unittest import mock
        legs = [{"lg": "nba", "kind": "prop", "player": "Brunson", "market": "Pts + Reb + Ast", "line": 24.5,
                 "label": "Brunson 25+ PRA"}]
        p = tempfile.mktemp(suffix=".json")
        json.dump(legs, open(p, "w"))
        seen = []
        log = [30, 34, 24, 40, 31, 28, 36, 33, 29, 41, 38]

        def vals(lg, st):
            seen.append(st)
            return [(i, v) for i, v in enumerate(lg)]
        with mock.patch.object(L.P, "find", lambda lg, n, get=None: n), mock.patch.object(L.P, "values", vals):
            out = L.slip_steps(p, get=lambda u: log)
        self.assertEqual(seen, ["points+totalRebounds+assists"])
        self.assertIn("9 of last 10 -- BELOW 10-OF-10; drop to 20+", out[0])

    def test_unread_prop_named(self):
        import json
        import tempfile
        legs = [{"lg": "nhl", "kind": "prop", "player": "Skater", "market": "Shots", "line": 1.5, "label": "Skater 2+ SOG"},
                {"lg": "nba", "kind": "ml", "team": "NY", "label": "NY ML"}]
        p = tempfile.mktemp(suffix=".json")
        json.dump(legs, open(p, "w"))
        out = L.slip_steps(p, get=lambda u: {})
        self.assertEqual(out, ["Skater 2+ SOG: NOT CHECKED here -- read it with send_gate"])
        from unittest import mock
        with mock.patch.object(L, "slip_steps", lambda p: out), mock.patch("builtins.print"):
            self.assertEqual(L.main(["x", "--slip", p]), 1)

    def test_nfl_leg_named_step(self):
        from unittest import mock
        logs = {"Keenan Allen": [3, 4, 2, 5, 3, 6, 2, 4, 3, 5], "Short Guy": [80] * 5}
        legs = [{"lg": "nfl", "kind": "prop", "player": "Keenan Allen", "market": "Receptions", "line": 2.5,
                 "label": "Allen 3+"},
                {"lg": "nfl", "kind": "prop", "player": "Keenan Allen", "market": "Receptions", "line": 1.5,
                 "label": "Allen 2+"},
                {"lg": "nfl", "kind": "prop", "player": "Short Guy", "market": "Rushing Yards", "line": 49.5,
                 "label": "Short 50+"},
                {"lg": "nfl", "kind": "ml", "team": "SF", "label": "SF ML"}]
        get = lambda u: next(v for k, v in logs.items() if k in u)  # noqa: E731
        with mock.patch.object(L.P, "find", lambda lg, n, get=None: n), \
                mock.patch.object(L.P, "values", lambda log, st: [(i, v) for i, v in enumerate(log)]):
            out = [L._nfl_leg(x, get) for x in legs]
        self.assertIn("6 of last 8 -- BELOW the NFL step rule; drop to 2+", out[0])
        self.assertIn("OK, last 8 all", out[1])
        self.assertIn("only 5 games", out[2])
        self.assertIsNone(out[3])

    def test_short_log(self):
        self.assertIn("only 3 games", L.step_line("X", 10, [12, 12, 12]))


if __name__ == "__main__":
    unittest.main()
