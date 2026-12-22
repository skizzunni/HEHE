import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import candidates as C  # noqa: E402


class WindowTest(unittest.TestCase):
    def test_price_and_market(self):
        self.assertTrue(C.in_window("nba", {"price": "-250", "market": "Points"}))
        # Dec 14: the -186..-400 window is retired -- -1000 to +200 is listed and the case decides
        self.assertTrue(C.in_window("nba", {"price": "-150", "market": "Points"}))
        self.assertTrue(C.in_window("nba", {"price": "-500", "market": "Points"}))
        self.assertTrue(C.in_window("nba", {"price": "+120", "market": "Points"}))
        self.assertFalse(C.in_window("nba", {"price": "-1200", "market": "Points"}))
        self.assertFalse(C.in_window("nba", {"price": "+250", "market": "Points"}))
        self.assertFalse(C.in_window("nhl", {"price": "-250", "market": "Shots on Goal", "line": "2+"}))  # rule 31
        self.assertTrue(C.in_window("nhl", {"price": "-250", "market": "Shots on Goal", "line": "u2.5"}))


class MainTest(unittest.TestCase):
    def test_only_clean_props_listed(self):
        g = [{"id": "nba:1", "match": "GS @ NO", "props": [
            {"name": "Stephen Curry", "market": "Points", "line": "20+", "price": "-265"},
            {"name": "Zion Williamson", "market": "Points", "line": "20+", "price": "-300"},
            {"name": "Saddiq Bey", "market": "Points", "line": "15+", "price": "-250"},
            {"name": "Trey Murphy III", "market": "Points", "line": "15+", "price": "-150"}]}]

        def report(lg, name, stat, line, price, under):
            return f"{name} points: last 10 5/10 -- SHORT: last 10 below the price" if name == "Saddiq Bey" else f"{name} ok"
        inj = {"injuries": [{"injuries": [{"athlete": {"displayName": "Stephen Curry"}, "status": "Out"}]}]}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C.main(["candidates.py", "2026-12-07"], lambda d: g, report, lambda lg, gid: inj)
        out = buf.getvalue()
        self.assertIn("Zion Williamson: 20+ Points -300", out)
        self.assertNotIn("Curry", out)
        self.assertNotIn("Bey", out)
        self.assertIn("Trey Murphy III: 15+ Points -150", out)      # Dec 14: -150 is no longer out of window
        self.assertIn("2 of 4 props", out)


class ParallelChecksTest(unittest.TestCase):
    def test_checks_run_side_by_side_and_keep_each_result(self):
        """Dec 16 hourly: the per-leg checks run in a thread pool; a slow leg must not swap results."""
        import threading
        import time
        names = [f"Player {i}" for i in range(12)]
        g = [{"id": "nba:1", "match": "A @ B", "props": [
            {"name": n, "market": "Points", "line": "10+", "price": "-250"} for n in names]}]
        live, peak = [0], [0]
        lock = threading.Lock()

        def report(lg, name, stat, line, price, under):
            with lock:
                live[0] += 1
                peak[0] = max(peak[0], live[0])
            time.sleep(0.05 if name.endswith("1") else 0.01)
            with lock:
                live[0] -= 1
            return f"{name} -- SHORT: last 10 below the price" if int(name.split()[1]) % 2 else f"{name} ok"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C.main(["candidates.py", "2026-12-07"], lambda d: g, report, lambda lg, gid: {"injuries": []})
        out = buf.getvalue()
        self.assertGreater(peak[0], 1)                                  # more than one check at a time
        for i, n in enumerate(names):
            (self.assertNotIn if i % 2 else self.assertIn)(f"{n}: 10+ Points", out)
        self.assertIn("6 of 12 props", out)


class RosterTest(unittest.TestCase):
    def test_off_roster_and_blowout(self):
        g = [{"id": "nba:1", "match": "SAC @ OKC", "teams": {"shai gilgeous-alexander": "OKC", "zach lavine": "SAC"},
              "props": [{"name": "Shai Gilgeous-Alexander", "market": "Points", "line": "25+", "price": "-300"},
                        {"name": "Zach LaVine", "market": "Points", "line": "20+", "price": "-250"},
                        {"name": "Traded Guy", "market": "Points", "line": "10+", "price": "-250"}]}]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C.main(["candidates.py", "2026-12-07"], lambda d: g, lambda *a: "ok",
                   lambda lg, gid: {"pickcenter": [{"details": "OKC -12.5"}]})
        out = buf.getvalue()
        self.assertNotIn("Zach LaVine", out)   # over on a 12.5-point underdog (rule 38)
        self.assertNotIn("Gilgeous", out)      # over on a 12.5-point favourite
        self.assertNotIn("Traded Guy", out)    # on neither roster
        self.assertIn("0 of 3 props", out)


class GoalieTest(unittest.TestCase):
    G = [{"id": "nhl:9", "match": "COL @ NYI",
          "props": [{"name": "Mathew Barzal", "market": "Points", "line": "1+", "price": "-200"}]}]

    def run_(self, flags):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C.main(["candidates.py", "2026-12-07"], lambda d: self.G, lambda *a: "ok", lambda lg, gid: {},
                   lambda legs, day: flags)
        return buf.getvalue()

    def test_backup_blocks_the_game(self):
        out = self.run_(["goalie: COL @ NYI -- Colorado Avalanche starts Scott Wedgewood -- not the usual starter: rule 21, off the ticket"])
        self.assertIn("0 candidate(s) -- Colorado Avalanche starts Scott Wedgewood", out)
        self.assertNotIn("Barzal", out)

    def test_unconfirmed_marks_waits(self):
        out = self.run_(["goalie: COL @ NYI -- New York Islanders goalie Ilya Sorokin is Unconfirmed: waits for the confirmed starter"])
        self.assertIn("Mathew Barzal: 1+ Points -200 (WAITS for goalies:", out)

    def test_confirmed_starters_clean(self):
        self.assertIn("Mathew Barzal: 1+ Points -200\n", self.run_([]))



class RoomTest(unittest.TestCase):
    def test_room_is_lower_rate_minus_implied(self):
        t = "X points at least 20: season 20/21 (95%), last 10 9/10 (90%), avg 25.6; price -300 implies 75%"
        self.assertAlmostEqual(C.room(t, "-300"), 0.15)
        self.assertIsNone(C.room("X: not found in ESPN nba", "-300"))

    def test_candidates_print_best_room_first(self):
        g = [{"id": "nba:1", "match": "GS @ NO", "props": [
            {"name": "Low Room", "market": "Points", "line": "10+", "price": "-300"},
            {"name": "High Room", "market": "Points", "line": "10+", "price": "-300"}]}]

        def report(lg, name, stat, line, price, under):
            r = "8/10" if name == "Low Room" else "10/10"
            return f"{name}: season 20/20 (100%), last 10 {r} (x), avg 15"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C.main(["candidates.py", "2026-12-07"], lambda d: g, report, lambda lg, gid: {"injuries": []})
        out = buf.getvalue()
        self.assertLess(out.index("High Room"), out.index("Low Room"))
        self.assertIn("+0.25 High Room", out)
        self.assertIn("NOT a reason to take a leg", out.splitlines()[0])
        self.assertIn("Dec 8 cushion rule", out.splitlines()[1])


