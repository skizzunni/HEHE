import json
import os
import tempfile
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import prop_hits as H  # noqa: E402

LOG = {"names": ["goals", "points", "shotsTotal"],
       "events": {"1": {"gameDate": "2026-11-01T00:00Z"}, "2": {"gameDate": "2026-11-03T00:00Z"},
                  "3": {"gameDate": "2026-11-05T00:00Z"}},
       "seasonTypes": [{"displayName": "2026-27 Regular Season", "categories": [{"events": [
           {"eventId": "3", "stats": ["1", "2", "4"]}, {"eventId": "2", "stats": ["0", "0", "2"]},
           {"eventId": "1", "stats": ["0", "1", "3"]}]}]},
                       {"displayName": "2026 Preseason", "categories": [{"events": [{"eventId": "9", "stats": ["5", "5", "9"]}]}]}]}


class PropHits(unittest.TestCase):
    def test_values_newest_first_regular_season_only(self):
        self.assertEqual(H.values(LOG, "points"), [("2026-11-05", 2.0), ("2026-11-03", 0.0), ("2026-11-01", 1.0)])
        with self.assertRaises(KeyError):
            H.values(LOG, "rebounds")

    def test_combo_stat(self):
        self.assertEqual(H.values(LOG, "points+shotsTotal")[0], ("2026-11-05", 6.0))

    def test_ticket_mode(self):
        import json, tempfile
        def get(url):
            if "search" in url:
                return {"items": [{"id": "7", "displayName": "Quinn Hughes", "league": "nhl"}]}
            return LOG
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump([{"lg": "nhl", "kind": "prop", "player": "Quinn Hughes", "market": "Shots on Goal",
                        "line": 3.0, "price": "-150", "label": "Quinn Hughes: 3+ Shots -150"},
                       {"lg": "nhl", "kind": "ml", "label": "X ML"}], f)
        out = H.ticket(f.name, get)
        os.unlink(f.name)
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0].startswith("Quinn Hughes shotsTotal at least 3: season 2/3"))

    def test_shots_need_ten_points_of_room(self):
        def get(url):
            if "search" in url:
                return {"items": [{"id": "7", "displayName": "Quinn Hughes", "league": "nhl"}]}
            return LOG
        # shots 3+: 2 of 3 (67%) vs -150 (60%) is above the price but inside rule 18's 10 points
        self.assertIn("THIN", H.report("nhl", "Quinn Hughes", "shotsTotal", "3", "-150", get=get))
        self.assertNotIn("THIN", H.report("nhl", "Quinn Hughes", "shotsTotal", "3", "-120", get=get))

    def test_nba_assists_need_ten_points_of_room(self):
        log = dict(LOG, names=["goals", "assists", "shotsTotal"])
        def get(url):
            if "search" in url:
                return {"items": [{"id": "7", "displayName": "A Guard", "league": "nba"}]}
            return log
        # assists 2, 0, 1: 1+ is 2 of 3 (67%), above -150 (60%) but inside rule 27's 10 points
        self.assertIn("rule 27", H.report("nba", "A Guard", "assists", "1", "-150", get=get))
        self.assertNotIn("rule 27", H.report("nba", "A Guard", "assists", "1", "-120", get=get))
        self.assertNotIn("rule 27", H.report("nhl", "A Guard", "assists", "1", "-150", get=get))

    def test_nfl_receiving_yards_from_ticket(self):
        log = dict(LOG, names=["receptions", "receivingYards", "rushingYards"])
        def get(url):
            if "search" in url:
                return {"items": [{"id": "7", "displayName": "A Receiver", "league": "nfl"}]}
            return log
        # receiving yards 2, 0, 1 (newest first): 1+ is 2 of 3
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump([{"lg": "nfl", "kind": "prop", "player": "A Receiver", "market": "Receiving Yards",
                        "line": "1", "price": "-150", "label": "A Receiver: 1+ Receiving Yards -150"}], f)
        out = H.ticket(f.name, get)
        os.unlink(f.name)
        self.assertEqual(len(out), 1)
        self.assertIn("receivingYards at least 1: season 2/3", out[0])
        self.assertIn("rule 27", out[0])

    def test_nfl_anytime_td_sums_rushing_and_receiving(self):
        log = dict(LOG, names=["rushingTouchdowns", "receivingTouchdowns", "rushingYards"])
        def get(url):
            if "search" in url:
                return {"items": [{"id": "7", "displayName": "A Back", "league": "nfl"}]}
            return log
        # rushing TDs 1, 0, 0 + receiving TDs 2, 0, 1 (newest first): a TD in 2 of 3 games
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump([{"lg": "nfl", "kind": "prop", "player": "A Back", "market": "Anytime Touchdown Scorer",
                        "line": 1.0, "price": "-115", "label": "A Back: anytime TD -115"}], f)
        out = H.ticket(f.name, get)
        os.unlink(f.name)
        self.assertIn("rushingTouchdowns+receivingTouchdowns at least 1: season 2/3", out[0])

    def test_flagged_lines_gate_the_ticket(self):
        ok = "A points at least 1: season 3/3 (100%), last 10 3/3 (100%), avg 2.0; price -150 implies 60%"
        self.assertEqual(H.flagged([ok]), [])
        for bad in (ok + " -- SHORT: last 10 below the price", ok + " -- AVG ABOVE LINE: x",
                    "B: check failed (URLError)", "C: not found in ESPN nfl"):
            self.assertEqual(H.flagged([ok, bad]), [bad])

    def test_under_below_season_average_is_flagged(self):
        def get(url):
            if "search" in url:
                return {"items": [{"id": "7", "displayName": "Quinn Hughes", "league": "nhl"}]}
            return LOG
        # shots 4, 2, 3: average 3.0
        self.assertIn("AVG ABOVE LINE", H.report("nhl", "Quinn Hughes", "shotsTotal", "2.5", under=True, get=get))
        self.assertNotIn("AVG ABOVE LINE", H.report("nhl", "Quinn Hughes", "shotsTotal", "3.5", under=True, get=get))
        self.assertIn("AVG BELOW LINE", H.report("nhl", "Quinn Hughes", "shotsTotal", "3.5", get=get))
        self.assertNotIn("AVG BELOW LINE", H.report("nhl", "Quinn Hughes", "shotsTotal", "2.5", get=get))

    def test_nba_points_need_ten_points_of_room(self):
        def get(url):
            if "search" in url:
                return {"items": [{"id": "7", "displayName": "Joel Embiid", "league": "nba"}]}
            return LOG
        # points 1+: 2 of 3 (67%) vs -150 (60%): above the price but inside rule 24's 10 points
        self.assertIn("rule 24", H.report("nba", "Joel Embiid", "points", "1", "-150", get=get))
        self.assertNotIn("rule 24", H.report("nba", "Joel Embiid", "points", "1", "-120", get=get))

    def test_whole_line_is_at_least_half_line_is_over(self):
        self.assertEqual(H.hits([2, 0, 1], 1), (2, 3))          # 1+ point
        self.assertEqual(H.hits([4, 2, 3], 2.5), (2, 3))        # over 2.5 shots
        self.assertEqual(H.hits([4, 2, 3], 2.5, under=True), (1, 3))
        self.assertEqual(H.hits([2, 0, 1], 1, under=True), (1, 3))   # 0 points

    def test_threes_shot_model(self):
        log = {"names": [H.THREES], "events": {str(i): {"gameDate": f"2026-11-{10 + i}"} for i in range(10)},
               "seasonTypes": [{"displayName": "2026-27 Regular Season", "categories": [
                   {"events": [{"eventId": str(i), "stats": ["2-5"]} for i in range(10)]}]}]}
        # 40% on 5 attempts: P(2+) = 1 - .6^5 - 5(.4)(.6^4) = 0.66304
        self.assertAlmostEqual(H.attempt_model(log, "2"), 0.66304, places=4)
        self.assertIsNone(H.attempt_model({"names": ["points"]}, "2"))

    def test_floor_leg_without_price_still_gets_cushion_check(self):
        def get(url):
            return {"items": [{"id": "7", "displayName": "X", "league": "nfl"}]} if "search" in url else {}
        orig = H.values
        try:
            # 10 of 12 at 200+ (83%), the Dec 10 Jefferson shape
            H.values = lambda log, stat: [("d", 250.0)] * 10 + [("d", 150.0)] * 2
            self.assertNotIn("NO CUSHION", H.report("nfl", "X", "passingYards", 200, get=get))
            self.assertIn("NO CUSHION", H.report("nfl", "X", "passingYards", 200, get=get, floor=True))
            self.assertNotIn("STRICT FLOOR", H.report("nfl", "X", "passingYards", 200, get=get, floor=True))
            H.values = lambda log, stat: [("d", 250.0)] * 20
            self.assertIn("STRICT FLOOR", H.report("nfl", "X", "passingYards", 200, get=get, floor=True))
            H.values = lambda log, stat: [("d", 250.0)] * 9 + [("d", 199.0)] + [("d", 250.0)] * 10
            self.assertNotIn("STRICT FLOOR", H.report("nfl", "X", "passingYards", 200, get=get, floor=True))
        finally:
            H.values = orig

    def test_send_lines(self):
        lines = ["Tyrese Maxey points at least 15: season 23/24 (96%), last 10 9/10 (90%), avg 24.5; bad night 15",
                 "Austin Reaves points at least 15: season 18/18 (100%), last 10 10/10 (100%), avg 24.5; STRICT FLOOR (x)",
                 "X: not found in ESPN nba"]
        self.assertEqual(H.send_lines(lines), [
            "Tyrese Maxey 15+ points: 23 of 24 this season, 9 of last 10",
            "Austin Reaves 15+ points: 18 of 18 this season, 10 of last 10 (strict floor)"])

    def test_whole_line_over_checks_the_average_too(self):
        def mk(_):
            def get(url):
                return {"items": [{"id": "7", "displayName": "X", "league": "nba"}]} if "search" in url else {}
            return get
        orig = H.values
        try:
            H.values = lambda log, stat: [("d", 23.0)] * 10
            self.assertIn("AVG BELOW LINE", H.report("nba", "X", "points", 25, get=mk(0)))
            H.values = lambda log, stat: [("d", 24.6)] * 10
            self.assertNotIn("AVG BELOW LINE", H.report("nba", "X", "points", 25, get=mk(0)))   # 24.6 > 24.5
            self.assertIn("AVG BELOW LINE", H.report("nba", "X", "points", 25.5, get=mk(0)))
        finally:
            H.values = orig

    def test_threes_without_model_room_is_flagged(self):
        """build check (e): VanVleet 2+ -330, model 77% vs 77% implied, lost."""
        log = {"names": [H.THREES], "events": {str(i): {"gameDate": f"2026-11-{10 + i}"} for i in range(10)},
               "seasonTypes": [{"displayName": "2026-27 Regular Season", "categories": [
                   {"events": [{"eventId": str(i), "stats": ["2-5"]} for i in range(10)]}]}]}
        get = lambda url: {"items": [{"id": "7", "displayName": "X", "league": "nba"}]} if "search" in url else log  # noqa: E731
        no_room = H.report("nba", "X", H.THREES, 2, "-250", get=get)      # model 66% vs 71% implied
        self.assertIn("NO MODEL ROOM", no_room)
        self.assertTrue(H.flagged([no_room]))
        room = H.report("nba", "X", H.THREES, 2, "-150", get=get)         # model 66% vs 60% implied
        self.assertIn("shot model 66%", room)
        self.assertNotIn("NO MODEL ROOM", room)

    def test_report(self):
        def get(url):
            if "search" in url:
                return {"items": [{"id": "7", "displayName": "Quinn Hughes", "league": "nhl"}]}
            self.assertIn("/athletes/7/gamelog", url)
            return LOG
        s = H.report("nhl", "Quinn Hughes", "points", "1", "-210", get=get)
        self.assertEqual(s, "Quinn Hughes points at least 1: season 2/3 (67%), last 10 2/3 (67%), avg 1.0; price -210 implies 68% -- SHORT: last 10 below the price"
                            " -- SMALL SAMPLE: 3 games in his log, a check needs 8+ (LESSONS rule 29)")
        self.assertNotIn("SHORT", H.report("nhl", "Quinn Hughes", "points", "1", "-150", get=get))

    def test_small_sample_flags_a_short_log_only(self):
        """rule 29: McCarthy's 7/7 at -265 was no check; 8+ games is."""
        def mk(n):
            return lambda url: ({"items": [{"id": "7", "displayName": "Quinn Hughes", "league": "nhl"}]}
                                if "search" in url else LOG)
        s = H.report("nhl", "Quinn Hughes", "points", "1", "-150", get=mk(3))
        self.assertIn("SMALL SAMPLE: 3 games", s)
        self.assertTrue(H.flagged([s]))
        self.assertNotIn("SMALL SAMPLE", H.report("nhl", "Quinn Hughes", "points", "1", get=mk(3)))
        orig = H.values
        try:
            H.values = lambda log, stat: [("d", 2)] * 8
            self.assertNotIn("SMALL SAMPLE", H.report("nhl", "Quinn Hughes", "points", "1", "-150", get=mk(8)))
        finally:
            H.values = orig


