import unittest

import advtile_compare as ac


def cand(kind=None, track=None):
    action = {'type': 'Research'}
    if kind:
        action['tech_tile_choice'] = {'kind': kind, 'track': track}
    return {'action': action}


STATE = {'round': 2, 'research_board': {'advanced_tech_tiles': [3, 5, 7, 9, 11, 13],
                                        'lost_fleet_advanced_tech_tile': {'Tile': 21}}}

EXPLAIN = '''
=== step 10 (frame 11) seat 1 BalTaks arm A: played 0 {}; re-chose 0; selected 0
-- root ranking
  [0] {"type":"Research"}  [1, 2]
-- comparisons
  goal_a first=[0] {"type":"Research"} {"value": 1.0}
  goal_b first=[1] {"type":"Research"} {"value": 0.5, "complete": true}
  goal_c first=[2] {"type":"Research"} {"value": 0.1, "complete": false}
  goal_d first=[3] {"type":"Pass"} {"value": 0.0}
=== step 20 (frame 21) seat 1 BalTaks arm A: played 1 {}; re-chose 1; selected 1
-- comparisons
  goal_a first=[1] {"type":"Research"} {"value": 1.0}
'''


class AdvtileCompareTest(unittest.TestCase):
    def test_tile_ids(self):
        self.assertEqual(ac.advanced_tile_id(STATE, cand('Advanced', 'GaiaProject')['action']), 9)
        self.assertEqual(ac.advanced_tile_id(STATE, cand('LostFleetAdvanced')['action']), 21)
        self.assertIsNone(ac.advanced_tile_id(STATE, cand('Standard', 'Economy')['action']))
        self.assertIsNone(ac.advanced_tile_id(STATE, cand()['action']))

    def test_step_record(self):
        cands = [cand('Advanced', 'Terraforming'), cand('Advanced', 'Navigation'), cand('Standard', 'Economy'), cand()]
        rec = ac.step_record(10, STATE, cands, 1)
        self.assertEqual(rec['advanced_candidates'], 2)
        self.assertEqual(rec['advanced_candidate_tiles'], ['3', '5'])
        self.assertEqual(rec['chosen_tile'], 5)
        self.assertIsNone(ac.step_record(11, STATE, cands[2:], 0))

    def test_parse_and_summarize(self):
        parsed = ac.parse_explain(EXPLAIN)
        self.assertEqual([c['first'] for c in parsed[10]], [0, 1, 3])
        self.assertEqual(len(parsed[20]), 1)
        cands = [cand('Advanced', 'Terraforming'), cand('Advanced', 'Navigation'), cand('Standard', 'Economy'), cand()]
        steps = [ac.step_record(10, STATE, cands, 0), ac.step_record(20, STATE, cands, 1)]
        summary = ac.summarize(steps, parsed)
        self.assertEqual(summary['decisions'], 2)
        self.assertEqual(summary['eligible_decisions'], 2)
        self.assertEqual(summary['decisions_with_2plus_advanced_compared'], 1)
        self.assertEqual(summary['comparisons_completed_per_decision'], [3, 1])
        self.assertEqual(summary['verdict'], 'not_compared')
        self.assertEqual(steps[0]['advanced_tiles_compared'], ['3', '5'])

    def test_single_tile_decision_not_eligible(self):
        parsed = ac.parse_explain(EXPLAIN)
        two = [cand('Advanced', 'Terraforming'), cand('Advanced', 'Navigation')]
        one = [cand('Advanced', 'Terraforming'), cand('Standard', 'Economy')]
        steps = [ac.step_record(10, STATE, two, 0), ac.step_record(20, STATE, one, 0)]
        summary = ac.summarize(steps, parsed)
        self.assertEqual(summary['decisions'], 2)
        self.assertEqual(summary['eligible_decisions'], 1)
        self.assertEqual(summary['decisions_with_2plus_advanced_compared'], 1)
        self.assertEqual(summary['verdict'], 'compared')
        self.assertFalse(steps[1]['eligible'])
        hold = ac.summarize([ac.step_record(20, STATE, one, 0)], parsed)
        self.assertEqual(hold['eligible_decisions'], 0)
        self.assertEqual(hold['verdict'], 'hold')


if __name__ == '__main__':
    unittest.main()
