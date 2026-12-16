"""balanced_materials: ore cap when ore to credits is banned (E823)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import guide_value as gv

STATE = {'round': 4}


def res(ore, credits):
    return {'ore': ore, 'credits': credits, 'knowledge': 3, 'qic': 1}


class BalancedMaterialsTest(unittest.TestCase):
    def test_none_keeps_old_result(self):
        r = res(9, 0)
        old = gv.materials(STATE, {**r, 'credits': min(0, 1.8*(9+2))})
        self.assertEqual(gv.balanced_materials(STATE, r, 2, 1.8), old)
        self.assertEqual(gv.balanced_materials(STATE, r, 2, 1.8, credit_income=None), old)

    def test_ore_without_credits_is_worth_nothing(self):
        got = gv.balanced_materials(STATE, res(9, 0), 0, 1.8, credit_income=0)
        self.assertEqual(got, gv.materials(STATE, res(0, 0)))

    def test_ore_within_credit_reach_unchanged(self):
        got = gv.balanced_materials(STATE, res(4, 9), 0, 1.8, credit_income=0)
        # ore stays 4; credits keep only the existing cap 1.8 x 4 = 7.2
        self.assertAlmostEqual(got, gv.materials(STATE, res(4, 7.2)))

    def test_credit_income_raises_cap(self):
        got = gv.balanced_materials(STATE, res(9, 0), 0, 1.8, credit_income=9)
        self.assertAlmostEqual(got, gv.materials(STATE, res(5, 0)))


if __name__ == '__main__':
    unittest.main()
