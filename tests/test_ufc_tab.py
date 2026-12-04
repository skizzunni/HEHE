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

    def test_swaps_and_price_moves_logged(self):
        bout = lambda a, pa, b, pb: dict(a=dict(name=a, price=pa), b=dict(name=b, price=pb))
        old = dict(bouts=[bout("Israel Adesanya", "-190", "Shara Magomedov", "+160"),
                          bout("Bruno Silva", "+120", "Jafel Filho", "-140")])
        new = dict(bouts=[bout("Israel Adesanya", "-188", "Roman Kopylov", "+152"),
                          bout("Bruno Silva", "+200", "Jafel Filho", "-240")])
        what = [c["what"] for c in U.changes(old, new, "t")]
        self.assertIn("Shara Magomedov is off the card", what)
        self.assertIn("new bout: Israel Adesanya vs Roman Kopylov", what)
        self.assertIn("Bruno Silva price +120 -> +200", what)
        self.assertIn("Jafel Filho price -140 -> -240", what)
        self.assertEqual(U.changes(None, new, "t"), [])


if __name__ == "__main__":
    unittest.main()