class UnderRoomNoteTest(unittest.TestCase):
    """Dec 16 audit E: an under with last 10 within 10 points of its price gets a note, never a flag."""

    def test_note_not_flag(self):
        get = lambda url: ({"items": [{"id": "7", "displayName": "Sidy Cissoko", "league": "nba"}]}
                           if "search" in url else LOG)
        orig = H.values
        try:
            H.values = lambda log, stat: [("d", v) for v in [5, 6, 7, 9, 10, 4, 12, 3, 8, 11] + [5] * 15]
            s = H.report("nba", "Sidy Cissoko", "points", 8.5, "-136", under=True, get=get)   # 6/10 vs 58%
            self.assertIn("an under within 10 points of its price", s)
            self.assertFalse(H.flagged([s]))
            wide = H.report("nba", "Sidy Cissoko", "points", 8.5, "+120", under=True, get=get)  # 6/10 vs 45%
            self.assertNotIn("within 10 points", wide)
            over = H.report("nba", "Sidy Cissoko", "points", 8.5, "-136", get=get)
            self.assertNotIn("an under within", over)
        finally:
            H.values = orig


class CushionTest(unittest.TestCase):
    """Dec 8 cushion rule: an over needs its line at or below the 2nd-lowest of the last 10 and a 90%+ season."""

    def run_with(self, vals, line, price="-250"):
        get = lambda url: ({"items": [{"id": "7", "displayName": "Kyle Connor", "league": "nhl"}]}
                           if "search" in url else LOG)
        orig = H.values
        try:
            H.values = lambda log, stat: [("d", v) for v in vals]
            return H.report("nhl", "Kyle Connor", "shotsTotal", line, price, get=get)
        finally:
            H.values = orig

    def test_line_under_bad_night_passes(self):
        s = self.run_with([3, 4, 2, 5, 3, 2, 4, 3, 6, 4, 3, 2], "1.5")       # 2nd-lowest 2, season 12/12
        self.assertIn("bad night (2nd-lowest of last 10) 2", s)
        self.assertNotIn("NO CUSHION", s)

    def test_line_above_bad_night_is_flagged(self):
        s = self.run_with([3, 4, 1, 5, 3, 1, 4, 3, 6, 4, 3, 3], "1.5")       # 2nd-lowest 1 < 2
        self.assertIn("NO CUSHION", s)
        self.assertTrue(H.flagged([s]))

    def test_thin_season_is_flagged_even_with_good_last_10(self):
        # last 10 all 2+, but 3 misses earlier: season 10/13 = 77% (the Tkachuk trap)
        s = self.run_with([2, 3, 2, 4, 2, 3, 2, 2, 3, 2, 0, 1, 0], "1.5")
        self.assertIn("NO CUSHION", s)
        self.assertIn("77%", s)

    def test_whole_number_line_and_unpriced_or_under_skip(self):
        self.assertNotIn("NO CUSHION", self.run_with([2] * 12, "2"))         # "2+" needs 2: passes
        self.assertIn("NO CUSHION", self.run_with([2] * 12, "3"))
        self.assertNotIn("bad night", self.run_with([0] * 12, "1.5", price=None))

    def test_line_on_bad_night_is_at_the_edge(self):
        # Dec 13 audit (Maxey 4+): lowest 1, 2nd-lowest exactly the line -> caution, not a block
        s = self.run_with([3, 4, 2, 5, 3, 1, 4, 3, 6, 4, 3, 2, 3, 3, 4, 3, 2, 5, 4, 3], "1.5")
        self.assertIn("AT THE EDGE", s)
        self.assertNotIn("NO CUSHION", s)
        self.assertFalse(H.flagged([s]))
        self.assertNotIn("AT THE EDGE", self.run_with([3] * 12, "1.5"))   # room to spare


