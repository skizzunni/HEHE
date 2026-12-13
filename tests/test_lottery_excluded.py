"""The lottery's leg pool leaves out the bet types locks.EXCLUDED names."""
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import lottery                                            # noqa: E402
import locks                                              # noqa: E402
import stacks                                             # noqa: E402


class Excluded(unittest.TestCase):
    def test_college_unders_never_lottery_legs(self):
        box = {}

        def fd_specs(FD, refs):
            box["refs"] = refs
            return None

        legs = [dict(label="Under 50.5", spec=dict(t="under", line=50.5), p=0.6),
                dict(label="Over 40.5", spec=dict(t="over", line=40.5), p=0.6)]

        def candidates(rows, soccer_keys, labels, extra=None, band=None):
            for L in legs:
                box["refs"][("ncaaf:1", json.dumps(L["spec"], sort_keys=True))] = ("r", "-150", None)
            return [dict(gid="ncaaf:1", league="ncaaf", lg="NCAAF", match="A at B", home="B", away="A",
                         legs=legs)]

        with mock.patch.object(locks, "fd_specs", fd_specs), mock.patch.object(stacks, "candidates", candidates), \
                mock.patch.object(locks, "two_sided", lambda *a, **k: (0.6, "two-sided")):
            out = lottery._game_legs({"ncaaf": []}, set(), {}, {})
        self.assertEqual([L["spec"]["t"] for L in out], ["over"])


class RetiredTest(unittest.TestCase):
    """Dec 8: the user retired the Lottery (286 tickets, 0 hits); no tab, no build."""

    def test_retired_and_off_the_nav(self):
        self.assertTrue(lottery.RETIRED)
        html = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "board.html")).read()
        more = [ln for ln in html.splitlines() if ln.startswith("const MORE = [")][0]
        self.assertNotIn('"lottery"', more)


class GradedAfterRetiredTest(unittest.TestCase):
    """Dec 13: retiring the builder also skipped grading; the Dec 7 card's legs sat open (STUCK)."""

    def test_grade_runs_before_the_retired_gate(self):
        src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rebuild_board.py")).read()
        g, r = src.find("lottery.grade(ledger._final)"), src.find("if lottery.RETIRED")
        self.assertTrue(0 <= g < r)
        self.assertEqual(src.count("lottery.grade("), 1)


if __name__ == "__main__":
    unittest.main()
