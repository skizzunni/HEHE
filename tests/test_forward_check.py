import os
import sys
import unittest

sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "tools"), os.path.join(os.path.dirname(__file__), "..")]
import forward_check as F  # noqa: E402


class ForwardCheckTest(unittest.TestCase):
    def test_legs_once_per_day_and_table(self):
        a = dict(kind="prop", lg="nhl", label="Steven Stamkos: 1+ Shots on Goal -1600 (87%) -- note: x", price="-1600")
        b = dict(kind="prop", lg="nhl", label="Mark Scheifele: 1+ Shots on Goal -1050 (86%)", price="-1050")
        ml = dict(kind="ml", lg="nhl", label="BOS moneyline -378", price="-378")
        graded = [("11-27", [a, b, ml], ["lost", "won", "won"]),
                  ("11-27", [dict(a, label="Steven Stamkos: 1+ Shots on Goal -1600 (87%)")], ["lost"]),  # same leg
                  ("11-26", [b], ["open"])]
        found = F.legs(graded)
        self.assertEqual(len(found), 2)                     # Stamkos once, Scheifele once; ml and open left out
        rows = {(lg, band): (w, n) for lg, band, w, n, ex, z in F.table(found)}
        self.assertEqual(rows[("nhl", "-1500 or shorter")], (0, 1))
        self.assertEqual(rows[("nhl", "longer than -1500")], (1, 1))

    def test_by_day(self):
        found = {("11-27", "nhl", "A"): (-2000, False, "1"), ("11-27", "nhl", "B"): (-2000, True, "1"),
                 ("11-28", "nhl", "A"): (-2200, False, "2"), ("11-28", "nba", "C"): (-3000, True, "3")}
        rows = F.by_day(found)
        self.assertIn(("11-27", "nhl", "-1500 or shorter", 1, 2), rows)
        self.assertIn(("11-28", "nhl", "-1500 or shorter", 0, 1), rows)
        self.assertIn(("11-28", "nba", "-2500 or shorter", 1, 1), rows)

    def test_voids_counted_once_per_day(self):
        z = dict(kind="prop", label="Zion Williamson: 15+ Pts + Reb -4000 -- note: x")
        graded = [("11-29", [z], ["push"]), ("11-29", [dict(z, label="Zion Williamson: 15+ Pts + Reb -4000")], ["push"]),
                  ("11-28", [z], ["won"])]
        self.assertEqual(F.voids(graded), 1)

    def test_halves_split_at_the_middle_day(self):
        found = {("11-24", "nba", "A"): (-3000, True, "1"), ("11-25", "nba", "B"): (-3000, False, "2"),
                 ("11-28", "nba", "C"): (-3000, True, "3"), ("11-29", "nba", "D"): (-3000, True, "4")}
        rows = F.halves(found)
        self.assertEqual(len(rows), 1)
        lg, band, a, b = rows[0]
        self.assertEqual((lg, band, a[0], a[1], a[2], b[0], b[1], b[2]),
                         ("nba", "-2500 or shorter", "11-24..11-25", 1, 2, "11-28..11-29", 2, 2))
        self.assertEqual(F.halves({("11-24", "nba", "A"): (-3000, True, "1")}), [])

    def test_verdict(self):
        self.assertEqual(F.verdict(-3.0, -2.9), " -- PAST THE BAR in both halves")
        self.assertEqual(F.verdict(0.38, -5.96), " -- one half only")
        self.assertEqual(F.verdict(-1.0, -2.0), "")

    def test_day_totals(self):
        found = {("11-27", "nhl", "A"): (-400, False, "1"), ("11-27", "nba", "B"): (-400, True, "2"),
                 ("11-28", "nhl", "A"): (-400, True, "3")}
        rows = {d: (w, n, round(ex, 2)) for d, w, n, ex, z in F.day_totals(found)}
        self.assertEqual(rows, {"11-27": (1, 2, 1.6), "11-28": (1, 1, 0.8)})

    def test_by_scoring(self):
        found = {("11-27", "nba", "A"): (-2500, False, "1"), ("11-27", "nba", "B"): (-2500, True, "1"),
                 ("11-27", "nba", "C"): (-2500, True, "2"), ("11-27", "nba", "D"): (-2500, True, None)}
        sc = {"1": (198, 230.5), "2": (224, 218.5)}
        rows = {(lg, side): (g, w, n) for lg, side, g, w, n, ex, z in F.by_scoring(found, lambda lg, e: sc.get(e))}
        self.assertEqual(rows[("nba", "under")], (1, 1, 2))
        self.assertEqual(rows[("nba", "over")], (1, 1, 1))

    def test_grade_one_survives_a_bad_ticket(self):
        def bad(path):
            raise ValueError("half-written")
        self.assertIsNone(F.grade_one("x.json", bad))
        self.assertEqual(F.grade_one("x.json", lambda p: ([1], ["won"], {})), ([1], ["won"]))

    def test_main_reads_slates_since_and_skips_bad(self):
        import io
        import os
        import tempfile
        from contextlib import redirect_stdout
        from unittest.mock import patch
        import grade_picks
        root = tempfile.mkdtemp()
        for d in ("slate_nov23", "slate_nov27"):
            os.makedirs(os.path.join(root, d))
            open(os.path.join(root, d, "ticket.json"), "w").write("[]")
        open(os.path.join(root, "slate_nov27", "ticket_safe.json"), "w").write("[]")
        leg = dict(kind="prop", lg="nba", label="A: 5+ Points -3000 (87%)", price="-3000", id="1")

        def fake(path, get=None):
            if path.endswith("ticket_safe.json"):
                raise ValueError("bad file")
            return [leg], ["won"], {}
        out = io.StringIO()
        with patch.object(grade_picks, "main", fake), redirect_stdout(out):
            F.main(["x", "--root", root, "--since", "2026-11-24"])
        text = out.getvalue()
        self.assertIn("1 settled prop legs, each once per day, from 1 saved tickets", text)   # nov23 left out
        self.assertIn("could not grade:", text)
        self.assertIn("nba -2500 or shorter: 1/1", text)
        out = io.StringIO()
        with patch.object(grade_picks, "main", fake), redirect_stdout(out):
            F.main(["x", "--root", root, "--since", "2026-11-24", "--days"])
        self.assertIn("11-27 all legs: 1/1 against 1.0 priced", out.getvalue())   # the night's legs together

    def test_main_header_names_voids_and_filters(self):
        import io
        import os
        import tempfile
        from contextlib import redirect_stdout
        from unittest.mock import patch
        import grade_picks
        root = tempfile.mkdtemp()
        os.makedirs(os.path.join(root, "slate_nov29"))
        open(os.path.join(root, "slate_nov29", "ticket.json"), "w").close()
        won = dict(kind="prop", lg="nhl", label="A: 1+ Shots on Goal -2000", price="-2000", id="1")
        void = dict(kind="prop", lg="nba", label="Zion Williamson: 15+ Pts + Reb -4000", price="-4000", id="2")
        out = io.StringIO()
        with patch.object(grade_picks, "main", lambda p, get=None: ([won, void], ["won", "push"], {})), \
                redirect_stdout(out):
            F.main(["x", "--root", root, "--league", "nhl"])
        self.assertIn("1 settled prop legs, each once per day, from 1 saved tickets (nhl only); "
                      "1 void (did not play) left out", out.getvalue())

    def test_only_league(self):
        found = {("11-27", "nhl", "A"): (-2000, False, "1"), ("11-27", "nba", "B"): (-3000, True, "2")}
        self.assertEqual(list(F.only_league(found, "nhl")), [("11-27", "nhl", "A")])
        self.assertEqual(F.only_league(found, None), found)
        with self.assertRaises(SystemExit):
            F.only_league(found, "mlb")

    def test_matching_keeps_tagged_legs(self):
        a = dict(label="A: 2+ Assists -1800 -- caution: big favourite in this game (blowout minutes)")
        b = dict(label="B: 5+ Points -3000")
        got = F.matching([("11-28", [a, b], ["won", "lost"])], "Big Favourite")
        self.assertEqual(got, [("11-28", [a], ["won"])])
        self.assertEqual(F.matching([("11-28", [a], ["won"])], None), [("11-28", [a], ["won"])])
        c = dict(label="C: 1+ Receptions -1000")
        got = F.matching([("11-29", [a, b, c], ["won", "lost", "lost"])], ": 5+ Points|: 1+ Receptions")
        self.assertEqual(got, [("11-29", [b, c], ["lost", "lost"])])

    def test_filters_note(self):
        self.assertEqual(F.filters_note(None, None), "")
        self.assertEqual(F.filters_note("nhl", "big favourite"), ' (nhl only; labels with "big favourite")')

    def test_implied_and_day(self):
        self.assertAlmostEqual(F.implied("-1500"), 0.9375)
        self.assertAlmostEqual(F.implied("+150"), 0.4)
        self.assertEqual(F.day_of("work/slate_nov27"), "11-27")
        self.assertIsNone(F.day_of("work/strategy_lab"))



