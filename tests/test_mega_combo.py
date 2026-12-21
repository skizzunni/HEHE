import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import mega_combo as M  # noqa: E402


class SafeStepTest(unittest.TestCase):
    def test_dec16_misses_drop_to_a_step_that_cashed(self):
        # Siakam's log before Dec 16 (newest first): 15+ missed 2 of 10 -> 10+ is the step; he scored 14
        siakam = [19, 20, 22, 24, 38, 14, 11, 20, 25, 21, 18, 16, 22, 17]
        self.assertEqual(M.safe_step(siakam, M.STEPS["points"])[0], 10)
        # Mitchell: 20+ held 10 of 10 but not 90% of the season -> 15+; he scored 18
        mitchell = [23, 38, 20, 31, 22, 27, 27, 30, 28, 20, 17, 25, 19, 26]
        self.assertEqual(M.safe_step(mitchell, M.STEPS["points"])[0], 15)

    def test_pick_caps_legs_per_game(self):
        rows = [(1.0, "a", "G1", {}), (0.99, "b", "G1", {}), (0.98, "c", "G1", {}), (0.97, "d", "G1", {}),
                (0.9, "e", "G2", {})]
        got = M.pick(rows, 10, 3)
        self.assertEqual([x[1] for x in got], ["a", "b", "c", "e"])
        self.assertEqual(len(M.pick(rows, 2, 3)), 2)

    def test_rebounds_six_go_first(self):
        rows = [(1.0, "pts", "G1", {"market": "Points", "line": 9.5}),
                (0.92, "reb", "G2", {"market": "Rebounds", "line": 5.5})]
        self.assertEqual([x[1] for x in M.pick(rows, 1, 3)], ["reb"])

    def test_cushion_drops_a_step_too_close_to_the_average(self):
        v = [12, 11, 13, 12, 14, 12, 11, 13, 12, 12, 13, 12]          # avg ~12.25: 10+ has only ~2 of room
        self.assertEqual(M.safe_step(v, M.STEPS["points"])[0], 10)
        self.assertEqual(M.safe_step(v, M.STEPS["points"], cushion=4)[0], 5)

    def test_rebounds_need_cushion_too(self):
        self.assertEqual(M.MIN_CUSHION["totalRebounds"], 4)

    def test_short_log(self):
        self.assertIsNone(M.safe_step([30] * 5, M.STEPS["points"]))



class GateSavedTest(unittest.TestCase):
    def test_flags_and_name(self):
        self.assertEqual(M.gate_saved("/x/combo_c.json", gate=lambda p: []), ["send_gate: clears every coded check"])
        out = M.gate_saved("/x/slip.json", gate=lambda p: ["rule 53: 4 legs"])
        self.assertIn("name it combo_c", out[0])
        self.assertEqual(out[1], "send_gate: rule 53: 4 legs")

    def test_gate_error_is_reported(self):
        def boom(p):
            raise ValueError("no file")
        self.assertIn("not run", M.gate_saved("/x/combo_c.json", gate=boom)[0])


class KalshiLinesTest(unittest.TestCase):
    def test_grouped_by_game(self):
        best = [(1.0, "x", "DAL @ PHI", {"player": "Tyrese Maxey", "market": "Points", "line": 9.5}),
                (0.96, "y", "ATL @ DEN", {"player": "Nikola Jokic", "market": "Points", "line": 14.5}),
                (0.95, "z", "POR @ IND", {"player": "Donovan Clingan", "market": "Rebounds", "line": 5.5})]
        self.assertEqual(M.kalshi_lines(best), ["Nikola Jokic 15+ points (ATL @ DEN)",
                                                "Tyrese Maxey 10+ points (DAL @ PHI)",
                                                "Donovan Clingan 6+ rebounds (POR @ IND)"])

class MainArgsTest(unittest.TestCase):
    def test_help_prints_doc_without_fetch(self):
        import io
        from unittest import mock
        with mock.patch.object(M.P, "_get", side_effect=AssertionError("fetched")), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(M.main(["mega_combo.py", "--help"]), 2)
            self.assertEqual(M.main(["mega_combo.py"]), 2)
        self.assertIn("X+", out.getvalue())


class BoardNotesTest(unittest.TestCase):
    def test_opposing_pair(self):
        import mega_combo as M
        legs = [{"kind": "prop", "id": "1", "team": "OKC", "market": "Rebounds", "line": 5.5, "label": "A 6+"},
                {"kind": "prop", "id": "1", "team": "CHA", "market": "Rebounds", "line": 5.5, "label": "B 6+"}]
        self.assertEqual(len(M.board_notes(legs)), 1)
        self.assertEqual(M.board_notes(legs[:1]), [])


class DropFlaggedTest(unittest.TestCase):
    def test_flagged_legs_dropped(self):
        legs = [{"label": "Ty Jerome: 10+ Points"}, {"label": "Zion Williamson: 15+ Points"},
                {"label": "Nikola Jokic: 15+ Points"}]
        flags = ["status: Ty Jerome: 10+ Points -- Ty Jerome is Out: off the ticket",
                 "blowout: Nikola Jokic: 15+ Points -- DEN is favoured by 11.5"]
        kept, dropped = M.drop_flagged(legs, flags)
        self.assertEqual([L["label"] for L in kept], ["Zion Williamson: 15+ Points"])
        self.assertEqual(len(dropped), 2)


if __name__ == "__main__":
    unittest.main()
