import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import send_gate as G  # noqa: E402

REC = {"label": "Edmonton Oilers moneyline -220", "kind": "ml", "price": "-220", "id": "1", "lg": "nhl",
       "why": "EDM 20-7-4 and 11-2-2 on the road vs CHI 12-16-2"}
GOOD = {"label": "St. Louis Blues moneyline -212", "kind": "ml", "team": "STL", "price": "-212", "id": "2", "lg": "nhl",
        "why": "NSH on a back-to-back with backup Annunen projected; STL rested at home"}
SOG = {"label": "Mark Scheifele: 2+ Shots on Goal -170", "kind": "prop", "lg": "nhl", "id": "3",
       "market": "Shots on Goal", "line_text": "2+", "price": "-170", "player": "Mark Scheifele", "line": 2.0}

NOINJ = lambda lg, gid: {}  # noqa: E731
NOG = lambda legs, day: []  # noqa: E731


class StatusTest(unittest.TestCase):
    def test_out_and_questionable(self):
        S = {"injuries": [{"injuries": [{"athlete": {"displayName": "Stephen Curry"}, "status": "Out"},
                                        {"athlete": {"displayName": "Giannis Antetokounmpo"}, "status": "Day-To-Day"}]}]}
        legs = [{"label": "Stephen Curry: 25+ Pts + Reb + Ast -265", "player": "Stephen Curry", "lg": "nba", "id": "1"},
                {"label": "Giannis Antetokounmpo: 40+ PRA -330", "player": "Giannis Antetokounmpo", "lg": "nba", "id": "2"},
                {"label": "Zion Williamson: 25+ PRA -360", "player": "Zion Williamson", "lg": "nba", "id": "1"}]
        f = G.status_flags(legs, lambda lg, gid: S)
        self.assertEqual(len(f), 2)
        self.assertIn("is Out: off the ticket", f[0])
        self.assertIn("is Day-To-Day: not on a ticket sent now", f[1])

    def test_dead_feed_is_a_flag(self):
        def boom(lg, gid):
            raise OSError("down")
        f = G.status_flags([{"label": "X 10+ -200", "player": "X", "lg": "nba", "id": "1"}], boom)
        self.assertIn("not readable", f[0])

    def test_league_report_fills_gap(self):
        leg = {"label": "Anthony Edwards: 25+ Points -250", "player": "Anthony Edwards", "lg": "nba", "id": "1"}
        f = G.status_flags([leg], lambda lg, gid: {"injuries": []},
                           lambda lg: {"Minnesota Timberwolves": [["Anthony Edwards", "Out"]]})
        self.assertEqual(len(f), 1)
        self.assertIn("Anthony Edwards is Out: off the ticket", f[0])
        S = {"injuries": [{"injuries": [{"athlete": {"displayName": "Anthony Edwards"}, "status": "Questionable"}]}]}
        f = G.status_flags([leg], lambda lg, gid: S, lambda lg: {"MIN": [["Anthony Edwards", "Out"]]})
        self.assertEqual(len(f), 1)                    # the game's own list wins when it names him


