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


if __name__ == "__main__":
    unittest.main()
