"""bescods_rules (E653): the Bescods rules as bans and orders; off in the base, Bescods only."""
import unittest

import teacher_patches as tp
import bescods_rules as br
from current_actions.conservation import BLOCKED, PREFIX, blocked

STRUCTS = [{'kind': 'ResearchLab', 'hex': '0,0'}]


def player(faction='Bescods', **extra):
    base = {'faction': faction, 'research_tracks': {}, 'structures': list(STRUCTS), 'tech_tiles': [],
            'covered_tech_tiles': [], 'resources': {}}
    base.update(extra)
    return base


def snap(actions, me=None, rival='Geodens', rnd=2, phase=None, board=None):
    me = me or player()
    state = {'round': rnd, 'phase': phase or {'ActionPhase': {}}, 'players': [me, player(rival)],
             'research_board': {'advanced_tech_tiles': board or [11, 7, 19, 3, 4, 8], 'tech_tile_slots': [5, 6, 7, 9, 2, 3, 4, 8, 10]}}
    return {'player': 0, 'state': state, 'steps': 1, 'candidates': [{'action': a} for a in actions]}


def values(scores):
    return [s[0] for s in scores]


class BescodsRulesTest(unittest.TestCase):
    def setUp(self):
        saved = dict(tp._guide)
        self.addCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))
        tp._guide['bescods_rules'] = True
        tp.SWITCH_HITS.clear()
        self.addCleanup(tp.SWITCH_HITS.clear)

    def run_rules(self, snapshot, scores):
        return br.scores_adjust(None, snapshot, scores)

    # 1 R6-6
    def test_institute_due_is_skipped_with_the_switch(self):
        tp._guide.update(byfaction=True, faction_guide=True, source_parts=True)
        actions = [{'type': 'Upgrade', 'coord': '1,0', 'to': 'ResearchLab'},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'PlanetaryInstitute'}]
        snapshot = snap(actions, me=player(structures=[]), rnd=3)
        scores = [(8.0, 'rl'), (5.0, 'pi')]
        if tp._part(snapshot['state']['players'][0], 'building_due'):
            tp._guide['bescods_rules'] = False
            self.assertEqual(values(tp.building_due_scores(None, snapshot, scores)), [5.0, 8.0])   # base: due round 3
            tp._guide['bescods_rules'] = True
        self.assertIs(tp.building_due_scores(None, snapshot, scores), scores)

    # 2 R6-4 R6-5
    def test_second_lab_leads_the_big_upgrades_from_round_2(self):
        actions = [{'type': 'Upgrade', 'coord': '1,0', 'to': 'PlanetaryInstitute'},
                   {'type': 'Upgrade', 'coord': '2,0', 'to': 'ResearchLab'}, {'type': 'Build', 'coord': '3,0'}]
        snapshot = snap(actions)
        scores = [(8.0, 'pi'), (5.0, 'rl'), (9.0, 'mine')]
        out = self.run_rules(snapshot, scores)
        self.assertEqual(values(out), [5.0, 8.0, 9.0])
        self.assertIn('R6-4', out[1][1])
        self.assertEqual(tp.root_switch_hits(snapshot), ['bescods_rules'])
        mine = snap(actions, rnd=1)
        self.assertIs(br.second_lab_scores(mine, scores, mine['state']['players'][0]), scores)       # round 1
        two = snap(actions, me=player(structures=STRUCTS*2))
        self.assertIs(br.second_lab_scores(two, scores, two['state']['players'][0]), scores)         # already two labs
        income = snap(actions, me=player(tech_tiles=[3]))
        self.assertIs(br.second_lab_scores(income, scores, income['state']['players'][0]), scores)   # the 4-credit tile

    # 3 R6-8
    def test_institute_goes_below_another_big_upgrade_under_five_planets(self):
        actions = [{'type': 'Upgrade', 'coord': '1,0', 'to': 'PlanetaryInstitute'},
                   {'type': 'Upgrade', 'coord': '2,0', 'to': {'Academy': 'Science'}}]
        scores = [(8.0, 'pi'), (5.0, 'ac')]
        many = player(structures=STRUCTS*2)       # two labs: item 2 is silent
        out = self.run_rules(snap(actions, me=many), scores)
        self.assertEqual(values(out), [5.0, 8.0])
        self.assertIn('R6-8', out[1][1])
        five = player(structures=STRUCTS*5)
        self.assertIs(self.run_rules(snap(actions, me=five), scores), scores)
        alone = snap(actions[:1], me=many)
        single = scores[:1]
        self.assertIs(br.institute_late_scores(alone, single, many), single)                     # no other big upgrade

    # 4 R3-1 R3-3 R4-5
    def test_track_targets_by_grey_rush(self):
        state = snap([], rival='Itars', rnd=1)['state']
        self.assertEqual(tp.track_step_targets(state, 0), ['Navigation'])
        state['round'] = 3
        self.assertEqual(tp.track_step_targets(state, 0), ['Navigation', 'Science', 'Economy', 'GaiaProject'])
        state = snap([], rival='Geodens', rnd=1)['state']
        self.assertEqual(tp.track_step_targets(state, 0), ['Science'])
        state['round'] = 3
        state['players'][0]['research_tracks'] = {'science': 3, 'economy': 2}
        self.assertEqual(tp.track_step_targets(state, 0), ['Navigation', 'GaiaProject'])
        tp._guide['bescods_rules'] = False
        self.assertNotEqual(tp.track_step_targets(state, 0), ['Navigation', 'GaiaProject'])

    # 5 R4-4 R5-7
    def test_no_gaia_or_terraforming_research_in_rounds_1_2(self):
        actions = [{'type': 'ResearchAdvance', 'track': 'GaiaProject'}, {'type': 'ResearchAdvance', 'track': 'Terraforming'},
                   {'type': 'ResearchAdvance', 'track': 'Science'}]
        scores = [(9.0, 'g'), (8.0, 't'), (3.0, 's')]
        out = self.run_rules(snap(actions), scores)
        self.assertTrue(blocked(out[0]) and blocked(out[1]) and not blocked(out[2]))
        self.assertIn('R4-4', out[0][1])
        self.assertIs(self.run_rules(snap(actions, rnd=3), scores), scores)
        only = self.run_rules(snap(actions[:2]), scores[:2])                                   # never every candidate
        self.assertFalse(any(blocked(s) for s in only))
        tiles = [{'type': 'Upgrade', 'coord': '1,0', 'to': 'ResearchLab',
                  'tech_tile_choice': {'kind': 'Standard', 'tile': 5, 'advance_track': t}} for t in ('GaiaProject', 'Economy')]
        out = self.run_rules(snap(tiles), [(9.0, 'g'), (3.0, 'e')])
        self.assertTrue(blocked(out[0]) and not blocked(out[1]))

    # 6 R4-1
    def test_faction_ability_before_a_paid_advance(self):
        actions = [{'type': 'ResearchAdvance', 'track': 'Science'}, {'type': 'BescodsLowestResearchAdvance', 'track': 'Navigation'}]
        scores = [(9.0, 'paid'), (4.0, 'free')]
        out = self.run_rules(snap(actions), scores)
        self.assertEqual(values(out), [4.0, 9.0])
        self.assertIn('R4-1', out[1][1])
        better = [(2.0, 'paid'), (4.0, 'free')]
        self.assertIs(self.run_rules(snap(actions), better), better)

    def test_faction_ability_before_a_tile_advance(self):
        actions = [{'type': 'Upgrade', 'coord': '1,0', 'to': 'ResearchLab',
                    'tech_tile_choice': {'kind': 'Standard', 'tile': 5, 'advance_track': 'Economy'}},
                   {'type': 'BescodsLowestResearchAdvance', 'track': 'Navigation'}]
        out = self.run_rules(snap(actions), [(9.0, 'lab'), (4.0, 'free')])
        self.assertEqual(values(out), [4.0, 9.0])
        self.assertIn('R4-1', out[1][1])

    # 7 R5-2 R5-4
    def test_standard_tile_order(self):
        def tile(n, to='PlanetaryInstitute'):
            return {'type': 'Upgrade', 'coord': '1,0', 'to': to,
                    'tech_tile_choice': {'kind': 'Standard', 'tile': n, 'advance_track': 'Economy'}}
        two = player(structures=STRUCTS*2)
        actions = [tile(3), tile(8), tile(6), tile(5)]
        out = self.run_rules(snap(actions, me=two), [(9.0, '3'), (8.0, '8'), (6.0, '6'), (1.0, '5')])
        self.assertEqual(values(out), [1.0, 8.0, 6.0, 9.0])              # 5 leads, the avoided 3 takes its place
        actions = [tile(8), tile(6), tile(4)]
        out = self.run_rules(snap(actions, me=two), [(9.0, '8'), (8.0, '6'), (1.0, '4')])
        self.assertEqual(values(out), [1.0, 8.0, 9.0])                    # 4 leads by the order 5, 4, 6; 8 is avoided
        lab = [tile(5, 'ResearchLab'), tile(2, 'ResearchLab')]
        out = self.run_rules(snap(lab, rnd=1), [(9.0, '5'), (1.0, '2')])  # second lab in round 1: 2 first
        self.assertEqual(values(out), [1.0, 9.0])
        out = self.run_rules(snap(lab, rnd=3), [(9.0, '5'), (1.0, '2')])
        self.assertEqual(values(out), [9.0, 1.0])                         # later: 5 stays first

    # 8 R5-5..R5-10
    def test_advanced_tile_order(self):
        # advanced_tech_tiles by track column: TF 11, Nav 7, AI 19, Gaia 3, Eco 4, Sci 8
        def adv(track):
            return {'type': 'Upgrade', 'coord': '1,0', 'to': 'Academy', 'tech_tile_choice': {'kind': 'Advanced', 'track': track}}
        actions = [adv('Navigation'), adv('GaiaProject'), adv('Terraforming'), adv('Science')]
        scores = [(9.0, 'tile 7'), (8.0, 'tile 3'), (6.0, 'tile 11'), (1.0, 'tile 8')]
        out = self.run_rules(snap(actions, rnd=3), scores)
        self.assertEqual(values(out), [6.0, 8.0, 9.0, 1.0])               # 11 leads the order 11, 8, 10
        self.assertFalse(any(blocked(s) for s in out))
        actions = [adv('Navigation'), adv('Economy'), adv('ArtificialIntelligence')]
        out = self.run_rules(snap(actions, rnd=3), [(9.0, '7'), (5.0, '4'), (2.0, '19')])
        self.assertEqual(values(out), [2.0, 5.0, 9.0])                    # no lead tile: avoided 7 swaps with the best other
        self.assertIn('R5-5', out[2][1])

    # 9 R2-1
    def test_setup_booster(self):
        snapshot = snap([])
        self.assertEqual(tp._faction_first_boosters(snapshot, snapshot['state']['players'][0]), (13,))
        tp._guide['bescods_rules'] = False
        self.assertEqual(tp._faction_first_boosters(snapshot, snapshot['state']['players'][0]), ())

    # 10 R2-2 R2-4
    def test_pass_booster(self):
        actions = [{'type': 'Pass', 'booster_id': 2}, {'type': 'Pass', 'booster_id': 4}, {'type': 'Pass', 'booster_id': 3}]
        scores = [(9.0, 'b2'), (8.0, 'b4'), (1.0, 'b3')]
        out = self.run_rules(snap(actions, rnd=3), scores)
        self.assertEqual(values(out), [1.0, 8.0, 9.0])
        self.assertIn('R2-2', out[2][1])
        out = self.run_rules(snap(actions[1:], rnd=3), scores[1:])
        self.assertEqual(values(out), [1.0, 8.0])                          # booster 4 is out before round 5
        both = [(1.0, 'b2'), (9.0, 'b4'), (2.0, 'b3')]
        self.assertIs(self.run_rules(snap(actions, rnd=5), both), both)    # round 5: booster 4 is fine

    # 11 R8-3
    def test_decline_a_big_charge_after_the_institute(self):
        actions = [{'type': 'ChargePower', 'accept': True}, {'type': 'ChargePower', 'accept': False}]
        scores = [(5.0, 'yes'), (2.0, 'no')]
        phase = {'ChargePowerPending': {'queue': [{'player': 0, 'max_power': 4}]}}
        me = player(structures=[{'kind': 'PlanetaryInstitute', 'hex': '0,0'}], vp=10,
                    resources={'power': {'bowl1': 2, 'bowl2': 0}})
        out = self.run_rules(snap(actions, me=me, phase=phase), scores)
        self.assertEqual(values(out), [2.0, 5.0])
        self.assertIn('R8-3', out[1][1])
        low = player(structures=[{'kind': 'PlanetaryInstitute', 'hex': '0,0'}], vp=10,
                     resources={'power': {'bowl1': 0, 'bowl2': 1}})                            # actual charge 1
        self.assertIs(self.run_rules(snap(actions, me=low, phase=phase), scores), scores)
        small = {'ChargePowerPending': {'queue': [{'player': 0, 'max_power': 3}]}}
        self.assertIs(self.run_rules(snap(actions, me=me, phase=small), scores), scores)
        self.assertIs(self.run_rules(snap(actions, phase=phase), scores), scores)            # no institute yet

    # off / other factions
    def test_switch_off_changes_nothing(self):
        tp._guide['bescods_rules'] = False
        actions = [{'type': 'ResearchAdvance', 'track': 'GaiaProject'}, {'type': 'Pass', 'booster_id': 2},
                   {'type': 'Pass', 'booster_id': 3}]
        scores = [(9.0, 'g'), (8.0, 'p2'), (1.0, 'p3')]
        self.assertIs(self.run_rules(snap(actions), scores), scores)
        self.assertEqual(tp.SWITCH_HITS, [])
        snapshot = snap([], rnd=1)
        self.assertEqual(tp.track_step_targets(snapshot['state'], 0), tp.track_step_targets(snapshot['state'], 0))

    def test_other_factions_unchanged_with_the_switch(self):
        actions = [{'type': 'ResearchAdvance', 'track': 'GaiaProject'}, {'type': 'Pass', 'booster_id': 2},
                   {'type': 'Pass', 'booster_id': 3}]
        scores = [(9.0, 'g'), (8.0, 'p2'), (1.0, 'p3')]
        snapshot = snap(actions, me=player('Geodens'))
        self.assertIs(self.run_rules(snapshot, scores), scores)
        self.assertEqual(tp.SWITCH_HITS, [])
        state = snapshot['state']
        tp._guide['bescods_rules'] = False
        base = tp.track_step_targets(state, 0)
        tp._guide['bescods_rules'] = True
        self.assertEqual(tp.track_step_targets(state, 0), base)
        self.assertEqual(tp._faction_first_boosters(snapshot, state['players'][0]),
                         tp._faction_first_boosters(snapshot, state['players'][0]))

    def test_switch_row_and_install(self):
        row = tp.SWITCHES['bescods_rules']
        self.assertEqual((row['flag'], row['status'], row['entry'], row['hits']), ('bescods_rules', 'trial', 'E653', True))


if __name__ == '__main__':
    unittest.main()