class GoalieTest(unittest.TestCase):
    SUM = {"header": {"competitions": [{"competitors": [{"team": {"displayName": "Winnipeg Jets"}},
                                                         {"team": {"displayName": "Anaheim Ducks"}}]}]}}
    LEG = {"label": "Kyle Connor: 1+ Points -250", "lg": "nhl", "id": "401892875", "kind": "prop"}

    def rows(self, away_st="Confirmed", home_st="Confirmed"):
        return lambda day: [dict(away="Winnipeg Jets", home="Anaheim Ducks", away_goalie="Eric Comrie",
                                 away_status=away_st, home_goalie="Lukas Dostal", home_status=home_st)]

    def run_(self, rows, flag=lambda g, r: ""):
        return G.goalie_flags([self.LEG], "2026-12-06", lambda lg, gid: self.SUM, rows, lambda: {}, flag)

    def test_unconfirmed_waits(self):
        f = self.run_(self.rows(home_st="Likely"))
        self.assertEqual(len(f), 1)
        self.assertIn("Anaheim Ducks goalie Lukas Dostal is Likely: waits", f[0])

    def test_confirmed_backup_is_off(self):
        f = self.run_(self.rows(), lambda g, r: " -- not the usual starter (3 starts; X has 20)" if g == "Eric Comrie" else "")
        self.assertEqual(len(f), 1)
        self.assertIn("Winnipeg Jets starts Eric Comrie", f[0])
        self.assertIn("rule 21, off the ticket", f[0])

    def test_other_side_named_backup_keeps_leg(self):
        # Dec 15: NJ ML vs NYR's confirmed backup Korpisalo -- a leg on the other team naming him stays on
        bk = lambda g, r: " -- not the usual starter (3 starts; X has 20)" if g == "Eric Comrie" else ""
        leg = {"label": "Anaheim Ducks ML -200", "team": "ANA", "kind": "ml", "lg": "nhl", "id": "401892875",
               "why": "Winnipeg starts backup Eric Comrie"}
        f = G.goalie_flags([leg], "2026-12-06", lambda lg, gid: self.SUM, self.rows(), lambda: {}, bk)
        self.assertEqual(len(f), 1)
        self.assertNotIn("off the ticket", f[0])
        self.assertIn("named in the why", f[0])
        leg["why"] = "Anaheim is 10-2 at home"                       # unnamed: still off
        f = G.goalie_flags([leg], "2026-12-06", lambda lg, gid: self.SUM, self.rows(), lambda: {}, bk)
        self.assertIn("off the ticket", f[0])
        own = dict(leg, label="Winnipeg Jets ML +170", team="WPG", why="Comrie starts")   # his own team: off
        f = G.goalie_flags([own], "2026-12-06", lambda lg, gid: self.SUM, self.rows(), lambda: {}, bk)
        self.assertIn("off the ticket", f[0])

    def test_projected_backup_is_named_while_waiting(self):
        f = self.run_(self.rows(away_st="Likely"),
                      lambda g, r: " -- not the usual starter (3 starts; X has 20)" if g == "Eric Comrie" else "")
        self.assertEqual(len(f), 1)
        self.assertIn("waits for the confirmed starter -- PROJECTED BACKUP", f[0])

    def test_other_side_projected_backup_named_in_why(self):
        # Dec 16 midday: COL ML vs NYI's projected backup Varlamov read 'rule 21 takes it off if confirmed'
        bk = lambda g, r: " -- not the usual starter (3 starts; X has 20)" if g == "Eric Comrie" else ""
        leg = {"label": "Anaheim Ducks ML -200", "team": "ANA", "kind": "ml", "lg": "nhl", "id": "401892875",
               "why": "Winnipeg projects backup Eric Comrie"}
        f = G.goalie_flags([leg], "2026-12-06", lambda lg, gid: self.SUM, self.rows(away_st="Likely"), lambda: {}, bk)
        self.assertEqual(len(f), 1)
        self.assertIn("waits for the confirmed starter", f[0])
        self.assertIn("facing a backup is the case", f[0])
        self.assertNotIn("takes it off", f[0])
        own = dict(leg, label="Winnipeg Jets ML +170", team="WPG", why="Comrie starts")
        f = G.goalie_flags([own], "2026-12-06", lambda lg, gid: self.SUM, self.rows(away_st="Likely"), lambda: {}, bk)
        self.assertIn("takes it off if confirmed", f[0])

    def test_other_side_usual_starter_likely_does_not_wait(self):
        # Dec 16 build: PHI ML waited on NYR's Garand (Likely, usual starter) and the link needed --force
        leg = {"label": "Anaheim Ducks ML -200", "team": "ANA", "kind": "ml", "lg": "nhl", "id": "401892875"}
        f = G.goalie_flags([leg], "2026-12-06", lambda lg, gid: self.SUM, self.rows(away_st="Likely"), lambda: {},
                           lambda g, r: "")
        self.assertEqual(len(f), 1)
        self.assertIn("rule 21 holds", f[0])
        own = dict(leg, label="Winnipeg Jets ML +170", team="WPG")          # his own team still waits
        f = G.goalie_flags([own], "2026-12-06", lambda lg, gid: self.SUM, self.rows(away_st="Likely"), lambda: {},
                           lambda g, r: "")
        self.assertIn("waits for the confirmed starter", f[0])
        tot = dict(leg, kind="team_over", label="Anaheim Ducks Alt Total Goals: Over 2.5 -150")
        f = G.goalie_flags([tot], "2026-12-06", lambda lg, gid: self.SUM, self.rows(away_st="Likely"), lambda: {},
                           lambda g, r: "")
        self.assertIn("waits for the confirmed starter", f[0])

    def test_usual_starter_injured_is_not_a_backup(self):
        """Dec 16 audit C: COL's Wedgewood tagged PROJECTED BACKUP while Blackwood was on the injured list."""
        import nhl_goalies as NG
        roster = {"Winnipeg Jets": [("Connor Hellebuyck", 20, .910), ("Eric Comrie", 9, .890)]}
        f = G.goalie_flags([self.LEG], "2026-12-06", lambda lg, gid: self.SUM, self.rows(away_st="Likely"),
                           lambda: roster, NG.flag, injured_fn=lambda: {"Connor Hellebuyck"})
        self.assertFalse(any("PROJECTED BACKUP" in x for x in f), f)
        f = G.goalie_flags([self.LEG], "2026-12-06", lambda lg, gid: self.SUM, self.rows(away_st="Likely"),
                           lambda: roster, NG.flag, injured_fn=lambda: set())
        self.assertTrue(any("PROJECTED BACKUP" in x for x in f), f)

    def test_goalie_back_to_back(self):
        leg = {"label": "Winnipeg Jets ML -200", "lg": "nhl", "id": "401892875", "kind": "ml"}
        last = lambda day: {"Winnipeg Jets": "Eric Comrie", "Anaheim Ducks": "John Gibson"}
        f = G.goalie_flags([leg], "2026-12-06", lambda lg, gid: self.SUM, self.rows(), lambda: {},
                           lambda g, r: "", last)
        self.assertEqual(len(f), 1)
        self.assertIn("Eric Comrie also started last night (back-to-back in net): rule 21, off the ticket", f[0])
        other = dict(leg, label="Anaheim Ducks ML -200")
        f = G.goalie_flags([other], "2026-12-06", lambda lg, gid: self.SUM, self.rows(), lambda: {},
                           lambda g, r: "", last)
        self.assertIn("the other side's goalie is tired", f[0])

    def test_team_total_reads_only_the_other_net(self):
        # Dec 13 build: a team-total under waited on its own goalie
        flag = lambda g, r: " -- not the usual starter (3 starts; X has 20)" if g == "Eric Comrie" else ""
        leg = {"label": "Winnipeg Jets Alt Total Goals: Under 3.5 -215", "lg": "nhl", "id": "401892875",
               "kind": "team_under", "team": "WPG"}
        f = G.goalie_flags([leg], "2026-12-06", lambda lg, gid: self.SUM, self.rows(away_st="Likely"), lambda: {}, flag)
        self.assertEqual(f, [])
        other = dict(leg, label="Anaheim Ducks Alt Total Goals: Under 3.5 -215", team="ANA")
        f = G.goalie_flags([other], "2026-12-06", lambda lg, gid: self.SUM, self.rows(away_st="Likely"), lambda: {}, flag)
        self.assertIn("PROJECTED BACKUP", f[0])

    def test_last_night_starters(self):
        def get(url):
            if "scoreboard" in url:
                self.assertIn("dates=20261209", url)
                return {"events": [{"id": "9"}]}
            return {"boxscore": {"players": [{"team": {"displayName": "Florida Panthers"}, "statistics": [
                {"name": "forwards", "athletes": [{"athlete": {"displayName": "A"}}]},
                {"name": "goalies", "athletes": [{"athlete": {"displayName": "Jacob Markstrom"}}]}]}]}}
        self.assertEqual(G.last_night_starters("2026-12-10", get), {"Florida Panthers": "Jacob Markstrom"})

    def test_both_usual_and_confirmed_pass(self):
        self.assertEqual(self.run_(self.rows()), [])

    def test_missing_game_and_dead_feed(self):
        self.assertIn("no DailyFaceoff starters", self.run_(lambda day: [])[0])

        def boom(day):
            raise OSError("down")
        self.assertIn("starters not readable", self.run_(boom)[0])
        self.assertEqual(G.goalie_flags([{"lg": "nba", "id": "1"}], "d", rows_fn=boom), [])

    def test_day_from_folder(self):
        self.assertTrue(G._day("work/slate_dec07/ticket_script.json").endswith("-12-07"))


