import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import ticket_rules as R  # noqa: E402


class TicketRules(unittest.TestCase):
    def test_close_moneyline(self):
        b = R.broken([{"label": "Philadelphia 76ers ML -118", "kind": "ml", "price": "-118", "id": "1", "lg": "nba"},
                      {"label": "Buffalo Sabres ML -210", "kind": "ml", "price": "-210", "id": "2", "lg": "nhl"}])
        self.assertEqual(b, [])     # rule 12 retired Dec 14: no price limit on script tickets
        self.assertEqual(R.broken([{"label": "Dog ML +120", "kind": "ml", "price": "+120", "id": "3"}]), [])

    def test_filler_leg(self):
        b = R.broken([{"label": "Stephen Curry: 1+ Made Threes -2500", "kind": "prop", "price": "-2500", "id": "5"},
                      {"label": "Over 214.5 -210", "kind": "over", "price": "-210", "id": "6"}])
        # Dec 14: the -186..-400 price window (rules 15/32) is retired -- a price alone is never a block
        self.assertEqual(b, [])

    def test_game_over_and_player_over_are_one_bet(self):
        over = {"label": "Utah Mammoth @ Los Angeles Kings Over 6.5 +104", "kind": "over", "id": "9", "lg": "nhl", "price": "+104"}
        pts = {"label": "Logan Cooley: 1+ Points -186", "kind": "prop", "player": "Logan Cooley", "line_text": "1+", "id": "9", "lg": "nhl", "price": "-186"}
        self.assertTrue(any(x.startswith("same script") for x in R.broken([over, pts])))
        under = dict(pts, line_text="u0.5")
        self.assertFalse(any(x.startswith("same script") for x in R.broken([over, under])))
        self.assertFalse(any(x.startswith("same script") for x in R.broken([over, dict(pts, id="8")])))

    def test_nhl_shots_over_off(self):
        b = R.broken([{"label": "Mark Scheifele: 2+ Shots on Goal -170", "kind": "prop", "lg": "nhl", "id": "9",
                       "market": "Shots on Goal", "stat": "SOG", "line_text": "2+", "price": "-250"}])
        self.assertEqual(len(b), 1)
        self.assertTrue(b[0].startswith("rule 31: NHL shots-on-goal over Mark Scheifele"))
        self.assertEqual(R.broken([{"label": "Kyle Connor: 1+ Points -250", "kind": "prop", "lg": "nhl", "id": "9",
                                    "market": "Points", "line_text": "1+", "price": "-250"},
                                   {"label": "X: Under 2.5 Shots on Goal -150", "kind": "prop", "lg": "nhl", "id": "8",
                                    "market": "Shots on Goal", "line_text": "U2.5", "price": "-250"}]), [])

    def test_plus_money_leg(self):
        b = R.broken([{"label": "Jalen Johnson: 25+ Points +136", "kind": "prop", "price": "+136", "id": "1", "lg": "nba"},
                      {"label": "Utah @ LA Over 6.5 +104", "kind": "over", "price": "+104", "id": "2", "lg": "nhl"},
                      {"label": "Bey: 15+ Points -205", "kind": "prop", "price": "-205", "id": "3", "lg": "nba"}])
        self.assertEqual([x for x in b if not x.startswith("rule 49")], [])   # rule 28 retired Dec 14

    def test_soccer_away_or_draw(self):
        away = {"label": "Wolfsburg or draw -300", "kind": "dc", "lg": "ger2", "id": "1", "price": "-300", "side": "away"}
        home = dict(away, label="Newcastle or draw -300", side="home", id="2")
        bare = dict(away, label="Getafe or draw -280", id="3")
        del bare["side"]
        b = R.broken([away, home, bare])
        self.assertEqual([x.split(" -- ")[0] for x in b if x.startswith("rule 33")],
                         ["rule 33: away 'or draw' favourite Wolfsburg or draw -300",
                          "rule 33: soccer leg Getafe or draw -280 has no side saved"])
        self.assertFalse(R.broken([{"label": "Boston Celtics or draw?", "lg": "nba", "id": "4", "price": "-250"}]))

    def test_mid_price_leg(self):
        b = R.broken([{"label": "Tyrese Maxey: 25+ Points -125", "kind": "prop", "price": "-125", "id": "1", "lg": "nba"},
                      {"label": "New York Islanders ML -178", "kind": "ml", "price": "-178", "id": "2", "lg": "nhl"},
                      {"label": "Philadelphia 76ers ML -118", "kind": "ml", "price": "-118", "id": "3", "lg": "nba"},
                      {"label": "Donovan Mitchell: 20+ Points -186", "kind": "prop", "price": "-186", "id": "4", "lg": "nba"},
                      {"label": "Buffalo Sabres ML -210", "kind": "ml", "price": "-210", "id": "5", "lg": "nhl"}])
        self.assertEqual([x for x in b if x.startswith("rule 32")], [])     # retired Dec 14
        self.assertEqual([x for x in b if not x.startswith("rule 49")], [])   # rules 12 / 32 retired Dec 14

    def test_game_under_and_player_over_contradict(self):
        under = {"label": "CBJ @ NSH Under 5.5 -120", "kind": "under", "id": "7", "lg": "nhl", "price": "-120"}
        pt = {"label": "Kent Johnson: 1+ Points -148", "kind": "prop", "player": "Kent Johnson", "line_text": "1+",
              "id": "7", "lg": "nhl", "price": "-148"}
        self.assertTrue(any(x.startswith("opposite script") for x in R.broken([under, pt])))
        saved_as_total = dict(under, kind="total", side="under")
        self.assertTrue(any(x.startswith("opposite script") for x in R.broken([saved_as_total, pt])))
        self.assertFalse(any(x.startswith("opposite script") for x in R.broken([under, dict(pt, id="8")])))

    def test_dog_spread_and_favourite_team_under_are_one_bet(self):
        dog = {"label": "Texas Longhorns +13.5 -194", "kind": "spread", "team": "TEX", "id": "5", "lg": "ncaaf", "price": "-194"}
        tu = {"label": "Georgia Bulldogs team total Under 28.5 -170", "kind": "team_under", "team": "UGA", "id": "5",
              "lg": "ncaaf", "price": "-170"}
        self.assertTrue(any("underdog spread" in x for x in R.broken([dog, tu])))
        fav = dict(dog, label="Georgia Bulldogs -13.5 -110", team="UGA")
        self.assertFalse(any("underdog spread" in x for x in R.broken([fav, dict(tu, team="TEX")])))

    def test_one_line_per_player(self):
        legs = [{"label": "Joel Embiid: 20+ Points -290", "player": "Joel Embiid", "id": "1", "lg": "nba", "price": "-290"},
                {"label": "Joel Embiid: 25+ Points +114", "player": "Joel Embiid", "id": "1", "lg": "nba", "price": "+114"}]
        self.assertTrue(any(x.startswith("rule 23") for x in R.broken(legs)))
        self.assertFalse(any(x.startswith("rule 23") for x in R.broken(legs[:1])))

    def test_per_game_cap(self):
        legs = [{"label": f"P{i}: 20+ Points", "kind": "prop", "id": "9", "lg": "nba"} for i in range(3)]
        self.assertEqual([x for x in R.broken(legs[:2]) if not x.startswith("rule 49")], [])
        self.assertTrue(R.broken(legs)[0].startswith("rule 13: 3 legs from one nba game"))

    def test_folder_skips_one_game_scripts(self):
        with tempfile.TemporaryDirectory() as d:
            three = [{"label": f"P{i}", "kind": "prop", "id": "9", "lg": "nba"} for i in range(3)]
            for n in ("ticket_script.json", "ticket_script_game.json"):
                with open(os.path.join(d, n), "w") as f:
                    json.dump(three, f)
            self.assertEqual(list(R.check(d)), ["ticket_script.json"])
            for n in ("ticket_combined.json", "ticket.json", "ticket_user_fd1.json", "ticket_safe.json"):
                with open(os.path.join(d, n), "w") as f:
                    json.dump(three, f)
            self.assertEqual(list(R.check(d)), ["ticket_combined.json", "ticket_script.json"])


