import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import ufc_tab as U


class UfcTabTest(unittest.TestCase):
    def test_same_fighter_across_spellings(self):
        self.assertTrue(U.same("JunYong Park", "Junyong Park"))
        self.assertTrue(U.same("Matthieu Letho Duclos", "Matthieu Duclos"))
        self.assertTrue(U.same("Mateusz Rębecki", "Mateusz Rebecki"))
        self.assertFalse(U.same("Bruno Silva", "Mairon Santos"))
        self.assertFalse(U.same("", "Bruno Silva"))

    def test_streak(self):
        self.assertEqual(U.streak(["L", "L", "L", "L", "W"]), "L4")
        self.assertEqual(U.streak(["W", "W", "L"]), "W2")
        self.assertEqual(U.streak([]), "")

    def test_price_for_either_order(self):
        prices = [("Israel Adesanya", "Roman Kopylov", {"Israel Adesanya": "-188", "Roman Kopylov": "+152"})]
        self.assertEqual(U.price_for("Roman Kopylov", "Israel Adesanya", prices), "+152")
        self.assertIsNone(U.price_for("Roman Kopylov", "Someone Else", prices))

    def test_fight_markets_read(self):
        page = {"attachments": {"markets": {
            "1": {"marketType": "METHOD_OF_VICTORY", "runners": [{"runnerName": "A by KO/TKO", "winRunnerOdds": {}}]},
            "2": {"marketType": "TOTAL_ROUNDS", "runners": [{"runnerName": "Over", "handicap": 2.5}]},
            "3": {"marketType": "MATCH_BETTING", "runners": []}}}}
        import fanduel
        real = fanduel._odds
        fanduel._odds = lambda r: "+150"
        try:
            m = U.fd_markets("9", get=lambda u: page)
        finally:
            fanduel._odds = real
        self.assertEqual(m, {"method": [["A by KO/TKO", "+150", "None:None"]], "rounds": [["Over 2.5", "+150", "None:None"]]})
        prices = [("A", "B", {"A": "-150", "B": "+130", "_event": "9", "_ref": {"B": "736.1:2"}})]
        self.assertEqual(U.event_for("B", "A", prices), "9")
        self.assertEqual(U.ref_for("B", "A", prices), "736.1:2")

    def test_swaps_and_price_moves_logged(self):
        bout = lambda a, pa, b, pb: dict(a=dict(name=a, price=pa), b=dict(name=b, price=pb))
        old = dict(bouts=[bout("Israel Adesanya", "-190", "Shara Magomedov", "+160"),
                          bout("Bruno Silva", "+120", "Jafel Filho", "-140")])
        new = dict(bouts=[bout("Israel Adesanya", "-188", "Roman Kopylov", "+152"),
                          bout("Bruno Silva", "+200", "Jafel Filho", "-240")])
        what = [c["what"] for c in U.changes(old, new, "t")]
        self.assertIn("Shara Magomedov is off the card", what)
        self.assertIn("new bout: Israel Adesanya vs Roman Kopylov", what)
        self.assertIn("Bruno Silva price +120 -> +200 (drifted: money on his opponent)", what)
        self.assertIn("Jafel Filho price -140 -> -240 (shortened: money on him)", what)
        self.assertEqual(U.changes(None, new, "t"), [])

    def test_pick_split_into_grade_why_and_play(self):
        self.assertEqual(U.split_pick("Lean: close fight, both chins hold | Play: Goes the distance -150"),
                         {"grade": "Lean", "why": "close fight, both chins hold", "play": "Goes the distance -150"})
        self.assertEqual(U.split_pick("Strong: wrestler vs a fighter with 40% TD defence"),
                         {"grade": "Strong", "why": "wrestler vs a fighter with 40% TD defence"})
        self.assertEqual(U.split_pick("no grade given"), {"why": "no grade given"})

    def test_ticket_legs_and_payout(self):
        card = {"bouts": [
            {"a": {"name": "Israel Adesanya", "price": "-188"}, "b": {"name": "Roman Kopylov", "price": "+152"},
             "markets": {"distance": [["Yes", "+122", "1.1:1"], ["No", "-156", "1.1:2"]]}},
            {"a": {"name": "Ion Cutelaba", "price": "+152"}, "b": {"name": "Magomed Tuchalov", "price": "-188"}}]}
        legs, pays = U.ticket_legs(card, ["Magomed Tuchalov", "Roman Kopylov:no-distance"])
        self.assertEqual(legs, [{"text": "Magomed Tuchalov to win vs Ion Cutelaba", "price": "-188"},
                                {"text": "Israel Adesanya vs Roman Kopylov: doesn't go the distance", "price": "-156"}])
        self.assertEqual(pays, 2.5)             # 1.532 * 1.641
        # a leg off the card: shown, but no payout claimed
        legs, pays = U.ticket_legs(card, ["Magomed Tuchalov", "Nobody Here"])
        self.assertEqual(legs[1], {"text": "Nobody Here to win", "price": None})
        self.assertIsNone(pays)
        # total rounds: "Fighter:under-1.5"
        card["bouts"][0]["markets"]["rounds"] = [["Over 1.5", "+128", "2.2:1"], ["Under 1.5", "-156", "2.2:2"]]
        legs, _ = U.ticket_legs(card, ["Roman Kopylov:under-1.5"])
        self.assertEqual(legs, [{"text": "Israel Adesanya vs Roman Kopylov: under 1.5 rounds", "price": "-156"}])


