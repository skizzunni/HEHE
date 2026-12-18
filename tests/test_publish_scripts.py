import datetime as dt
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import publish_scripts as P  # noqa: E402


class PublishScriptsTest(unittest.TestCase):
    def test_sgp_slip_is_posted_and_linked(self):
        # rule 45 (Dec 11 night): the big-payout same-game slip goes up next to the ticket, with its own link
        import gambly_link as G
        self.assertEqual(P.ORDER[:2], ("ticket_script.json", "sgp_long.json"))
        self.assertIn("long shot", P.NAMES["sgp_long.json"])
        self.assertIn("sgp_long.json", G.TICKETS)

    def test_sgp_rebuild_replaces_the_first_slip(self):
        d = tempfile.mkdtemp()
        for n in ("ticket_script.json", "sgp_long.json", "sgp_long_v2.json"):
            open(os.path.join(d, n), "w").write("[]")
        self.assertEqual(P.current(d), ["ticket_script.json", "sgp_long_v2.json"])

    def test_sgp_read_by_one_script_rule_not_ticket_rules(self):
        d = tempfile.mkdtemp()
        leg = {"lg": "nba", "id": "9", "kind": "prop", "team": "PHI", "market": "Points", "side": "under", "line": "22.5"}
        legs = [dict(leg, label="A: Under 22.5 Points -130", player="A", price="-130"),
                dict(leg, label="B: Under 9.5 Points -112", player="B", price="-112"),
                dict(leg, label="C: Under 1.5 Threes Made -225", player="C", price="-225")]
        json.dump(legs, open(os.path.join(d, "sgp_long.json"), "w"))
        self.assertNotIn("sgp_long.json", P.blocked(d))

    def test_saved_tickets_posted_unchanged_with_game_payout_and_record(self):
        d = tempfile.mkdtemp()
        folder = os.path.join(d, "slate_dec02")
        os.makedirs(folder)
        legs = [{"label": "Luka Doncic: 30+ Points -215", "price": "-215", "lg": "nba", "id": "9"},
                {"label": "Zion Williamson: 20+ Points +100", "price": "+100", "lg": "nba", "id": "9"}]
        json.dump(legs, open(os.path.join(folder, "ticket_script.json"), "w"))
        summary = {"header": {"competitions": [{"competitors": [
            {"homeAway": "home", "team": {"abbreviation": "NO"}},
            {"homeAway": "away", "team": {"abbreviation": "LAL"}}]}]}}
        out = P.build(folder, get=lambda u: summary,
                      run=lambda: "x\nscript tickets cashed: 0 of 2 settled\n  12-01 script: 2/6 legs\n",
                      now=dt.datetime(2026, 12, 3, 4, 0, tzinfo=dt.timezone.utc),
                      grade=lambda p: (None, ["won", "lost"], None),
                      note=lambda p: " -- had 14 in 32 min (final: LAL 129, NO 123)",
                      prices=lambda L: None,
                      status=lambda n: "Questionable" if n == "Zion Williamson" else None,
                      losses=lambda: "71 lost legs:\n  11-24 x\nby market: nhl Shots on Goal 17\ngames those legs were in went: under 49, over 22\n")
        self.assertEqual(out["day"], "12-02")
        self.assertEqual(out["built"], "2026-12-03 04:00 UTC")
        self.assertEqual(out["tickets"], [])          # Dec 7, user: a lost ticket comes off the site
        t = P.ticket("ticket_script.json", legs, lambda u: summary, ["won", "lost"], ["had 14 in 32 min"] * 2)
        self.assertEqual((t["name"], t["game"], t["pays"]), ("Script ticket", "LAL @ NO", "2.9"))
        self.assertEqual(t["legs"][0], {"label": "Luka Doncic: 30+ Points", "price": "-215", "result": "won",
                                        "note": "had 14 in 32 min"})
        self.assertEqual((t["legs"][1]["result"], t["result"]), ("lost", "lost"))
        self.assertEqual(t["legs"][1]["note"], "had 14 in 32 min -- short by 6")
        self.assertEqual(out["misses"], ["71 lost legs:", "by market: nhl Shots on Goal 17",
                                         "games those legs were in went: under 49, over 22",
                                         "Script legs lost: 1 -- by 1-2: 0, by 3-5: 0, by 6+: 1"])
        self.assertEqual(out["record"], ["script tickets cashed: 0 of 2 settled", "12-01 script: 2/6 legs"])
        self.assertEqual(out["injuries"], ["Zion Williamson: Questionable"])
        self.assertIsNone(P.injury_check([], status=lambda n: 1 / 0) if False else P.injury_check([{"legs": [{"label": "A: 1+ X"}]}], status=lambda n: 1 / 0))
        self.assertEqual(P.injury_check([{"legs": [{"label": "A: 1+ X"}]}], status=lambda n: None), [])

    def test_last_check_read_from_the_saved_brief(self):
        d = tempfile.mkdtemp()
        self.assertIsNone(P.last_check(d))
        open(os.path.join(d, "brief_1850.txt"), "w").write(
            "Pre-game brief, 2026-12-03 (as of 06:45 PM ET)\n\n[ticket_safe.json]\n35 of 35 legs stay.\n"
            "[ticket_script.json]\n  KEEP x\n9 of 9 legs stay.\n[ticket_script_all.json]\n3 of 4 legs stay.\n")
        self.assertEqual(P.last_check(d), {"at": "6:45 PM ET", "stay": [
            "Script ticket: 9 of 9 legs stay", "Script ticket, all games: 3 of 4 legs stay"]})
        open(os.path.join(d, "brief_1900.txt"), "w").write("garbled")
        self.assertIsNone(P.last_check(d))

    def test_live_leg_shows_its_stat_so_far(self):
        live = {"header": {"competitions": [{"status": {"type": {"state": "in"}}}]}}
        pre = {"header": {"competitions": [{"status": {"type": {"state": "pre"}}}]}}
        self.assertEqual(P.live_note(" -- had 112 in 2 quarters", live), "so far: had 112 in 2 quarters")
        self.assertEqual(P.live_note(" -- had 0", pre), "")
        self.assertEqual(P.live_note(" -- had 3", {}), "")
        self.assertEqual(P.live_note("", live), "")
        self.assertEqual(P.live_note("", live, prop=True), "so far: not in the box score yet")
        self.assertEqual(P.live_note("", pre, prop=True), "")
        t = P.ticket("ticket_script.json", [{"label": "A: 225+ Passing Yards", "price": "-190", "lg": "nfl", "id": "1"},
                                            {"label": "B: 40+ Receiving Yards", "price": "-150", "lg": "nfl", "id": "1"}],
                     get=lambda u: 1 / 0, why=["so far: had 112", ""])
        self.assertEqual([L["note"] for L in t["legs"]], ["so far: had 112 -- needs 113 more", ""])
        t = P.ticket("ticket_script.json", [{"label": "A: 40+ Receiving Yards", "price": "-150", "lg": "nfl", "id": "1"},
                                            {"label": "B: anytime TD", "price": "-130", "lg": "nfl", "id": "1"},
                                            {"label": "C: 30+ Receiving Yards", "price": "-150", "lg": "nfl", "id": "1"}],
                     get=lambda u: 1 / 0, why=["so far: had 52", "so far: had 0", "so far: not in the box score yet"])
        self.assertEqual([L["note"] for L in t["legs"]], ["so far: had 52 -- line reached",
                                                         "so far: had 0", "so far: not in the box score yet"])
        self.assertEqual(t["result"], "open")
        t = P.ticket("ticket_script.json", [{"label": "B: anytime TD", "price": "-130", "lg": "nfl", "id": "1"}],
                     get=lambda u: 1 / 0, why=["so far: had 1"])
        self.assertEqual(t["legs"][0]["note"], "so far: had 1 -- scored, this leg is in")

    def test_why_line_kept(self):
        legs = [{"label": "New York Islanders moneyline -180", "price": "-180", "lg": "nhl", "id": "1", "kind": "ml",
                 "team": "NYI", "why": "SJ lost 10-3 last night and plays again tonight"},
                {"label": "B: 20+ Points", "price": "-150", "lg": "nba", "id": "2"}]
        t = P.ticket("ticket_script.json", legs, get=lambda u: 1 / 0)
        self.assertEqual(t["legs"][0]["why"], "SJ lost 10-3 last night and plays again tonight")
        self.assertNotIn("why", t["legs"][1])
        legs[0]["fd"], legs[1]["fd"] = "736.123:456", "javascript:alert(1)"
        t = P.ticket("ticket_script.json", legs, get=lambda u: 1 / 0)
        self.assertEqual(t["legs"][0]["fd"], "736.123:456")
        self.assertNotIn("fd", t["legs"][1])

    def test_legs_per_team_split(self):
        legs = [{"label": "A: 225+ Passing Yards", "price": "-190", "lg": "nfl", "id": "1", "team": "KC"},
                {"label": "B: 200+ Passing Yards", "price": "-170", "lg": "nfl", "id": "1", "team": "LAR"},
                {"label": "C: 40+ Receiving Yards", "price": "-150", "lg": "nfl", "id": "1", "team": "LAR"}]
        self.assertEqual(P.ticket("ticket_script.json", legs, get=lambda u: 1 / 0)["split"], "LAR 2, KC 1")
        self.assertNotIn("split", P.ticket("ticket_script.json", [dict(L, team="") for L in legs], get=lambda u: 1 / 0))

    def test_price_move_direction(self):
        self.assertEqual(P.moved("-130", "-150"), "shorter")
        self.assertEqual(P.moved("-130", "-110"), "longer")
        self.assertEqual(P.moved("+120", "-105"), "shorter")
        self.assertEqual(P.moved("-110", "+100"), "longer")
        self.assertEqual(P.moved("-110", "-110"), "")
        self.assertEqual(P.moved("?", "-110"), "")
        self.assertEqual(P.moved("+0", "-110"), "")

    def test_start_time_kept_for_countdown(self):
        summary = {"header": {"competitions": [{"date": "2026-12-04T01:15Z", "competitors": [
            {"homeAway": "home", "team": {"abbreviation": "LAR"}},
            {"homeAway": "away", "team": {"abbreviation": "KC"}}]}]}}
        self.assertEqual(P.game_info("nfl", "1", get=lambda u: summary),
                         ("KC @ LAR, Thu 8:15 PM ET", "2026-12-04T01:15Z"))
        t = P.ticket("ticket_script.json", [{"label": "A: 1+ X", "price": "-110", "lg": "nfl", "id": "1"}],
                     get=lambda u: summary)
        self.assertEqual(t["starts"], "2026-12-04T01:15Z")
        self.assertNotIn("starts", P.ticket("ticket_script.json", [{"label": "A: 1+ X", "price": "-110",
                                                                    "lg": "nfl", "id": "1"}], get=lambda u: 1 / 0))
        self.assertEqual(P.game_info("nba", "1", get=lambda u: 1 / 0), ("", ""))

    def test_unreadable_game_and_record_never_sink_it(self):
        self.assertEqual(P.game_name("nba", "1", get=lambda u: 1 / 0), "")
        self.assertEqual(P.kickoff("2026-12-04T01:15Z"), ", Thu 8:15 PM ET")
        self.assertEqual(P.kickoff("2026-12-04T00:00Z"), ", Thu 7:00 PM ET")
        self.assertEqual(P.kickoff(None), "")
        self.assertEqual(P.record(run=lambda: 1 / 0), [])
        self.assertEqual(P.results("x", grade=lambda p: 1 / 0), [])
        self.assertEqual(P.misses(run=lambda: 1 / 0), [])
        self.assertEqual(P.notes("x", note=lambda p: 1 / 0), [])
        # an open leg carries no note even if one was read
        self.assertEqual(P.ticket("t", [{"label": "A: 1+ X -200", "price": "-200"}], res=["open"], why=["had 0"])["legs"][0]["note"], "")
        self.assertEqual(P.ticket("ticket_script.json", [{"label": "A: 1+ X -200", "price": "-200"}], res=["won"])["result"], "cashed")