class MainOutput(unittest.TestCase):
    def test_clean_folder_names_every_rule(self):
        import contextlib
        import io
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), patch.object(R, "ufc_check", return_value={}):
                code = R.main(["ticket_rules.py", d])
        self.assertEqual(code, 0)
        self.assertIn("tickets OK by every coded rule", buf.getvalue().splitlines()[-1])


class UfcRules(unittest.TestCase):
    def test_close_winner_flagged_distance_not(self):
        card = {"link_legs": {"Core": {"legs": [
            {"text": "A vs B: doesn't go the distance", "price": "-500"},
            {"text": "Akbar Abdullaev to win vs Mairon Santos", "price": "-320"},
            {"text": "Pavel Andrusca to win vs Mehemmedeli Osmanli", "price": "-134"}]}}}
        self.assertEqual(R.ufc_broken(card),
                         ["rule 12: Core: close winner Pavel Andrusca to win vs Mehemmedeli Osmanli -134"])

    def test_durability_watch(self):
        card = {"bouts": [{"a": {"name": "A", "rec": "14-1-0", "ko": "12-0", "sub": "0-0"},
                           "b": {"name": "B", "rec": "18-8-0", "ko": "12-1", "sub": "1-1"}},
                          {"a": {"name": "C", "rec": "11-3-0", "ko": "9-2", "sub": "0-1"},
                           "b": {"name": "D", "rec": "8-1-0", "ko": "8-1", "sub": "0-0"}}],
                "link_legs": {"T": {"legs": [{"text": "B vs A: doesn't go the distance"},
                                             {"text": "C vs D: under 1.5 rounds"}]}}}
        w = R.ufc_durability(card)
        self.assertEqual(len(w), 1)
        self.assertIn("B vs A", w[0])
        self.assertIn("B 8%", w[0])

    def test_rule39_no_props_on_script_ticket(self):
        legs = [{"lg": "nhl", "id": "1", "kind": "ml", "team": "DAL", "label": "Dallas ML -198", "price": "-198"},
                {"lg": "nba", "id": "2", "kind": "prop", "player": "X", "team": "BOS", "label": "X: 20+ Points -250", "price": "-250"}]
        with tempfile.TemporaryDirectory() as d:
            for n in ("ticket_script.json", "ticket_safe.json"):
                with open(os.path.join(d, n), "w") as f:
                    json.dump(legs, f)
            got = R.check(d)
        self.assertEqual([x for x in got["ticket_script.json"] if x.startswith("rule 39")],
                         ["rule 39: player prop on the script ticket (X: 20+ Points -250) is not a floor leg -- run prop_hits and mark floor only if it clears"])
        self.assertFalse(any(x.startswith("rule 39") for x in got.get("ticket_safe.json", [])))
        legs[1]["floor"] = True
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ticket_script.json"), "w") as f:
                json.dump(legs, f)
            got = R.check(d)
        self.assertFalse(any(x.startswith("rule 39") for x in got.get("ticket_script.json", [])))
        legs[1].update(label="X anytime TD +120", market="Anytime Touchdown Scorer")
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ticket_script.json"), "w") as f:
                json.dump(legs, f)
            got = R.check(d)
        self.assertEqual([x for x in got["ticket_script.json"] if x.startswith("rule 39")],
                         ["rule 39: touchdown leg (X anytime TD +120) is never a floor leg"])
        legs[1].pop("price")
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ticket_script.json"), "w") as f:
                json.dump(legs, f)
            got = R.check(d)
        self.assertTrue(any("has no FanDuel price" in x for x in got["ticket_script.json"]))

    def test_rule39_legs_need_ids(self):
        legs = [{"lg": "nba", "id": "1", "kind": "ml", "team": "PHI", "label": "PHI ML -194", "price": "-194"},
                {"lg": "nba", "id": "1", "kind": "prop", "label": "Tyrese Maxey: 15+ Points", "floor": True, "price": "-300"},
                {"kind": "ml", "team": "MIN", "label": "MIN ML -240", "price": "-240"}]
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ticket_script.json"), "w") as f:
                json.dump(legs, f)
            got = [x for x in R.check(d)["ticket_script.json"] if "save it so every gate check runs" in x]
        self.assertEqual(got, ["rule 39: Tyrese Maxey: 15+ Points is missing team -- save it so every gate check runs",
                               "rule 39: MIN ML -240 is missing lg, id -- save it so every gate check runs"])

    def test_rule39_leg_cap(self):
        leg = {"lg": "nhl", "id": "1", "kind": "ml", "team": "DAL", "label": "Dallas ML -198", "price": "-198"}
        for n, want in ((4, False), (5, True)):   # 2-4 legs since Dec 14
            legs = [dict(leg, id=str(i), team=f"T{i}", label=f"T{i} ML -198") for i in range(n)]
            with tempfile.TemporaryDirectory() as d:
                for f in ("ticket_script.json", "ticket_safe.json"):
                    with open(os.path.join(d, f), "w") as fh:
                        json.dump(legs, fh)
                got = R.check(d)
            cap = [x for x in got.get("ticket_script.json", []) if "legs on the script ticket" in x]
            self.assertEqual(bool(cap), want)
            self.assertFalse(any("legs on the script ticket" in x for x in got.get("ticket_safe.json", [])))

    def test_big_receiving_note(self):
        legs = [{"lg": "nfl", "market": "Receiving Yards", "line": 40.0, "line_text": "40+", "label": "Kelce 40+ -182"},
                {"lg": "nfl", "market": "Receiving Yards", "line": 25.0, "line_text": "25+", "label": "X 25+"},
                {"lg": "nfl", "market": "Rushing Yards", "line": 60.0, "line_text": "60+", "label": "Y 60+"}]
        w = R.notes(legs)
        self.assertEqual(len(w), 1)
        self.assertIn("Kelce", w[0])
        self.assertEqual(R.broken(legs[1:]), [])

    def test_ml_reason_note(self):
        legs = [{"kind": "ml", "label": "A ML -200", "why": "BartTorvik #20 vs #100, better form"},
                {"kind": "ml", "label": "B ML -250", "why": "MEM without Grant and Jerome (ESPN, 3:35 PM)"},
                {"kind": "ml", "label": "C ML -220", "why": "Oettinger starts vs a backup"},
                {"kind": "spread", "label": "D -3.5", "why": "ratings"}]
        w = R.ml_reason_notes(legs)
        self.assertEqual(len(w), 1)
        self.assertIn("A ML -200", w[0])
        self.assertEqual(len(R.ml_reason_notes(legs)), 1)

    def test_total_note(self):
        legs = [{"kind": "team_under", "label": "IU u27.5", "why": "Indiana without its QB (ESPN)"},
                {"kind": "ml", "label": "SA ML", "why": "MEM without Grant"}]
        self.assertEqual([x.split(" -- ")[0] for x in R.total_notes(legs)], ["note: IU u27.5"])

    def test_rule42_streak_note(self):
        legs = [{"kind": "ml", "label": "WSH ML -205", "why": "TEN 1-10, lost 5 straight, 0-5 at home; WSH won 4 of 5"},
                {"kind": "ml", "label": "NYI ML -178", "why": "SJ lost 4 of 5, played last night, 5th straight road game"},
                {"kind": "team_under", "label": "IU u27.5", "why": "IU scored 27 or fewer in 6 of 8 vs real defenses"},
                {"kind": "ml", "label": "SA ML", "why": "MEM without Grant and Jerome; SA 12-3"}]
        got = R.streak_notes(legs)
        self.assertEqual([g.split(" -- ")[0] for g in got], ["note: WSH ML -205", "note: IU u27.5"])

    def test_qb_out_needs_backup_named(self):
        legs = [{"kind": "ml", "label": "WSH ML -290", "why": "ATL without starting QB Michael Penix Jr. (IR, NEW)"},
                {"kind": "ml", "label": "X ML", "why": "Y without QB Z; backup W is 0-4 as a starter"}]
        self.assertEqual([n.split(" -- ")[0] for n in R.qb_out_backup_notes(legs)], ["note: WSH ML -290"])

    def test_rule42_matchup_number_is_a_game_fact(self):
        legs = [{"kind": "ml", "label": "DEN ML -300",
                 "why": "LV defense allows 29.3 points and 140.8 rush yards a game; DEN allows 20.7; DEN 10-3"}]
        self.assertEqual(R.streak_notes(legs), [])

    def test_middle_band_note(self):
        card = {"bouts": [{"a": {"name": "A", "rec": "16-3-0", "ko": "12-1", "sub": "0-1"},
                           "b": {"name": "B", "rec": "12-2-0", "ko": "8-0", "sub": "4-0"}},
                          {"a": {"name": "C", "rec": "10-5-0", "ko": "5-3", "sub": "2-1"},
                           "b": {"name": "D", "rec": "8-1-0", "ko": "8-1", "sub": "0-0"}}],
                "link_legs": {"T": {"legs": [{"text": "A vs B: doesn't go the distance"},
                                             {"text": "C vs D: doesn't go the distance"}]}}}
        w = R.ufc_middle(card)
        self.assertEqual(len(w), 1)
        self.assertIn("A vs B", w[0])
        self.assertIn("most-stopped only 11%", w[0])
        self.assertEqual(R.ufc_durability(card), [])

    def test_method_leg_note(self):
        card = {"bouts": [{"a": {"name": "Chris Ewert", "rec": "9-2-0", "ko": "7-1", "sub": "0-0"},
                           "b": {"name": "Damian Pinas", "rec": "11-1-0", "ko": "10-0", "sub": "1-0"}},
                          {"a": {"name": "Junior Tafa", "rec": "8-5-0", "ko": "6-3", "sub": "0-0"},
                           "b": {"name": "Quentin Pasley", "rec": "9-0-0", "ko": "6-0", "sub": "1-0"}}],
                "link_legs": {"T": {"legs": [{"text": "Damian Pinas to win by KO/TKO vs Chris Ewert"},
                                             {"text": "Quentin Pasley to win by KO/TKO vs Junior Tafa"}]}}}
        w = R.ufc_middle(card)
        self.assertEqual(w, ["note: T: Damian Pinas to win by KO/TKO vs Chris Ewert -- "
                             "Chris Ewert stopped in only 9% of his fights"])

    def test_distance_watch(self):
        dur = {"rec": "20-1-0", "ko": "9-0", "sub": "5-0"}
        card = {"bouts": [{"a": dict(dur, name="A"), "b": dict(dur, name="B"),
                           "markets": {"rounds": [["Over 4.5", "-190"], ["Under 4.5", "+156"]]}},
                          {"a": dict(dur, name="C"), "b": dict(dur, name="D"),
                           "markets": {"rounds": [["Over 2.5", "-150"], ["Under 2.5", "+120"]]}},
                          {"a": dict(dur, name="E"), "b": {"name": "F", "rec": "10-5-0", "ko": "5-3", "sub": "2-1"},
                           "markets": {"rounds": [["Over 1.5", "-150"]]}}],
                "link_legs": {"T": {"legs": [{"text": "A vs B: goes the distance"},
                                             {"text": "C vs D: goes the distance"},
                                             {"text": "E vs F: goes the distance"}]}}}
        w = R.ufc_distance(card)
        self.assertEqual(len(w), 2)
        self.assertIn("A vs B", w[0])
        self.assertIn("5-round", w[0])
        self.assertIn("F 27%", w[1])

    def test_rule19_blocks_unplaced_finish_leg(self):
        card = {"id": "9", "name": "c", "bouts": [{"state": "pre", "a": {"name": "A", "rec": "14-1-0", "ko": "12-0", "sub": "0-0"},
                                                   "b": {"name": "B", "rec": "18-8-0", "ko": "12-1", "sub": "1-1"}}],
                "link_legs": {"T": {"legs": [{"text": "B vs A: doesn't go the distance"}]},
                              "Placed": {"legs": [{"text": "B vs A: doesn't go the distance"}]}}}
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "ufc.json")
            with open(p, "w") as f:
                json.dump({"cards": [card]}, f)
            with open(os.path.join(d, "ufc_picks.json"), "w") as f:
                json.dump({"9": {"_placed": ["Placed"]}}, f)
            got = R.ufc_check(p)["c"]
        self.assertEqual(len(got), 1)
        self.assertTrue(got[0].startswith("rule 19: T: B vs A"))

    def test_ufc_check_skips_finished_cards(self):
        legs = {"T": {"legs": [{"text": "X to win vs Y", "price": "-120"}]}}
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "ufc.json")
            with open(p, "w") as f:
                json.dump({"cards": [{"name": "done", "bouts": [{"state": "post"}], "link_legs": legs},
                                     {"name": "next", "bouts": [{"state": "pre"}], "link_legs": legs}]}, f)
            self.assertEqual(list(R.ufc_check(p)), ["next"])

    def test_placed_ticket_skipped(self):
        legs = {"Old": {"legs": [{"text": "X to win vs Y", "price": "-120"}]}}
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "ufc.json")
            with open(p, "w") as f:
                json.dump({"cards": [{"id": "9", "name": "c", "bouts": [{"state": "pre"}], "link_legs": legs}]}, f)
            with open(os.path.join(d, "ufc_picks.json"), "w") as f:
                json.dump({"9": {"_placed": ["Old"]}}, f)
            self.assertEqual(R.ufc_check(p), {})