class BlowoutTest(unittest.TestCase):
    S = {"pickcenter": [{"details": "OKC -12.5"}]}

    def test_over_on_big_favourite_and_under_on_big_dog(self):
        legs = [{"label": "SGA: 25+ Points -300", "lg": "nba", "id": "1", "player": "SGA", "team": "OKC", "line_text": "25+"},
                {"label": "Sabonis: Under 20.5 Points -250", "lg": "nba", "id": "1", "player": "Sabonis", "team": "SAC",
                 "line_text": "U20.5"},
                {"label": "Holmgren: Under 15.5 Points -250", "lg": "nba", "id": "1", "player": "Holmgren", "team": "OKC",
                 "line_text": "U15.5"},
                {"label": "Murray: 20+ Points -250", "lg": "nba", "id": "1", "player": "Murray", "team": "SAC", "line_text": "20+"}]
        f = G.blowout_flags(legs, lambda lg, gid: self.S)
        self.assertEqual(len(f), 3)
        self.assertIn("SGA", f[0])
        self.assertIn("Sabonis", f[1])
        self.assertIn("Murray", f[2])
        self.assertIn("rule 38", f[2])

    def test_near_blowout_note(self):
        L = {"label": "Murray: 20+ Points -250", "lg": "nba", "id": "1", "player": "Murray", "team": "SAC", "line_text": "20+"}
        self.assertIn("NEAR 10", G.near_blowout(L, lambda lg, gid: {"pickcenter": [{"details": "OKC -9.5"}]}))
        self.assertEqual(G.near_blowout(L, lambda lg, gid: {"pickcenter": [{"details": "OKC -6.5"}]}), "")
        self.assertEqual(G.near_blowout(L, lambda lg, gid: {"pickcenter": [{"details": "OKC -12.5"}]}), "")
        U = dict(L, label="Murray: Under 20.5 Points", line_text="U20.5")
        self.assertEqual(G.near_blowout(U, lambda lg, gid: {"pickcenter": [{"details": "OKC -9.5"}]}), "")

    def test_small_spread_and_unparsed(self):
        leg = [{"label": "X: 20+ -250", "lg": "nba", "id": "1", "player": "X", "team": "GS"}]
        self.assertEqual(G.blowout_flags(leg, lambda lg, gid: {"pickcenter": [{"details": "GS -3.5"}]}), [])
        self.assertEqual(G.blowout_flags(leg, lambda lg, gid: {"pickcenter": [{"details": "EVEN"}]}), [])
        self.assertEqual(G.spread_of({"pickcenter": [{"details": "GS -3.5"}]}), ("GS", 3.5))

    def test_leg_without_team_is_named_not_skipped(self):
        # Dec 8 audit A: 61 props on the Dec 1-3 tickets had no team and the check passed them in silence
        leg = [{"label": "X: 20+ -250", "lg": "nba", "id": "1", "player": "X"}]
        f = G.blowout_flags(leg, lambda lg, gid: {})
        self.assertEqual(len(f), 1)
        self.assertIn("blowout check not run", f[0])