class PublishGateTest(unittest.TestCase):
    def test_rule_breaking_ticket_is_not_published(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            leg = {"label": "Mark Scheifele: 2+ Shots on Goal -250", "kind": "prop", "lg": "nhl", "id": "9",
                   "market": "Shots on Goal", "line_text": "2+", "price": "-250", "player": "Mark Scheifele"}
            json.dump([leg], open(os.path.join(d, "ticket_script.json"), "w"))
            out = os.path.join(d, "scripts.json")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertIsNone(P.main(["publish_scripts.py", d, "--out", out]))
            self.assertFalse(os.path.exists(out))
            self.assertIn("rule 31", buf.getvalue())
            self.assertIn("NOT published", buf.getvalue())
            self.assertEqual(P.blocked(d)["ticket_script.json"][0][:7], "rule 31")

    def test_user_asked_ticket_not_blocked(self):
        """Dec 14: the night slip the user asked for (4 NBA legs, rule 49) blocked the whole folder."""
        with tempfile.TemporaryDirectory() as d:
            legs = [{"label": f"Team{i} ML -150", "lg": "nba", "kind": "ml", "team": f"T{i}", "price": "-150",
                     "id": str(i), "why": "x"} for i in range(4)]
            json.dump(legs, open(os.path.join(d, "ticket_script_night.json"), "w"))
            self.assertIn("ticket_script_night.json", P.blocked(d))
            open(os.path.join(d, "ticket_script_night.json.asked"), "w").write("user, Dec 14")
            self.assertNotIn("ticket_script_night.json", P.blocked(d))


class CurrentVersionTest(unittest.TestCase):
    def test_only_the_newest_version_of_each_ticket(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("ticket_script_1pm.json", "ticket_script_1pm_v2.json", "ticket_script_v2.json",
                      "ticket_script_v5.json", "ticket_script_v4.json.rejected", "ticket_script_4pm.json",
                      "ticket_script_big_v6.json", "ticket.json"):
                open(os.path.join(d, n), "w").write("[]")
            self.assertEqual(P.current(d), ["ticket_script_1pm_v2.json", "ticket_script_4pm.json",
                                            "ticket_script_big_v6.json", "ticket_script_v5.json"])

    def test_names_a_later_rebuild(self):
        self.assertEqual(P.name_of("ticket_script_v5.json"), "Script ticket, rebuilt (v5)")
        self.assertEqual(P.name_of("ticket_script_1pm_v2.json"), "Window ticket, 1 PM NFL, rebuilt")


class SizeNoteTest(unittest.TestCase):
    def test_no_size_label(self):
        """rule 30 (Dec 6, user): the leg count is his call"""
        self.assertEqual(P.size_note(18), "")


class PriceNowTest(unittest.TestCase):
    def test_open_ticket_shows_moved_prices_and_payout_now(self):
        legs = [{"label": "A: 225+ Passing Yards -188", "price": "-188", "player": "A", "market": "Passing Yards", "line_text": "225+", "id": "9"},
                {"label": "B: 40+ Receiving Yards -150", "price": "-150", "player": "B", "market": "Receiving Yards", "line_text": "40+", "id": "9"}]
        now = P.current_prices("2026-12-03", get_games=lambda: {"9": {"props": [
            {"name": "A", "market": "Passing Yards", "line": "225+", "price": "-192"},
            {"name": "B", "market": "Receiving Yards", "line": "40+", "price": "-150"}]}})
        t = P.ticket("ticket_script.json", legs, get=lambda u: 1 / 0, now=now)
        self.assertEqual([L["now"] for L in t["legs"]], ["-192", ""])
        self.assertTrue(float(t["pays_now"]) < float(t["pays"]))
        # a settled ticket keeps its saved prices
        self.assertNotIn("now", P.ticket("t", legs, get=lambda u: 1 / 0, res=["won", "lost"], now=now)["legs"][0])
        # a line no longer posted: no 'now' at all
        gone = P.current_prices("x", get_games=lambda: {"9": {"props": []}})
        self.assertNotIn("pays_now", P.ticket("t", legs, get=lambda u: 1 / 0, now=gone))


class CleanLabelTest(unittest.TestCase):
    def test_price_and_chance_are_cut_from_the_label(self):
        self.assertEqual(P.clean_label({"label": "Kenneth Walker III: anytime TD -130 (46%)", "price": "-130"}),
                         "Kenneth Walker III: anytime TD")
        self.assertEqual(P.clean_label({"label": "Josh Downs: 30+ Receiving Yards -180", "price": "-180"}),
                         "Josh Downs: 30+ Receiving Yards")
        self.assertEqual(P.clean_label({"label": "Mahomes: 250+ Passing Yards +100", "price": "+100"}),
                         "Mahomes: 250+ Passing Yards")
        self.assertEqual(P.clean_label({"label": "A: 1+ X"}), "A: 1+ X")


class ShortByTest(unittest.TestCase):
    def test_gap_only_for_a_real_miss_with_both_numbers(self):
        self.assertEqual(P.short_by("Austin Reaves: 20+ Points", "had 19 in 38 min"), 1)
        self.assertEqual(P.short_by("Josh Downs: 30+ Receiving Yards", "had 22.0"), 8)
        self.assertIsNone(P.short_by("Blake Corum: anytime TD", "had 0"))
        self.assertIsNone(P.short_by("A: 20+ Points", "did not play: void"))
        self.assertIsNone(P.short_by("A: 20+ Points", "had 25"))


class CommittedScriptsTest(unittest.TestCase):
    """The committed data/scripts.json is what the Scripts tab reads: a bad
    hand edit or a half-written file would blank the tab (2026-12-03: the
    user asked "where is the script posted"). Check the shape the page uses."""
    def test_page_shows_the_record_when_every_ticket_lost(self):
        """Dec 16: with no ticket left on the tab the page returned before the record (Dec 15 lost both)."""
        page = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "board.html")).read()
        i = page.index("if(SCRERR !== null || !(SCR.tickets || []).length){")
        self.assertIn("scrRecord(SCR)", page[i:page.index("return;", i)])

    def test_committed_file_has_the_shape_the_page_reads(self):
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "scripts.json")
        if not os.path.exists(path):
            self.skipTest("no scripts posted yet")
        d = json.load(open(path))
        self.assertRegex(d["day"], r"^\d\d-\d\d$")
        self.assertRegex(d["built"], r"^\d{4}-\d\d-\d\d \d\d:\d\d UTC$")
        if d.get("none"):   # a no-ticket day: no tickets, a plain reason (rule 35)
            self.assertEqual(d["tickets"], [])
            self.assertIsInstance(d["none"], str)
        elif not d["tickets"]:   # every ticket settled lost (they come off, Dec 7): the record must say how
            self.assertTrue(any(str(x).startswith(d["day"]) for x in d["record"]), d["record"])
        for t in d["tickets"]:
            self.assertIn(t["result"], ("cashed", "lost", "open"))
            self.assertTrue(t["legs"])
            for L in t["legs"]:
                self.assertTrue(L["label"])
                self.assertIn(L["result"], ("", "won", "lost", "push", "open"))
                # optional fields the page reads: a moved price says which way it went
                self.assertIn(L.get("moved", ""), ("", "shorter", "longer"))
                if L.get("moved"):
                    self.assertTrue(L.get("now"))
                self.assertIsInstance(L.get("why", ""), str)   # the handicapped script's reason line
            if "starts" in t:                    # ESPN start, read by the countdown and last-check line
                self.assertRegex(t["starts"], r"^\d{4}-\d\d-\d\dT\d\d:\d\dZ$")
        self.assertIsInstance(d["record"], list)
        self.assertIsInstance(d["misses"], list)