class FilePathTest(unittest.TestCase):
    """Dec 8 audit D: a ticket FILE passed to ticket_rules was never read and the run said 'tickets OK'."""

    def test_file_is_checked_and_empty_input_refused(self):
        import tempfile, json as _j
        d = tempfile.mkdtemp()
        f = os.path.join(d, "ticket_script.json")
        _j.dump([dict(label="Houston ML -118", lg="nba", kind="ml", team="HOU", price="-118", id="1", why="x"),
                 dict(label="Boston ML -200", lg="nba", kind="ml", team="BOS", price="-200", id="2", why="x")],
                open(f, "w"))   # two NBA legs: rule 49 still blocks
        self.assertIn("ticket_script.json", R.check(f))
        self.assertEqual(R.main(["ticket_rules.py", os.path.join(d, "nothing_here")]), 2)

    def test_legs_wrapped_in_a_dict_are_read(self):
        """Dec 14 build: {"legs": [...]} crashed the readers with AttributeError."""
        import tempfile, json as _j
        d = tempfile.mkdtemp()
        f = os.path.join(d, "ticket_script.json")
        _j.dump({"legs": [dict(label="Houston ML -118", lg="nba", kind="ml", team="HOU", price="-118", id="1", why="x"),
                          dict(label="Boston ML -200", lg="nba", kind="ml", team="BOS", price="-200", id="2", why="x")]},
                open(f, "w"))
        self.assertIn("ticket_script.json", R.check(f))   # read, and rule 49 still blocks