class ByNoteTest(unittest.TestCase):
    def test_notes_counted_once_per_day_worst_first(self):
        mk = lambda label, price="-500", kind="prop": dict(label=label, price=price, kind=kind, lg="nba")
        graded = [("11-28", [mk("A: 10+ Pts + Reb -- note: NBA Pts + Reb at -1000 or shorter won 39/52 (75%)"),
                             mk("B: 2+ Shots -- note: heavy NHL shots (see below)"),
                             mk("C: 5+ Rush -- note: early kickoff (before 3 PM ET) -- NFL props ran"),
                             mk("D: Over 210.5", kind="total")],
                   ["lost", "won", "won", "won"]),
                  ("11-28", [mk("A: 10+ Pts + Reb -- note: NBA Pts + Reb (see below)")], ["lost"]),
                  ("11-29", [mk("E: 8+ Pts + Reb -- note: NBA Pts + Reb (see below)"),
                             mk("F: 1+ Threes")], ["won", "lost"])]
        rows = {r[0]: r[1:3] for r in F.by_note(graded)}
        self.assertEqual(rows, {"NBA Pts + Reb": (1, 2), "heavy NHL shots": (1, 1), "early kickoff": (1, 1)})
        self.assertEqual(F.by_note(graded)[0][0], "NBA Pts + Reb")
        self.assertEqual(F.by_note([]), [])
        self.assertEqual(F.note_halves(graded, "heavy NHL shots"), "")            # one day only
        h = F.note_halves(graded, "NBA Pts + Reb")
        self.assertTrue(h.startswith("; halves 11-28..11-28 0/1 (z "), h)
        self.assertIn(", 11-29..11-29 1/1 (z ", h)
        self.assertEqual(F.unflagged(graded)[:2], (0, 1))                       # F: 1+ Threes lost; D is a total
        self.assertEqual(F.by_note(F.graded_league(graded, "nhl")), [])        # every leg here is nba
        self.assertEqual(F.graded_league(graded, None), graded)
        with self.assertRaises(SystemExit):
            F.graded_league(graded, "mlb")