class LiveTest(unittest.TestCase):
    """Dec 7, user: a leg settles as soon as it's decided, and a lost ticket comes off the site."""
    def _d(self):
        src = [{"label": "A: 20+ Points", "price": "-300", "lg": "nba", "id": "1", "kind": "prop"},
               {"label": "B: 10+ Points", "price": "-300", "lg": "nba", "id": "1", "kind": "prop"}]
        legs = [{"label": "A: 20+ Points", "price": "-300", "result": "", "note": "", "now": ""},
                {"label": "B: 10+ Points", "price": "-300", "result": "", "note": "", "now": ""}]
        return {"day": "12-07", "tickets": [{"name": "Script ticket", "legs": legs, "result": "open", "src": src},
                                            {"name": "Old", "legs": [], "result": "open"}]}

    def test_reached_leg_reads_won_and_ticket_stays(self):
        d = P.live(self._d(), lambda src: ["won", "open"], lambda p: "so far: had 22" if p["label"][0] == "A" else "")
        t = d["tickets"][0]
        self.assertEqual([L["result"] for L in t["legs"]], ["won", "open"])
        self.assertEqual(t["legs"][0]["note"], "so far: had 22 -- line reached, this leg is in")
        self.assertEqual(t["result"], "open")
        self.assertEqual(len(d["tickets"]), 2)          # a ticket without src is left alone
        self.assertRegex(d["graded"], r"^\d{4}-\d\d-\d\d \d\d:\d\d UTC$")

    def test_lost_ticket_comes_off(self):
        d = P.live(self._d(), lambda src: ["won", "lost"], lambda p: "")
        self.assertEqual([t["name"] for t in d["tickets"]], ["Old"])

    def test_under_past_its_line_is_lost_mid_game(self):
        import grade_picks as G
        live = {"header": {"competitions": [{"status": {"type": {"state": "in"}}}]}}
        orig = (G.final, G.grade, G.board_prop)
        try:
            G.final = lambda lg, gid, get, raw=False: ({}, False, live)
            G.grade = lambda p, s, done, d: "open"
            G.board_prop = lambda p, d: "lost"
            r = P.live_results([{"lg": "nba", "id": "1", "kind": "prop", "market": "Points", "line_text": "u20.5"},
                                {"lg": "nba", "id": "1", "kind": "prop", "market": "Points", "line_text": "20+"}],
                               get=lambda u: {})
        finally:
            G.final, G.grade, G.board_prop = orig
        self.assertEqual(r, ["lost", "open"])


