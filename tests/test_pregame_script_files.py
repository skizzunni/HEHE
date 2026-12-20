import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import pregame_brief as P  # noqa: E402


class ScriptFilesTest(unittest.TestCase):
    """Dec 19 hourly: the pre-game re-check reads the sent (newest) version of each ticket."""
    def test_newest(self):
        d = tempfile.mkdtemp()
        for n in ("ticket_script.json", "ticket_script_v3.json", "sgp_long_v14.json", "sgp_long.json"):
            json.dump([], open(os.path.join(d, n), "w"))
        got = sorted(os.path.basename(p) for p in P.script_files(d))
        self.assertEqual(got, ["sgp_long_v14.json", "ticket_script_v3.json"])


class EarlyTicketPublishedTest(unittest.TestCase):
    """Dec 20: the early NFL ticket (games before the 4:30 cut) is published and graded like ticket A."""
    def test_current_and_names(self):
        import tempfile
        import publish_scripts
        import grade_picks
        d = tempfile.mkdtemp()
        for n in ("ticket_script_early.json", "ticket_script_early_v2.json", "ticket_script.json"):
            open(os.path.join(d, n), "w").write("[]")
        cur = publish_scripts.current(d)
        self.assertIn("ticket_script_early_v2.json", cur)
        self.assertNotIn("ticket_script_early.json", cur)
        self.assertEqual(grade_picks.NAMES["ticket_script_early.json"], "early ticket")


class EarlyTicketNewestVersionTest(unittest.TestCase):
    def test_only_newest_early_version_kept(self):
        import tempfile
        import publish_scripts
        with tempfile.TemporaryDirectory() as d:
            for n in ("ticket_script_v2.json", "ticket_script_early.json", "ticket_script_early_v2.json"):
                open(os.path.join(d, n), "w").close()
            got = publish_scripts.current(d)
        self.assertIn("ticket_script_early_v2.json", got)
        self.assertNotIn("ticket_script_early.json", got)
        self.assertIn("ticket_script_v2.json", got)


class TodayFolderTest(unittest.TestCase):
    def test_default_folder_is_today(self):
        import datetime as dt
        import publish_scripts
        self.assertTrue(publish_scripts.today_folder(dt.datetime(2026, 12, 5, 9)).endswith(os.path.join("work", "slate_dec05")))


if __name__ == "__main__":
    unittest.main()