class Rule34Test(unittest.TestCase):
    """Dec 8: NBA game-total overs ran short in both halves of the board's Locks."""

    def test_nba_over_flagged_under_not(self):
        over = [dict(label="BOS @ ATL Over 217.5 -110", lg="nba", kind="over", id="1", price="-200")]
        tot = [dict(label="BOS @ ATL Over 217.5", lg="nba", kind="total", side="over", id="1", price="-200")]
        under = [dict(label="BOS @ ATL Under 217.5", lg="nba", kind="under", id="1", price="-200")]
        nhl = [dict(label="Over 5.5", lg="nhl", kind="over", id="2", price="-200")]
        self.assertTrue(any("rule 34" in x for x in R.broken(over)))
        self.assertTrue(any("rule 34" in x for x in R.broken(tot)))
        self.assertFalse(any("rule 34" in x for x in R.broken(under)))
        self.assertFalse(any("rule 34" in x for x in R.broken(nhl)))


class Rule36Test(unittest.TestCase):
    """Dec 9 audit E: two legs of one game (or bout) that cannot both land."""

    def test_both_teams_to_win(self):
        legs = [dict(lg="ncaab", id="1", kind="ml", team="ECU", label="East Carolina ML -275", price="-275"),
                dict(lg="ncaab", id="1", kind="spread", team="CCU", label="Coastal Carolina -1.5 -200", price="-200")]
        self.assertTrue(any(x.startswith("rule 36") for x in R.broken(legs)))

    def test_ml_and_own_spread_fine(self):
        legs = [dict(lg="ncaab", id="1", kind="ml", team="ECU", label="East Carolina ML -275", price="-275"),
                dict(lg="ncaab", id="1", kind="spread", team="ECU", label="East Carolina -2.5 -220", price="-220")]
        self.assertFalse(any(x.startswith("rule 36") for x in R.broken(legs)))

    def test_crossing_over_under(self):
        o = dict(lg="nhl", id="2", kind="total", side="over", label="Over 6.5 -250", price="-250")
        u = dict(lg="nhl", id="2", kind="total", side="under", label="Under 6.5 -200", price="-200")
        self.assertTrue(any(x.startswith("rule 36") for x in R.broken([o, u])))
        band = dict(u, label="Under 8.5 -300", price="-300")
        self.assertFalse(any(x.startswith("rule 36") for x in R.broken([o, band])))   # 7 or 8 cashes both

    def test_ufc_bout_conflicts(self):
        card = {"bouts": [{"id": "b1", "a": {"name": "Chris Ewert"}, "b": {"name": "Damian Pinas"}},
                          {"id": "b2", "a": {"name": "Chris Gutierrez"}, "b": {"name": "Cody Haddon"}}]}
        bad = {"_link_legs": {"Core": ["Damian Pinas:ko", "Damian Pinas:distance", "Cody Haddon:points"]}}
        self.assertEqual(len(R.ufc_conflicts(card, bad)), 1)
        two = {"_link_legs": {"Core": ["Damian Pinas", "Chris Ewert:ko"]}}
        self.assertEqual(len(R.ufc_conflicts(card, two)), 1)
        ok = {"_link_legs": {"Core": ["Damian Pinas:ko", "Cody Haddon:points"]}}
        self.assertEqual(R.ufc_conflicts(card, ok), [])
        same = {"_link_legs": {"Core": ["Damian Pinas:ko", "Cody Haddon:points", "Cody Haddon:distance"]}}
        self.assertEqual([x[:7] for x in R.ufc_conflicts(card, same)], ["rule 43"])
        placed = dict(bad, _placed=["Core"])
        self.assertEqual(R.ufc_conflicts(card, placed), [])


