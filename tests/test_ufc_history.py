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


if __name__ == "__main__":
    unittest.main()