class StrictFirstTest(unittest.TestCase):
    def test_strict_floor_listed_first(self):
        g = [{"id": "nba:1", "match": "GS @ NO", "props": [
            {"name": "High Room", "market": "Points", "line": "10+", "price": "-300"},
            {"name": "Strict Leg", "market": "Points", "line": "10+", "price": "-300"}]}]

        def report(lg, name, stat, line, price, under):
            r = "8/10" if name == "Strict Leg" else "10/10"
            tag = "; STRICT FLOOR (lowest of last 10 clears, season 95%+)" if name == "Strict Leg" else ""
            return f"{name}: season 20/20 (100%), last 10 {r} (x), avg 15{tag}"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C.main(["candidates.py", "2026-12-07"], lambda d: g, report, lambda lg, gid: {"injuries": []})
        out = buf.getvalue()
        self.assertLess(out.index("STRICT Strict Leg"), out.index("High Room"))


class PlayerTest(unittest.TestCase):
    def test_player_lists_every_line_with_why(self):
        g = [{"id": "nfl:1", "match": "DAL @ SEA", "props": [
            {"name": "Ryan Flournoy", "market": "Receiving Yards", "line": "20+", "price": "-182"},
            {"name": "Ryan Flournoy", "market": "Receiving Yards", "line": "15+", "price": "-275"},
            {"name": "CeeDee Lamb", "market": "Receiving Yards", "line": "60+", "price": "-320"}]}]

        def report(lg, name, stat, line, price, under):
            return f"{name}: season 10/12 (83%), last 10 8/10 (80%) -- THIN: NFL receiving-yards overs run short"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C.main(["candidates.py", "2026-12-07", "--player", "Ryan Flournoy"], lambda d: g, report,
                   lambda lg, gid: {"injuries": []})
        out = buf.getvalue()
        self.assertIn("fails: Ryan Flournoy: 20+ Receiving Yards -182 -- ", out)    # Dec 14: in range now
        self.assertIn("fails: Ryan Flournoy: 15+ Receiving Yards -275 -- ", out)
        self.assertNotIn("Lamb", out)


class EdgeTest(unittest.TestCase):
    def test_near_edge(self):
        self.assertEqual(C.near_edge("-188"), "")      # Dec 14: no -186/-400 limits left to drift past
        self.assertEqual(C.near_edge("-390"), "")
        self.assertEqual(C.near_edge("-300"), "")
        self.assertEqual(C.near_edge("x"), "")


class CushionModeTest(unittest.TestCase):
    """Dec 8: --cushion widens the price window to -1000 for the user's call; rule 15 stays the default."""

    def test_window(self):
        sog = dict(price="-800", line="2+", market="Shots on Goal")
        self.assertFalse(C.in_window("nhl", sog))
        # Dec 8 audit E: cushion-passing shots overs at -401..-1000 still ran short in both halves
        self.assertFalse(C.in_window("nhl", sog, C.CUSHION_FLOOR))
        self.assertTrue(C.in_window("nhl", dict(price="-800", line="u3.5", market="Shots on Goal"), C.CUSHION_FLOOR))
        self.assertFalse(C.in_window("nba", dict(price="-1800", line="30+", market="Pts + Reb + Ast"), C.CUSHION_FLOOR))
        self.assertTrue(C.in_window("nba", dict(price="-300", line="20+", market="Points")))

    def test_heavy_note(self):
        self.assertIn("PAST -400", C.heavy_note("-670"))
        self.assertEqual(C.heavy_note("-400"), "")
        self.assertEqual(C.heavy_note("-250"), "")
        self.assertEqual(C.heavy_note("x"), "")


class MoneylineModeTest(unittest.TestCase):
    """Dec 8: --ml lists window moneylines with NEAR EDGE and the NHL goalie state."""

    def rows(self, day):
        return [dict(lg="nhl", game="New York Rangers @ Carolina Hurricanes",
                     ml={"Carolina Hurricanes": ["-345", "r1"], "New York Rangers": ["+270", "r2"]}),
                dict(lg="nhl", game="Chicago Blackhawks @ Pittsburgh Penguins",
                     ml={"Pittsburgh Penguins": ["-220", "r3"]}),
                dict(lg="nba", game="Boston Celtics @ Atlanta Hawks", ml={"Boston Celtics": ["-194", "r4"]}),
                dict(lg="nba", game="Houston @ X", ml={"Houston": ["-670", "r5"]})]

    def test_window_goalies_and_edge(self):
        ids = lambda lg, day: {("New York Rangers", "Carolina Hurricanes"): "1",
                               ("Chicago Blackhawks", "Pittsburgh Penguins"): "2"}
        goalies = lambda legs, d: (["x -- confirmed backup: off the ticket"] if legs[0]["id"] == "2"
                                   else ["x -- Kochetkov is Unconfirmed"])
        got = C.ml_candidates("2026-12-08", rows_fn=self.rows, ids_fn=ids, goalies=goalies)
        text = [x for _, _, x in got]
        # Dec 14: -1000..+200 listed -- Houston -670 and NYR +270? (+270 past +200 stays out)
        self.assertEqual(len(got), 4)
        self.assertTrue(any(t.startswith("OFF: Pittsburgh Penguins ML") for t in text))   # named, not dropped (Dec 8)
        self.assertTrue(any("WAITS for goalies" in t for t in text))
        self.assertFalse(any("NEAR EDGE" in t for t in text))

    def test_missing_espn_game_is_named(self):
        got = C.ml_candidates("2026-12-08", rows_fn=lambda d: self.rows(d)[:1], ids_fn=lambda lg, d: {},
                              goalies=lambda legs, d: [])
        self.assertIn("goalie check not run", got[0][2])


class MoneylineInjuryTest(unittest.TestCase):
    """Dec 8: --ml names who is Out on both NBA teams."""

    def test_out_list(self):
        summ = {"injuries": [{"team": {"abbreviation": "MEM"},
                              "injuries": [{"athlete": {"displayName": "Jerami Grant"}, "status": "Out"},
                                           {"athlete": {"displayName": "Ty Jerome"}, "status": "Day-To-Day"}]},
                             {"team": {"abbreviation": "SA"}, "injuries": []}]}
        got = C.out_list("1", lambda lg, gid: summ)
        self.assertEqual(got, "Out: MEM Jerami Grant; Questionable/DTD: MEM Ty Jerome")
        self.assertEqual(C.out_list("1", lambda lg, gid: {}), "Out: none")

    def test_nba_ml_carries_the_list(self):
        rows = lambda d: [dict(lg="nba", game="San Antonio Spurs @ Memphis Grizzlies",
                               ml={"San Antonio Spurs": ["-340", "r"]})]
        got = C.ml_candidates("2026-12-08", rows_fn=rows,
                              ids_fn=lambda lg, d: {("San Antonio Spurs", "Memphis Grizzlies"): "9"},
                              injuries=lambda gid: "Out: MEM Jerami Grant")
        self.assertIn("Out: MEM Jerami Grant", got[0][2])