class IsUnderTest(unittest.TestCase):
    def test_every_under_form(self):
        import ticket_rules as TR
        for L in ({"line_text": "u2.5"}, {"side": "under"}, {"label": "De'Aaron Fox: under 1.5 Threes Made -205"},
                  {"label": "Derrick White: u2.5 Threes Made"}):
            self.assertTrue(TR.is_under(L), L)
        self.assertFalse(TR.is_under({"label": "Tyrese Maxey: 4+ Assists -330"}))
        # rule 31 (NHL shots over) must not fire on an under saved with side only
        leg = {"lg": "nhl", "kind": "prop", "market": "Shots on Goal", "side": "under", "label": "X: 2.5 Shots on Goal"}
        self.assertFalse(any("rule 31" in x for x in TR.broken([leg])))

class SgpTest(unittest.TestCase):
    def leg(self, **k):
        return dict({"lg": "nba", "id": "1", "label": "x", "price": "-250"}, **k)

    def test_clean_one_game_script(self):
        legs = [self.leg(kind="total", label="Under 213.5", side="under"),
                self.leg(kind="prop", player="A", team="SA", label="A Under 24.5 Points", side="under"),
                self.leg(kind="ml", team="BOS", label="BOS ML")]
        self.assertEqual(R.sgp_broken(legs), [])

    def test_two_games_and_opposite_script(self):
        legs = [self.leg(kind="total", label="Under 213.5", side="under"),
                self.leg(kind="prop", player="A", team="SA", label="A 25+ Points"),
                self.leg(id="2", kind="ml", team="NYK", label="NYK ML")]
        b = R.sgp_broken(legs)
        self.assertTrue(any("spans 2 games" in x for x in b), b)
        self.assertTrue(any("opposite script" in x for x in b), b)

    def test_game_over_with_player_under(self):
        legs = [self.leg(kind="total", label="Over 213.5", side="over"),
                self.leg(kind="prop", player="A", team="SA", label="A Under 24.5 Points", side="under")]
        self.assertTrue(any("game over and a player under" in x for x in R.sgp_broken(legs)))

    def test_folder_check_reads_sgp(self):
        import tempfile
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "sgp_long.json"), "w") as f:
            json.dump([self.leg(kind="ml", team="SA", label="SA ML"), self.leg(kind="ml", team="BOS", label="BOS ML")], f)
        self.assertIn("sgp_long.json", R.check(d))


class HomeFavNoteTest(unittest.TestCase):
    def test_nba_home_fav_note(self):
        legs = [{"lg": "nba", "kind": "ml", "side": "home", "price": "-250", "label": "BOS ML"}]
        self.assertTrue(any("NBA home favourites" in x for x in R.notes(legs)))
        legs[0]["side"] = "away"
        self.assertFalse(any("NBA home favourites" in x for x in R.notes(legs)))


class WeatherNoteTest(unittest.TestCase):
    def test_weather_why_noted(self):
        legs = [{"label": "YSU +20.5 -230", "kind": "spread", "why": "35F with 30 mph gusts keeps the score down"}]
        self.assertTrue(any("weather" in x for x in R.notes(legs)))
        self.assertFalse(any("leans on weather" in x for x in R.notes([{"label": "x", "why": "lost by 7 here"}])))


