import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import lineup_watch as W  # noqa: E402

NYI = "San Jose Sharks @ New York Islanders: Yaroslav Askarov (Unconfirmed) vs Semyon Varlamov (Confirmed, 12:00 PM ET) -- not the usual starter"
VAN = "Buffalo Sabres @ Vancouver Canucks: Alex Lyon (Unconfirmed) vs Leevi Merilainen (Unconfirmed)"


class LineupWatch(unittest.TestCase):
    def test_status_upgrade_is_not_a_change(self):
        now = [NYI, VAN.replace("Merilainen (Unconfirmed)", "Merilainen (Likely, 1:05 PM ET)")]
        self.assertEqual(W.verdict([NYI, VAN], now, []), "")

    def test_new_goalie_is_a_change(self):
        now = [NYI, VAN.replace("Alex Lyon", "Colten Ellis")]
        self.assertTrue(W.verdict([NYI, VAN], now, []).startswith("GOALIE CHANGE"))

    def test_player_listed_comes_first(self):
        self.assertEqual(W.verdict([NYI], [NYI], ["Joel Embiid Questionable"]), "ON INJURY REPORT Joel Embiid Questionable")

    def test_all_confirmed(self):
        done = [NYI.replace("Askarov (Unconfirmed)", "Askarov (Confirmed)"),
                VAN.replace("(Unconfirmed)", "(Confirmed)")]
        self.assertTrue(W.verdict(done, done, []).startswith("BACKUP STARTS"))   # Varlamov is a backup
        clean = [done[0].replace(" -- not the usual starter", ""), done[1]]
        self.assertTrue(W.verdict(clean, clean, []).startswith("ALL CONFIRMED"))
        self.assertEqual(W.verdict([NYI], [NYI], []), "")     # one side still open
        bk = [done[0] + " -- not the usual starter (5 starts, .912; Stuart Skinner has 21)", done[1]]
        self.assertTrue(W.verdict(bk, bk, []).startswith("BACKUP STARTS"))

    def test_slip_reads_script_tickets(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ticket_script.json"), "w") as f:
                json.dump([{"label": "New York Islanders ML -178", "lg": "nhl", "id": "4", "kind": "ml"},
                           {"label": "Tyrese Maxey: 25+ Points -125", "lg": "nba", "id": "9", "kind": "prop", "player": "Tyrese Maxey"}], f)
            players, games, teams = W.slip(d, ["Joel Embiid"])
        self.assertEqual(players, {"Tyrese Maxey", "Joel Embiid"})
        self.assertEqual(games, {("nba", "9")})
        self.assertEqual(teams, {"New York Islanders ML -178"})
        self.assertEqual(W.goalie_lines(NYI + "\n" + VAN + "\nNo other line", {"Islanders"}), [NYI])

    def test_goalie_lines_by_nickname_not_city(self):
        nyr = "Washington Capitals @ New York Rangers: Logan Thompson (Likely) vs Igor Shesterkin (Confirmed)"
        stl = "Chicago Blackhawks @ St Louis Blues: Drew Commesso (Likely) vs Jordan Binnington (Likely)"
        text = "\n".join([NYI, nyr, stl, VAN])
        self.assertEqual(W.goalie_lines(text, {"New York Islanders ML -178"}), [NYI])
        self.assertEqual(W.goalie_lines(text, {"Blackhawks @ Blues Under 6.5 -134"}), [stl])
        self.assertEqual(len(W.goalie_lines(text)), 4)

    def test_player_leg_watches_his_team(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ticket_script.json"), "w") as f:
                json.dump([{"label": "Jason Robertson: 3+ Shots on Goal -215", "lg": "nhl", "id": "7",
                            "kind": "prop", "player": "Jason Robertson", "team": "DAL"}], f)
            _, _, teams = W.slip(d)
        dal = "Dallas Stars @ Vancouver Canucks: Jake Oettinger (Confirmed) vs Kevin Lankinen (Likely)"
        self.assertEqual(W.goalie_lines(NYI + "\n" + dal, teams), [dal])

    def test_deadline_rolls_past_midnight_utc(self):
        self.assertEqual(W.deadline("2026-12-04", "01:05").isoformat(), "2026-12-05T01:05:00+00:00")
        self.assertEqual(W.deadline("2026-12-04", "23:50").isoformat(), "2026-12-04T23:50:00+00:00")

    def test_injuries_only_watched_players(self):
        get = lambda url: {"injuries": [{"injuries": [{"athlete": {"displayName": "Joel Embiid"}, "status": "Questionable"},
                                                      {"athlete": {"displayName": "Someone Else"}, "status": "Out"}]}]}
        self.assertEqual(W.injuries({("nba", "9")}, {"Joel Embiid", "Tyrese Maxey"}, get), ["Joel Embiid Questionable"])


if __name__ == "__main__":
    unittest.main()
