import os
import sys
import unittest

sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "tools"), os.path.join(os.path.dirname(__file__), "..")]
import script_ticket as T  # noqa: E402


def mk(name, line, price, market="Points"):
    return dict(name=name, market=market, line=line, price=price, label=f"{name}: {line} {market}")


class HotGameTest(unittest.TestCase):
    def test_highest_total_league_order(self):
        rows = [dict(lg="nba", game="A", total=220, blind_total=225), dict(lg="nba", game="B", total=230, blind_total=229),
                dict(lg="nhl", game="C", total=5.5, blind_total=8.0)]
        self.assertEqual(T.hot_game(rows)["game"], "B")          # nba before nhl, then the highest total (not the gap)
        rows.append(dict(lg="nfl", game="D", total=40, blind_total=39))
        self.assertEqual(T.hot_game(rows)["game"], "D")          # nfl first
        self.assertIsNone(T.hot_game([dict(lg="nba", total=None, blind_total=None)]))


class LegsTest(unittest.TestCase):
    def test_one_leg_per_player_near_minus_150(self):
        game = {"props": [mk("Star", "15+", "-3500"), mk("Star", "25+", "-164"), mk("Star", "30+", "+164"),
                          mk("Star", "u26.5", "-122"), mk("Big", "10+", "-390"), mk("Big", "15+", "+120"),
                          mk("Star", "5+", "-130", "Assists")]}
        legs = T.legs_for(game, "nba")
        self.assertEqual([(p["name"], p["line"]) for p in legs], [("Star", "25+"), ("Big", "15+")])

    def test_pra_markets_build_on_pts_reb_ast(self):
        game = {"props": [mk("Big", "15+", "-150"), mk("Big", "30+", "-160", "Pts + Reb + Ast"),
                          mk("Big", "35+", "+130", "Pts + Reb + Ast")]}
        legs = T.legs_for(game, "nba", markets=T.PRA)
        self.assertEqual([(p["market"], p["line"]) for p in legs], [("Pts + Reb + Ast", "30+")])
        self.assertEqual([p["market"] for p in T.legs_for(game, "nba")], ["Points"])   # default unchanged

    def test_ticket_payout_and_saved_format(self):
        game = {"id": "nba:1", "props": [mk("A", "20+", "-150"), mk("B", "20+", "-150")]}
        t = T.ticket(dict(lg="nba", game="X @ Y", total=220, blind_total=224), game)
        self.assertAlmostEqual(t["pays"], (1 + 100 / 150) ** 2)
        self.assertIn("2 legs, pays about 2.8x", T.text(t))
        self.assertIn("(NBA, ", T.text(dict(t, start="2026-12-02T00:00Z")))       # kickoff time beside the league
        leg = T.saved_legs(t, "nba:1")[0]
        self.assertEqual((leg["id"], leg["kind"], leg["stat"], leg["line"]), ("1", "prop", "PTS", 20.0))
        self.assertIn("no game", T.text(dict(legs=[])))


class BumpTest(unittest.TestCase):
    def test_shortest_leg_moves_up_until_goal(self):
        game = {"props": [mk("A", "20+", "-300"), mk("A", "25+", "+150"), mk("B", "20+", "-150"), mk("B", "25+", "+200")]}
        base = [game["props"][0], game["props"][2]]
        out = T.bump_to(game, base, 4.0)
        self.assertEqual([(p["name"], p["line"]) for p in out], [("A", "25+"), ("B", "20+")])   # 2.5 x 1.67 = 4.2
        self.assertEqual(T.bump_to(game, base, 1.0), base)                                     # already there


class TdTest(unittest.TestCase):
    def test_td_legs_join_the_ticket(self):
        game = {"id": "nfl:9", "props": [mk("QB", "250+", "-150", "Passing Yards"), mk("RB", "70+", "-150", "Rushing Yards")]}
        t = T.ticket(dict(lg="nfl", game="A @ B", total=48, blind_total=47), game)
        base = t["pays"]
        td = [dict(label="RB: anytime TD -140 (55%)", id="9", lg="nfl", kind="prop", player="RB", stat="TD",
                   market="Anytime Touchdown Scorer", line=1.0, line_text="1+", price="-140"),
              dict(label="X: anytime TD None (0%)", price=None)]
        T.with_td(t, td)
        self.assertEqual(len(t["td"]), 1)                       # the unpriced one left off
        self.assertAlmostEqual(t["pays"], base * (1 + 100 / 140))
        self.assertIn("RB: anytime TD -140", T.text(t))
        self.assertIn("3 legs", T.text(t))
        self.assertEqual(T.saved_legs(t, "nfl:9")[0]["stat"], "TD")


class InjuryTest(unittest.TestCase):
    def test_injured_players_left_off(self):
        game = {"props": [mk("Star", "25+", "-150"), mk("Hurt", "30+", "-150"), mk("Bench", "10+", "-150")]}
        st = {"Hurt": "Out", "Bench": "Probable"}.get
        self.assertEqual([p["name"] for p in T.legs_for(game, "nba", status_fn=st)], ["Star", "Bench"])
        self.assertEqual(len(T.legs_for(game, "nba", status_fn=lambda n: 1 / 0)), 3)   # a broken report drops nobody