class UngradableTest(unittest.TestCase):
    def _run(self, legs):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ticket_script.json")
            json.dump(legs, open(path, "w"))
            return R.ungradable(path)

    def test_dec10_prop_with_no_player_or_line_is_flagged(self):
        out = self._run([dict(label="Tyrese Maxey: 15+ Points", id="1", lg="nba", kind="prop")])
        self.assertTrue(any("no number for its line" in x for x in out))
        self.assertTrue(any("no player" in x for x in out))

    def test_text_lines_and_side_totals_pass(self):
        out = self._run([dict(label="YSU +20.5", id="1", lg="ncaaf", kind="spread", team="YSU", line="20.5"),
                         dict(label="Under 213.5", id="2", lg="nba", kind="total", side="under", line="213.5"),
                         dict(label="Wagner: Under 1.5 Threes", id="2", lg="nba", kind="prop", player="Franz Wagner",
                              market="Threes Made", side="under", line="1.5"),
                         dict(label="UNCW ML", id="3", lg="ncaab", kind="ml", team="UNCW")])
        self.assertEqual(out, [])

    def test_under_label_saved_as_over_and_unknown_kind(self):
        out = self._run([dict(label="Embiid: Under 20.5 Points", id="2", lg="nba", kind="prop", player="Joel Embiid",
                              market="Points", line=20.5),
                         dict(label="Something", id="2", lg="nba", kind="total", line=200)])
        self.assertTrue(any("saved as an over" in x for x in out))
        self.assertTrue(any("has kind 'total'" in x for x in out))


class SellNoteTest(unittest.TestCase):
    def test_lock_safe_strict_are_flagged(self):
        legs = [dict(label="Maxey 4+ AST", why="STRICT floor, 24 of 24"), dict(label="A", why="safest leg on the card"),
                dict(label="B", why="won 11 of 12; Cleveland is a 2.5-point favourite"),
                dict(label="C", why="a lock"), dict(label="D", why="blocks 2 shots a game")]
        got = R.sell_notes(legs)
        self.assertEqual([x.split(" -- ")[0] for x in got], ["note: Maxey 4+ AST", "note: A", "note: C"])


class NbaCapTest(unittest.TestCase):
    """Rule 49 (Dec 13 audit A): the scripts' NBA legs ran short of their price in both halves."""

    def test_two_nba_legs_flagged_one_is_fine(self):
        a = {"label": "Curry: 20+ Points -320", "kind": "prop", "price": "-320", "id": "1", "lg": "nba", "player": "Curry"}
        b = dict(a, label="Maxey: 4+ Assists -320", id="2", player="Maxey")
        nhl = {"label": "Carolina Hurricanes ML -260", "kind": "ml", "price": "-260", "id": "3", "lg": "nhl"}
        self.assertFalse([x for x in R.broken([a, nhl]) if x.startswith("rule 49")])
        self.assertTrue([x for x in R.broken([a, b, nhl]) if x.startswith("rule 49: 2 NBA legs")])




class LegCountTest(unittest.TestCase):
    """Dec 14 audit E: the script ticket is 2-4 legs -- never empty or one leg, never 5+."""

    def _check(self, n):
        d = tempfile.mkdtemp()
        f = os.path.join(d, "ticket_script.json")
        legs = [dict(label=f"Team{i} -1.5 -110", lg="nhl", kind="spread", team=f"T{i}", price="-110", id=str(i),
                     why="goalie out") for i in range(n)]
        json.dump(legs, open(f, "w"))
        return [x for x in R.check(d).get("ticket_script.json", []) if "legs on the script" in x or "leg(s) on the script" in x]

    def test_bounds(self):
        self.assertTrue(self._check(1))
        self.assertEqual(self._check(2), [])
        self.assertEqual(self._check(4), [])
        self.assertTrue(self._check(5))


class OppositeVolumeTest(unittest.TestCase):
    """Dec 14 MNF: PIT TT Under 16.5 won, Rudolph U184.5 pass yds and Meyers U4.5 rec lost."""

    def test_flagged_beside_team_under(self):
        g = dict(lg="nfl", id="401873123")
        legs = [dict(g, label="Pittsburgh Steelers Team Total Under 16.5 -132", kind="team_under",
                     team="Pittsburgh Steelers", line=16.5, side="under", price="-132"),
                dict(g, label="Mason Rudolph: Under 184.5 Passing Yards -113", kind="prop", player="Mason Rudolph",
                     team="PIT", market="Passing Yards", line=184.5, side="under", price="-113"),
                dict(g, label="Brian Thomas Jr.: Under 1.5 Receptions -130", kind="prop", player="Brian Thomas Jr.",
                     team="JAX", market="Receptions", line=1.5, side="under", price="-130")]
        b = R.sgp_broken(legs)
        self.assertTrue(any("opposite volume" in x and "Rudolph" in x for x in b))
        self.assertFalse(any("opposite volume" in x and "Thomas" in x for x in b))   # the other team's receiver

    def test_team_spellings_match(self):
        self.assertTrue(R._team_word("Jacksonville Jaguars") & R._team_word("JAX"))
        self.assertTrue(R._team_word("Kansas City Chiefs") & R._team_word("KC"))
        self.assertTrue(R._team_word("Pittsburgh Steelers") & R._team_word("PIT"))
        self.assertFalse(R._team_word("Pittsburgh Steelers") & R._team_word("JAX"))


class MainLineOverTest(unittest.TestCase):
    """Dec 16 hourly: NBA main-line overs at -101..-139 short of their price both halves."""

    def test_flags_main_line_over_only(self):
        g = dict(lg="nba", id="1", kind="prop")
        main = dict(g, label="Jalen Brunson: Over 26.5 Points", price="-118", line=26.5, side="over")
        alt = dict(g, label="Jalen Brunson: 25+ Points", price="-118", line=25, line_text="25+")
        heavy = dict(main, price="-160")
        under = dict(g, label="Jalen Brunson: Under 26.5 Points", price="-118", line=26.5, side="under")
        nhl = dict(main, lg="nhl")
        b = [x for x in R.broken([main, alt, heavy, under, nhl]) if x.startswith("main-line NBA over")]
        self.assertEqual(len(b), 1, b)
        self.assertIn("Over 26.5", b[0])