class UnderLabelTest(unittest.TestCase):
    """Dec 8: candidates.py labels an under "Derrick White: u2.5 Threes Made -188" with no "under" word;
    the send check read it as an over and failed it on over checks."""

    def test_is_under(self):
        self.assertTrue(H.is_under({"label": "Derrick White: u2.5 Threes Made -188"}))
        self.assertTrue(H.is_under({"label": "X", "line_text": "u3.5"}))
        self.assertTrue(H.is_under({"label": "Tatum Under 30.5 Points"}))
        self.assertFalse(H.is_under({"label": "Jalen Johnson: 6+ Rebounds -300", "line_text": "6+"}))


class LabelOnlyTest(unittest.TestCase):
    """Dec 10: label-only prop legs were skipped and the gate said every prop cleared."""

    def test_from_label(self):
        self.assertEqual(H.from_label(dict(lg="nba", label="Tyrese Maxey: 15+ Points")),
                         ("Tyrese Maxey", "Points", "15"))
        self.assertEqual(H.from_label(dict(lg="nfl", label="Hunter Henry: 20+ receiving yards -150 (80%)")),
                         ("Hunter Henry", "Receiving Yards", "20"))
        self.assertEqual(H.from_label(dict(lg="nba", label="Philadelphia 76ers ML -194")), (None, None, None))

    def test_unreadable_prop_is_flagged_not_skipped(self):
        import json, tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump([dict(lg="nba", kind="prop", label="Somebody scores a lot"),
                       dict(lg="nba", kind="ml", label="Philadelphia 76ers ML -194")], f)
        out = H.ticket(f.name, get=lambda u: {})
        self.assertEqual(len(out), 1)
        self.assertEqual(H.flagged(out), out)