class LivePrevTest(unittest.TestCase):
    """A failed ESPN read keeps the last build's settled legs; a ticket taken off stays off (same day only)."""
    def _d(self, day="12-07"):
        return LiveTest._d(LiveTest())

    def test_failed_read_keeps_settled_leg(self):
        prev = {"day": "12-07", "tickets": [{"name": "Script ticket", "legs": [{"label": "A: 20+ Points", "result": "won"},
                                                                         {"label": "B: 10+ Points", "result": ""}]}]}
        d = P.live(self._d(), lambda src: [None, None], lambda p: "", prev=prev)
        self.assertEqual([L["result"] for L in d["tickets"][0]["legs"]], ["won", "open"])

    def test_ticket_taken_off_stays_off(self):
        prev = {"day": "12-07", "tickets": [], "off": ["Script ticket"]}
        d = P.live(self._d(), lambda src: [None, None], lambda p: "", prev=prev)
        self.assertEqual([t["name"] for t in d["tickets"]], ["Old"])
        self.assertEqual(d["off"], ["Script ticket"])
        d = P.live(self._d(), lambda src: ["won", "lost"], lambda p: "")
        self.assertEqual(d["off"], ["Script ticket"])

    def test_unread_keeps_the_published_result(self):
        d = self._d()
        for L in d["tickets"][0]["legs"]:
            L["result"] = "won"                      # what publish_scripts baked into data/scripts.json
        d = P.live(d, lambda src: [None, None], lambda p: "", prev=None)
        self.assertEqual([L["result"] for L in d["tickets"][0]["legs"]], ["won", "won"])

    def test_empty_espn_read_is_unread_not_open(self):
        legs = [{"lg": "nba", "id": "1", "kind": "ml", "team": "SA", "label": "SA ML"}]
        self.assertEqual(P.live_results(legs, get=lambda u: None), [None])

    def test_yesterdays_copy_is_ignored(self):
        prev = {"day": "12-06", "tickets": [], "off": ["Script ticket"]}
        d = P.live(self._d(), lambda src: ["open", "open"], lambda p: "", prev=prev)
        self.assertEqual(len(d["tickets"]), 2)