class EspnIdsTest(unittest.TestCase):
    """--ml matches FanDuel's "Away @ Home" to ESPN's event by both display names."""

    def test_ids_by_away_home(self):
        sb = {"events": [{"id": 401892885, "competitions": [{"competitors": [
            {"homeAway": "home", "team": {"displayName": "Carolina Hurricanes"}},
            {"homeAway": "away", "team": {"displayName": "New York Rangers"}}]}]}]}
        seen = []
        got = C.espn_ids("nhl", "2026-12-08", get=lambda u: seen.append(u) or sb)
        self.assertEqual(got, {("New York Rangers", "Carolina Hurricanes"): "401892885"})
        self.assertIn("dates=20261208", seen[0])
        self.assertEqual(C.espn_ids("nba", "2026-12-08", get=lambda u: None), {})


class LineCandidatesTest(unittest.TestCase):
    """--lines: spreads, totals, alternates and team totals in the -186..-400 window; rule 34 on NBA."""

    def run_lines(self, lg, alts):
        rows = [dict(lg=lg, game="A @ B", spread={"A": [7.5, "-110", "r"], "B": [-7.5, "-110", "r"]},
                     total={"over": [220.5, "-110", "r"], "under": [220.5, "-110", "r"]})]
        book = {lg: [dict(away="A", home="B", id="1")]}
        return C.line_candidates("2026-12-09", rows_fn=lambda d, b: rows, book_fn=lambda: book,
                                 alts_fn=lambda g: alts)

    def test_window_and_rule34(self):
        alts = [("total", None, "over", 200.5, "r", "-300", "Alternate Total Points: Over 200.5"),
                ("total", None, "under", 240.5, "r", "-250", "Alternate Total Points: Under 240.5"),
                ("teamtotal", "B", "over", 100.5, "r", "-220", "Home Team Alternate Total: Over 100.5"),
                ("spread", "A", None, 15.5, "r", "-600", "Alternate Spread: A +15.5"),
                ("spread", "B", None, -2.5, "r", "-190", "Alternate Spread: B -2.5")]
        (lg, game, n, xs), = self.run_lines("nba", alts)
        self.assertEqual(n, 5)
        self.assertFalse(any("Over 200.5" in x for x in xs))          # rule 34
        self.assertTrue(any("Under 240.5 -250" in x for x in xs))
        self.assertTrue(any("Home Team Alternate Total: Over 100.5" in x for x in xs))
        # Dec 14: the window is -1000..+200 -- the -600 alt and the -110 main lines are listed
        self.assertTrue(any("+15.5" in x for x in xs))
        self.assertTrue(any("-110" in x for x in xs))
        self.assertTrue(any("B -2.5 -190" in x and "NEAR EDGE" not in x for x in xs))

    def test_nhl_game_over_kept_and_no_alts(self):
        alts = [("total", None, "over", 4.5, "r", "-250", "Alternate Total Goals: Over 4.5")]
        (_, _, n, xs), = self.run_lines("nhl", alts)
        self.assertIn("Alternate Total Goals: Over 4.5 -250", xs)
        (_, _, n, xs), = self.run_lines("ncaab", [])
        self.assertEqual(n, 0)                          # no alternates posted
        self.assertIn("Over 220.5 -110", xs)            # Dec 14: main lines are in range now


class MissingRegularsTest(unittest.TestCase):
    """Dec 9: college injury lists are empty -- a regular who sat out the last game(s) is named from box scores."""

    def fake(self, lineups):
        events = [{"id": str(i), "competitions": [{"status": {"type": {"completed": True}}}]} for i in range(len(lineups))]

        def get(url):
            if url.endswith("/schedule"):
                return {"events": events}
            i = url.rsplit("=", 1)[1]
            ath = [{"athlete": {"displayName": n}, "stats": [str(m)]} for n, m in lineups[int(i)].items()]
            return {"boxscore": {"players": [{"team": {"id": "7"}, "statistics": [{"keys": ["minutes"], "athletes": ath}]},
                                             {"team": {"id": "8"}, "statistics": [{"keys": ["minutes"], "athletes": []}]}]}}
        return get

    def test_regular_missing_last_two(self):
        games = [{"Sisk": 30, "Ramsey": 25}, {"Sisk": 26, "Ramsey": 27}, {"Sisk": 25, "Ramsey": 30},
                 {"Ramsey": 31}, {"Ramsey": 28}]
        out = C.missing_regulars("ncaab", "7", self.fake(games))
        self.assertEqual(out, ["Sisk (missed last 2; 27 min before)"])

    def test_bench_player_and_long_absence_ignored(self):
        games = [{"Old": 30, "Bench": 8}, {"Bench": 9}, {"Bench": 6}, {"Bench": 7}, {"A": 30}]
        out = C.missing_regulars("ncaab", "7", self.fake(games))
        self.assertEqual(out, [])               # Bench under 20 min; Old gone 4 games (not news)

    def test_match_game_short_names(self):
        ids = {("Georgia Southern Eagles", "Wofford Terriers"): "401921034"}
        self.assertEqual(C._match_game(ids, "Georgia Southern", "Wofford"), "401921034")
        self.assertEqual(C._match_game(ids, "Wofford", "Georgia Southern"), "401921034")   # neutral, swapped
        self.assertIsNone(C._match_game(ids, "Georgia", "Wofford"))

    def test_match_game_aliases(self):
        ids = {("Sam Houston Bearkats", "Denver Pioneers"): "1", ("Eastern Illinois Panthers", "Kansas City Roos"): "2",
               ("UMass Lowell River Hawks", "Sacred Heart Pioneers"): "3", ("Western Michigan Broncos", "Massachusetts Minutemen"): "4"}
        self.assertEqual(C._match_game(ids, "Denver", "Sam Houston State"), "1")
        self.assertEqual(C._match_game(ids, "Eastern Illinois", "UMKC"), "2")
        self.assertEqual(C._match_game(ids, "Western Michigan", "UMass"), "4")     # not UMass Lowell
        self.assertEqual(C._match_game({("UConn Huskies", "Notre Dame Fighting Irish"): "5"},
                                       "UConn (W)", "Notre Dame (W)"), "5")


