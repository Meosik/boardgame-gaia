import unittest

import fed_only_report as report


def row(first, formed, held, old, complete=True):
    return {'first': first, 'complete': complete, 'fed_only': {'formed': formed, 'held': held, 'old': old}}


class SummarizeTests(unittest.TestCase):
    def test_which_key_changed_the_choice(self):
        count = report.summarize([row(0, 0, 3, 9.0), row(1, 1, 0, 5.0)])
        self.assertEqual((count['formed differs'], count['changed by formed'], count['changed (formed, then held)']), (1, 1, 1))
        count = report.summarize([row(0, 0, 3, 9.0), row(1, 0, 5, 5.0)])
        self.assertEqual((count['only held differs'], count['changed by formed'], count['changed (formed, then held)']), (1, 0, 1))
        count = report.summarize([row(0, 0, 3, 9.0), row(0, 0, 3, 9.0)])
        self.assertEqual((count['all equal'], count['first moves 1'], count['changed (formed, then held)']), (1, 1, 0))

    def test_needs_two_finished_comparisons(self):
        self.assertIsNone(report.summarize([row(0, 0, 3, 9.0), row(1, 1, 0, 5.0, complete=False)]))
        self.assertIsNone(report.summarize([]))


if __name__ == '__main__':
    unittest.main()
