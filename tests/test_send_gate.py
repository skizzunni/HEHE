import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import send_gate as G  # noqa: E402

REC = {"label": "Edmonton Oilers moneyline -220", "kind": "ml", "price": "-220", "id": "1", "lg": "nhl",
       "why": "EDM 20-7-4 and 11-2-2 on the road vs CHI 12-16-2"}
GOOD = {"label": "St. Louis Blues moneyline -162", "kind": "ml", "price": "-162", "id": "2", "lg": "nhl",
        "why": "NSH on a back-to-back with backup Annunen projected; STL rested at home"}
SOG = {"label": "Mark Scheifele: 2+ Shots on Goal -170", "kind": "prop", "lg": "nhl", "id": "3",
       "market": "Shots on Goal", "line_text": "2+", "price": "-170", "player": "Mark Scheifele", "line": 2.0}


class WhyTest(unittest.TestCase):
    def test_record_only_flagged(self):
        f = G.why_flags([REC, GOOD])
        self.assertEqual(len(f), 1)
        self.assertIn("Edmonton", f[0])

    def test_missing_why(self):
        self.assertIn("no reason", G.why_flags([{"label": "X ML -200", "kind": "ml"}])[0])

    def test_rest_and_defence_reasons_pass(self):
        nyi = dict(REC, why="SJ lost 4 of 5 giving up 31 goals, played last night")
        self.assertEqual(G.why_flags([nyi]), [])


class GateTest(unittest.TestCase):
    def test_gate_and_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            bad = os.path.join(d, "a.json")
            ok = os.path.join(d, "b.json")
            json.dump([REC, SOG], open(bad, "w"))
            json.dump([GOOD], open(ok, "w"))
            logs = lambda p: ["Mark Scheifele shotsTotal at least 2: ... -- THIN: shots"] if p == bad else []  # noqa: E731
            flags = G.gate(bad, logs)
            self.assertTrue(any(x.startswith("rule 31") for x in flags))
            self.assertTrue(any(x.startswith("log: ") for x in flags))
            self.assertTrue(any(x.startswith("why: ") for x in flags))
            self.assertEqual(G.gate(ok, logs), [])
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(G.main(["send_gate.py", ok], logs), 0)
                self.assertEqual(G.main(["send_gate.py", bad, ok], logs), 1)

    def test_folder_uses_current_tickets_only(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("ticket_script_night.json", "ticket_script_night_v2.json"):
                json.dump([GOOD], open(os.path.join(d, n), "w"))
            self.assertEqual([os.path.basename(p) for p in G.targets([d])], ["ticket_script_night_v2.json"])


if __name__ == "__main__":
    unittest.main()