class SlowGameTest(unittest.TestCase):
    def test_rule37_note(self):
        rows = [dict(lg="ncaab", game="A @ B", ml={"B": ["-250", "r"]}, total={"over": [139.5, "-110", "r"]}),
                dict(lg="ncaab", game="C @ D", ml={"D": ["-250", "r"]}, total={"over": [158.5, "-110", "r"]})]
        out = C.ml_candidates("2026-12-09", rows_fn=lambda d: rows, ids_fn=lambda lg, d: {})
        self.assertIn("SLOW GAME: total 139.5", out[0][2])
        self.assertNotIn("SLOW GAME", out[1][2])
        w = [dict(lg="ncaab", game="Louisville (W) @ Kentucky (W)", ml={"Kentucky (W)": ["-245", "r"]},
                  total={"over": [136.5, "-110", "r"]})]
        self.assertNotIn("SLOW GAME", C.ml_candidates("2026-12-09", rows_fn=lambda d: w, ids_fn=lambda lg, d: {})[0][2])


class HeavyHomeTest(unittest.TestCase):
    def test_rule41_note(self):
        rows = [dict(lg="ncaab", game="UT Arlington @ Stephen F. Austin", ml={"Stephen F. Austin": ["-340", "r"]},
                     total={"over": [150.5, "-110", "r"]}),
                dict(lg="ncaab", game="Coastal Carolina @ East Carolina", ml={"East Carolina": ["-275", "r"]},
                     total={"over": [150.5, "-110", "r"]}),
                dict(lg="ncaab", game="Washington State @ Weber State", ml={"Washington State": ["-325", "r"]},
                     total={"over": [158.5, "-110", "r"]})]
        out = C.ml_candidates("2026-12-09", rows_fn=lambda d: rows, ids_fn=lambda lg, d: {})
        notes = {o[1]: o[2] for o in out}
        self.assertIn("HEAVY HOME", notes["UT Arlington @ Stephen F. Austin"])
        self.assertNotIn("HEAVY HOME", notes["Coastal Carolina @ East Carolina"])
        self.assertNotIn("HEAVY HOME", notes["Washington State @ Weber State"])
        self.assertNotIn("ROAD FAV", notes["Washington State @ Weber State"])      # -325: past -299
        self.assertNotIn("ROAD FAV", notes["Coastal Carolina @ East Carolina"])    # home side

    def test_road_fav_note(self):
        rows = [dict(lg="ncaab", game="Michigan @ Rutgers", ml={"Michigan": ["-240", "r"]},
                     total={"over": [150.5, "-110", "r"]}),
                dict(lg="ncaaw", game="UConn (W) @ Notre Dame (W)", ml={"UConn (W)": ["-230", "r"]},
                     total={"over": [150.5, "-110", "r"]})]
        out = C.ml_candidates("2026-12-09", rows_fn=lambda d: rows, ids_fn=lambda lg, d: {})
        notes = {o[1]: o[2] for o in out}
        self.assertIn("ROAD FAV", notes["Michigan @ Rutgers"])
        self.assertNotIn("ROAD FAV", notes["UConn (W) @ Notre Dame (W)"])


class SinceTest(unittest.TestCase):
    def test_moves_parsed_and_described(self):
        before = C.earlier_prices("## Michigan @ Rutgers (ncaab): Michigan ML -210 (no regular missing)\n"
                                  "## Detroit Red Wings @ New Jersey Devils (nhl): OFF: New Jersey Devils ML -225 -- x\n")
        self.assertEqual(before["Michigan @ Rutgers"], ("Michigan", "-210"))
        self.assertEqual(before["Detroit Red Wings @ New Jersey Devils"], ("New Jersey Devils", "-225"))
        self.assertIn("10 cents shorter", C.moved("Michigan ML -220 (x)", before["Michigan @ Rutgers"]))
        self.assertIn("drifted", C.moved("Michigan ML -195", before["Michigan @ Rutgers"]))
        self.assertEqual(C.moved("Michigan ML -210", before["Michigan @ Rutgers"]), "")
        self.assertEqual(C.moved("Rutgers ML -210", before["Michigan @ Rutgers"]), "")

class PassedListTest(unittest.TestCase):
    def test_writes_grade_picks_rows(self):
        found = [("ncaab", "Utah State @ BYU", "BYU ML -215 (no regular missing from the last games)"),
                 ("nhl", "Detroit Red Wings @ New Jersey Devils", "OFF: New Jersey Devils ML -200 -- backup"),
                 ("ncaab", "Nowhere @ Gone", "Gone ML -250")]
        teams = {"ncaab": {("Utah State", "BYU"): ("401", {"BYU": "BYU", "Utah State": "USU"})},
                 "nhl": {("Detroit Red Wings", "New Jersey Devils"): ("402", {"New Jersey Devils": "NJ"})}}
        out = C.passed_list(found, "2026-12-09", teams_fn=lambda lg, day: teams[lg])
        self.assertEqual(out, [
            dict(label="BYU ML -215 [pass]", id="401", lg="ncaab", kind="ml", team="BYU", price=-215),
            dict(label="New Jersey Devils ML -200 [pass]", id="402", lg="nhl", kind="ml", team="NJ", price=-200)])

    def test_college_short_names(self):
        found = [("ncaab", "Utah State @ BYU", "BYU ML -215")]
        teams = {("Utah State Aggies", "BYU Cougars"): ("401", {"BYU Cougars": "BYU", "Utah State Aggies": "USU"})}
        out = C.passed_list(found, "2026-12-09", teams_fn=lambda lg, day: teams)
        self.assertEqual(out[0]["team"], "BYU")
        self.assertEqual(out[0]["id"], "401")

class ClippersMatchTest(unittest.TestCase):
    def test_fanduel_los_angeles_matches_espn_la(self):
        self.assertEqual(C._match_game({("Houston Rockets", "LA Clippers"): "9"}, "Houston Rockets", "Los Angeles Clippers"), "9")

