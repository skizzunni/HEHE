import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import pregame_brief as P  # noqa: E402


class BriefTest(unittest.TestCase):
    def test_sections_in_order_and_failure_isolated(self):
        def boom(day):
            raise RuntimeError("feed down")
        out = P.brief("2026-11-24", sections=(("Numbers", lambda d: "blind first"), ("Injuries", boom),
                                              ("Goalies", lambda d: "goalies " + d)))
        self.assertLess(out.index("## Numbers"), out.index("## Injuries"))
        self.assertIn("blind first", out)
        self.assertIn("unavailable (RuntimeError)", out)
        self.assertIn("goalies 2026-11-24", out)


    def test_save_names_file_by_time(self):
        import datetime as dt
        import tempfile
        d = tempfile.mkdtemp()
        p = P.save("hello", os.path.join(d, "x"), now=dt.datetime(2026, 11, 23, 18, 40, tzinfo=P.ET))
        self.assertTrue(p.endswith("brief_1840.txt"))
        self.assertEqual(open(p).read(), "hello\n")


class TicketSectionTest(unittest.TestCase):
    def test_path_and_missing(self):
        import tempfile
        self.assertTrue(P.ticket_path("2026-11-24", "/r").endswith(os.path.join("work", "slate_nov24", "ticket.json")))
        self.assertTrue(P.ticket_path("2026-12-05", "/r").endswith(os.path.join("work", "slate_dec05", "ticket.json")))
        self.assertIn(("Your saved ticket, re-checked", P._ticket), P.SECTIONS)
        self.assertIn(("Script props vs the player's game log", P._prop_form), P.SECTIONS)

    def test_own_backup(self):
        text = ("Florida Panthers @ Montreal Canadiens: Akira Schmid (Confirmed) -- not the usual starter (11 starts) "
                "vs Jacob Fowler (Confirmed)\nToronto Maple Leafs @ Carolina Hurricanes: A (Confirmed) vs B (Likely)")
        legs = [{"lg": "nhl", "team": "FLA", "label": "Matthew Tkachuk: 1+ Points -180"},
                {"lg": "nhl", "team": "MTL", "label": "Suzuki: 1+ Points"},
                {"lg": "nhl", "team": "CAR", "label": "Jackson Blake: 1+ Points -250"}]
        out = P.own_backups(legs, text)
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0].startswith("Matthew Tkachuk: 1+ Points -180: Panthers start a backup"))


    def test_ticket_section_runs_the_final_recheck(self):
        import tempfile
        from unittest import mock
        import recheck_ticket
        root = tempfile.mkdtemp()
        path = P.ticket_path("2026-11-25", root)
        os.makedirs(os.path.dirname(path))
        open(path, "w").write("[]")
        seen = {}
        with mock.patch.object(P, "ticket_path", lambda d, root=None: path), \
                mock.patch.object(recheck_ticket, "main", lambda p, d, final=False: seen.update(final=final) or "ok"):
            self.assertEqual(P._ticket("2026-11-25"), "ok")
        self.assertTrue(seen["final"])


    def test_both_tickets_rechecked_safest_first(self):
        import tempfile
        from unittest import mock
        import recheck_ticket
        root = tempfile.mkdtemp()
        path = P.ticket_path("2026-11-26", root)
        os.makedirs(os.path.dirname(path))
        open(path, "w").write("[]")
        open(os.path.join(os.path.dirname(path), "ticket_safe.json"), "w").write("[]")
        with mock.patch.object(P, "ticket_path", lambda d, root=None: path), \
                mock.patch.object(recheck_ticket, "main", lambda p, d, final=False: os.path.basename(p)):
            self.assertEqual(P._ticket("2026-11-26"),
                             "[ticket_safe.json]\nticket_safe.json\n\n[ticket.json]\nticket.json")
            open(os.path.join(os.path.dirname(path), "ticket_script.json"), "w").write("[]")
            self.assertTrue(P._ticket("2026-11-26").endswith("[ticket_script.json]\nticket_script.json"))

    def test_key_absences_section(self):
        import key_absences
        from unittest.mock import patch
        names = [n for n, _ in P.SECTIONS]
        self.assertIn("NBA key players out or in doubt", names)
        rows = ["A @ B Team A: X (30.1 min) Out", "A @ B Team B: no key player out (of the 6 who ...)"]
        with patch.object(key_absences, "main", return_value=rows):
            self.assertEqual(P._key_absences("2026-11-28"), "A @ B Team A: X (30.1 min) Out")
        with patch.object(key_absences, "main", return_value=rows[1:]):
            self.assertIn("No NBA team is missing", P._key_absences("2026-11-28"))

    def test_script_moves_section(self):
        import price_moves
        from unittest.mock import patch
        self.assertIn(("Script legs' price moves", P._script_moves), P.SECTIONS)
        with patch.object(price_moves, "now_prices", return_value={}), \
                patch.object(price_moves, "report", return_value=["ticket_script.json: X ML -150: -150 -> -185 (-35 cents)"]) as r:
            self.assertIn("-35 cents", P._script_moves("2026-12-04"))
        self.assertTrue(r.call_args[0][0].endswith("slate_dec04") and r.call_args[1]["least"] == 20)
        with patch.object(price_moves, "now_prices", return_value={}), patch.object(price_moves, "report", return_value=[]):
            self.assertEqual(P._script_moves("2026-12-04"), "No script leg moved 20+ cents.")

    def test_prop_form_puts_flagged_legs_first(self):
        from unittest.mock import patch
        import prop_hits
        ok = "A points at least 1: season 3/3 (100%), last 10 3/3 (100%), avg 2.0; price -150 implies 60%"
        bad = "B points under 20.5: season 1/3 (33%) -- AVG ABOVE LINE: x"
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "ticket_script.json"), "w").write("[]")
            with patch.object(P, "ticket_path", return_value=os.path.join(d, "ticket.json")), \
                    patch.object(prop_hits, "ticket", return_value=[ok, bad]):
                out = P._prop_form("2026-12-06").splitlines()
        self.assertEqual(out[:2], ["1 prop leg(s) flagged -- swap or drop before sending:", bad])
        self.assertEqual(out[-1], ok)

    def test_prop_form_reads_combined_ticket_not_board_ticket(self):
        from unittest.mock import patch
        import prop_hits
        with tempfile.TemporaryDirectory() as d:
            for n in ("ticket_combined.json", "ticket.json", "ticket_user_x.json"):
                open(os.path.join(d, n), "w").write("[]")
            with patch.object(P, "ticket_path", return_value=os.path.join(d, "ticket.json")), \
                    patch.object(prop_hits, "ticket", side_effect=lambda p: [os.path.basename(p)]) as t:
                P._prop_form("2026-12-06")
        self.assertEqual([os.path.basename(c.args[0]) for c in t.call_args_list], ["ticket_combined.json"])

    def test_nfl_qbs_section(self):
        from unittest.mock import patch
        import recheck_ticket
        self.assertIn(("NFL quarterbacks on the injury report (checklist item 13)", P._nfl_qbs), P.SECTIONS)
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "ticket_script_1pm.json"), "w").write('[{"label": "CIN ML", "lg": "nfl", "id": "9"}]')
            open(os.path.join(d, "ticket.json"), "w").write('[{"label": "board leg", "lg": "nfl", "id": "8"}]')
            with patch.object(P, "ticket_path", return_value=os.path.join(d, "ticket.json")), \
                    patch.object(recheck_ticket, "nfl_qb_flags", side_effect=lambda legs, s: [(L["label"], "QB x") for L in legs]):
                self.assertEqual(P._nfl_qbs("2026-12-06"), "CIN ML: QB x")

    def test_ticket_rules_section(self):
        import ticket_rules
        from unittest.mock import patch
        self.assertIn(("Script tickets vs LESSONS rules", P._ticket_rules), P.SECTIONS)
        with patch.object(ticket_rules, "check", return_value={"ticket_script.json": ["rule 12: close moneyline X ML -118"]}) as c:
            self.assertEqual(P._ticket_rules("2026-12-04"), "ticket_script.json: rule 12: close moneyline X ML -118")
        self.assertTrue(c.call_args[0][0].endswith("slate_dec04"))
        with patch.object(ticket_rules, "check", return_value={}):
            self.assertEqual(P._ticket_rules("2026-12-04"), "Every script ticket passes the coded rules (12, 13, 15, 23, 28, same script).")

    def test_weather_section_listed(self):
        self.assertIn(("NFL kickoff weather", P._weather), P.SECTIONS)
        self.assertIn(("Other side (NFL underdogs getting 7.5-14)", P._other), P.SECTIONS)