class TdRateTest(unittest.TestCase):
    """Dec 13: anytime-TD scorers whose season TD rate sat under the price ran short both halves."""

    def run_with(self, vals, price):
        get = lambda url: ({"items": [{"id": "7", "displayName": "Some Back", "league": "nfl"}]}
                           if "search" in url else LOG)
        orig = H.values
        try:
            H.values = lambda log, stat: [("d", v) for v in vals]
            return H.report("nfl", "Some Back", "rushingTouchdowns+receivingTouchdowns", "0.5", price, get=get)
        finally:
            H.values = orig

    def test_flags_rate_under_price(self):
        s = self.run_with([1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0], "-150")     # 5/12 = 42% vs 60%
        self.assertIn("TD RATE UNDER PRICE", s)
        self.assertTrue(H.flagged([s]))

    def test_rate_over_price_and_long_prices_pass(self):
        self.assertNotIn("TD RATE", self.run_with([1] * 11 + [0], "-150"))
        self.assertNotIn("TD RATE", self.run_with([1, 0, 0, 0] * 3, "+250"))  # under 40% implied: not studied



class LegsOfTest(unittest.TestCase):
    """Dec 14 build: a ticket saved as {"legs": [...]} crashed prop_hits / send_gate."""

    def test_both_shapes(self):
        legs = [dict(label="x", kind="ml")]
        self.assertEqual(H.legs_of(legs), legs)
        self.assertEqual(H.legs_of({"legs": legs}), legs)

    def test_ticket_reads_wrapped_file(self):
        d = tempfile.mkdtemp()
        f = os.path.join(d, "t.json")
        json.dump({"legs": [dict(label="Jacksonville Jaguars ML -275", lg="nfl", kind="ml", team="JAX")]}, open(f, "w"))
        self.assertEqual(H.ticket(f, get=lambda u: {}), [])


