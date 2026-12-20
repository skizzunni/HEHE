import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import grade_picks as G  # noqa: E402


class GradeTest(unittest.TestCase):
    S = {"MEM": 110.0, "CHA": 106.0}

    def test_spread_ml_totals(self):
        self.assertEqual(G.grade(dict(kind="spread", team="MEM", line=-2.5), self.S, True), "won")
        self.assertEqual(G.grade(dict(kind="spread", team="MEM", line=-4.0), self.S, True), "push")
        self.assertEqual(G.grade(dict(kind="spread", team="CHA", line=3.5), self.S, True), "lost")
        self.assertEqual(G.grade(dict(kind="ml", team="CHA"), self.S, True), "lost")
        self.assertEqual(G.grade(dict(kind="under", line=222.5), self.S, True), "won")
        self.assertEqual(G.grade(dict(kind="over", line=216.0), self.S, True), "push")
        self.assertEqual(G.grade(dict(kind="ml", team="MEM"), self.S, False), "open")

    def test_summary_units(self):
        picks = [dict(price=-116), dict(price=124), dict(price=-105), dict(price=-110)]
        s = G.summary(picks, ["won", "won", "lost", "open"])
        self.assertEqual((s["won"], s["lost"], s["open"]), (2, 1, 1))
        self.assertAlmostEqual(s["units"], round(100 / 116 + 1.24 - 1, 2))

    def test_final_from_espn_shape(self):
        page = {"header": {"competitions": [{"status": {"type": {"completed": True}}, "competitors": [
            {"team": {"abbreviation": "NJ"}, "score": "4"}, {"team": {"abbreviation": "CBJ"}, "score": "2"}]}]}}
        scores, done = G.final("nhl", "1", get=lambda u: page)
        self.assertEqual((scores, done), ({"NJ": 4.0, "CBJ": 2.0}, True))


class TeamTotalTest(unittest.TestCase):
    def test_team_under_and_over(self):
        sc = {"IU": 24, "UCLA": 13}
        self.assertEqual(G.grade({"kind": "team_under", "team": "IU", "line": 27.5}, sc, True), "won")
        self.assertEqual(G.grade({"kind": "team_over", "team": "IU", "line": 27.5}, sc, True), "lost")
        self.assertEqual(G.grade({"kind": "team_under", "team": "IU", "line": 27.5}, sc, False), "open")

    def test_under_prop_not_won_before_the_final(self):
        import unittest.mock as m
        pick = {"kind": "prop", "market": "Points", "line_text": "u25.5", "line": 25.5, "player": "X", "stat": "PTS"}
        with m.patch.object(G, "board_prop", lambda p, s: "won"):
            self.assertEqual(G.grade(pick, {"A": 1, "B": 2}, False, {}), "open")
            self.assertEqual(G.grade(pick, {"A": 1, "B": 2}, True, {}), "won")


class PostponedTest(unittest.TestCase):
    def test_postponed_game_settles_as_push(self):
        page = {"header": {"competitions": [{"status": {"type": {"completed": False, "name": "STATUS_POSTPONED"}},
                                             "competitors": []}]}}
        scores, done = G.final("nba", "1", get=lambda u: page)
        self.assertTrue(done)
        for pk in (dict(kind="ml", team="BOS"), dict(kind="prop", player="X", stat="PTS", line=5),
                   dict(kind="prop", lg="nba", market="Points", player="X", line=5.0, line_text="5+")):
            self.assertEqual(G.grade(pk, scores, done, page), "push")


class StandingTest(unittest.TestCase):
    def test_words(self):
        S = {"MEM": 89.0, "CHA": 81.0}
        self.assertEqual(G.standing(dict(kind="spread", team="MEM", line=-2.5), S), "89-81, ahead by 5.5")
        self.assertEqual(G.standing(dict(kind="under", line=222.5), {"MIN": 74.0, "BKN": 61.0}), "135 so far, 87.5 to spare before the line")
        self.assertEqual(G.standing(dict(kind="over", line=6.5), {"A": 3.0, "B": 2.0}), "5 so far, needs 1.5 more")
        self.assertEqual(G.standing(dict(kind="ml", team="X"), {}), "not started")


BOX = {"header": {"competitions": [{"status": {"type": {"completed": False}}, "competitors": [
    {"team": {"abbreviation": "SA"}, "score": "35"}, {"team": {"abbreviation": "SAC"}, "score": "36"}]}]},
       "boxscore": {"players": [{"statistics": [{"labels": ["MIN", "PTS", "REB", "AST", "3PT"], "athletes": [
           {"athlete": {"displayName": "Keegan Murray"}, "stats": ["20", "5", "3", "1", "1-4"]},
           {"athlete": {"displayName": "Bench Guy"}, "stats": []}]}]}]}}

BOX_DONE = dict(BOX, header={"competitions": [{"status": {"type": {"completed": True}},
                                               "competitors": BOX["header"]["competitions"][0]["competitors"]}]})