class ShouldWriteTest(unittest.TestCase):
    """Dec 8: the workflow refreshes the tab every build; an empty read keeps the saved card."""

    def test_empty_read_keeps_saved(self):
        saved = {"cards": [{"bouts": [{}, {}]}]}
        self.assertFalse(U.should_write({"cards": []}, saved))
        self.assertFalse(U.should_write({"cards": [{"bouts": []}]}, saved))
        self.assertTrue(U.should_write({"cards": [{"bouts": [{}]}]}, saved))
        self.assertTrue(U.should_write({"cards": []}, {}))


class LiveCardAcrossMidnightTest(unittest.TestCase):
    def test_card_that_started_yesterday_utc_stays_while_live(self):
        # Dec 12: UFC 335 began 22:00 UTC; after 00:00 UTC it fell off the tab mid-event
        import datetime as dt
        asked = []
        evs = {"events": [{"id": "335", "date": "2026-12-12T22:00Z", "status": {"type": {"state": "in"}}},
                          {"id": "334", "date": "2026-12-05T22:00Z", "status": {"type": {"state": "post"}}}]}
        got = U.cards(dt.date(2026, 12, 13), 2, lambda u: asked.append(u) or evs)
        self.assertIn("dates=20261212-", asked[0])
        self.assertEqual([e["id"] for e in got], ["335"])



class ArchiveMarkets(unittest.TestCase):
    def card(self, state, price, markets):
        return {"built": "2027-01-16 20:00 UTC", "cards": [{"name": "UFC FN", "date": "2027-01-16T22:00Z", "bouts": [
            {"id": 7, "start": "2027-01-17T01:00Z", "state": state,
             "a": {"name": "A", "price": price}, "b": {"name": "B", "price": "+150"},
             "markets": markets}]}]}

    def test_keeps_latest_pre_fight_prices(self):
        book = {}
        mk = {"distance": [["Yes", "-150", "1:2"], ["No", "+120", "1:3"]]}
        self.assertEqual(U.archive_markets(self.card("pre", "-180", mk), book), 1)
        e = book["7"]
        self.assertEqual(e["ml"], {"A": "-180", "B": "+150"})
        self.assertEqual(e["markets"]["distance"], [["Yes", "-150"], ["No", "+120"]])   # selection ids dropped
        self.assertEqual(e["date"], "2027-01-16")
        U.archive_markets(self.card("pre", "-200", mk), book)
        self.assertEqual(book["7"]["ml"]["A"], "-200")

    def test_started_fight_never_overwritten(self):
        book = {"7": {"ml": {"A": "-200"}}}
        self.assertEqual(U.archive_markets(self.card("in", "+400", {}), book), 0)
        self.assertEqual(book["7"]["ml"]["A"], "-200")

    def test_unpriced_bout_skipped(self):
        book = {}
        self.assertEqual(U.archive_markets(self.card("pre", None, {}), book), 0)
        self.assertEqual(book, {})


if __name__ == "__main__":
    unittest.main()
