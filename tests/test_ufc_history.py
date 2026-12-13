import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

import ufc_history as U  # noqa: E402


def det(*texts):
    return [{"type": {"text": t}} for t in texts]


class MethodOf(unittest.TestCase):
    def test_reads_unofficial_winner(self):
        self.assertEqual(U.method_of(det("Takedown", "Unofficial Winner Kotko")), "KO/TKO")
        self.assertEqual(U.method_of(det("Unofficial Winner Submission")), "Submission")
        self.assertEqual(U.method_of(det("Unofficial Winner Decision")), "Decision")

    def test_attempt_is_not_a_result(self):
        # a submission attempt during a fight that went to the cards is not a submission
        self.assertIsNone(U.method_of(det("Submission Attempt", "Round End")))
        self.assertEqual(U.method_of(det("Submission Attempt", "Unofficial Winner Decision")), "Decision")

    def test_fights_saves_method(self):
        sb = {"events": [{"id": "e", "name": "UFC", "date": "2026-12-12T22:00Z", "competitions": [{
            "id": "c1", "date": "2026-12-12T22:00Z",
            "status": {"period": 2, "displayClock": "2:20", "type": {"completed": True}},
            "format": {"regulation": {"periods": 3}},
            "details": det("Submission Attempt", "Unofficial Winner Kotko"),
            "competitors": [{"id": "1", "winner": True, "athlete": {"displayName": "A"}},
                            {"id": "2", "winner": False, "athlete": {"displayName": "B"}}]}]}]}
        (cid, rec), = U.fights(sb)
        self.assertEqual(cid, "c1")
        self.assertEqual(rec["result"], "KO/TKO")


class CoreFill(unittest.TestCase):
    def test_method_from_core(self):
        self.assertEqual(U.method_from_core({"name": "decision---unanimous"}), "Decision")
        self.assertEqual(U.method_from_core({"name": "decision---split"}), "Decision")
        self.assertEqual(U.method_from_core({"name": "ko-tko"}), "KO/TKO")
        self.assertEqual(U.method_from_core({"name": "tko-doctor-stoppage"}), "KO/TKO")
        self.assertEqual(U.method_from_core({"name": "submission"}), "Submission")
        self.assertEqual(U.method_from_core({"name": "no-contest", "shortDisplayName": "NC"}), "NC")
        self.assertIsNone(U.method_from_core(None))

    def test_fill_only_blanks(self):
        book = {"c1": {"eid": "e1", "result": None}, "c2": {"eid": "e2", "result": "KO/TKO"}}
        seen = []

        def fetch(url):
            seen.append(url)
            return {"result": {"name": "submission"}}
        self.assertEqual(U.fill_methods(book, fetch=fetch, pause=0), 1)
        self.assertEqual(book["c1"]["result"], "Submission")
        self.assertEqual(len(seen), 1)
        self.assertIn("events/e1/competitions/c1/status", seen[0])


if __name__ == "__main__":
    unittest.main()