class NflTest(unittest.TestCase):
    def test_own_qb_out_takes_a_catches_leg_off(self):
        S = {"injuries": [{"team": {"abbreviation": "ARI"}, "injuries": [
            {"athlete": {"displayName": "Jacoby Brissett", "position": {"abbreviation": "QB"}}, "status": "Out"}]}]}
        legs = [{"label": "Trey McBride: 5+ Receptions -330", "lg": "nfl", "id": "7", "kind": "prop",
                 "market": "Receptions", "team": "ARI", "player": "Trey McBride"},
                {"label": "Jaxon Smith-Njigba: 80+ Receiving Yards -300", "lg": "nba", "id": "8"}]
        f = G.nfl_flags(legs, lambda lg, gid: S)
        self.assertEqual(len(f), 1)
        self.assertIn("take it off", f[0])
        self.assertEqual(G.nfl_flags([legs[1]], lambda lg, gid: S), [])


class WhyTest(unittest.TestCase):
    def test_record_only_flagged(self):
        f = G.why_flags([REC, GOOD])
        self.assertEqual(len(f), 1)
        self.assertIn("Edmonton", f[0])

    def test_college_leg_needs_peer_record(self):
        wich = {"label": "Wichita State Shockers ML -275", "kind": "ml", "lg": "ncaab",
                "why": "matchup: Wichita's offense scored 85+ in 7 of 10 vs a K-State defense allowing 100"}
        self.assertTrue(any("record vs opponents of tonight's level" in x for x in G.why_flags([wich])))
        ok = dict(wich, why=wich["why"] + "; peers: 4-1 vs opponents rated -0.3+")
        self.assertEqual(G.why_flags([ok]), [])
        mer = {"label": "Mercer Bears +27.5 -320", "kind": "spread", "lg": "ncaaf", "why": "Mercer 11-2"}
        self.assertTrue(any("record vs opponents" in x for x in G.why_flags([mer])))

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
            flags = G.gate(bad, logs, NOINJ, NOG)
            self.assertTrue(any(x.startswith("rule 31") for x in flags))
            self.assertTrue(any(x.startswith("log: ") for x in flags))
            self.assertTrue(any(x.startswith("why: ") for x in flags))
            self.assertEqual(G.gate(ok, logs, NOINJ, NOG), [])
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(G.main(["send_gate.py", ok], logs, NOINJ, NOG), 0)
                self.assertEqual(G.main(["send_gate.py", bad, ok], logs, NOINJ, NOG), 1)

    def test_named_backup_note_does_not_block(self):
        # Dec 15 build: gambly_link reads gate() directly; 'rule 21 holds' blocked the ticket link
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "b.json")
            json.dump([GOOD], open(p, "w"))
            note = lambda legs, day: ["goalie: X ML -- Y starts Z: named in the why -- rule 21 holds (facing a backup)"]  # noqa: E731
            self.assertEqual(G.gate(p, lambda p: [], NOINJ, note), [])

    def test_gate_runs_rule39_on_script_tickets(self):
        prop = dict(SOG, id="9", why="x")
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "ticket_script.json")
            with open(p, "w") as f:
                json.dump([prop], f)
            flags = G.gate(p, lambda p: [], NOINJ, NOG)
            self.assertTrue(any(x.startswith("rule 39") and "not a floor leg" in x for x in flags))
            q = os.path.join(d, "other.json")
            with open(q, "w") as f:
                json.dump([prop], f)
            self.assertFalse(any(x.startswith("rule 39") for x in G.gate(q, lambda p: [], NOINJ, NOG)))

    def test_slip_gets_slip_rules_not_ticket_rules(self):
        # Dec 14 audit D: the Dec 13 slip (5 BUF@GB legs) was flagged 'rule 13' and 'same script'
        legs = [dict(lg="nfl", id="7", kind="spread", team="BUF", label="Buffalo Bills +3.5 -265", line=3.5, why="x"),
                dict(lg="nfl", id="7", kind="team_under", team="GB", label="Green Bay Packers Team Total Under 27.5 -186",
                     line=27.5, why="x"),
                dict(lg="nfl", id="7", kind="under", label="BUF @ GB Under 59.5 -110", line=59.5, why="x")]
        with tempfile.TemporaryDirectory() as d:
            for name in ("sgp_long.json", "ticket_x.json"):
                with open(os.path.join(d, name), "w") as f:
                    json.dump(legs, f)
            slip = G.gate(os.path.join(d, "sgp_long.json"), lambda p: [], NOINJ, NOG)
            tick = G.gate(os.path.join(d, "ticket_x.json"), lambda p: [], NOINJ, NOG)
        self.assertFalse(any(x.startswith(("rule 13", "same script")) for x in slip))
        self.assertTrue(any(x.startswith("rule 13") for x in tick))

    def test_label_only_props_get_player_checks(self):
        legs = G.with_player([{"label": "Tyrese Maxey: 15+ Points", "kind": "prop", "lg": "nba", "id": "1"},
                              {"label": "Philadelphia 76ers ML -194", "kind": "ml", "lg": "nba", "id": "1"}])
        self.assertEqual(legs[0]["player"], "Tyrese Maxey")
        self.assertNotIn("player", legs[1])
        # the blowout check now sees him (and asks for his team) instead of skipping the leg
        flags = G.blowout_flags(legs, lambda lg, gid: {})
        self.assertTrue(any("Tyrese Maxey" in x and "without its team" in x for x in flags))

    def test_official_nba_report_rows(self):
        rows = G.official_rows({"rows": [{"team": "San Antonio Spurs", "player": "Quaintance, Jayden", "status": "Out"},
                                         {"team": "San Antonio Spurs", "player": "Wembanyama, Victor", "status": "Questionable"}]})
        self.assertEqual(rows, {"NBA official: San Antonio Spurs": [["Jayden Quaintance", "Out"], ["Victor Wembanyama", "Questionable"]]})
        L = [{"lg": "nba", "id": "1", "player": "Jayden Quaintance", "label": "Jayden Quaintance: 4+ Rebounds"}]
        flags = G.status_flags(L, lambda lg, gid: {"injuries": []}, league_fn=lambda lg: rows)
        self.assertEqual(flags, ["status: Jayden Quaintance: 4+ Rebounds -- Jayden Quaintance is Out: off the ticket"])

    def test_total_hit_flags(self):
        legs = [{"lg": "nhl", "id": "1", "kind": "total", "label": "Carolina Hurricanes Alt Total Goals: Over 3.5", "price": "-196",
                 "game": "New York Islanders @ Carolina Hurricanes"},
                {"lg": "nhl", "id": "1", "kind": "ml", "label": "CAR ML -430"}]
        seen = []

        def note(lg, game, text):
            seen.append((game, text))
            return " (season 18 of 30 -- SHORT: x)" if "Over 3.5" in text else ""
        flags = G.total_hit_flags(legs, lambda lg, gid: {}, note)
        self.assertEqual(len(flags), 1)
        self.assertIn("Carolina Hurricanes Alt Total Goals: Over 3.5", flags[0])
        self.assertEqual(seen[0], ("New York Islanders @ Carolina Hurricanes", "Carolina Hurricanes Alt Total Goals: Over 3.5 -196"))

    def test_folder_uses_current_tickets_only(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("ticket_script_night.json", "ticket_script_night_v2.json"):
                json.dump([GOOD], open(os.path.join(d, n), "w"))
            self.assertEqual([os.path.basename(p) for p in G.targets([d])], ["ticket_script_night_v2.json"])


class LowTotalTest(unittest.TestCase):
    def test_rushing_and_td_flagged_under_42(self):
        s = {"pickcenter": [{"overUnder": 39.5}]}
        legs = [dict(lg="nfl", kind="prop", id="1", label="Jordan Mason: 40+ Rushing Yards", market="Rushing Yards"),
                dict(lg="nfl", kind="prop", id="1", label="Rhamondre Stevenson anytime TD", market="Anytime Touchdown Scorer"),
                dict(lg="nfl", kind="prop", id="1", label="Hunter Henry: 20+ Receiving Yards", market="Receiving Yards"),
                dict(lg="nfl", kind="ml", id="1", label="MIN ML", team="MIN")]
        out = G.low_total_flags(legs, summary=lambda lg, gid: s)
        self.assertEqual(len(out), 2)
        self.assertIn("39.5", out[0])
        self.assertEqual(G.low_total_flags(legs, summary=lambda lg, gid: {"pickcenter": [{"overUnder": 47.5}]}), [])


class QuestionableCaseTest(unittest.TestCase):
    def test_case_naming_questionable_player(self):
        s = {"injuries": [{"injuries": [{"athlete": {"displayName": "Lauri Markkanen"}, "status": "Questionable"},
                                        {"athlete": {"displayName": "Svi Mykhailiuk"}, "status": "Out"}]}]}
        legs = [dict(lg="nba", id="1", kind="ml", team="LAL", label="LAL ML -245",
                     why="Utah without Mykhailiuk; Markkanen Questionable after missing 3")]
        out = G.questionable_case_flags(legs, summary=lambda lg, gid: s)
        self.assertEqual(len(out), 1)
        self.assertIn("Lauri Markkanen", out[0])
        legs[0]["why"] = "Utah without Mykhailiuk"
        self.assertEqual(G.questionable_case_flags(legs, summary=lambda lg, gid: s), [])

    def test_case_checked_against_league_lists_for_this_game_only(self):
        s = {"injuries": [], "header": {"competitions": [{"competitors": [
            {"team": {"displayName": "San Antonio Spurs"}}, {"team": {"displayName": "Boston Celtics"}}]}]}}
        league = {"NBA official: San Antonio Spurs": [["Victor Wembanyama", "Questionable"]],
                  "Utah Jazz": [["Isaiah Collier", "Questionable"]]}
        legs = [dict(lg="nba", id="1", kind="ml", team="BOS", label="BOS ML -200",
                     why="Wembanyama questionable, Collier irrelevant")]
        out = G.questionable_case_flags(legs, summary=lambda lg, gid: s, league_fn=lambda lg: league)
        self.assertEqual(len(out), 1)
        self.assertIn("Victor Wembanyama", out[0])
        legs[0]["why"] = "Wembanyamas"   # whole word only
        self.assertEqual(G.questionable_case_flags(legs, summary=lambda lg, gid: s, league_fn=lambda lg: league), [])


class RosterForTest(unittest.TestCase):
    def test_accent_insensitive(self):
        r = {"Montréal Canadiens": [("Jacob Fowler", 21, 0.907)]}
        self.assertEqual(G._roster_for(r, "Montreal Canadiens"), r["Montréal Canadiens"])
        self.assertIsNone(G._roster_for(r, "Ottawa Senators"))


class RosterCacheTest(unittest.TestCase):
    """Dec 14 hourly: the NHL roster pull (33 requests) ran once per NHL moneyline; one copy per 10 minutes."""

    def test_one_fetch_and_empty_not_kept(self):
        import nhl_goalies
        from unittest.mock import patch
        G._ROSTER_CACHE.clear()
        with patch.object(nhl_goalies, "team_goalies", return_value={}) as tg:
            self.assertEqual(G._rosters(), {})
            self.assertEqual(G._rosters(), {})
            self.assertEqual(tg.call_count, 2)          # NHL unreachable: try again next time
        with patch.object(nhl_goalies, "team_goalies", return_value={"Ottawa Senators": []}) as tg:
            G._rosters()
            G._rosters()
            self.assertEqual(tg.call_count, 1)
        G._ROSTER_CACHE.clear()



class TeammateNotesTest(unittest.TestCase):
    def test_fresh_same_position_out_is_noted(self):
        import datetime as dt
        leg = {"lg": "nba", "id": "9", "player": "Zach Edey", "team": "MEM", "side": "under",
               "label": "Zach Edey: Under 17.5 Pts + Reb -102"}
        inj = {"injuries": [{"injuries": [
            {"status": "Out", "date": "2026-12-17T00:04Z", "athlete": {"displayName": "Quinten Post",
                                                                      "position": {"abbreviation": "C"}}},
            {"status": "Out", "date": "2026-11-23T23:07Z", "athlete": {"displayName": "Old Center",
                                                                      "position": {"abbreviation": "C"}}},
            {"status": "Out", "date": "2026-12-17T00:04Z", "athlete": {"displayName": "Some Guard",
                                                                      "position": {"abbreviation": "G"}}}]}]}
        pos = lambda lg, tm: {"Zach Edey": "C", "Quinten Post": "C", "Old Center": "C", "Some Guard": "G"}
        now = dt.datetime(2026, 12, 17, 0, 10, tzinfo=dt.timezone.utc)
        out = G.teammate_notes([leg], lambda lg, gid: inj, pos, now)
        self.assertEqual(len(out), 1)
        self.assertIn("Quinten Post (C)", out[0])
        self.assertEqual(G.teammate_notes([dict(leg, side="over")], lambda lg, gid: inj, pos, now), [])

    def test_assists_under_next_to_an_absent_guard(self):
        # Dec 16 slip B: Spencer u7.5 assists, Jerome out since Dec 10 -> 8 assists
        import datetime as dt
        leg = {"lg": "nba", "id": "9", "player": "Cam Spencer", "team": "MEM", "side": "under",
               "market": "Assists", "label": "Cam Spencer: Under 7.5 Assists -114"}
        inj = {"injuries": [{"injuries": [{"status": "Out", "date": "2026-12-10T19:22Z",
                                           "athlete": {"displayName": "Ty Jerome", "position": {"abbreviation": "G"}}}]}]}
        pos = lambda lg, tm: {"Cam Spencer": "G", "Ty Jerome": "G"}
        now = dt.datetime(2026, 12, 16, 20, 0, tzinfo=dt.timezone.utc)
        out = G.teammate_notes([leg], lambda lg, gid: inj, pos, now)
        self.assertEqual(len(out), 1)
        self.assertIn("Ty Jerome", out[0])
        self.assertEqual(G.teammate_notes([dict(leg, market="Points", label="x")], lambda lg, gid: inj, pos, now), [])


class OldAbsenceWhyTest(unittest.TestCase):
    def test_old_absences_alone_flag(self):
        mia = {"lg": "nba", "kind": "ml", "label": "Miami Heat ML -122",
               "why": "Memphis is without Jerome, Boozer, Lopez, GG Jackson and Saunders; Miami has no one out and is 7-5 on the road"}
        self.assertTrue(any("none marked NEW" in x for x in G.why_flags([mia])))
        hou = dict(mia, why="Milwaukee is 1-12 on the road and without Myles Turner, Jaime Jaquez Jr. (new)")
        self.assertFalse(any("none marked NEW" in x for x in G.why_flags([hou])))
        phi = dict(mia, lg="nhl", why="The Rangers played last night and are without Tolvanen")
        self.assertFalse(any("none marked NEW" in x for x in G.why_flags([phi])))


class ComboFlagsTest(unittest.TestCase):
    def test_slip_c_keeps_three_a_game(self):
        legs = [{"lg": "nba", "id": "1", "label": f"P{i}: 10+ Points"} for i in range(3)]
        self.assertEqual(G.combo_flags(legs), [])
        flags = G.combo_flags(legs + [{"lg": "nba", "id": "1", "label": "P9: 10+ Points"}])
        self.assertEqual(len(flags), 1)
        self.assertIn("rule 53: 4 legs", flags[0])

class GateNotesTest(unittest.TestCase):
    def test_nhl_flip_note_reaches_gate(self):
        import tempfile
        d = tempfile.mkdtemp()
        leg = {"lg": "nhl", "kind": "ml", "label": "WSH ML -172", "price": "-172", "id": "1", "team": "WSH"}
        for name in ("ticket_script.json", "combo_c.json"):
            with open(os.path.join(d, name), "w") as f:
                json.dump({"legs": [leg]}, f)
        out = G.gate_notes(os.path.join(d, "ticket_script.json"))
        self.assertTrue(any("WSH ML -172" in x and "rule-48" in x for x in out))
        self.assertEqual(G.gate_notes(os.path.join(d, "combo_c.json")), [])
        self.assertEqual(G.gate_notes(os.path.join(d, "missing.json")), [])


class EarlyStartFlagsTest(unittest.TestCase):
    def test_flags_before_cut(self):
        import send_gate as G
        legs = [{"lg": "nhl", "id": "1", "label": "OTT ML"}, {"lg": "nhl", "id": "2", "label": "PHI ML"}]
        dates = {"1": "2026-12-18T18:00Z", "2": "2026-12-19T00:00Z"}
        out = G.early_start_flags(legs, summary=lambda lg, g: {"header": {"competitions": [{"date": dates[g]}]}})
        self.assertEqual(out, ["early start: OTT ML -- game starts 1:00 PM ET, before the 4:30 PM ET cut"])


class OpposingBoardsTest(unittest.TestCase):
    def test_pair_noted(self):
        import send_gate as G
        legs = [{"kind": "prop", "id": "1", "team": "OKC", "market": "Rebounds", "line": 5.5, "label": "Hart 6+"},
                {"kind": "prop", "id": "1", "team": "CHA", "market": "Rebounds", "line": 5.5, "label": "Diabate 6+"},
                {"kind": "prop", "id": "2", "team": "SAC", "market": "Rebounds", "line": 5.5, "label": "Sabonis 6+"}]
        out = G.opposing_boards_notes(legs)
        self.assertEqual(len(out), 1)
        self.assertIn("Hart 6+; Diabate 6+", out[0])
        self.assertEqual(G.opposing_boards_notes(legs[1:]), [])


class EarlyTicketStartTest(unittest.TestCase):
    def test_early_ticket_only_flags_started_games(self):
        import datetime as dt
        legs = [dict(lg="nfl", id="1", label="WSH ML"), dict(lg="nfl", id="2", label="DEN ML")]
        dates = {"1": "2026-12-20T18:00Z", "2": "2026-12-20T21:25Z"}
        sm = lambda lg, g: {"header": {"competitions": [{"date": dates[g]}]}}
        now = dt.datetime(2026, 12, 20, 19, 0, tzinfo=dt.timezone.utc)
        out = G.early_start_flags(legs, summary=sm, early=True, now=now)
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0].startswith("started: WSH ML"))
        self.assertEqual(len(G.early_start_flags(legs, summary=sm)), 2)    # ticket A: both before the cut

    def test_early_ticket_flags_evening_game(self):
        import datetime as dt
        legs = [dict(lg="nba", id="3", label="BOS ML")]
        sm = lambda lg, g: {"header": {"competitions": [{"date": "2026-12-21T00:00Z"}]}}    # 7:00 PM ET
        now = dt.datetime(2026, 12, 20, 16, 0, tzinfo=dt.timezone.utc)
        out = G.early_start_flags(legs, summary=sm, early=True, now=now)
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0].startswith("late game: BOS ML"))