class NoneDayTest(unittest.TestCase):
    def test_no_ticket_day_keeps_record(self):
        import datetime as dt, tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"day": "12-08", "record": [{"day": "12-08", "result": "won"}]}, f)
        d = P.none_day("work/slate_dec09", "No leg reached Strong.", f.name, now=dt.datetime(2026, 12, 9, 20, 55, tzinfo=dt.timezone.utc))
        os.unlink(f.name)
        self.assertEqual((d["day"], d["tickets"], d["none"]), ("12-09", [], "No leg reached Strong."))
        self.assertEqual(d["record"], [{"day": "12-08", "result": "won"}])


class NoneDayLiveTest(unittest.TestCase):
    def test_board_build_keeps_the_no_ticket_day(self):
        d = {"day": "12-09", "built": "x", "tickets": [], "none": "No leg reached Strong.", "record": []}
        out = P.live(dict(d), lambda src: [], lambda p: "", prev={"day": "12-08", "tickets": [{"name": "Old", "legs": []}]})
        self.assertEqual((out["none"], out["tickets"], out["day"]), ("No leg reached Strong.", [], "12-09"))


class UngradableTest(unittest.TestCase):
    def test_leg_without_grading_fields_is_named(self):
        ok = {"label": "A: 20+ Points", "lg": "nba", "id": "1", "kind": "prop", "player": "A", "market": "Points"}
        self.assertEqual(P.ungradable([ok]), [])
        self.assertEqual(P.ungradable([{"label": "B: 20+ Points", "lg": "nba", "kind": "prop", "player": "B"}]),
                         ["B: 20+ Points: missing id, market -- the site cannot grade it live"])
        self.assertEqual(P.ungradable([{"label": "NYI ML", "lg": "nhl", "id": "2", "kind": "ml"}]), [])