class QbCameoTest(unittest.TestCase):
    """Dec 14 MNF: Rudolph u184.5 'cleared' 7 of 8 on backup games with 0-2 yards; he threw 286 in his start."""

    def test_cameo_games_left_out(self):
        log = {"names": ["passingAttempts", "passingYards"],
               "events": {str(i): {"gameDate": f"2026-11-0{i}T00:00Z"} for i in range(1, 5)},
               "seasonTypes": [{"displayName": "2026 Regular Season", "categories": [{"events": [
                   {"eventId": "4", "stats": ["29", "286"]}, {"eventId": "3", "stats": ["2", "0"]},
                   {"eventId": "2", "stats": ["0", "0"]}, {"eventId": "1", "stats": ["1", "2"]}]}]}]}

        def get(url):
            if "search" in url:
                return {"items": [{"id": "7", "displayName": "Mason Rudolph", "league": "nfl"}]}
            return log
        r = H.report("nfl", "Mason Rudolph", "passingYards", "184.5", "-113", under=True, get=get)
        self.assertIn("season 0/1", r)
        self.assertIn("3 cameo games left out", r)


class LastTwoOverTest(unittest.TestCase):
    """Dec 14 MNF: Meyers u4.5 catches, season 8/12 under, last two games 9 and 6."""

    def test_note_not_flag(self):
        log = {"names": ["receptions"],
               "events": {str(i): {"gameDate": f"2026-11-0{i}T00:00Z"} for i in range(1, 5)},
               "seasonTypes": [{"displayName": "2026 Regular Season", "categories": [{"events": [
                   {"eventId": "4", "stats": ["9"]}, {"eventId": "3", "stats": ["6"]},
                   {"eventId": "2", "stats": ["3"]}, {"eventId": "1", "stats": ["2"]}]}]}]}

        def get(url):
            if "search" in url:
                return {"items": [{"id": "7", "displayName": "Jakobi Meyers", "league": "nfl"}]}
            return log
        r = H.report("nfl", "Jakobi Meyers", "receptions", "4.5", "+124", under=True, get=get)
        self.assertIn("last 2 games both went over this line -- 9, 6", r)

if __name__ == "__main__":
    unittest.main()
