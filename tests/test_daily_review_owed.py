import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import daily_review as D  # noqa: E402


class OwedLineTest(unittest.TestCase):
    """Dec 19 hourly: the review lists lost sent legs still owed a post-mortem."""
    def test_owed(self):
        d = tempfile.mkdtemp()
        lp, mp = os.path.join(d, "legs.json"), os.path.join(d, "L.md")
        json.dump([{"day": "12-18", "label": "Moussa Diabate: 6+ Rebounds", "result": "lost"}], open(lp, "w"))
        open(mp, "w").write("## Post-mortems\n\n### 2026-12-17, x\n")
        self.assertEqual(D.owed_line(lp, mp), "POST-MORTEM OWED: 12-18 Moussa Diabate: 6+ Rebounds")
        open(mp, "w").write("## Post-mortems\n\n### 2026-12-18, slip C: Diabate 6+\n")
        self.assertEqual(D.owed_line(lp, mp), "")


if __name__ == "__main__":
    unittest.main()