class GameStateTest(unittest.TestCase):
    def test_clock_and_score_on_live_note(self):
        live = {"header": {"competitions": [{"status": {"type": {"state": "in", "detail": "End of 3rd Quarter"}},
                                              "competitors": [{"team": {"abbreviation": "IND"}, "score": "113"},
                                                              {"team": {"abbreviation": "MIA"}, "score": "94"}]}]}}
        n = P.live_note(" -- had 16 in 26 min", live)
        self.assertEqual(n, "so far: had 16 in 26 min (End of 3rd Quarter, IND 113 - MIA 94)")
        self.assertEqual(P.short_by("D: 20+ Pts + Ast", n), 4)
        self.assertEqual(P.game_state({}), "")


class CushionNoteTest(unittest.TestCase):
    """Dec 8: each open prop over shows its bad night against the line on the Scripts tab."""

    def test_note(self):
        rep = lambda lg, name, stat, line, price=None: "x; bad night (2nd-lowest of last 10) 2"
        L = dict(kind="prop", lg="nhl", player="Kyle Connor", market="Shots on Goal", line=1.5, price="-250")
        self.assertEqual(P.cushion_note(L, rep), "bad night 2, line needs 2")
        bad = lambda *a, **k: "x; bad night (2nd-lowest of last 10) 1 -- NO CUSHION: ..."
        self.assertEqual(P.cushion_note(L, bad), "bad night 1, line needs 2 -- NO CUSHION")
        self.assertEqual(P.cushion_note(dict(L, line_text="U1.5"), rep), "")             # unders: no note
        self.assertEqual(P.cushion_note(dict(kind="ml", lg="nhl"), rep), "")
        boom = lambda *a, **k: (_ for _ in ()).throw(OSError("feed"))
        self.assertEqual(P.cushion_note(L, boom), "")


