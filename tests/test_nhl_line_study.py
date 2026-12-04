import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import nhl_line_study as S  # noqa: E402


def summ(hg, ag, hml=-150, aml=130, ou=6.5):
    pl = [{"team": {"abbreviation": "H"}, "statistics": [{"name": "goalies", "athletes": [{"athlete": {"displayName": hg}}]}]},
          {"team": {"abbreviation": "A"}, "statistics": [{"name": "goalies", "athletes": [{"athlete": {"displayName": ag}}]}]}]
    return {"players": pl, "pickcenter": [{"overUnder": ou, "overOdds": -110, "underOdds": -110,
                                           "homeTeamOdds": {"moneyLine": hml}, "awayTeamOdds": {"moneyLine": aml}}]}


class LineStudy(unittest.TestCase):
    def test_no_vig(self):
        self.assertAlmostEqual(S.no_vig(-110, -110), 0.5)
        self.assertAlmostEqual(S.no_vig(-200, 170), (2 / 3) / (2 / 3 + 100 / 270))

    def test_backup_after_five_starts(self):
        games = [dict(id=str(i), date=f"2026-10-{10 + i:02d}", home="H", away="A", hs=3, as_=1) for i in range(7)]
        S_ = {g["id"]: summ("Reg", "Other") for g in games}
        S_["6"] = summ("Backup", "Other")              # 7th game: H starts its backup
        rs = S.rows(games, S_.get)
        self.assertEqual(len(rs), 7)
        self.assertFalse(rs[5]["fb"])
        self.assertTrue(rs[6]["fb"])                   # H is the favourite (-150) and in net with its backup
        self.assertTrue(rs[6]["fw"])
        self.assertEqual(rs[6]["uh"], 5)               # 4 goals vs 6.5: every earlier game went under

    def test_split_by_halves(self):
        rs = [dict(date=f"2026-11-0{d}", w=1, p=0.5) for d in range(1, 5)]
        out = S.split(rs, lambda r: True, lambda r: r["w"], lambda r: r["p"])
        self.assertEqual([(h, n) for h, n, *_ in out], [("first", 2), ("second", 2)])
        self.assertAlmostEqual(out[0][2], 1.0)


if __name__ == "__main__":
    unittest.main()