class NflOutListTest(unittest.TestCase):
    def test_nfl_summary_and_weather(self):
        asked = []
        def summ(lg, gid):
            asked.append(lg)
            return {"injuries": [{"team": {"abbreviation": "MIN"}, "injuries": [
                        {"athlete": {"displayName": "J. Jefferson"}, "status": "Out"}]}],
                    "gameInfo": {"weather": {"temperature": 36, "gust": 6, "precipitation": 7}}}
        out = C.out_list("1", summ, "nfl")
        self.assertEqual(asked, ["nfl"])
        self.assertEqual(out, "Out: MIN J. Jefferson; weather 36F, gust 6, precip 7%")
        self.assertNotIn("weather", C.out_list("1", summ, "nba"))

    def test_league_report_fills_gaps(self):
        summ = lambda lg, gid: {"injuries": [{"team": {"abbreviation": "MIN"}, "injuries": [
                                    {"athlete": {"displayName": "LaMelo Ball"}, "status": "Out"}]}],
                                "header": {"competitions": [{"competitors": [
                                    {"team": {"displayName": "Minnesota Timberwolves", "abbreviation": "MIN"}},
                                    {"team": {"displayName": "Sacramento Kings", "abbreviation": "SAC"}}]}]}}
        league = {"Minnesota Timberwolves": [["LaMelo Ball", "Out"], ["Anthony Edwards", "Out"]],
                  "Sacramento Kings": [["Keon Ellis", "Questionable"]], "Boston Celtics": [["X", "Out"]]}
        out = C.out_list("1", summ, "nba", league)
        self.assertEqual(out, "Out: MIN LaMelo Ball, MIN Anthony Edwards; Questionable/DTD: SAC Keon Ellis")

    def test_ml_candidates_reads_nfl(self):
        rows = [dict(lg="nfl", game="Minnesota Vikings @ New England Patriots", ml={"Minnesota Vikings": ["-250", "r"]},
                     total={"over": [39.5, "-110", "r"]})]
        out = C.ml_candidates("2026-12-10", rows_fn=lambda d: rows,
                              ids_fn=lambda lg, d: {("Minnesota Vikings", "New England Patriots"): "9"},
                              injuries=lambda gid, lg="nba": f"Out: none ({lg})")
        self.assertIn("Out: none (nfl)", out[0][2])


    def test_ml_candidates_college_peers(self):
        rows = [dict(lg="ncaab", game="Wichita State Shockers @ Kansas State Wildcats",
                     ml={"Wichita State Shockers": ["-275", "r"]})]
        got = []
        out = C.ml_candidates("2026-12-11", rows_fn=lambda d: rows,
                              peers=lambda lg, t, o: got.append((lg, t, o)) or "4-1 vs opponents rated -0.3+")
        self.assertEqual(got, [("ncaab", "Wichita State Shockers", "Kansas State Wildcats")])
        self.assertIn("(peers: 4-1 vs opponents rated -0.3+)", out[0][2])

    def test_peers_use_espn_full_names(self):
        # Dec 15: 'North Carolina' tied Tar Heels / A&T / Central and read "peers: not found"
        rows = [dict(lg="ncaab", game="North Carolina @ NC State", ml={"North Carolina": ["-108", "r"]})]
        got = []
        C.ml_candidates("2026-12-15", rows_fn=lambda d: rows,
                        ids_fn=lambda lg, d: {("North Carolina Tar Heels", "NC State Wolfpack"): "7"},
                        absences=lambda lg, gid: "",
                        peers=lambda lg, t, o: got.append((t, o)) or "0-3")
        self.assertEqual(got, [("North Carolina Tar Heels", "NC State Wolfpack")])

    def test_omaha_alias(self):
        ids = {("Sam Houston Bearkats", "Omaha Mavericks"): "9"}
        self.assertEqual(C._match_game(ids, "Sam Houston State", "Nebraska Omaha"), "9")


class HomeFavTagTest(unittest.TestCase):
    def test_nba_home_fav_tagged(self):
        rows = [dict(lg="nba", game="Chicago Bulls @ Boston Celtics", ml={"Boston Celtics": ["-250", "r"]})]
        out = C.ml_candidates("2026-12-12", rows_fn=lambda d: rows)
        self.assertIn("NBA HOME FAV", out[0][2])

    def test_underdog_gets_no_favourite_tags(self):
        # Dec 14 audit D: Flyers +112 at home read 'NHL home fav' and 'WEAK AT HOME: the favourite ...'
        rows = [dict(lg="nhl", game="Florida Panthers @ Philadelphia Flyers",
                     ml={"Florida Panthers": ["-134", "r"], "Philadelphia Flyers": ["+112", "r"]}),
                dict(lg="ncaab", game="McNeese @ Santa Clara", ml={"McNeese": ["+150", "r"], "Santa Clara": ["-182", "r"]})]
        out = {x[2].split(" ML ")[0]: x[2] for x in C.ml_candidates("2026-12-14", rows_fn=lambda d: rows)}
        self.assertNotIn("home fav", out["Philadelphia Flyers"])
        self.assertNotIn("ROAD FAV", out["McNeese"])
        self.assertNotIn("rule-48", out["McNeese"])
        self.assertIn("rule-48", out["Santa Clara"])
        row = {"home": ["PHI", 0, "6-7-3"], "away": ["FLA", 0, "11-6-3"]}
        self.assertNotIn("WEAK", C.venue_note(row, "PHI", fav=False))
        self.assertIn("WEAK AT HOME", C.venue_note(row, "PHI"))

    def test_backup_note_only_for_favourite_facing_backup(self):
        f = ["goalie: x -- Buffalo Sabres goalie Colten Ellis is Unconfirmed: waits -- PROJECTED BACKUP -- not the usual starter"]
        self.assertIn("FACES BACKUP", C.backup_note("Ottawa Senators", "Buffalo Sabres", f, True))
        self.assertEqual(C.backup_note("Ottawa Senators", "Buffalo Sabres", f, False), "")
        self.assertEqual(C.backup_note("Buffalo Sabres", "Ottawa Senators", f, True), "")

    def test_pickem_has_no_favourite(self):
        rows = [dict(lg="nhl", game="Edmonton Oilers @ Montreal Canadiens",
                     ml={"Edmonton Oilers": ["-110", "r"], "Montreal Canadiens": ["-110", "r"]})]
        out = C.ml_candidates("2026-12-14", rows_fn=lambda d: rows)
        self.assertFalse(any("home fav" in x[2] for x in out))


class LinesSinceTest(unittest.TestCase):
    def test_line_moves_since_earlier_run(self):
        txt = "## A @ B (nba): 2 line(s)\n   Alternate Total Points: Under 215.5 -112\n   Under 213.5 -150 (NEAR EDGE)\n"
        b = C.earlier_lines(txt)
        self.assertEqual(C.line_moved("A @ B", "Alternate Total Points: Under 215.5 -140", b), " (was -112 at the earlier run)")
        self.assertEqual(C.line_moved("A @ B", "Under 213.5 -150 (NEAR EDGE)", b), "")
        self.assertEqual(C.line_moved("A @ B", "Under 211.5 -120", b), " (NEW since the earlier run)")


class VenueTest(unittest.TestCase):
    def test_weak_home_favourite_flagged(self):
        row = {"home": ("Orlando Magic", "11-10", "1-6"), "away": ("Chicago Bulls", "8-14", "4-6")}
        n = C.venue_note(row, "Orlando Magic")
        self.assertIn("VENUE: Orlando Magic home 1-6; Chicago Bulls road 4-6", n)
        self.assertIn("WEAK AT HOME", n)
        ok = {"home": ("LA Clippers", "5-17", "3-8"), "away": ("Houston Rockets", "18-5", "9-2")}
        self.assertNotIn("WEAK", C.venue_note(ok, "Houston Rockets"))
        self.assertIn("Houston Rockets road 9-2", C.venue_note(ok, "Houston Rockets"))
        self.assertEqual(C.venue_note(None, "X"), "")

    def test_records_from_scoreboard(self):
        doc = {"events": [{"competitions": [{"competitors": [
            {"homeAway": "home", "team": {"displayName": "Orlando Magic"},
             "records": [{"type": "total", "summary": "11-10"}, {"type": "home", "summary": "1-6"}, {"type": "road", "summary": "10-4"}]},
            {"homeAway": "away", "team": {"displayName": "Chicago Bulls"},
             "records": [{"type": "total", "summary": "8-14"}, {"type": "home", "summary": "4-8"}, {"type": "road", "summary": "4-6"}]}]}]}]}
        got = C.venue_records("nba", "2026-12-10", lambda url: doc)
        self.assertEqual(got[("Chicago Bulls", "Orlando Magic")]["home"], ("Orlando Magic", "11-10", "1-6"))
        self.assertEqual(got[("Chicago Bulls", "Orlando Magic")]["away"][2], "4-6")