class TagCountsTest(unittest.TestCase):
    def test_counts_flags_per_ticket(self):
        import json
        import tempfile
        d = tempfile.mkdtemp()
        a, b, e = (os.path.join(d, n) for n in ("ticket_safe.json", "ticket.json", "empty.json"))
        json.dump([{"label": "X: 10+ Pts + Reb -- note: NBA Pts + Reb (see below) -- note: heavy NBA (see below)"},
                   {"label": "Y: 2+ Shots -- note: heavy NBA (see below)"},
                   {"label": "Z: 5+ Rushing -- note: early kickoff (before 3 PM ET) -- NFL props there ran"},
                   {"label": "W: 1+ Reception -- note: no ESPN game log found, last-10 check skipped [props 94%]"},
                   {"label": "V: Over 6.5"}], open(a, "w"))
        json.dump([{"label": "V: Over 6.5"}], open(b, "w"))
        json.dump([], open(e, "w"))
        self.assertEqual(P.tag_counts([a, b, e, os.path.join(d, "missing.json")]),
                         "ticket_safe.json: 5 legs, flagged: 2 heavy NBA, 1 NBA Pts + Reb, 1 early kickoff, "
                         "1 no ESPN game log found, last-10 check skipped\n"
                         "ticket.json: 1 leg, flagged: none")