class WatchNoteTest(unittest.TestCase):
    SUMM = {"header": {"links": [{"href": "https://www.espn.com/nba/game?gameId=1"}],
                       "competitions": [{"broadcasts": [
                           {"type": {"shortName": "TV"}, "market": {"type": "Home"}, "media": {"shortName": "FDSN"}},
                           {"type": {"shortName": "Radio"}, "market": {"type": "National"}, "media": {"shortName": "SiriusXM"}},
                           {"type": {"shortName": "TV"}, "market": {"type": "National"}, "media": {"shortName": "ABC"}}]}]}}

    def test_national_first_no_radio_free_flag(self):
        w = P.watch_note({"lg": "nba", "id": "1"}, summary=self.SUMM)
        self.assertEqual(w["where"], "ABC \u00b7 FDSN")
        self.assertEqual(w["url"], "https://www.espn.com/nba/game?gameId=1")
        self.assertTrue(w["free"])

    def test_non_espn_link_dropped_and_no_id(self):
        s = {"header": {"links": [{"href": "https://example.com/x"}], "competitions": [{"broadcasts": [
            {"type": {"shortName": "Streaming"}, "market": {"type": "National"}, "media": {"shortName": "Prime Video"}}]}]}}
        w = P.watch_note({"lg": "nba", "id": "2"}, summary=s)
        self.assertEqual(w, {"where": "Prime Video"})
        self.assertIsNone(P.watch_note({"lg": "nba"}, summary=s))

    def test_fetch_error_is_none(self):
        def bad(lg, gid):
            raise OSError("down")
        self.assertIsNone(P.watch_note({"lg": "nba", "id": "3"}, fetch=bad))