class FlagFirstTest(unittest.TestCase):
    def test_flag_without_day_is_today(self):
        import build_ticket as B
        seen = []
        real = B.resolve_day
        B.resolve_day = lambda a: seen.append(a) or "2026-12-10"
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                C.main(["candidates.py", "--player", "Nobody"], lambda d: [], lambda *a: "ok", lambda lg, gid: {})
        finally:
            B.resolve_day = real
        self.assertEqual(seen, [None])


class AbsenceAgeTest(unittest.TestCase):
    """Dec 10: PHI -194 leaned on Detroit absences that were already in the price."""

    def test_old_and_new(self):
        played = [{"X"}, {"X", "C"}, {"X", "C", "D"}]          # newest first
        r = C.absence_age(["A", "C", "D"], played)
        self.assertEqual(r, "OLD (missed the last 3, already in the price): A; NEW: C (missed last 1), D (missed last 2)")
        self.assertEqual(C.absence_age(["A"], []), "")

    def test_out_list_adds_ages(self):
        s = {"injuries": [{"team": {"abbreviation": "DET"}, "injuries": [{"athlete": {"displayName": "Cade"}, "status": "Out"}]}],
             "header": {"competitions": [{"competitors": [{"team": {"abbreviation": "DET", "id": "8"}},
                                                          {"team": {"abbreviation": "PHI", "id": "20"}}]}]}}
        r = C.out_list("1", summary=lambda lg, gid: s, recent=lambda lg, tid: [{"Ivey"}, {"Ivey"}])
        self.assertIn("absences: DET OLD (missed the last 2, already in the price): Cade", r)
        self.assertNotIn("absences", C.out_list("1", summary=lambda lg, gid: s))

    def test_both_new_flagged(self):
        """Dec 14 PHI @ ORL: both teams had a new absence; the case read only Orlando's."""
        s = {"injuries": [{"team": {"abbreviation": "ORL"}, "injuries": [{"athlete": {"displayName": "Wagner"}, "status": "Out"}]},
                          {"team": {"abbreviation": "PHI"}, "injuries": [{"athlete": {"displayName": "Brown"}, "status": "Out"}]}],
             "header": {"competitions": [{"competitors": [{"team": {"abbreviation": "ORL", "id": "19"}},
                                                          {"team": {"abbreviation": "PHI", "id": "20"}}]}]}}
        r = C.out_list("1", summary=lambda lg, gid: s, recent=lambda lg, tid: [{"Wagner", "Brown"}, {"X"}])
        self.assertIn("BOTH NEW", r)
        r1 = C.out_list("1", summary=lambda lg, gid: s, recent=lambda lg, tid: [{"X"}] if tid == "19" else [{"Wagner", "Brown"}])
        self.assertNotIn("BOTH NEW", r1)


class B2BNoteTest(unittest.TestCase):
    def test_note_names_teams_that_played(self):
        last = {"Calgary Flames": "Dustin Wolf", "New York Islanders": "Ilya Sorokin"}
        self.assertEqual(C.b2b_note("Philadelphia Flyers", "Calgary Flames", last),
                         " (BACK-TO-BACK: Calgary Flames played last night (Dustin Wolf started))")
        self.assertEqual(C.b2b_note("Detroit Red Wings", "New York Rangers", last), "")


class Rule48TagTest(unittest.TestCase):
    def test_groups(self):
        self.assertIn("RULE 48", C.rule48_tag("nhl", -250))
        self.assertIn("no longer a rule-48 group", C.rule48_tag("nfl", -200))
        self.assertIn("needs a game reason", C.rule48_tag("nfl", -245, home=True))
        self.assertIn("NFL -250..-399: not a rule-48 group", C.rule48_tag("nfl", -300))
        self.assertEqual(C.rule48_tag("nfl", -450), "")
        self.assertIn("RULE 48", C.rule48_tag("ncaaf", -120))
        self.assertIn("not a rule-48 group", C.rule48_tag("nba", -250))
        self.assertEqual(C.rule48_tag("nhl", None), "")
        self.assertIn("ROAD favourites split", C.rule48_tag("nhl", -220, home=False))
        self.assertIn("home 19/23", C.rule48_tag("nhl", -220, home=True))
        # 2026-12-16 audit C: short favourites and college football past -149 are tagged, not blank
        self.assertIn("NHL HOME favourites -101..-185 ran short", C.rule48_tag("nhl", -154, home=True))
        self.assertIn("NFL favourites -101..-185", C.rule48_tag("nfl", -130))
        self.assertIn("past -149", C.rule48_tag("ncaaf", -192))
        self.assertEqual(C.rule48_tag("nhl", -450), "")


class CollegeAliasDec13Test(unittest.TestCase):
    def test_app_state_and_uno_match_espn(self):
        ids = {("East Carolina Pirates", "App State Mountaineers"): "1", ("LSU New Orleans Privateers", "Grambling Tigers"): "2",
               ("New Orleans Pelicans", "Sacramento Kings"): "3"}
        self.assertEqual(C._match_game(ids, "East Carolina", "Appalachian State"), "1")
        self.assertEqual(C._match_game(ids, "New Orleans", "Grambling"), "2")
        self.assertEqual(C._match_game(ids, "New Orleans Pelicans", "Sacramento Kings"), "3")


class BuyDownTest(unittest.TestCase):
    """Dec 13: big NFL favourites' alt spreads bought down covered under their price both halves (README)."""

    def test_tags(self):
        main = {"Detroit Lions": -9.5, "Tennessee Titans": 9.5, "Buffalo Bills": -2.5}
        self.assertIn("BUY-DOWN", C.buy_down("nfl", "spread", "Detroit Lions", -3.5, main))
        self.assertEqual(C.buy_down("nfl", "spread", "Detroit Lions", -7.5, main), "")      # only 2 points
        self.assertEqual(C.buy_down("nfl", "spread", "Buffalo Bills", 3.5, main), "")       # small favourite
        self.assertEqual(C.buy_down("nfl", "spread", "Tennessee Titans", 14.5, main), "")   # the dog
        self.assertEqual(C.buy_down("nfl", "total", "Detroit Lions", -3.5, main), "")
        self.assertEqual(C.buy_down("nba", "spread", "Detroit Lions", -3.5, main), "")