class FinalCacheTest(unittest.TestCase):
    def test_keeps_finished_games_only(self):
        import tempfile
        d = tempfile.mkdtemp()
        calls = []
        done = {"header": {"competitions": [{"status": {"type": {"completed": True}}}]}}
        live = {"header": {"competitions": [{"status": {"type": {"completed": False}}}]}}
        src = {"u1": done, "u2": live}
        get = lambda u: calls.append(u) or src[u]
        f = F.final_cache(d, get)
        self.assertEqual(f("u1"), done)
        self.assertEqual(f("u1"), done)
        self.assertEqual(f("u2"), live)
        self.assertEqual(f("u2"), live)
        self.assertEqual(calls, ["u1", "u2", "u2"])      # the finished game read once, the live one each time
        self.assertEqual(F.final_cache(d, lambda u: None)("u1"), done)   # read back by a new run


class NotesTextTest(unittest.TestCase):
    def test_all_leagues_unless_asked(self):
        mk = lambda lg, label: dict(label=label, price="-500", kind="prop", lg=lg)
        graded = [("11-29", [mk("nba", "A: 10+ Points"), mk("nhl", "B: 1+ Shots -- note: heavy NHL shots (see below)"),
                             mk("nfl", "C: 5+ Rush")], ["won", "won", "lost"])]
        out = F.notes_text(graded)
        self.assertIn("heavy NHL shots: 1/1", out)
        self.assertIn("(no note, same tickets: 1/2 ", out)          # nba and nfl both counted
        nfl = F.notes_text(graded, "nfl")
        self.assertNotIn("heavy NHL shots", nfl)
        self.assertIn("(no note, same tickets: 0/1 ", nfl)


