import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import priced_record_audit as A  # noqa: E402


class SummarizeTest(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(A.summarize([]), dict(n=0, won=0, lost=0, hit=None))

    def test_counts(self):
        rows = [{"status": "won"}, {"status": "won"}, {"status": "lost"}]
        self.assertEqual(A.summarize(rows), dict(n=3, won=2, lost=1, hit=66.67))


class CompareTest(unittest.TestCase):
    def test_windows_present_and_open_rows_ignored(self):
        book = {"a": {"status": "won", "date": "2026-10-20"}, "b": {"status": "open", "date": "2026-10-20"}}
        out = A.compare(book, book)
        self.assertEqual(set(out), {"all", "Oct20", "Oct7-20"})
        self.assertEqual(out["Oct20"]["before"]["overall"]["n"], 1)


if __name__ == "__main__":
    unittest.main()
