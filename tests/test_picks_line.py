import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)
import daily_review as D  # noqa: E402


class PicksLineTest(unittest.TestCase):
    def test_line_from_the_days_final_tickets(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "work", "slate_dec06"))
            seen = []

            def rec(folder):
                seen.append(folder)
                return [("Sabonis 25+ PRA -370", "-370", "won"), ("Scheifele 2+ SOG -170", "-170", "lost")]
            s = D.picks_line("2026-12-06", root, rec)
            self.assertTrue(seen[0].endswith(os.path.join("work", "slate_dec06")))
            self.assertTrue(s.startswith("Your picks (2026-12-06): 1 won, 1 lost of 2 settled"))
            self.assertIn("lost: Scheifele 2+ SOG -170", s)

    def test_no_folder_or_nothing_settled_is_silent(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(D.picks_line("2026-12-06", root, lambda f: []), "")
            os.makedirs(os.path.join(root, "work", "slate_dec06"))
            self.assertEqual(D.picks_line("2026-12-06", root, lambda f: []), "")

    def test_dead_feed_does_not_stop_the_review(self):
        def boom(folder):
            raise OSError("down")
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "work", "slate_dec06"))
            self.assertIn("not read (OSError)", D.picks_line("2026-12-06", root, boom))


if __name__ == "__main__":
    unittest.main()