class TdTicketListedTest(unittest.TestCase):
    def test_ticket_td_is_published(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "ticket_td8.json"), "w").write("[]")
            self.assertIn("ticket_td8.json", P.current(d))
        self.assertIn("Anytime TD", P.name_of("ticket_td8.json"))

    def test_td_ticket_is_not_held_to_the_script_rules(self):
        import tempfile
        leg = dict(label="Jaxon Smith-Njigba: anytime TD -120", id="1", lg="nfl", kind="prop", player="Jaxon Smith-Njigba",
                   stat="TD", market="Anytime Touchdown Scorer", line=1.0, line_text="1+", price="-120")
        with tempfile.TemporaryDirectory() as d:
            json.dump([leg], open(os.path.join(d, "ticket_td8.json"), "w"))
            self.assertEqual(P.blocked(d), {})


class MergeRecordTest(unittest.TestCase):
    """Dec 14 hourly: a container without work/slate_* must not wipe the published record."""

    def test_empty_run_keeps_prev_and_new_day_added(self):
        prev = ["script tickets cashed: 1 of 2 settled", "12-08 script: 4/4 legs, paid about 4x -- CASHED",
                "12-12 script: 3/4 legs, would have paid about 3x; missed: Maxey Assists"]
        self.assertEqual(P.merge_record(["script tickets cashed: 0 of 0 settled"], prev), prev)
        got = P.merge_record(["script tickets cashed: 0 of 1 settled", "12-13 script: 2/3 legs; missed: X"], prev)
        self.assertEqual(got[0], "script tickets cashed: 1 of 3 settled")
        self.assertEqual(got[-1], "12-13 script: 2/3 legs; missed: X")
        again = P.merge_record(["h", "12-12 script: 3/4 legs, regraded"], prev)
        self.assertEqual(again[2], "12-12 script: 3/4 legs, regraded")
        self.assertEqual(P.merge_record([], []), [])



class LegLogTest(unittest.TestCase):
    """2026-12-16 audit A: settled legs go to a durable log, lost ones included, re-runs replace."""

    def test_log_keeps_lost_legs_and_replaces_on_rerun(self):
        import tempfile
        d = tempfile.mkdtemp()
        legs = [dict(lg="nhl", id="1", kind="ml", team="NJ", label="New Jersey Devils ML -250", price="-250"),
                dict(lg="nhl", id="2", kind="ml", team="MIN", label="Minnesota Wild ML -192", price="-192")]
        json.dump(legs, open(os.path.join(d, "ticket_script.json"), "w"))
        log = os.path.join(d, "log.json")
        grade = lambda p: (None, ["lost", "won"])
        self.assertEqual(P.log_legs(d, "12-15", path=log, grade=grade), 2)
        self.assertEqual(P.log_legs(d, "12-15", path=log, grade=grade), 2)
        rows = json.load(open(log))
        self.assertEqual(len(rows), 2)                                   # replaced, not doubled
        self.assertEqual([r["result"] for r in rows], ["lost", "won"])
        self.assertEqual(rows[0]["team"], "NJ")
        self.assertEqual(P.log_legs(d, "12-15", path=log, grade=lambda p: (None, ["open", "open"])), 0)

    def test_leg_tally_in_the_header(self):
        import tempfile
        log = os.path.join(tempfile.mkdtemp(), "legs.json")
        json.dump([dict(day="12-14", result="won"), dict(day="12-15", result="lost"), dict(day="12-15", result="push")],
                  open(log, "w"))
        t = P.leg_tally(log)
        self.assertEqual(t, "; legs 1 of 2 won since 12-14")
        rec = P.merge_record(["h", "12-15 script: 1/2 legs"], [], t)
        self.assertEqual(rec[0], "script tickets cashed: 0 of 1 settled; legs 1 of 2 won since 12-14")
        self.assertEqual(P.leg_tally(log + ".none"), "")
        json.dump([dict(day="12-17", file="combo_c.json", result="won"),
                   dict(day="12-17", file="ticket_script.json", result="lost")], open(log, "w"))
        self.assertEqual(P.leg_tally(log), "; legs 1 of 2 won since 12-17 (slip C 1/1, ticket A 0/1)")



class SlipCPublishTest(unittest.TestCase):
    def test_combo_c_is_published_and_named(self):
        import tempfile
        d = tempfile.mkdtemp()
        for n in ("ticket_script.json", "combo_c.json"):
            with open(os.path.join(d, n), "w") as f:
                f.write("[]")
        self.assertIn("combo_c.json", P.current(d))
        self.assertIn("Slip C", P.name_of("combo_c.json"))

if __name__ == "__main__":
    unittest.main()