class PropTest(unittest.TestCase):
    def test_player_stat(self):
        self.assertEqual(G.player_stat(BOX, "Keegan Murray", "PTS"), 5.0)
        self.assertEqual(G.player_stat(BOX, "Keegan Murray", "PTS+REB+AST"), 9.0)
        self.assertEqual(G.player_stat(BOX, "Keegan Murray", "3PM"), 1.0)
        self.assertEqual(G.player_stat(BOX, "Bench Guy", "PTS"), 0.0)
        self.assertIsNone(G.player_stat(BOX, "Nobody", "PTS"))
        box = {"boxscore": {"players": [{"statistics": [{"labels": ["PTS"], "athletes": [
            {"athlete": {"displayName": "Luka Dončić"}, "stats": ["31"]}]}]}]}}
        self.assertEqual(G.player_stat(box, "Luka Doncic", "PTS"), 31.0)               # accents

    def test_dressed_but_did_not_play_is_a_push(self):
        box = {"boxscore": {"players": [{"team": {"abbreviation": "GS"}, "statistics": [
            {"name": "", "keys": ["points"], "labels": ["PTS"], "athletes": [
                {"athlete": {"id": "7", "displayName": "Kevon Looney"}, "didNotPlay": True, "reason": "COACH'S DECISION", "stats": []}]}]}]}}
        pk = dict(kind="prop", lg="nba", market="Points", player="Kevon Looney", line=5.0, line_text="5+", stat="PTS")
        self.assertEqual(G.grade(pk, {"A": 1.0, "B": 2.0}, True, box), "push")
        self.assertEqual(G.grade(pk, {}, False, box), "open")
        self.assertEqual(G.grade(dict(kind="prop", player="Kevon Looney", stat="PTS", line=5), {}, True, box), "push")

    def test_absent_player_with_a_surname_twin_is_a_push(self):
        """2026-11-25: Dejounte Murray did not play; Kris Murray did, so the
        name was 'unresolved' and the prop graded LOST. FanDuel voids a DNP."""
        from unittest import mock
        pk = dict(kind="prop", lg="nba", market="Points", player="Dejounte Murray", line=5.0, line_text="5+", stat="PTS")
        with mock.patch.object(G, "board_value", lambda p, s: (None, "unresolved")):
            self.assertEqual(G.grade(pk, {"A": 1.0, "B": 2.0}, True, BOX_DONE), "push")
            self.assertEqual(G.grade(pk, {}, False, BOX_DONE), "open")
        kp = dict(pk, player="Keegan Murray", market=None)    # the one who did play still grades (label path)
        self.assertEqual(G.grade(kp, {"A": 1.0, "B": 2.0}, True, BOX_DONE), "won")

    def test_prop_settles_when_reached(self):
        self.assertEqual(G.grade(dict(kind="prop", player="Keegan Murray", stat="PTS", line=5), {}, False, BOX), "won")
        self.assertEqual(G.grade(dict(kind="prop", player="Keegan Murray", stat="REB", line=6), {}, False, BOX), "open")
        self.assertEqual(G.grade(dict(kind="prop", player="Keegan Murray", stat="REB", line=6), {}, True, BOX), "lost")

    def test_record_counts_a_prop_only_at_the_final(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="k", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)],
                  open(path, "w"))
        self.assertEqual(G.main(path, get=lambda u: BOX)[1], ["open"])        # reached mid-game
        self.assertEqual(G.main(path, get=lambda u: BOX_DONE)[1], ["won"])

    def test_dropped_count_without_and_with_sidecar(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "ticket.json")
        json.dump([dict(label=x, id="1", lg="nba", kind="ml", team="BOS") for x in ("a", "b")], open(path, "w"))
        self.assertEqual(G.dropped_count(path), 0)
        self.assertEqual(G.dropped_count(path + ".missing"), 0)
        json.dump(["b", "not on this ticket"], open(path + ".dropped", "w"))
        self.assertEqual(G.dropped_count(path), 1)
        head = G.brief(path, get=lambda u: {})[0]
        self.assertTrue(head.endswith("(1 dropped before tip, not counted)"), head)

    def test_slate_lists_every_saved_ticket(self):
        import json
        import tempfile
        d = tempfile.mkdtemp()
        leg = dict(label="k", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)
        json.dump([leg, dict(leg, label="r", stat="REB", line=50)], open(os.path.join(d, "ticket.json"), "w"))
        json.dump([leg], open(os.path.join(d, "ticket_ladder.json"), "w"))
        out = G.slate(d, get=lambda u: BOX_DONE)
        self.assertEqual(out[0], "ticket, 2 legs: 1 won, 1 lost, 0 still open")
        self.assertTrue(out[1].startswith("  lost: "), out[1])                   # the lost leg, named
        self.assertEqual(out[2], "  safest bands 0/0, the rest 1/2 (50%)")     # the main ticket's band split
        self.assertEqual(out[3], "ladder stand-in, 1 legs: 1 won, 0 lost, 0 still open -- every leg won"
                                 " (pays about 1.20x at the saved prices)")
        self.assertEqual(len(out), 4)                                            # no lost line when all won

    def test_slate_includes_slip_b(self):
        """2026-12-16 audit E: sgp_long.json (slip B) was left out of --slate, so its losses had no end-of-night line."""
        import json
        import tempfile
        d = tempfile.mkdtemp()
        leg = dict(label="k", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)
        json.dump([leg], open(os.path.join(d, "ticket_script.json"), "w"))
        json.dump([leg, dict(leg, label="r", stat="REB", line=50)], open(os.path.join(d, "sgp_long.json"), "w"))
        out = G.slate(d, get=lambda u: BOX_DONE)
        self.assertTrue(out[0].startswith("script ticket, 1 legs"), out)
        self.assertIn("slip B (long shot), 2 legs: 1 won, 1 lost, 0 still open", out)
        self.assertTrue(out[-1].startswith("  lost: "), out)

    def test_rebuilt_ticket_name(self):
        self.assertEqual(G._name("ticket_script_v2.json"), "script ticket (rebuilt v2)")
        self.assertEqual(G._name("sgp_long.json"), "slip B (long shot)")
        self.assertEqual(G._name("odd.json"), "odd.json")

    def test_slate_includes_the_users_own_slip(self):
        """2026-12-16: the user's 10-leg combo was saved as user_slip_combo.json and --slate skipped it."""
        import json
        import tempfile
        d = tempfile.mkdtemp()
        leg = dict(label="k", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)
        json.dump([leg], open(os.path.join(d, "user_slip_combo.json"), "w"))
        out = G.slate(d, get=lambda u: BOX_DONE)
        self.assertTrue(out[0].startswith("your combo, 1 legs: 1 won"), out)

    def test_live_marks_an_under_already_past_its_line(self):
        """2026-12-16: Morant u3.5 rebounds read 'OPEN ... 7 of 3.5' in the 3rd quarter."""
        import json
        import tempfile
        from unittest.mock import patch
        path = os.path.join(tempfile.mkdtemp(), "sgp_long.json")
        leg = dict(id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", market="player_points", price=-150)
        json.dump([dict(leg, label="Murray: Under 3.5 Points", line=3.5, side="under", line_text="u3.5"),
                   dict(leg, label="Murray: Under 30.5 Points", line=30.5, side="under", line_text="u30.5")], open(path, "w"))
        with patch.object(G, "final", lambda lg, gid, get=None, with_clock=False, raw=False: ({"SAC": 50, "BOS": 40}, False, "3:25 - 3rd", {})), \
                patch.object(G, "board_value", lambda p, d: (5, None)), patch.object(G, "board_prop", lambda p, d: "lost" if p["line"] < 5 else "won"):
            out = G.live(path, get=lambda u: {})
            head = G.brief(path, get=lambda u: {})[0]
        self.assertTrue(out[0].startswith("PAST  Murray: Under 3.5 Points -- 3:25 - 3rd: 5 of 3.5 -- already over"), out[0])
        self.assertTrue(out[1].startswith("OPEN  Murray: Under 30.5 Points"), out[1])
        self.assertIn("(1 under(s) already past the line)", head)
        self.assertTrue(G._under_prop(dict(label="X: Under 2.5 Assists")))
        self.assertEqual(G.pace("3:25 - 3rd: 5 of 14.5", "nba", under=True), "on pace for 7")
        self.assertEqual(G.pace("3:25 - 3rd: 15 of 15.5", "nba", under=True), "on pace for 22 -- over the line")
        self.assertEqual(G.pace("3:25 - 3rd: 5 of 14.5", "nba"), "on pace for 7 -- behind")
        self.assertFalse(G._under_prop(dict(label="X: 3+ Assists", line_text="3+")))

    def test_slate_adds_the_short_ticket_result(self):
        import json
        import tempfile
        from unittest.mock import patch
        d = tempfile.mkdtemp()
        leg = dict(label="k", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)
        json.dump([leg], open(os.path.join(d, "ticket.json"), "w"))
        with patch.object(G, "_short_clause", lambda picks, res: "; short 6: 6-0 (all won)"):
            out = G.slate(d, get=lambda u: BOX_DONE)
        self.assertTrue(out[0].endswith("-- every leg won (pays about 1.20x at the saved prices); short 6: 6-0 (all won)"), out[0])
        self.assertEqual(G._pays([dict(price="+150"), dict(price=-200)]), " (pays about 3.75x at the saved prices)")
        self.assertEqual(G._pays([dict(price=None)]), "")

    def test_watch_picks_up_a_drop_made_while_it_runs(self):
        """A recheck at 6:30 PM may drop a leg after the watch started; the
        next round must leave it out of the record (2026-11-25)."""
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="keep", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500),
                   dict(label="drop", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="REB", line=50, price=-500)],
                  open(path, "w"))
        state = {"box": BOX}

        def nap(s):
            json.dump(["drop"], open(path + ".dropped", "w"))
            state["box"] = BOX_DONE
        out = []
        G.watch(path, get=lambda u: state["box"], sleep=nap, emit=out.append, remember=False)
        self.assertEqual(out[-1], "all picks settled: 1-0; all won: YES")
        self.assertFalse(any("drop" in m for m in out))

    def test_failed_read_on_a_final_game_is_not_a_correction(self):
        """2026-11-25: an empty ESPN read on finished games announced BACK BELOW
        for three legs that had won (Kent Johnson, Hamilton, Coyle)."""
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="done", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500),
                   dict(label="late", id="2", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)],
                  open(path, "w"))
        rnd = {"n": 0}

        def get(u):
            if "event=1" in u:
                return BOX_DONE if rnd["n"] != 1 else None     # round 2: the read fails
            return BOX if rnd["n"] < 2 else BOX_DONE

        def nap(s):
            rnd["n"] += 1
        out = []
        G.watch(path, get=get, sleep=nap, emit=out.append, remember=False)
        self.assertFalse(any(m.startswith("BACK BELOW") for m in out), out)
        self.assertEqual(sum(m.startswith("WON done") for m in out), 1, out)
        self.assertEqual(out[-1], "all picks settled: 2-0; all won: YES")

    def test_watch_fetches_each_game_once_per_round(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label=f"leg{i}", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)
                   for i in range(3)], open(path, "w"))
        calls = []
        G.watch(path, get=lambda u: calls.append(u) or BOX_DONE, sleep=lambda s: None, emit=lambda m: None)
        self.assertEqual(len(calls), 1)

    def test_watch_skips_legs_already_final(self):
        """2026-11-27: once a game's legs are settled, later rounds do not read it."""
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        legs = [dict(label="done", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500),
                dict(label="later", id="2", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)]
        json.dump(legs, open(path, "w"))
        calls, rounds = [], []
        live = {"header": {"competitions": [{"status": {"type": {"completed": False, "state": "in"}}}]}}
        def get(u):
            calls.append(u)
            return BOX_DONE if "event=1" in u or len(rounds) >= 2 else live
        G.watch(path, get=get, sleep=lambda s: rounds.append(s), emit=lambda m: None, remember=False)
        self.assertEqual(sum("event=1" in u for u in calls), 1, calls)    # read once, then skipped

    def test_standing_after_a_loss(self):
        picks = [dict(label=f"L{i}") for i in range(5)]
        seen = {"L0": "won", "L0|final": True, "L1": "lost", "L1|final": True, "L2": "reached"}
        self.assertEqual(G._standing(picks, seen), " (ticket now 1-1, 3 to go)")
        seen.update({"L3": "push", "L3|final": True})
        self.assertEqual(G._standing(picks, seen), " (ticket now 1-1, 1 void, 2 to go)")

    def test_final_score(self):
        sm = {"header": {"competitions": [{"status": {"type": {"detail": "Final/SO"}},
                                           "competitors": [{"team": {"abbreviation": "NSH"}, "score": "5"},
                                                           {"team": {"abbreviation": "UTA"}, "score": "6"}]}]}}
        self.assertEqual(G._final_score(sm), " (final: UTA 6, NSH 5, Final/SO)")
        sm["header"]["competitions"][0]["status"]["type"]["detail"] = "Final"
        self.assertEqual(G._final_score(sm), " (final: UTA 6, NSH 5)")
        self.assertEqual(G._final_score({}), "")
        sm["pickcenter"] = [{"provider": "x"}, {"overUnder": 6.5}]
        self.assertEqual(G._final_score(sm), " (final: UTA 6, NSH 5; total 6.5, went over by 4.5)")
        sm["pickcenter"] = [{"overUnder": 11}]
        self.assertEqual(G._final_score(sm), " (final: UTA 6, NSH 5; total 11, landed on it)")

    def test_team_margin(self):
        sm = {"header": {"competitions": [{"competitors": [{"team": {"abbreviation": "PHI"}, "score": "119"},
                                                           {"team": {"abbreviation": "DEN"}, "score": "103"}]}]},
              "boxscore": {"players": [{"team": {"abbreviation": "DEN"}, "statistics": [
                  {"athletes": [{"athlete": {"displayName": "Aaron Gordon"}}]}]},
                                       {"team": {"abbreviation": "PHI"}, "statistics": [
                  {"athletes": [{"athlete": {"displayName": "Tyrese Maxey"}}]}]}]}}
        self.assertEqual(G._team_margin(sm, "Aaron Gordon"), "; his team lost by 16")
        self.assertEqual(G._team_margin(sm, "Tyrese Maxey"), "; his team won by 16")
        self.assertEqual(G._team_margin(sm, "Nobody"), "")
        self.assertEqual(G._team_margin({}, "Aaron Gordon"), "")
        sm["header"]["competitions"][0]["competitors"][1]["score"] = "119"
        self.assertEqual(G._team_margin(sm, "Aaron Gordon"), "; his team tied")

    def test_short_clause(self):
        picks = [dict(id=str(g), price=p) for g in range(6) for p in ("-1500", "-6000")]
        res = ["lost", "won"] * 6
        self.assertEqual(G._short_clause(picks, res), "; short 6: 6-0 (all won)")
        self.assertEqual(G._short_clause(picks[:4], res[:4]), "")

    def test_watch_survives_a_bad_read(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="Murray 5+", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500),
                   dict(label="Murray 9 reb", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="REB", line=9, price=-500)],
                  open(path, "w"))
        rounds = []

        def sleep(s):
            rounds.append(s)
            if len(rounds) == 1:
                open(path, "w").write("[{")            # half-written file on the next read
            else:
                done = dict(BOX, header={"competitions": [{"status": {"type": {"completed": True}},
                                                           "competitors": BOX["header"]["competitions"][0]["competitors"]}]})
                box.update(done)
        box = dict(BOX)
        out = []
        G.watch(path, get=lambda u: box, sleep=sleep, emit=out.append)
        self.assertEqual(out, ["REACHED Murray 5+ -- had 5 in 20 min (settles when the game ends); ticket: 1 of 2 legs reached or won, 0 lost",
                               "WON Murray 5+ -- had 5 in 20 min (final: SAC 36, SA 35)", "LOST Murray 9 reb -- had 3 in 20 min (final: SAC 36, SA 35) (ticket now 1-1, 0 to go)", "all picks settled: 1-1; all won: no"])

    def test_restarted_watch_does_not_repeat(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="Murray 5+", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)],
                  open(path, "w"))
        first, second = [], []
        G.watch(path, get=lambda u: BOX_DONE, sleep=lambda s: None, emit=first.append)
        G.watch(path, get=lambda u: BOX_DONE, sleep=lambda s: None, emit=second.append)      # the Monitor re-armed
        self.assertEqual(first, ["WON Murray 5+ -- had 5 in 20 min (final: SAC 36, SA 35)", "all picks settled: 1-0; all won: YES"])
        self.assertEqual(second, [])           # 2026-11-27: the closing line is said once too

    def test_brief_all_open_reached(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="Murray 5+", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS",
                        line=5, price=-500)], open(path, "w"))
        out = G.brief(path, get=lambda u: BOX)
        self.assertEqual(out[0], "0 won, 0 lost, 1 still open (1 reached, settles at the final)"
                                 " -- every open leg already reached its number")

    def test_brief_view(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="Murray 5+ long label -- caution: reached it in 6 of his last 10", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS",
                        line=5, price=-500),
                   dict(label="Murray 9 reb", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="REB", line=9,
                        price=-500),
                   dict(label="Nobody 5+", id="1", lg="nba", kind="prop", player="Nobody Here", stat="PTS", line=5, price=-500)],
                  open(path, "w"))
        out = G.brief(path, get=lambda u: BOX)                 # game in progress
        self.assertEqual(out[0], "0 won, 0 lost, 3 still open (1 reached, settles at the final)")
        self.assertTrue(out[1].startswith("REACHED Keegan Murray 5+ PTS -- "), out[1])   # not WON mid-game
        self.assertTrue(out[2].startswith("OPEN  Keegan Murray 9+ REB -- "))
        self.assertEqual(out[-1], "(1 not started yet)")
        done = G.brief(path, get=lambda u: BOX_DONE)            # final
        self.assertEqual(done[1], "WON   Keegan Murray 5+ PTS -- had 5 in 20 min (final: SAC 36, SA 35)")     # what settled it, not the label note
        self.assertEqual(G.short(dict(kind="ml", team="IOWA")), "IOWA ML")
        self.assertEqual(G.short(dict(kind="spread", team="BOS", line=-2.5)), "BOS -2.5")

    def test_watch_emits_each_settle_once(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="Murray 5+", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)],
                  open(path, "w"))
        out = []
        G.watch(path, get=lambda u: BOX_DONE, sleep=lambda s: None, emit=out.append)
        self.assertEqual(out, ["WON Murray 5+ -- had 5 in 20 min (final: SAC 36, SA 35)", "all picks settled: 1-0; all won: YES"])

    def test_stat_correction_mid_game(self):
        # Nov 24: Suggs reached 5 reb+ast, then ESPN corrected him to 4 before the end
        import copy
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="Murray 5+", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)],
                  open(path, "w"))
        lower = copy.deepcopy(BOX)
        lower["boxscore"]["players"][0]["statistics"][0]["athletes"][0]["stats"][1] = "4"
        frames = [BOX, lower, BOX_DONE]
        state = {"i": 0}

        def sleep(s):
            state["i"] = min(state["i"] + 1, len(frames) - 1)
        out = []
        G.watch(path, get=lambda u: frames[state["i"]], sleep=sleep, emit=out.append)
        self.assertEqual(out, ["REACHED Murray 5+ -- had 5 in 20 min (settles when the game ends)",
                               "BACK BELOW Murray 5+ -- had 4 in 20 min -- the box score was corrected; not won yet",
                               "WON Murray 5+ -- had 5 in 20 min (final: SAC 36, SA 35) -- ESPN took back a counted stat once mid-game",
                               "all picks settled: 1-0; all won: YES"])

    def test_correction_count_survives_a_rearm(self):
        """The live watch is re-armed every 30 minutes: a correction seen by one
        run must still be named on the settle line printed by the next."""
        import copy
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="Murray 5+", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)],
                  open(path, "w"))
        lower = copy.deepcopy(BOX)
        lower["boxscore"]["players"][0]["statistics"][0]["athletes"][0]["stats"][1] = "4"
        frames, state = [BOX, lower], {"i": 0}

        def stop(s):
            state["i"] += 1
            if state["i"] >= len(frames):
                raise KeyboardInterrupt                      # the first run ends (Monitor expiry)
        out = []
        with self.assertRaises(KeyboardInterrupt):
            G.watch(path, get=lambda u: frames[state["i"]], sleep=stop, emit=out.append)
        out2 = []
        G.watch(path, get=lambda u: BOX_DONE, sleep=lambda s: None, emit=out2.append)   # the re-armed run
        self.assertEqual(out2[0], "WON Murray 5+ -- had 5 in 20 min (final: SAC 36, SA 35)"
                                  " -- ESPN took back a counted stat once mid-game")

    def test_main_reads_each_game_once(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        leg = dict(label="a", id="1", lg="nba", kind="prop", player="Keegan Murray", stat="PTS", line=5, price=-500)
        json.dump([leg, dict(leg, label="b", line=3), dict(leg, label="c", line=1)], open(path, "w"))
        calls = []

        def get(u):
            calls.append(u)
            return BOX_DONE
        G.main(path, get)
        self.assertEqual(len(calls), len(set(calls)))          # three legs, one game: no URL read twice

    def test_short_notes(self):
        early = ("REACHED A: 1+ Receptions -1450 (87%) -- note: early kickoff (before 3 PM ET) -- NFL props there ran"
                 " 7.9 / 4.6 points under their price by date half vs about even later in the day (README 2026-11-27,"
                 " on watch) -- had 1 (settles when the game ends)")
        self.assertEqual(G.short_notes(early), "REACHED A: 1+ Receptions -1450 (87%) -- note: early kickoff -- had 1"
                                               " (settles when the game ends)")
        rush = ("WON B: 5+ Rushing Yards -1450 (87%) -- note: low rushing line (under 15 yards) -- 24/30 (80%) at -700"
                " or shorter vs 90% for 15-39 (README 2026-11-26, on watch) -- had 9")
        self.assertEqual(G.short_notes(rush), "WON B: 5+ Rushing Yards -1450 (87%) -- note: low rushing line -- had 9")
        catch = ("WON C: 3+ Receptions -1400 (87%) -- note: 3+ catches -- 25/37 (68%) since Nov 5 against 85% priced,"
                 " 39/44 before (README 2026-11-27, on watch) [props like it 85% on 345] -- had 4")
        self.assertEqual(G.short_notes(catch), "WON C: 3+ Receptions -1400 (87%) -- note: 3+ catches [props like it 85% on 345] -- had 4")
        plain = "WON D: 5+ Points -3000 (87%) [props like it 94% on 316] -- note: heavy NHL shots (see below) -- had 9"
        self.assertEqual(G.short_notes(plain), plain.replace(" (see below)", ""))   # 2026-11-30: no 'below' live
        tagged = "WON D: 1+ Shots on Goal -1500 (87%) -- note: heavy NHL shots (see below) -- had 3"
        self.assertEqual(G.short_notes(tagged), "WON D: 1+ Shots on Goal -1500 (87%) -- note: heavy NHL shots -- had 3")

    def test_cli_outputs_use_short_notes(self):
        """--slate, --brief, --live and the plain grade all print through
        short_notes (2026-11-29: the plain grade printed Breece Hall's LOST
        with 150 characters of early-kickoff text)."""
        src = open(os.path.join(os.path.dirname(__file__), "..", "tools", "grade_picks.py")).read()
        main_block = src[src.index("if __name__ == " + chr(34) + "__main" + "__" + chr(34)):]
        self.assertEqual(main_block.count("short_notes("), 5)

    def test_corrections_wording(self):
        self.assertEqual(G._corrections(0), "")
        self.assertEqual(G._corrections(2), " -- ESPN took back a counted stat twice mid-game")
        self.assertEqual(G._corrections(3), " -- ESPN took back a counted stat 3 times mid-game")


NHL_BOX = {"boxscore": {"players": [{"team": {"abbreviation": "MIN"}, "statistics": [
    {"name": "forwards", "keys": ["goals", "assists", "shotsTotal"],
     "labels": ["G", "A", "S"],
     "athletes": [{"athlete": {"id": "1", "displayName": "Matt Boldy"}, "stats": ["1", "0", "5"]}]}]}]}}


class BoardPropTest(unittest.TestCase):
    def test_nhl_shots_graded_like_the_board(self):
        pk = dict(kind="prop", lg="nhl", market="Shots on Goal", player="Matt Boldy", line=2.0, line_text="2+",
                  stat="Shots on Goal")
        self.assertEqual(G.board_prop(pk, NHL_BOX), "won")
        self.assertEqual(G.grade(pk, {}, True, NHL_BOX), "won")
        self.assertEqual(G.grade(dict(pk, line=6.0, line_text="6+"), {}, True, NHL_BOX), "lost")
        self.assertEqual(G.grade(dict(pk, line=6.0, line_text="6+"), {}, False, NHL_BOX), "open")
        self.assertEqual(G.grade(dict(pk, player="Nobody Else"), {}, True, NHL_BOX), "push")   # did not play: void

    def test_football_player_in_plays_only_is_lost_not_void(self):
        """2026-11-27: a receiver targeted without a catch is missing from
        ESPN's football box; named in the play-by-play he played -- 0, lost."""
        box = {"boxscore": {"players": [{"team": {"abbreviation": "LAC"}, "statistics": [
            {"name": "receiving", "keys": ["receptions", "receivingYards"], "labels": ["REC", "YDS"],
             "athletes": [{"athlete": {"id": "7", "displayName": "Keenan Allen"}, "stats": ["6", "71"]}]}]}]},
               "drives": {"previous": [{"plays": [
                   {"text": "(Shotgun) J.Herbert pass incomplete short middle to D.Njoku (T.Buchanan)."}]}]}}
        pk = dict(kind="prop", lg="nfl", market="Receptions", player="David Njoku", line=1.0, line_text="1+",
                  stat="Receptions")
        self.assertEqual(G.board_prop(pk, box), "lost")
        self.assertEqual(G.board_prop(dict(pk, player="Tyler Warren"), box), "void")    # never named: DNP
        self.assertEqual(G.board_prop(dict(pk, player="D.J. Allen"), box), "void")      # another first letter

    def test_nickname_in_box_score(self):
        # FanDuel's "Mitchell Marner" is ESPN's "Mitch Marner" (Nov 24 ticket leg)
        box = {"boxscore": {"players": [{"team": {"abbreviation": "VGK"}, "statistics": [
            {"name": "forwards", "keys": ["shotsTotal"], "labels": ["S"],
             "athletes": [{"athlete": {"id": "1", "displayName": "Mitch Marner"}, "stats": ["3"]}]}]}]}}
        pk = dict(kind="prop", lg="nhl", market="Shots on Goal", player="Mitchell Marner", line=1.0, line_text="1+",
                  stat="Shots on Goal")
        self.assertEqual(G.grade(pk, {}, False, box), "won")

    def test_live_shows_nhl_shots_count(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.json")
        json.dump([dict(label="Boldy 6+ SOG", id="1", lg="nhl", kind="prop", market="Shots on Goal",
                        player="Matt Boldy", stat="Shots on Goal", line=6.0, line_text="6+", price=-150)], open(path, "w"))
        box = dict(NHL_BOX, header={"competitions": [{"status": {"type": {"completed": False, "shortDetail": "10:00 - 2nd"}},
                                                     "competitors": []}]})
        out = G.live(path, get=lambda u: box)
        self.assertEqual(out, ["OPEN  Boldy 6+ SOG -- 10:00 - 2nd: 5 of 6"])

class StuckLineTest(unittest.TestCase):
    def test_names_the_cause(self):
        import daily_review as D
        st = [("picks", "ncaab:401921804")]
        self.assertIn("grading is broken", D.stuck_line(st))
        self.assertIn("the grader has not run", D.stuck_line(st, "STALE GRADER: ..."))
        self.assertTrue(D.stuck_line(st).startswith("STUCK 1 record(s)"))

class ValueLongshotClauseTest(unittest.TestCase):
    def test_counts_longshots_claiming_big_edges(self):
        import daily_review as D
        mk = lambda st, fair=0.15, ev=0.04, kind="value": dict(kind=kind, status=st, fair=fair, ev=ev)
        finds = [mk("lost")] * 11 + [mk("won", ev=0.02)] * 5 + [mk("lost", kind="suspect")] * 5
        out = D.value_longshot_clause(finds)
        self.assertEqual(out, "; longshots claiming a 3%+ edge (fair under 25%): 0/11 against 1.6 expected "
                              "(README 2026-11-27, caution)")
        self.assertEqual(D.value_longshot_clause(finds[:5]), "")      # too few: nothing said


class BoxNoteTest(unittest.TestCase):
    def _summary(self, **extra):
        a = dict(athlete={"displayName": "Jalen Green"}, stats=["19", "5"], **extra)
        return {"boxscore": {"players": [{"statistics": [{"athletes": [a]}]}]}}

    def test_reason_and_ejection(self):
        # ESPN's default, printed beside nearly everyone, says nothing
        self.assertEqual(G._box_note(self._summary(reason="COACH'S DECISION"), "Jalen Green"), "")
        self.assertEqual(G._box_note(self._summary(reason="LEFT ANKLE SPRAIN"), "Jalen Green"),
                         " (ESPN: left ankle sprain)")
        self.assertEqual(G._box_note(self._summary(ejected=True), "Jalen Green"), " (ESPN: ejected)")
        self.assertEqual(G._box_note(self._summary(), "Jalen Green"), "")
        self.assertEqual(G._box_note(self._summary(reason="X"), "Someone Else"), "")
        # a DNP (no stats) is the void path's business, not this note's
        dnp = {"boxscore": {"players": [{"statistics": [{"athletes": [
            dict(athlete={"displayName": "Jalen Green"}, stats=[], reason="INJURY")]}]}]}}
        self.assertEqual(G._box_note(dnp, "Jalen Green"), "")


class RecordLineTest(unittest.TestCase):
    def test_points_to_live_only_while_open(self):
        self.assertEqual(G.record_line(dict(won=3, lost=1, push=0, open=0, units=0.4)),
                         "Record 3-1, 0 open, +0.40 units at $1 a pick")
        self.assertTrue(G.record_line(dict(won=0, lost=0, push=1, open=35, units=0.0))
                        .endswith("(add --live for each open leg's count so far)"))


class NoteSplitTest(unittest.TestCase):
    def test_flagged_vs_plain(self):
        picks = [dict(label="A: 10+ Pts + Reb -- note: NBA Pts + Reb (see below)"),
                 dict(label="B: 5+ Rush -- note: early kickoff (before 3 PM ET) -- NFL props ran"),
                 dict(label="C: 1+ Threes"), dict(label="D: 2+ Shots"),
                 dict(label="E: 10+ Pts + Reb -- note: NBA Pts + Reb at -1000 or shorter won 39/52")]
        res = ["lost", "won", "won", "push", "won"]
        self.assertEqual(G.note_split(picks, res),
                         "  by note: NBA Pts + Reb 1/2, early kickoff 1/1; no note 1/1")
        self.assertEqual(G.note_split(picks[2:4], res[2:4]), "")


class GameDoneTest(unittest.TestCase):
    def test_last_leg_of_a_game(self):
        picks = [dict(label="A", id="g1"), dict(label="B", id="g1"), dict(label="C", id="g2")]
        seen = {"A": "won", "A|final": True}
        self.assertEqual(G._game_done(picks, seen, "g1"), "")              # B still open
        seen.update({"B": "won", "B|final": True})
        self.assertEqual(G._game_done(picks, seen, "g1"), " -- game done: 2/2 legs won here (ticket now 2-0, 1 to go)")
        self.assertEqual(G._game_done(picks, seen, None), "")


class IceTimeTest(unittest.TestCase):
    def test_zero_ice_time_is_left_out(self):
        from unittest import mock
        pick = dict(kind="prop", lg="nhl", player="K M", market="Shots on Goal", line=1)
        with mock.patch.object(G, "board_value", return_value=(2,)), mock.patch.object(G, "_dnp", return_value=False), \
                mock.patch.object(G, "_completed", return_value=False), mock.patch.object(G, "_box_note", return_value=""):
            with mock.patch.object(G, "_toi", return_value="0:00"):
                self.assertEqual(G.detail(pick, {}, {}), " -- had 2")
            with mock.patch.object(G, "_toi", return_value="12:05"):
                self.assertEqual(G.detail(pick, {}, {}), " -- had 2 in 12:05 of ice time")


class ProgressTest(unittest.TestCase):
    def test_running_count(self):
        picks = [dict(label="A"), dict(label="B"), dict(label="C")]
        self.assertEqual(G._progress(picks, {"A": "won", "B": "reached"}), "; ticket: 2 of 3 legs reached or won, 0 lost")
        self.assertEqual(G._progress(picks, {"A": "lost"}), "; ticket: 0 of 3 legs reached or won, 1 lost")
        self.assertEqual(G._progress(picks[:1], {"A": "reached"}), "")


class DnpReasonTest(unittest.TestCase):
    def test_reason_or_absent(self):
        box = {"boxscore": {"players": [{"statistics": [{"athletes": [
            {"athlete": {"displayName": "Paul Reed"}, "didNotPlay": True, "reason": "COACH'S DECISION"},
            {"athlete": {"displayName": "Jalen Duren"}, "didNotPlay": True}]}]}]}}
        self.assertEqual(G._dnp_reason(box, "Paul Reed"), " (in the box score: DNP, coach's decision)")
        self.assertEqual(G._dnp_reason(box, "Jalen Duren"), " (in the box score with no minutes)")
        self.assertEqual(G._dnp_reason(box, "Kevin Huerter"), " (not in the box score at all)")



class TextLineTest(unittest.TestCase):
    def test_line_saved_as_text_still_grades(self):
        # 2026-12-12: "line": "20.5" crashed the spread math; the site showed every leg blank
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ticket_script.json")
            json.dump([dict(label="YSU +20.5", kind="spread", team="YSU", line="+20.5"),
                       dict(label="Maxey 4+", kind="prop", line="4"),
                       dict(label="odd", kind="ml", line="n/a")], open(path, "w"))
            legs = G.load(path)
        self.assertEqual([L["line"] for L in legs], [20.5, 4.0, "n/a"])
        self.assertEqual(G.grade(legs[0], {"YSU": 23.0, "SDST": 33.0}, True), "won")

    def test_slip_under_total_and_under_prop_read_as_unders(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "sgp_long.json")
            json.dump([dict(label="Under 213.5", kind="total", side="under", line="213.5"),
                       dict(label="Wagner u1.5 threes", kind="prop", market="Threes Made", side="under", line="1.5"),
                       dict(label="Maxey 4+", kind="prop", market="Assists", line="4")], open(path, "w"))
            legs = G.load(path)
        self.assertEqual(legs[0]["kind"], "under")
        self.assertEqual(G.grade(legs[0], {"ORL": 100.0, "PHI": 105.0}, True), "won")
        self.assertEqual(legs[1]["line_text"], "u1.5")
        self.assertNotIn("line_text", legs[2])

class FinalCacheTest(unittest.TestCase):
    def test_finished_game_read_once_live_game_read_every_round(self):
        from unittest import mock
        done = {"header": {"competitions": [{"status": {"type": {"completed": True}}}]}}
        live = {"header": {"competitions": [{"status": {"type": {"completed": False}}}]}}
        calls = []

        def fake(u):
            calls.append(u)
            return done if u == "final" else live
        with mock.patch.object(G, "_fetch", fake), mock.patch.object(G, "_FINAL", {}):
            for _ in range(3):
                f = G._once(None)
                f("final"), f("live"), f("live")
        self.assertEqual(calls.count("final"), 1)
        self.assertEqual(calls.count("live"), 3)


class SavedFieldsTest(unittest.TestCase):
    """Dec 14 audit A: legs graded from saved fields -- full team names and side=under props."""
    SUMM = {"header": {"competitions": [{"competitors": [
        {"team": {"abbreviation": "GB", "displayName": "Green Bay Packers"}},
        {"team": {"abbreviation": "BUF", "displayName": "Buffalo Bills"}}]}]}}

    def test_full_team_names(self):
        sc = {"GB": 37.0, "BUF": 40.0}
        self.assertEqual(G.grade(dict(kind="spread", team="Buffalo Bills", line=3.5), sc, True, self.SUMM), "won")
        self.assertEqual(G.grade(dict(kind="team_under", team="Green Bay Packers", line=27.5), sc, True, self.SUMM), "lost")
        self.assertEqual(G.grade(dict(kind="ml", team="GB"), sc, True, self.SUMM), "lost")

    def test_side_under_prop_reads_as_under(self):
        from unittest.mock import patch
        seen = []
        with patch.object(G, "board_prop", side_effect=lambda p, s: seen.append(p.get("line_text")) or "lost"):
            G.grade(dict(kind="prop", market="Passing Touchdowns", player="Josh Allen", line=1.5, side="under"),
                    {"GB": 37.0, "BUF": 40.0}, True, self.SUMM)
        self.assertEqual(seen, ["u1.5"])



class PaceNoteTest(unittest.TestCase):
    def test_pace(self):
        import grade_picks as G
        self.assertEqual(G.pace_note({"kind": "under", "lg": "nba", "line": 233.5}, {"A": 42, "B": 33}, "7:42 - 2nd"),
                         " (pace 221 vs 233.5)")
        self.assertEqual(G.pace_note({"kind": "ml", "lg": "nba"}, {"A": 1, "B": 2}, "7:42 - 2nd"), "")
        self.assertEqual(G.pace_note({"kind": "under", "lg": "nba", "line": 220}, {"A": 4, "B": 2}, "11:00 - 1st"), "")
        self.assertEqual(G.pace_note({"kind": "under", "lg": "nba", "line": 220}, {"A": 4, "B": 2}, "Halftime"), "")



class SlateArgTest(unittest.TestCase):
    def test_folder_with_or_without_flag(self):
        self.assertEqual(G.slate_arg(["x", "work/slate_dec16"]), "work/slate_dec16")
        self.assertEqual(G.slate_arg(["x", "--slate", "work/slate_dec16"]), "work/slate_dec16")


class MarketNoStatTest(unittest.TestCase):
    def test_market_prop_before_box_score_is_open(self):
        leg = {"lg": "nba", "id": "1", "kind": "prop", "player": "Tyrese Maxey", "market": "Points",
               "line": 9.5, "side": "over", "line_text": "10+", "price": "-2000"}
        self.assertEqual(G.grade(leg, {"PHI": 0, "DAL": 0}, False, {}), "open")


class PregameTest(unittest.TestCase):
    def test_start_time_is_pregame(self):
        self.assertTrue(G._pregame("12/17 - 9:00 PM EST"))
        self.assertFalse(G._pregame("10:29 - 4th"))
        self.assertFalse(G._pregame(None))

class UnpricedSummaryTest(unittest.TestCase):
    def test_unpriced_legs_counted_not_priced(self):
        out = G.summary([{"label": "Clingan 6+"}, {"price": "-200"}, {"price": ""}], ["won", "won", "lost"])
        self.assertEqual((out["won"], out["lost"], out["units"]), (2, 1, 0.5))


class LatestVersionsTest(unittest.TestCase):
    """Dec 19 audit D: only the newest rebuild of each ticket is graded, numerically (v14 over v9)."""
    def test_newest_only(self):
        import grade_picks as G
        fs = ["d/sgp_long.json", "d/sgp_long_v9.json", "d/sgp_long_v14.json", "d/ticket_script.json",
              "d/ticket_script_v3.json", "d/ticket.json", "d/combo_c.json"]
        self.assertEqual(G.latest_versions(fs), ["d/sgp_long_v14.json", "d/ticket_script_v3.json", "d/ticket.json",
                                                 "d/combo_c.json"])


class KalshiNoMarginLegTest(unittest.TestCase):
    """Dec 20: the user's Kalshi combo saved 'No HOU win by over 6.5' as JAX +6.5 -- a 7-point HOU win loses it."""
    def test_no_win_by_over_is_dog_plus(self):
        p = dict(kind="spread", team="JAX", line=6.5)
        self.assertEqual(G.grade(p, {"HOU": 27, "JAX": 20}, True), "lost")
        self.assertEqual(G.grade(p, {"HOU": 26, "JAX": 20}, True), "won")
        self.assertEqual(G.grade(dict(kind="spread", team="GB", line=-6.5), {"GB": 27, "MIA": 20}, True), "won")


if __name__ == "__main__":
    unittest.main()
