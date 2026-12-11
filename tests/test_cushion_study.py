import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import cushion_study as CS  # noqa: E402


class Rows(unittest.TestCase):
    """Dec 8: --prop-locks studies only the board's Prop Locks legs."""

    def test_locks_only(self):
        base = dict(league="nba", status="won", price="-300", market="Points", line="20+")
        props = {"a": dict(base, prop_lock=True), "b": dict(base), "c": dict(base, league="nfl", prop_lock=True)}
        self.assertEqual(len(CS.rows(props)), 2)
        self.assertEqual(len(CS.rows(props, locks_only=True)), 1)

    def test_nfl_rows_and_unders(self):
        base = dict(league="nfl", status="won", price="-300", market="Receiving Yards", line="50+")
        props = {"a": base, "b": dict(base, line="u49.5")}
        self.assertEqual(len(CS.rows(props)), 0)                      # NBA/NHL by default
        self.assertEqual(len(CS.rows(props, leagues=("nfl",))), 1)    # unders are not the rule's

    def test_need_whole_float_is_at_least(self):
        self.assertEqual(CS.need("15.0"), 15)
        self.assertEqual(CS.need("4.5"), 5)
        self.assertEqual(CS.need("5+"), 5)

    def test_passes(self):
        self.assertTrue(CS.passes([12] * 10, 10))
        self.assertFalse(CS.passes([12] * 9 + [8], 10, season_rate=0.95))
        self.assertIsNone(CS.passes([12] * 5, 10))


class StrictAndHeavy(unittest.TestCase):
    def test_strict_needs_lowest_and_95(self):
        self.assertIsNone(CS.strict([9] * 9, 5))
        self.assertTrue(CS.strict([6] * 20, 5))
        self.assertFalse(CS.strict([6] * 9 + [4] + [6] * 10, 5))         # lowest of last 10 under the line
        self.assertFalse(CS.strict([6] * 10 + [4] * 2, 5))               # season 10 of 12, under 95%

    def test_heavy_rows_only_past_400(self):
        props = {str(i): dict(league="nba", status="won", line="5+", market=m, price=p, name="X", date="2026-11-01")
                 for i, (p, m) in enumerate((("-300", "Points"), ("-500", "Points"), ("-1500", "Points")))}
        got = [x["price"] for x in CS.rows(props, heavy=True) if x["market"] in CS.prop_hits.MARKET["nba"]]
        self.assertEqual(got, ["-500"] if "Points" in CS.prop_hits.MARKET["nba"] else [])


class TicketCheck(unittest.TestCase):
    def test_counts_passes_and_fails(self):
        logs = {"A": [("2026-11-%02d" % (i + 1), 30) for i in range(12)],      # always 30: passes 20+
                "B": [("2026-11-%02d" % (i + 1), v) for i, v in enumerate([10, 30] * 6)]}
        orig_log, CS.log_for = CS.log_for, (lambda lg, name, get: name)
        orig = CS.prop_hits.values
        CS.prop_hits.values = lambda log, stat: list(reversed(logs[log]))
        try:
            legs = [dict(lg="nba", kind="prop", player="A", market="Points", line=20.0, price="-250",
                         date="2026-12-01", result="lost", label="A: 20+ Points -250"),
                    dict(lg="nba", kind="prop", player="B", market="Points", line=20.0, price="-250",
                         date="2026-12-01", result="won", label="B: 20+ Points -250"),
                    dict(lg="nba", kind="prop", player="B", market="Points", line=20.0, price="-120",
                         date="2026-12-01", result="won", label="B: 20+ Points -120")]       # out of window
            self.assertEqual(CS.ticket_check(legs), {True: [0, 1], False: [1, 1]})
        finally:
            CS.prop_hits.values, CS.log_for = orig, orig_log


class LadderReplay(unittest.TestCase):
    def test_failing_prop_left_out(self):
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        legs = {"p": dict(kind="prop", league="nba", name="A", market="Points", line="30+", price="-200",
                          p=0.7, gid="g1", status="won"),
                "w": dict(league="nba", label="Team X", price="-200", p=0.7, gid="g2", status="won")}
        book = dict(days={"2026-11-01": ["p", "w"], "2026-11-20": ["p", "w"]}, legs=legs)
        log = {"names": ["points"], "events": {}, "seasonTypes": []}
        counts, out = CS.ladder_replay(book, log_fn=lambda lg, n, g: log)
        self.assertEqual(counts[None], 1)              # too few games: not judged, stays in
        self.assertEqual(out["A"]["without"], out["A"]["all"])


if __name__ == "__main__":
    unittest.main()