class NearEvenUnderTest(unittest.TestCase):
    def test_note_on_near_even_under_only(self):
        legs = [dict(kind="prop", side="under", label="A u7.5 ast -114", price="-114"),
                dict(kind="prop", side="under", label="B u3.5 reb -400", price="-400"),
                dict(kind="prop", side="over", label="C 10+ pts -150", price="-150")]
        out = G.near_even_under_notes(legs)
        self.assertEqual(len(out), 1)
        self.assertIn("A u7.5", out[0])


class OwnQbOutTest(unittest.TestCase):
    def test_note_when_backed_team_lacks_its_qb(self):
        inj = [{"team": {"abbreviation": "CLE"}, "injuries": [
            {"athlete": {"displayName": "Deshaun Watson", "position": {"abbreviation": "QB"}}, "status": "Out"}]},
               {"team": {"abbreviation": "NYG"}, "injuries": []}]
        lead = [{"team": {"abbreviation": "CLE"}, "leaders": [{"name": "passingYards", "leaders": [
            {"athlete": {"displayName": "Deshaun Watson"}}]}]}]
        sm = lambda lg, g: {"injuries": inj, "leaders": lead}
        self.assertEqual(G.own_qb_out_notes([dict(lg="nfl", id="1", kind="ml", team="CLE", label="CLE ML")],
                                            summary=lambda lg, g: {"injuries": inj}), [])   # not the leading passer
        legs = [dict(lg="nfl", id="1", kind="spread", team="CLE", line=3.5, label="CLE +3.5"),
                dict(lg="nfl", id="1", kind="spread", team="NYG", line=-3.5, label="NYG -3.5")]
        out = G.own_qb_out_notes(legs, summary=sm)
        self.assertEqual(len(out), 1)
        self.assertIn("CLE +3.5", out[0])