class TotalRecordTest(unittest.TestCase):
    def test_counts_totals_from_the_leg_log(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "legs.json")
        json.dump([dict(day="12-14", kind="team_under", result="won"), dict(day="12-15", kind="under", result="lost"),
                   dict(day="12-14", kind="ml", result="won")], open(path, "w"))
        self.assertEqual(R.total_record(path), ", 1 of 2 since 12-14 (data/script_legs.json)")
        self.assertEqual(R.total_record(path + ".none"), "")
        self.assertIn("2 of 7 to Dec 10", R.total_notes([dict(kind="under", label="X Under 5.5")])[0])


class SmallAssistUnderTest(unittest.TestCase):
    """Dec 16 hourly: NBA assists unders at 4.5 or lower ran short of their price in both halves."""

    def test_flags_small_assists_under_only(self):
        g = dict(lg="nba", id="1", kind="prop")
        a = dict(g, label="Ja Morant: Under 3.5 Assists", market="Assists", line=3.5, side="under", line_text="u3.5")
        big = dict(a, label="Trae Young: Under 10.5 Assists", line=10.5, line_text="u10.5")
        combo = dict(a, label="Deni Avdija: Under 14.5 Reb + Ast", market="Reb + Ast", line=4.5)
        over = dict(a, label="Ja Morant: 3+ Assists", side=None, line_text="3+", line=3)
        nolab = dict(g, label="Ja Morant: Under 4.5 Assists")
        b = [x for x in R.broken([a, big, combo, over, nolab]) if x.startswith("small assists under")]
        self.assertEqual(len(b), 2, b)
        self.assertTrue(all("Morant: Under" in x for x in b))


class UnderReboundsTest(unittest.TestCase):
    """Dec 16 hourly: a game under with a rebounds under (DEN@POR, Morant u3.5 reb had 7 in a 231 game)."""

    def test_game_under_with_rebounds_under(self):
        g = dict(lg="nba", id="401910116")
        under = dict(g, label="DEN @ POR Under 233.5", kind="under", line=233.5, price="-110")
        reb = dict(g, label="Ja Morant: Under 3.5 Rebounds", kind="prop", player="Ja Morant", team="POR",
                   market="Rebounds", line=3.5, side="under", line_text="u3.5", price="-168")
        pts = dict(reb, label="Sidy Cissoko: Under 8.5 Points", player="Sidy Cissoko", market="Points", line=8.5, line_text="u8.5")
        b = R.sgp_broken([under, reb, pts])
        self.assertTrue(any("rebounds under beside a game under" in x and "Morant" in x for x in b), b)
        self.assertFalse(any("rebounds under" in x and "Cissoko" in x for x in b))
        self.assertFalse(any("rebounds under" in x for x in R.sgp_broken([reb, pts])))   # no game under, no clash


class SameTeamClashTest(unittest.TestCase):
    """Dec 15 audit A: a team under with its own player's over (or team over with its player's under)."""

    def test_clash_both_ways(self):
        g = dict(lg="nba", id="1")
        legs = [dict(g, label="Cavaliers Team Total Under 112.5", kind="team_under", team="Cleveland Cavaliers",
                     line=112.5, side="under", price="-110"),
                dict(g, label="Donovan Mitchell 25+ Points", kind="prop", player="Donovan Mitchell", team="CLE",
                     market="Points", line=25, price="-120"),
                dict(g, label="Spurs Team Total Over 115.5", kind="team_over", team="SA",
                     line=115.5, price="-110"),
                dict(g, label="Victor Wembanyama: Under 24.5 Points", kind="prop", player="Victor Wembanyama",
                     team="SA", market="Points", line=24.5, side="under", line_text="u24.5", price="-110"),
                dict(g, label="Stephon Castle: Under 4.5 Rebounds", kind="prop", player="Stephon Castle",
                     team="SA", market="Rebounds", line=4.5, side="under", line_text="u4.5", price="-110")]
        b = [x for x in R.sgp_broken(legs) if x.startswith("same-team clash")]
        self.assertTrue(any("Mitchell" in x for x in b))
        self.assertTrue(any("Wembanyama" in x for x in b))
        self.assertFalse(any("Castle" in x for x in b))     # rebounds are not scoring volume

    def test_no_clash_on_other_team(self):
        g = dict(lg="nfl", id="2")
        legs = [dict(g, label="PIT Team Total Under 16.5", kind="team_under", team="PIT", line=16.5,
                     side="under", price="-132"),
                dict(g, label="Travis Etienne 60+ Rushing Yards", kind="prop", player="Travis Etienne",
                     team="JAX", market="Rushing Yards", line=60, price="-110")]
        self.assertFalse(any(x.startswith("same-team clash") for x in R.sgp_broken(legs)))


class SgpSizeTest(unittest.TestCase):
    """Slip B is 5-9 legs (user, Dec 14: 'add more picks to the long slip')."""

    def test_size_bounds(self):
        import tempfile
        d = tempfile.mkdtemp()
        for n, bad in ((3, True), (5, False), (9, False), (10, True)):
            p = os.path.join(d, f"sgp_{n}.json")
            json.dump({"legs": [{"label": f"leg {i}"} for i in range(n)]}, open(p, "w"))
            self.assertEqual(bool(R.sgp_size(p)), bad, n)



class UnderPropNoteTest(unittest.TestCase):
    def test_note_when_unders_short(self):
        legs = [{"kind": "prop", "side": "under", "label": "X: Under 7.5 Assists -114", "line": 7.5},
                {"kind": "prop", "side": "over", "label": "Y: 10+ Points -360", "line": 9.5}]
        out = R.under_prop_notes(legs, (5, 10, "12-14"))
        self.assertEqual(len(out), 1)
        self.assertIn("5 of 10 since 12-14", out[0])
        self.assertEqual(R.under_prop_notes(legs, (8, 10, "12-14")), [])
        self.assertEqual(R.under_prop_notes(legs, (1, 3, "12-14")), [])