class NflOutListTest(unittest.TestCase):
    def test_ir_is_out_and_qb_named(self):
        summ = {"injuries": [{"team": {"abbreviation": "NO"}, "injuries": [
            {"athlete": {"displayName": "Tyler Shough", "position": {"abbreviation": "QB"}}, "status": "Out"},
            {"athlete": {"displayName": "Jaycee Horn", "position": {"abbreviation": "CB"}}, "status": "Injured Reserve"},
            {"athlete": {"displayName": "Carl Granderson", "position": {"abbreviation": "DE"}}, "status": "Questionable"}]}]}
        got = C.out_list("1", lambda lg, gid: summ, lg="nfl")
        self.assertIn("Out: NO Tyler Shough, NO Jaycee Horn", got)
        self.assertIn("Questionable/DTD: NO Carl Granderson", got)
        self.assertIn("QB OUT: NO Tyler Shough", got)
        self.assertNotIn("QB OUT", C.out_list("1", lambda lg, gid: summ, lg="nba"))

    def test_league_report_only_qb(self):
        summ = {"injuries": [], "header": {"competitions": [{"competitors": [
            {"team": {"displayName": "New Orleans Saints", "abbreviation": "NO"}}]}]}}
        league = {"New Orleans Saints": [["Tyler Shough", "Out"], ["Barion Brown", "Out"]]}
        feed = lambda: {"injuries": [{"injuries": [
            {"athlete": {"displayName": "Tyler Shough", "position": {"abbreviation": "QB"}}},
            {"athlete": {"displayName": "Barion Brown", "position": {"abbreviation": "WR"}}}]}]}
        got = C.out_list("1", lambda lg, gid: summ, lg="nfl", league=league, qb_fetch=feed)
        self.assertIn("QB OUT: NO Tyler Shough", got)
        self.assertNotIn("Barion Brown;", got.split("QB OUT")[1])


class NflHistTest(unittest.TestCase):
    rows = ([[2022, 9.5, 14, 44.0, 40]] * 8 + [[2022, 9.5, 2, 44.0, 50]] * 4
            + [[2025, 9.5, 10, 44.0, 38]] * 9 + [[2025, 9.5, -3, 44.0, 52]] * 3)

    def test_spread_and_total_by_half(self):
        main = {"Detroit Lions": -9.5, "Tennessee Titans": 9.5}
        s = C.nfl_hist("spread", "Detroit Lions", None, -3.5, "-330", main, 44.0, rows=self.rows)
        self.assertIn("2021-23 8/12 67% | 2024-26 9/12 75%", s)
        self.assertIn("SHORT BOTH", s)                                 # 77% implied
        u = C.nfl_hist("total", None, "under", 47.5, "-150", main, 44.0, rows=self.rows)
        self.assertIn("AHEAD BOTH", u)                                 # 8/12 then 9/12 vs 60%
        self.assertEqual(C.nfl_hist("spread", "Nobody", None, 3.5, "-200", main, 44.0, rows=self.rows), "")
        self.assertEqual(C.nfl_hist("spread", "Detroit Lions", None, -3.5, "-330", main, 44.0, rows=self.rows[:5]), "")



class NoAltNoteTest(unittest.TestCase):
    def test_game_day_wording(self):
        self.assertEqual(C.no_alt_note(3, "2026-12-15", "2026-12-15"), "")
        self.assertIn("no alternates on this game today", C.no_alt_note(0, "2026-12-15", "2026-12-15"))
        self.assertIn("run again on game day", C.no_alt_note(0, "2026-12-16", "2026-12-15"))



class ZeroNoteTest(unittest.TestCase):
    def test_says_why_zero(self):
        self.assertEqual(C.zero_note(2, 5, 9), "")
        self.assertIn("no props for this game yet", C.zero_note(0, 0, 0))
        self.assertIn("12 props posted, none from", C.zero_note(0, 0, 12))
        self.assertIn("4 props in the window, all failed", C.zero_note(0, 4, 12))



class ConfirmedBackupFavTest(unittest.TestCase):
    def test_fav_facing_confirmed_backup_stays(self):
        rows = [dict(lg="nhl", game="New York Rangers @ New Jersey Devils",
                     ml={"New Jersey Devils": ["-240", "r"], "New York Rangers": ["+195", "r"]})]
        flag = ["X -- New York Rangers starts Joonas Korpisalo -- not the usual starter: rule 21, off the ticket"]
        out = C.ml_candidates("2026-12-15", rows_fn=lambda d: rows,
                              ids_fn=lambda lg, d: {("New York Rangers", "New Jersey Devils"): "1"},
                              goalies=lambda legs, d: flag)
        byteam = {x[2].split(" ML")[0].replace("OFF: ", ""): x[2] for x in out}
        self.assertIn("FACES CONFIRMED BACKUP", byteam["New Jersey Devils"])
        self.assertTrue(byteam["New York Rangers"].startswith("OFF:"))      # his own side still comes off



class NhlSinceTest(unittest.TestCase):
    def test_new_and_old(self):
        import datetime as dt
        now = dt.datetime(2026, 12, 15, 18, tzinfo=dt.timezone.utc)
        self.assertEqual(C.nhl_since("2026-12-12T20:29Z", now), " (since 12-12, NEW)")
        self.assertEqual(C.nhl_since("2026-11-30T16:35Z", now), " (since 11-30)")
        self.assertEqual(C.nhl_since(None, now), "")

    def test_out_list_nhl_dates(self):
        S = {"injuries": [{"team": {"abbreviation": "MIN"}, "injuries": [
            {"athlete": {"displayName": "Kirill Kaprizov"}, "status": "Injured Reserve", "date": "2000-01-01T00:00Z"}]}]}
        self.assertIn("MIN Kirill Kaprizov (since 01-01)", C.out_list("1", lambda lg, gid: S, "nhl"))



class OwnNewOutsTest(unittest.TestCase):
    def test_two_new_own_outs(self):
        inj = ("Out: NJ Brett Pesce (since 12-11, NEW), NJ Cody Glass (since 12-11, NEW), "
               "NYR Eeli Tolvanen (since 12-10), MIN Kirill Kaprizov (since 12-12, NEW)")
        self.assertIn("Brett Pesce, Cody Glass", C.own_new_note("New Jersey Devils", inj))
        self.assertEqual(C.own_new_note("New York Rangers", inj), "")
        self.assertEqual(C.own_new_note("Minnesota Wild", inj), "")      # one NEW: no note
        # rule 55: facing a backup, one NEW absence is tagged
        self.assertIn("rule 55", C.own_new_note("Minnesota Wild", inj, backup=True))



class RuleNoteTest(unittest.TestCase):
    def test_flags_what_ticket_rules_flags(self):
        a = dict(lg="nba", id="1", label="Victor Wembanyama: u3.5 Assists -154", market="Assists", line=3.5,
                 side="under", line_text="u3.5", price="-154")
        self.assertIn("FLAGGED: small assists under", C.rule_note(a))
        o = dict(lg="nba", id="1", label="Jalen Brunson: Over 26.5 Points", line=26.5, side="over", price="-118")
        self.assertIn("main-line NBA over", C.rule_note(o))
        self.assertEqual(C.rule_note(dict(a, label="X: u14.5 Reb + Ast", market="Reb + Ast", line=14.5)), "")