class NhlBackToBackTest(unittest.TestCase):
    def test_note_without_shots_case(self):
        legs = [dict(lg="nhl", id="1", kind="ml", team="NJ", label="NJ ML", why="NSH starts backup Annunen"),
                dict(lg="nhl", id="2", kind="ml", team="BOS", label="BOS ML", why="BOS outshot its last 5 opponents")]
        out = G.nhl_b2b_notes(legs, played=lambda L: True)
        self.assertEqual([o.split(" -- ")[0] for o in out], ["note: NJ ML"])
        self.assertEqual(G.nhl_b2b_notes(legs, played=lambda L: False), [])

    def test_played_day_before_reads_board(self):
        sm = lambda lg, g: {"header": {"competitions": [{"date": "2026-12-21T00:00Z"}]}}
        board = {"events": [{"competitions": [{"competitors": [{"team": {"abbreviation": "NJ"}}]}]}]}
        self.assertTrue(G._played_day_before("nhl", "1", "NJ", summary=sm, board=board))
        self.assertFalse(G._played_day_before("nhl", "1", "NSH", summary=sm, board=board))


class NbaHomeFavTest(unittest.TestCase):
    def test_home_favourite_in_band_gets_note(self):
        leg = {"lg": "nba", "kind": "ml", "team": "MIA", "price": "-300", "label": "Miami Heat ML -300", "id": "1"}
        self.assertEqual(len(G.nba_home_fav_notes([leg], home=lambda L: True)), 1)
        self.assertEqual(G.nba_home_fav_notes([leg], home=lambda L: False), [])
        leg["price"] = "-700"
        self.assertEqual(G.nba_home_fav_notes([leg], home=lambda L: True), [])

    def test_is_home_reads_header(self):
        sm = {"header": {"competitions": [{"competitors": [{"homeAway": "home", "team": {"abbreviation": "MIA"}},
                                                           {"homeAway": "away", "team": {"abbreviation": "SAC"}}]}]}}
        self.assertTrue(G._is_home("nba", "1", "MIA", summary=lambda lg, g: sm))
        self.assertFalse(G._is_home("nba", "1", "SAC", summary=lambda lg, g: sm))