class RosterTest(unittest.TestCase):
    def test_players_off_the_slate_rosters_are_out(self):
        pages = {"summary": {"header": {"competitions": [{"competitors": [{"team": {"id": "1"}}, {"team": {"id": "2"}}]}]}},
                 "/1/roster": {"athletes": [{"items": [{"displayName": "Patrick Mahomes"}]}]},
                 "/2/roster": {"athletes": [{"displayName": "Matthew Stafford"}]}}
        get = lambda u: next(v for k, v in pages.items() if k in u)
        roster = T.slate_roster([{"lg": "nfl", "id": "nfl:9"}], get=get)
        fn = T.with_roster(lambda n: "Questionable" if n == "Matthew Stafford" else None, roster)
        self.assertEqual((fn("Patrick Mahomes"), fn("Matthew Stafford"), fn("Traded Guy")), (None, "Questionable", "Out"))
        self.assertEqual(T.slate_roster([{"lg": "nfl", "id": "9"}], get=lambda u: 1 / 0), set())
        self.assertIsNone(T.with_roster(None, set()))

    def test_legs_per_team(self):
        pages = {"summary": {"header": {"competitions": [{"competitors": [{"team": {"id": "1", "abbreviation": "KC"}},
                                                                          {"team": {"id": "2", "abbreviation": "LAR"}}]}]}},
                 "/1/roster": {"athletes": [{"items": [{"displayName": "Patrick Mahomes"}]}]},
                 "/2/roster": {"athletes": [{"displayName": "Matthew Stafford"}, {"displayName": "Blake Corum"}]}}
        get = lambda u: next(v for k, v in pages.items() if k in u)
        teams = T.slate_teams([{"lg": "nfl", "id": "nfl:9"}], get=get)
        legs = [{"player": "Matthew Stafford"}, {"label": "Blake Corum: anytime TD -115 (43%)"},
                {"player": "Patrick Mahomes"}, {"player": "Nobody Known"}]
        self.assertEqual(T.team_split(legs, teams), "Legs per team: LAR 2, KC 1")
        self.assertEqual(T.team_split(legs, {}), "")
        tagged = T.tag_teams([{"player": "Matthew Stafford"}, {"label": "Nobody: 1+ x"}], teams)
        self.assertEqual(tagged, [{"player": "Matthew Stafford", "team": "LAR"}, {"label": "Nobody: 1+ x"}])


class SpreadTest(unittest.TestCase):
    @staticmethod
    def _game(*players):
        return {"props": [{"name": n, "market": "Points", "line": f"{ln}+", "price": pr, "label": f"{n}: {ln}+ Points"}
                          for n, ln, pr in players]}

    def test_one_star_per_game_hottest_first_until_the_goal(self):
        rows = [{"id": "nba:1", "lg": "nba", "game": "A @ B", "total": 220},
                {"id": "nba:2", "lg": "nba", "game": "C @ D", "total": 240},
                {"id": "nhl:3", "lg": "nhl", "game": "E @ F", "total": 6.5}]
        games = {"1": self._game(("Star One", 25, "-200"), ("Role One", 15, "-200")),
                 "2": self._game(("Star Two", 30, "-200"), ("Role Two", 10, "-200")),
                 "3": {"props": [{"name": "Skater", "market": "Shots on Goal", "line": "3+", "price": "-200"}]}}
        legs, pays = T.spread(rows, games, goal=2.0)
        self.assertEqual([p["name"] for _, p in legs], ["Star Two", "Star One"])        # NHL left out
        self.assertAlmostEqual(pays, 2.25)
        legs, pays = T.spread(rows, games, goal=4.0)                                 # no filler: stars only
        self.assertEqual([p["name"] for _, p in legs], ["Star Two", "Star One"])
        self.assertIn("Short of 4.0x", T.spread_text(legs, pays, 4.0))
        legs, _ = T.spread(rows, games, goal=100, most=1)
        self.assertEqual(len(legs), 1)
        saved = T.spread_saved(legs[:1])
        self.assertEqual((saved[0]["id"], saved[0]["player"], saved[0]["line"]), ("2", "Star Two", 30.0))
        self.assertIn("2 legs, pays about 2.2x", T.spread_text(*T.spread(rows, games, goal=2.0), 2.0))


class RecordTextTest(unittest.TestCase):
    def test_record_lines_lifted_from_forward_check(self):
        out = ("7 settled prop legs\n  nba longer than -2500: 2/7\nscript tickets cashed: 0 of 2 settled\n"
               "  12-01 script: 2/6 legs, would have paid about 34x\n  12-01 script, big: 1/6 legs\n")
        self.assertEqual(T.record_text(lambda: out),
                         "Script tickets so far -- 0 of 2 settled\n  12-01 script: 2/6 legs, would have paid about 34x\n"
                         "  12-01 script, big: 1/6 legs")

    def test_record_never_sinks_the_ticket(self):
        def boom():
            raise OSError("no network")
        self.assertEqual(T.record_text(boom), "")
        self.assertEqual(T.record_text(lambda: "nothing here"), "")

class UnpricedNoteTest(unittest.TestCase):
    def test_counts_unpriced_games_by_league(self):
        a, b, c, d = {"lg": "nfl"}, {"lg": "nba"}, {"lg": "nba"}, {"lg": "ncaab"}
        self.assertEqual(T.unpriced_note([a, b, c, d], [a]),
                         "Not priced yet (no player lines): 2 nba games -- rebuild the all-games ticket once they post.")
        self.assertEqual(T.unpriced_note([a, b], [a, b]), "")


if __name__ == "__main__":
    unittest.main()
