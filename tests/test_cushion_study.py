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


if __name__ == "__main__":
    unittest.main()
