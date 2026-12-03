import unittest

import fed_only_report as report


def row(first, formed, held, old, complete=True):
    return {'first': first, 'complete': complete, 'value': 1e6*formed+1e3*held+old, 'fed_only': {'formed': formed, 'held': held, 'old': old}}


class SummarizeTests(unittest.TestCase):
    def test_which_key_changed_the_choice(self):
        count = report.summarize([row(0, 0, 3, 9.0), row(1, 1, 0, 5.0)])
        self.assertEqual((count['formed differs'], count['changed by formed'], count['changed only by held']), (1, 1, 0))
        count = report.summarize([row(0, 0, 3, 9.0), row(1, 0, 5, 5.0)])
        self.assertEqual((count['only held differs'], count['changed by formed'], count['changed only by held']), (1, 0, 1))
        count = report.summarize([row(0, 0, 3, 9.0), row(0, 0, 3, 9.0)])
        self.assertEqual((count['all equal'], count['first moves 1'], count['changed only by held']), (1, 1, 0))

    def test_needs_two_finished_comparisons(self):
        self.assertIsNone(report.summarize([row(0, 0, 3, 9.0), row(1, 1, 0, 5.0, complete=False)]))
        self.assertIsNone(report.summarize([]))


class AgainstRealTests(unittest.TestCase):
    def count(self, fed, at, end, now=0, why=None):
        return report.against_real({'now': now, 'fed': {'formed': fed[0], 'held': fed[1]}, 'why': why},
                                   {'formed': at[0], 'held': at[1]}, end)

    def test_only_more_expected_than_real_is_a_miss(self):
        self.assertEqual(self.count((1, 0), (1, 0), 1)['formed expected > real'], 0)        # expected one, got one
        self.assertEqual(self.count((2, 0), (1, 0), 1)['formed expected > real'], 1)
        self.assertEqual(self.count((0, 3), (1, 0), 1)['formed expected < real'], 1)

    def test_changed_by_power_is_followed_to_the_federation(self):
        count = self.count((0, 6), (0, 4), 1, why='held')
        self.assertEqual([count['held-changed'+k] for k in ('', ': power not there at the horizon', ': another federation by the horizon',
                                                           ': another federation by the end')], [1, 1, 0, 1])
        count = self.count((0, 6), (1, 0), 1, why='held')                                   # the power became a federation
        self.assertEqual((count['held-changed: power not there at the horizon'], count['held-changed: another federation by the horizon']), (0, 1))
        self.assertEqual(self.count((0, 6), (0, 4), 1)['held-changed'], 0)

    def test_expected_is_the_best_comparison_of_the_move_played(self):
        compared = [row(0, 0, 1, 9.0), row(0, 0, 3, 5.0), row(1, 1, 0, 5.0)]
        self.assertEqual(report.expected({'index': 0, 'compared': compared})['held'], 3)
        self.assertIsNone(report.expected({'index': 7, 'compared': compared}))

    def test_horizon(self):
        self.assertEqual([report.target_round(r) for r in range(7)], [4, 4, 4, 4, 5, 6, 7])


if __name__ == '__main__':
    unittest.main()
