import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import leg_log as L  # noqa: E402


class SummaryTest(unittest.TestCase):
    ROWS = [dict(day="12-14", lg="nhl", kind="ml", label="NJ ML -250", result="won"),
            dict(day="12-15", lg="nhl", kind="ml", label="NJ ML -250", result="lost"),
            dict(day="12-15", lg="nba", kind="prop", label="Ja Morant: Under 3.5 Rebounds", side="under", result="lost"),
            dict(day="12-15", lg="nba", kind="prop", label="X: 25+ Points", result="push")]

    def test_groups_and_lost(self):
        out = L.summary(self.ROWS)
        self.assertEqual(out[0], "1 of 3 legs won, 12-14 to 12-15")
        self.assertIn("  nhl ml side: 1/2", out)
        self.assertIn("  nba prop under: 0/1", out)
        self.assertEqual(out[-1], "  12-15 Ja Morant: Under 3.5 Rebounds")

    def test_since_and_empty(self):
        self.assertEqual(L.summary(self.ROWS, since="12-15")[0], "0 of 2 legs won, 12-15 to 12-15")
        self.assertEqual(L.summary([]), ["no settled legs in the log"])


class BySlipTest(unittest.TestCase):
    def test_slip_counts(self):
        rows = [dict(day="12-17", file="combo_c.json", result="won"), dict(day="12-17", file="combo_c.json", result="won"),
                dict(day="12-17", file="ticket_script.json", result="won"),
                dict(day="12-17", file="ticket_script.json", result="lost"),
                dict(day="12-16", file="sgp_long.json", result="lost")]
        out = L.by_slip(rows)
        self.assertIn("  slip C (Kalshi combo): 2/2 legs, 1 of 1 slips cashed", out)
        self.assertIn("  ticket A: 1/2 legs, 0 of 1 slips cashed", out)
        self.assertIn("  slip B (long same-game): 0/1 legs, 0 of 1 slips cashed", out)

    def test_kind_split(self):
        rows = [dict(day="12-18", file="sgp_long.json", kind="ml", result="lost"),
                dict(day="12-18", file="sgp_long.json", kind="prop", result="won"),
                dict(day="12-18", file="sgp_long.json", kind="prop", result="won")]
        self.assertEqual(L.by_slip(rows), ["  slip B (long same-game): 2/3 legs, 0 of 1 slips cashed (ml 0/1, prop 2/2)"])


class OwedTest(unittest.TestCase):
    def test_owed(self):
        rows = [dict(day="12-16", label="Miami Heat ML -122", result="lost"),
                dict(day="12-18", label="Moussa Diabate: 6+ Rebounds", result="lost"),
                dict(day="12-18", label="KAT 8+", result="won")]
        lessons = "x\n## Post-mortems\n\n### 2026-12-16, slip B: Miami ML -122\n- what\n### 2026-12-17, other\n"
        self.assertEqual(L.no_postmortem(rows, lessons), ["12-18 Moussa Diabate: 6+ Rebounds"])


class EarlySlipLabelTest(unittest.TestCase):
    def test_early_ticket_not_counted_as_ticket_a(self):
        self.assertEqual(L._slip("ticket_script_early.json"), "early ticket")
        self.assertEqual(L._slip("ticket_script_v2.json"), "ticket A")


class AbbrPostmortemTest(unittest.TestCase):
    def test_block_headed_by_team_abbreviation_counts(self):
        rows = [{"day": "12-20", "team": "NJ", "label": "New Jersey Devils ML -170", "result": "lost"}]
        lessons = "## Post-mortems\n\n### 2026-12-20 ticket A: NJ ML -170 lost 2-3 (NSH)\n- x\n"
        self.assertEqual(L.no_postmortem(rows, lessons), [])
        other = "## Post-mortems\n\n### 2026-12-20 ticket A: NJD something else\n- x\n"
        self.assertEqual(len(L.no_postmortem(rows, other)), 1)


class SlipAnchorTest(unittest.TestCase):
    def test_anchored_vs_props_only(self):
        rows = [{"file": "sgp_long.json", "day": "12-18", "kind": "ml", "label": "NY ML", "result": "lost"},
                {"file": "sgp_long.json", "day": "12-18", "kind": "prop", "label": "a", "result": "won"},
                {"file": "sgp_long.json", "day": "12-19", "kind": "prop", "label": "b", "result": "won"},
                {"file": "ticket_script.json", "day": "12-19", "kind": "ml", "label": "c", "result": "lost"}]
        out = L.slip_b_anchors(rows)
        self.assertEqual(out[0], "anchored: 0 of 1 slips cashed, anchors 0 of 1")
        self.assertEqual(out[1], "props-only: 1 of 1 slips cashed")
        self.assertIn("  12-18: anchored lost 1/2 (NY ML lost)", out)
        rows.append({"file": "sgp_long.json", "day": "12-19", "kind": "prop", "label": "d 5+ Points", "result": "lost"})
        self.assertIn("  12-19: props-only lost 1/2 -- lost: d 5+ Points", L.slip_b_anchors(rows))


class SlipCDaysTest(unittest.TestCase):
    def test_days(self):
        rows = [{"file": "combo_c_v3.json", "day": "12-20", "result": "won"},
                {"file": "combo_c.json", "day": "12-18", "result": "lost"},
                {"file": "combo_c.json", "day": "12-18", "result": "won"}]
        out = L.slip_c_days(rows)
        self.assertEqual(out[0], "slip C: 1 of 2 days cashed, legs 2 of 3")
        self.assertIn("  12-18: lost 1/2", out)
        self.assertIn("  by size: <=7 legs 1/2", out)


if __name__ == "__main__":
    unittest.main()