class ScriptTest(unittest.TestCase):
    def test_cashed(self):
        graded = [("12-01", [{}] * 3, ["won", "won", "push"]), ("12-02", [{}] * 2, ["won", "lost"]),
                  ("12-03", [{}] * 2, ["won", "open"])]
        self.assertEqual(F.cashed(graded), [("12-01", 2, 2, True), ("12-02", 1, 2, False)])
        self.assertEqual(F.TICKETS[True], ("ticket_script.json", "ticket_script_big.json",
                                           "ticket_script_pra.json", "ticket_script_core.json",
                                           "ticket_script_all.json", "ticket_script_game.json",
                                       "ticket_script_game_big.json", "ticket_script_game_all.json", "sgp_long.json", "ticket_script_night.json"))
        self.assertEqual(F.SCRIPT_NAMES["ticket_script_pra.json"], "script, Pts + Reb + Ast")

    def test_script_lines_name_each_ticket_and_its_payout(self):
        graded = [("12-01", [{"price": "+100"}, {"price": "+100"}, {"price": "-150"}], ["won", "lost", "push"]),
                  ("12-01", [{"price": "+100"}, {"price": "+100"}], ["won", "won"]),
                  ("12-02", [{"price": "+100"}], ["open"])]
        out = F.script_lines(graded, ["ticket_script.json", "ticket_script_big.json", "ticket_script.json"])
        self.assertEqual(out, ["  12-01 script: 1/2 legs, would have paid about 4x; missed: ?",
                               "  12-01 script, big: 2/2 legs, paid about 4x -- CASHED"])

    def test_slips_in_record_with_honest_payout(self):
        """Dec 15 audit D: the long-shot and night slips were never in the record."""
        self.assertIn("sgp_long.json", F.TICKETS[True])
        self.assertIn("ticket_script_night.json", F.TICKETS[True])
        graded = [("12-14", [{"price": "+100"}, {"price": "+100"}], ["won", "lost"])]
        out = F.script_lines(graded, ["sgp_long.json"])
        self.assertEqual(out[0][:60], "  12-14 long-shot slip: 1/2 legs, legs as separate bets abou")
        self.assertIn("same-game price is lower", out[0])

    def test_script_lines_say_how_the_game_scored(self):
        picks = [{"price": "+100", "id": "401", "lg": "nba"}, {"price": "+100", "id": "401", "lg": "nba"}]
        out = F.script_lines([("12-01", picks, ["won", "lost"])], ["ticket_script.json"],
                             lambda lg, eid: (231, 234.5) if (lg, eid) == ("nba", "401") else None)
        self.assertEqual(out, ["  12-01 script: 1/2 legs, would have paid about 4x, game went under by 3.5; missed: ?"])
        boom = lambda lg, eid: 1 / 0
        self.assertEqual(F.script_lines([("12-01", picks, ["won", "lost"])], ["ticket_script.json"], boom),
                         ["  12-01 script: 1/2 legs, would have paid about 4x; missed: ?"])

    def test_script_lines_name_the_missed_legs(self):
        picks = [{"price": "+100", "player": "Obi Toppin", "line_text": "15+", "market": "Points"},
                 {"price": "+100", "label": "Odd leg"}, {"price": "+100", "player": "A B"}]
        out = F.script_lines([("12-01", picks, ["lost", "lost", "won"])], ["ticket_script.json"])
        self.assertEqual(out, ["  12-01 script: 1/3 legs, would have paid about 8x; missed: Toppin 15+ Points, Odd leg"])

    def test_script_lines_name_a_missed_moneyline(self):
        """2026-12-16 audit B: the Dec 15 record read 'missed: moneyline' for NJ ML -250."""
        picks = [{"price": "-250", "kind": "ml", "team": "NJ", "label": "New Jersey Devils ML -250", "market": "moneyline"}]
        out = F.script_lines([("12-15", picks, ["lost"])], ["ticket_script.json"])
        self.assertTrue(out[0].endswith("; missed: New Jersey Devils ML -250"), out)

    def test_script_lines_survive_an_unreadable_price(self):
        out = F.script_lines([("12-01", [{"price": None}], ["lost"])], ["ticket_script.json"])
        self.assertEqual(out, ["  12-01 script: 0/1 legs; missed: ?"])

class LossLinesTest(unittest.TestCase):
    def test_each_lost_leg_once_with_its_tickets_and_a_tally(self):
        a = {"label": "Aaron Gordon: 5+ Points -4000 (87%) -- note: heavy NBA", "lg": "nba", "id": "1", "market": "Points"}
        b = {"label": "Sam Reinhart: 1+ Shots on Goal -2000", "lg": "nhl", "id": "2", "market": "Shots on Goal"}
        w = {"label": "Won leg", "lg": "nba", "id": "1", "market": "Points"}
        graded = [("12-02", [a, w], ["lost", "won"]), ("12-02", [a, b], ["lost", "lost"])]
        sc = lambda lg, eid: {"1": (222, 228.5), "2": (7, 5.5)}[eid]
        out = F.loss_lines(graded, ["ticket_safe.json", "ticket_script_core.json"], sc)
        self.assertEqual(out, ["2 lost legs:",
                               "  12-02 [safest + script, core 4] Aaron Gordon: 5+ Points -4000, game went under by 6.5",
                               "  12-02 [script, core 4] Sam Reinhart: 1+ Shots on Goal -2000, game went over by 1.5",
                               "by market: nba Points 1, nhl Shots on Goal 1",
                               "games those legs were in went: under 1, over 1"])
        self.assertEqual(F.loss_lines([("12-02", [w], ["won"])], ["ticket.json"]), ["no lost legs on the saved tickets"])


if __name__ == "__main__":
    unittest.main()