class SummaryMemoTest(unittest.TestCase):
    def test_one_fetch_per_game(self):
        import live_legs
        calls = []
        real = live_legs.fetch
        live_legs.fetch = lambda lg, gid: calls.append(gid) or {"id": gid}
        try:
            G._SUMMARIES.clear()
            G._summary("nba", "9"); G._summary("nba", "9"); G._summary("nba", "8")
        finally:
            live_legs.fetch = real
            G._SUMMARIES.clear()
        self.assertEqual(calls, ["9", "8"])


class PlaceholderWhyTest(unittest.TestCase):
    def test_flags_placeholder(self):
        legs = [{"label": "A: 5+ Points -820", "why": "clears send_gate (clean_steps); write the game reason before sending"},
                {"label": "B: 10+ Points", "why": "averages 22 and the opponent allows the most points to guards"}]
        out = G.placeholder_notes(legs)
        self.assertEqual(len(out), 1)
        self.assertIn("1 leg(s)", out[0])
        self.assertIn("A: 5+ Points -820", out[0])
        self.assertEqual(G.placeholder_notes(legs[1:]), [])


class NflMarketNoteTest(unittest.TestCase):
    def test_notes(self):
        legs = [{"lg": "nfl", "market": "Rushing Yards", "label": "Walker 40+ Rushing Yards"},
                {"lg": "nfl", "market": "Receptions", "label": "Kelce 3+ Receptions"},
                {"lg": "nfl", "market": "Anytime Touchdown Scorer", "label": "Walker TD"}]
        out = G.nfl_market_notes(legs)
        self.assertEqual(len(out), 2)
        self.assertIn("Rushing Yards board props ran short", out[0])