class SharedPlayersTest(unittest.TestCase):
    def test_players_on_both_tickets(self):
        import json
        import tempfile
        d = tempfile.mkdtemp()
        a, b = os.path.join(d, "ticket_safe.json"), os.path.join(d, "ticket.json")
        json.dump([{"player": "Colston Loveland"}, {"player": "Sam LaPorta"}], open(a, "w"))
        json.dump([{"player": "Colston Loveland"}, {"team": "DAL"}], open(b, "w"))
        self.assertEqual(P.shared_players([a, b]), ["Colston Loveland"])
        self.assertEqual(P.shared_players([a]), [])

class SharedTextTest(unittest.TestCase):
    def test_counts_names(self):
        import pregame_brief as PB
        self.assertTrue(PB.shared_text(["A", "B"]).startswith("On both tickets, 2 players (one bad game"))
        self.assertTrue(PB.shared_text(["A"]).startswith("On both tickets, 1 player (one bad game"))
        self.assertTrue(PB.shared_text(["A", "B"]).endswith(": A, B"))



class ShortenTest(unittest.TestCase):
    def test_drop_reason_follows_a_short_note(self):
        import pregame_brief as PB
        line = ("    DROP    Mike Gesicki: 5+ Receiving Yards -900 (87%) -- note: early kickoff (before 3 PM ET) -- NFL"
                " props there ran 7.9 / 4.6 points under their price by date half vs about even later in the day"
                " (README 2026-11-27, on watch) -- this line is no longer posted at FanDuel")
        out = PB.shorten("header\n" + line)
        self.assertEqual(out.split("\n")[1], "    DROP    Mike Gesicki: 5+ Receiving Yards -900 (87%) -- note: early"
                                             " kickoff -- this line is no longer posted at FanDuel")
        self.assertEqual(out.split("\n")[0], "header")




class BackToBacks(unittest.TestCase):
    def test_rested(self):
        import pregame_brief as P
        got = P.rested([("NSH", "STL"), ("OTT", "MTL"), ("EDM", "CHI")], [("CBJ", "NSH"), ("TB", "OTT"), ("FLA", "MTL")])
        self.assertEqual(got, ["NSH (road) on the 2nd night of a back-to-back vs a rested STL",
                               "OTT (road) on the 2nd night of a back-to-back vs MTL, also on a back-to-back",
                               "MTL (home) on the 2nd night of a back-to-back vs OTT, also on a back-to-back"])

class ParallelOrderTest(unittest.TestCase):
    def test_sections_in_order_and_side_by_side(self):
        import time
        slow = lambda d: (time.sleep(0.3), "slow")[1]
        t0 = time.time()
        out = P.brief("2026-11-24", sections=(("A", slow), ("B", lambda d: "fast"), ("C", slow)))
        self.assertLess(time.time() - t0, 0.55)           # the two slow ones overlapped
        self.assertLess(out.index("## A"), out.index("## B"))
        self.assertLess(out.index("## B"), out.index("## C"))
        self.assertIn("## A\nslow", out)


if __name__ == "__main__":
    unittest.main()