class EarlierSidesTest(unittest.TestCase):
    """Dec 18 audit C: both sides of a game keep their own earlier price; moves across even money count right."""
    def test_both_sides_and_even_money(self):
        b = C.earlier_sides("## A @ B (nba): A ML +100 (x)\n## A @ B (nba): B ML -118 (y)\n"
                            "## I @ Y (ncaaf): Y ML -102\n")
        self.assertEqual(b, {("A @ B", "A"): "+100", ("A @ B", "B"): "-118", ("I @ Y", "Y"): "-102"})
        self.assertIn("8 cents shorter", C.moved("A ML -108", ("A", b[("A @ B", "A")])))
        self.assertIn("2 cents longer", C.moved("Y ML +100", ("Y", b[("I @ Y", "Y")])))
        self.assertIn("10 cents shorter", C.moved("M ML -220", ("M", "-210")))


class NbaEvenHomeTest(unittest.TestCase):
    def test_band_and_venue(self):
        self.assertIn("NEAR-EVEN HOME", C.nba_even_home_note("nba", True, -108))
        self.assertIn("NEAR-EVEN HOME", C.nba_even_home_note("nba", True, 110))
        self.assertEqual(C.nba_even_home_note("nba", False, -108), "")
        self.assertEqual(C.nba_even_home_note("nba", True, -130), "")
        self.assertEqual(C.nba_even_home_note("nhl", True, -108), "")


class EarlyStartTest(unittest.TestCase):
    """Dec 19 audit C: a game starting before 4:30 PM ET is tagged off ticket A (Dec 18 CHI@OTT, 1 PM)."""
    def test_note(self):
        import candidates as C
        self.assertIn("STARTS 1:00 PM ET", C.early_note("2026-12-19T18:00Z"))
        self.assertIn("ticket_script_early.json", C.early_note("2026-12-19T18:00Z"))   # Dec 20: where it can go
        self.assertEqual(C.early_note("2026-12-19T22:00Z"), "")
        self.assertEqual(C.early_note(None), "")

    def test_college_prefix(self):
        import candidates as C
        st = {"Iowa Hawkeyes @ Tennessee Volunteers": "2026-12-19T17:00Z", "Miami (OH) RedHawks @ Ohio Bobcats": "x"}
        self.assertEqual(C.start_for("Iowa @ Tennessee", st), "2026-12-19T17:00Z")
        self.assertIsNone(C.start_for("Iowa State @ Tennessee", st))

    def test_starts_map(self):
        import candidates as C
        d = {"events": [{"name": "Boston Bruins at New Jersey Devils", "date": "2026-12-19T18:00Z"}]}
        self.assertEqual(C.game_starts("20261219", ["nhl"], get=lambda u: d),
                         {"Boston Bruins @ New Jersey Devils": "2026-12-19T18:00Z"})


class NhlShortFavSideTagTest(unittest.TestCase):
    def test_road_group_home_short(self):
        self.assertIn("RULE 48 road group", C.rule48_tag("nhl", -150, home=False))
        self.assertIn("HOME favourites -101..-185 ran short", C.rule48_tag("nhl", -150, home=True))
        self.assertIn("(flips)", C.rule48_tag("nhl", -150))


class CfbSideTagTest(unittest.TestCase):
    def test_road_split_home_group(self):
        self.assertIn("ROAD favourites here split", C.rule48_tag("ncaaf", -120, home=False))
        self.assertIn("RULE 48: college football", C.rule48_tag("ncaaf", -120, home=True))
        self.assertIn("RULE 48: college football", C.rule48_tag("ncaaf", -120))


class NbaHomeFavTagTest(unittest.TestCase):
    def test_home_band_tagged(self):
        self.assertIn("NBA HOME favourites -200..-399", C.rule48_tag("nba", -300, home=True))
        self.assertNotIn("HOME", C.rule48_tag("nba", -300, home=False))
        self.assertNotIn("HOME", C.rule48_tag("nba", -500, home=True))


class NbaB2bTest(unittest.TestCase):
    def test_notes(self):
        last = {"San Antonio Spurs": True, "Milwaukee Bucks": True}
        self.assertIn("both", C.nba_b2b_note("San Antonio Spurs", "Milwaukee Bucks", last))
        self.assertIn("Portland Trail Blazers played", C.nba_b2b_note("Portland Trail Blazers", "Brooklyn Nets",
                                                                       {"Portland Trail Blazers": True}))
        self.assertEqual(C.nba_b2b_note("Miami Heat", "Chicago Bulls", last), "")

    def test_last_night_reads_board(self):
        board = {"events": [{"competitions": [{"competitors": [{"team": {"displayName": "San Antonio Spurs"}},
                                                               {"team": {"displayName": "New Orleans Pelicans"}}]}]}]}
        self.assertEqual(set(C.nba_last_night("2026-12-21", get=lambda u: board)),
                         {"San Antonio Spurs", "New Orleans Pelicans"})


class BackupQbListedTest(unittest.TestCase):
    def test_questionable_backup_named(self):
        summ = {"injuries": [{"team": {"abbreviation": "NE"}, "injuries": [
            {"athlete": {"displayName": "Drake Maye", "position": {"abbreviation": "QB"}}, "status": "Out"},
            {"athlete": {"displayName": "Tommy DeVito", "position": {"abbreviation": "QB"}}, "status": "Questionable"}]}]}
        got = C.out_list("1", lambda lg, gid: summ, lg="nfl")
        self.assertIn("backup QB also listed: NE Tommy DeVito (Questionable)", got)
        summ["injuries"][0]["injuries"].pop()
        self.assertIn("name the starter (rule 59)", C.out_list("1", lambda lg, gid: summ, lg="nfl"))


class NcaabMidFavTagTest(unittest.TestCase):
    def test_tag(self):
        self.assertIn("college basketball favourites -200..-399 ran short", C.rule48_tag("ncaab", -250, home=True))
        self.assertIn("college basketball favourites -200..-399 ran short", C.rule48_tag("ncaab", -399, home=False))
        self.assertNotIn("-200..-399", C.rule48_tag("ncaab", -150, home=True))


class NbaRoadFavTagTest(unittest.TestCase):
    def test_road_group(self):
        self.assertIn("NBA ROAD favourites -101..-399", C.rule48_tag("nba", -150, home=False))
        self.assertIn("NBA ROAD favourites -101..-399", C.rule48_tag("nba", -300, home=False))
        self.assertNotIn("NBA ROAD", C.rule48_tag("nba", -300, home=True))
        self.assertNotIn("NBA ROAD", C.rule48_tag("nba", -150))


class NbaUnderTagTest(unittest.TestCase):
    def test_tag(self):
        self.assertIn("NBA game unders made money", C.nba_under_tag("nba", True))
        self.assertEqual(C.nba_under_tag("nba", False), "")
        self.assertEqual(C.nba_under_tag("nhl", True), "")


if __name__ == "__main__":
    unittest.main()