class NearEvenNoteTest(unittest.TestCase):
    def test_note_when_near_even_short(self):
        legs = [{"label": "MIA ML -122", "price": "-122"}, {"label": "HOU ML -950", "price": "-950"},
                {"label": "X +124", "price": "+124"}]
        out = R.near_even_notes(legs, (5, 11, 6.1, "12-14"))
        self.assertEqual(len(out), 1)
        self.assertIn("5 of 11 since 12-14", out[0])
        self.assertEqual(R.near_even_notes(legs, (7, 11, 6.1, "12-14")), [])
        self.assertEqual(R.near_even_notes(legs, (1, 3, 1.7, "12-14")), [])

    def test_record_reads_log(self):
        rec = R.near_even_record()
        if rec:
            self.assertLessEqual(rec[0], rec[1])

class NhlFlipNoteTest(unittest.TestCase):
    def test_note_in_flip_band_only(self):
        legs = [{"lg": "nhl", "kind": "ml", "label": "WSH ML -172", "price": "-172"},
                {"lg": "nhl", "kind": "ml", "label": "OTT ML -345", "price": "-345"},
                {"lg": "nba", "kind": "ml", "label": "OKC ML -172", "price": "-172"},
                {"lg": "nhl", "kind": "prop", "label": "X 2+ SOG -172", "price": "-172"}]
        out = R.nhl_flip_notes(legs)
        self.assertEqual(len(out), 1)
        self.assertIn("WSH ML -172", out[0])
        self.assertEqual(R.nhl_flip_notes([{"lg": "nhl", "kind": "ml", "price": None}]), [])


class NhlDeepUnderNoteTest(unittest.TestCase):
    def test_deep_nhl_under_only(self):
        legs = [{"lg": "nhl", "kind": "team_under", "label": "PIT under 5.5 goals", "price": "-1800"},
                {"lg": "nhl", "kind": "under", "label": "Under 6.5 goals", "price": "-400"},
                {"lg": "nba", "kind": "under", "label": "Under 255.5", "price": "-2000"},
                {"lg": "nhl", "kind": "prop", "player": "X", "label": "X Under 0.5 goals", "price": "-1200"}]
        out = R.nhl_deep_under_notes(legs)
        self.assertEqual(len(out), 1)
        self.assertIn("PIT under 5.5", out[0])
        self.assertTrue(any("124/134" in x for x in R.rule_notes(legs)))


class NflStepPriceNoteTest(unittest.TestCase):
    def test_short_nfl_over_noted(self):
        legs = [{"lg": "nfl", "kind": "prop", "label": "CMC 25+ Rushing Yards", "price": "-1800"},
                {"lg": "nfl", "kind": "prop", "label": "Allen 2+ Receptions", "price": "-500"},
                {"lg": "nfl", "kind": "prop", "label": "Rudolph Under 184.5", "side": "under", "price": "-900"},
                {"lg": "nba", "kind": "prop", "label": "X 10+", "price": "-1800"}]
        out = R.nfl_step_price_notes(legs)
        self.assertEqual(len(out), 1)
        self.assertIn("CMC 25+", out[0])
        self.assertTrue(any("83-86%" in x for x in R.rule_notes(legs)))


class BackupOnlyTest(unittest.TestCase):
    def test_backup_with_only_a_record_gets_a_note(self):
        leg = {"lg": "nhl", "kind": "ml", "label": "New Jersey Devils ML -170",
               "why": "NSH starts backup goalie Justus Annunen (8 starts, .868) instead of Saros; NJ 16-4-0 at home, its outs all OLD"}
        self.assertEqual(len(R.backup_only_notes([leg])), 1)
        self.assertTrue(any("rule 55" in n for n in R.rule_notes([leg])))

    def test_second_fact_clears_it(self):
        leg = {"lg": "nhl", "kind": "ml", "label": "X ML -200",
               "why": "DET starts backup Postava and is on a back-to-back"}
        self.assertEqual(R.backup_only_notes([leg]), [])


class NhlFlipSideTest(unittest.TestCase):
    def test_home_in_band_noted_road_clear(self):
        leg = {"lg": "nhl", "kind": "ml", "price": "-130", "label": "X ML -130", "team": "X"}
        self.assertEqual(R.nhl_flip_notes([leg]), [])                     # side unknown, under -150: no note
        self.assertTrue("HOME" in R.nhl_flip_notes([leg], home=lambda L: True)[0])
        leg["price"] = "-170"
        self.assertEqual(R.nhl_flip_notes([leg], home=lambda L: False), [])
        self.assertEqual(len(R.nhl_flip_notes([leg], home=lambda L: None)), 1)


class BothTeamsFactTest(unittest.TestCase):
    def test_shared_fact_is_not_a_game_reason(self):
        leg = {"kind": "ml", "label": "New York Knicks ML -350",
               "why": "NY 8-6 on the road; WSH 4-8 at home and 9-18 overall; both teams played last night"}
        self.assertEqual(len(R.streak_notes([leg])), 1)
        self.assertEqual(len(R.ml_reason_notes([leg])), 1)
        leg["why"] += "; WSH without Kyshawn George (new)"
        self.assertEqual(R.streak_notes([leg]), [])


class NeitherTeamFactTest(unittest.TestCase):
    def test_neither_team_is_shared(self):
        self.assertIsNone(R._game_fact("neither team played last night"))
        self.assertIsNone(R._game_fact("both sides rested two days"))
        self.assertIsNotNone(R._game_fact("neither team played last night; VAN without Jake DeBrusk (new)"))


class NhlRoadBigFavTest(unittest.TestCase):
    def test_road_big_fav_noted(self):
        leg = {"lg": "nhl", "kind": "ml", "price": "-310", "label": "Utah Mammoth ML -310"}
        self.assertEqual(len(R.nhl_flip_notes([leg], home=lambda L: False)), 1)
        self.assertEqual(R.nhl_flip_notes([leg], home=lambda L: True), [])
        self.assertEqual(R.nhl_flip_notes([leg]), [])


if __name__ == "__main__":
    unittest.main()