class AllFinalTest(unittest.TestCase):
    def test_final_and_not(self):
        import tempfile
        p = os.path.join(tempfile.mkdtemp(), "ticket_script.json")
        with open(p, "w") as f:
            json.dump([{"lg": "nba", "id": "1", "kind": "ml", "team": "LAL", "label": "LAL ML"}], f)
        done = lambda lg, gid: {"header": {"competitions": [{"status": {"type": {"completed": True}}}]}}
        live = lambda lg, gid: {"header": {"competitions": [{"status": {"type": {"completed": False}}}]}}
        self.assertTrue(G.all_final(p, done))
        self.assertFalse(G.all_final(p, live))
        self.assertFalse(G.all_final(p, lambda lg, gid: None))


class SmallPointsTest(unittest.TestCase):
    def test_small_step(self):
        legs = [{"lg": "nba", "market": "Points", "line": 4.5, "side": "over", "label": "Diabate: 5+ Points"},
                {"lg": "nba", "market": "Points", "line": 9.5, "side": "over", "label": "Maxey: 10+ Points"},
                {"lg": "nba", "market": "Rebounds", "line": 4.5, "side": "over", "label": "Diabate: 5+ Rebounds"}]
        out = G.small_points_notes(legs)
        self.assertEqual(len(out), 1)
        self.assertIn("Diabate: 5+ Points", out[0])


class NhlBothSidesTest(unittest.TestCase):
    def test_needs_special_teams(self):
        leg = {"lg": "nhl", "kind": "ml", "label": "MIN ML", "why": "LA backup Forsberg starts"}
        self.assertEqual(len(G.nhl_both_sides_notes([leg])), 1)
        self.assertEqual(G.nhl_both_sides_notes([dict(leg, why="MIN PK 85% vs LA PP 18%")]), [])


class CollegeMarginTest(unittest.TestCase):
    def test_short_college_ml_needs_own_margin(self):
        leg = {"lg": "ncaab", "kind": "ml", "price": "-900", "label": "Rice ML -900", "why": "TXSO 0-9 vs opponents rated -4.4+"}
        self.assertEqual(len(G.college_margin_notes([leg])), 1)
        self.assertEqual(G.college_margin_notes([dict(leg, why="Rice 7-5, avg margin +2.7")]), [])
        self.assertEqual(G.college_margin_notes([dict(leg, price="-300")]), [])


class PeerRecordWhyTest(unittest.TestCase):
    def test_peer_record_counts_as_matchup(self):
        self.assertTrue(G.MATCHUP.search("Coppin State is 0-9 vs opponents rated 0.7+ (peer_results)"))
        self.assertFalse(G.MATCHUP.search("JMU 9-4 and 5-2 at home"))


if __name__ == "__main__":
    unittest.main()
