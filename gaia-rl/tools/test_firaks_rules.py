"""firaks_rules (E675): the Firaks rules as bans and orders; off in the base, Firaks only."""
import unittest
from unittest import mock

import firaks_rules as fr
import teacher_patches as tp
from current_actions.conservation import blocked

PLAIN = {'condition': 'BuildMine'}
TS_TILE = {'condition': 'UpgradeTradingStation'}
BIG_TILE = {'condition': 'UpgradeLargeBuilding'}


def player(faction='Firaks', structures=('Mine', 'Mine'), economy=0, gaia=0, navigation=0, knowledge=4, booster=None,
           used=False, bowls=(5, 4, 0)):
    return {'faction': faction, 'player_id': 0, 'booster': booster,
            'research_tracks': {'navigation': navigation, 'gaia': gaia, 'ai': 0, 'terraforming': 0,
                                'economy': economy, 'science': 0},
            'structures': [{'kind': k, 'hex': f'{n},0'} for n, k in enumerate(structures)],
            'tech_tiles': [], 'covered_tech_tiles': [], 'advanced_tech_tiles': [], 'federation_tokens': [],
            'passed': False, 'explored_ships': [], 'gaiaformers_total': 0, 'gaiaformers_deployed': 0,
            'gaiaformers_in_gaia_area': 0, 'faction_special_action_used_this_round': used,
            'resources': {'power': {'bowl1': bowls[0], 'bowl2': bowls[1], 'bowl3': bowls[2]}, 'qic': 1, 'credits': 10,
                          'ore': 4, 'knowledge': knowledge, 'spent_gaia_formers': 0}}


def snap(actions, me=None, rnd=2, tiles=(PLAIN, PLAIN, PLAIN), board=None, rival='Terrans'):
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [me or player(), player(rival)],
             'board': {'hexes': {}, 'spaceship_tiles': {}}, 'round_tiles': list(tiles), 'final_scoring_tiles': [],
             'used_power_actions': [],
             'research_board': {'advanced_tech_tiles': board or [11, 12, 19, 5, 16, 1],
                                'tech_tile_slots': [5, 6, 7, 9, 2, 3, 4, 8, 10]}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7,
            'candidates': [{'action': a} for a in actions]}


def upgrade(to, coord='1,0', tile=None):
    action = {'type': 'Upgrade', 'coord': coord, 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Standard', 'tile': tile, 'advance_track': 'Economy'}
    return action


def values(scores):
    return [s[0] for s in scores]


class FiraksRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['firaks_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(fr.ours(snapshot))
        self.assertIsNone(fr.ours(snap([], me=player('Terrans'))))
        tp._guide['firaks_rules'] = False
        self.assertIsNone(fr.ours(snapshot))

    # A-1 booster needs of the council opening
    def test_opening_boosters(self):
        row = tp.OPENING_NEEDS['Firaks']['1PI+1TS']
        self.assertNotIn('boosters', row)
        self.assertEqual(fr.needs('1PI+1TS', row)['boosters'], frozenset({9}) | tp.ORE_BS)
        self.assertEqual(fr.needs('1PI+1TS', row)['cheap_ts'], 2)
        self.assertIs(fr.needs('1RL+1TS+2M', row), row)
        credit = snap([], me=player(booster=9), rnd=1)
        slow = snap([], me=player(booster=11), rnd=1)
        self.assertNotIn('boosters', tp.opening_need_missing(credit, '1PI+1TS'))
        self.assertIn('boosters', tp.opening_need_missing(slow, '1PI+1TS'))
        tp._guide['firaks_rules'] = False
        self.assertNotIn('boosters', tp.opening_need_missing(slow, '1PI+1TS'))
        tp._guide['firaks_rules'] = True
        other = snap([], me=player('Terrans', booster=11), rnd=1)
        with_on = tp.opening_need_missing(other, '1PI+1TS')
        tp._guide['firaks_rules'] = False
        self.assertEqual(with_on, tp.opening_need_missing(other, '1PI+1TS'))

    def test_opening_needs_boosters(self):
        snapshot = snap([], me=player(booster=9), rnd=1)
        with mock.patch.object(tp, '_opening_needs_on', return_value=True):
            self.assertEqual(tp.opening_needs_boosters(snapshot), frozenset({9}) | tp.ORE_BS)
            tp._guide['firaks_rules'] = False
            self.assertEqual(tp.opening_needs_boosters(snapshot), frozenset())

    # A-2 opening order by the round tiles
    def test_opening_order(self):
        base = tp.UIQOO_OPENINGS['Firaks']
        for tiles in ((TS_TILE, BIG_TILE, PLAIN), (BIG_TILE, BIG_TILE, PLAIN), (PLAIN, PLAIN, PLAIN)):
            self.assertEqual(tp._guide_opening_labels('Firaks', snap([], rnd=1, tiles=tiles)), base)
        second = snap([], rnd=1, tiles=(PLAIN, BIG_TILE, PLAIN))
        labels = tp._guide_opening_labels('Firaks', second)
        self.assertEqual(labels[0], '1RL+1TS+2M')
        self.assertEqual(sorted(labels), sorted(base))
        self.assertEqual(tp._guide_opening_labels('Firaks', snap([], rnd=1, tiles=(PLAIN, PLAIN, BIG_TILE))), base)
        tp._guide['firaks_rules'] = False
        self.assertEqual(tp._guide_opening_labels('Firaks', second), base)
        tp._guide['firaks_rules'] = True
        self.assertEqual(tp._guide_opening_labels('Terrans', second), tp.UIQOO_OPENINGS['Terrans'])

    # D-1 no Economy cap, TRACK_STEPS, A-4 Gaia steps
    def test_economy_cap_lifted(self):
        me = player()
        state = snap([], me=me)['state']
        with mock.patch.object(tp, '_part', return_value=True):
            self.assertEqual(tp._track_caps(me, state=state).get('economy', 5), 5)
            tp._guide['firaks_rules'] = False
            self.assertEqual(tp._track_caps(me, state=state)['economy'], 2)
            tp._guide['firaks_rules'] = True
            other = player('Terrans')
            self.assertEqual(tp._track_caps(other, state=state)['economy'], 2)

    def test_round_steps(self):
        me = player()
        with mock.patch.object(tp, '_part', return_value=True):
            self.assertEqual(tp._track_steps_table(me), (*tp.TRACK_STEPS['Firaks'], *fr.GAIA_STEPS))
            self.assertEqual(tp._track_steps_table(me)[0], (1, 'economy', 4))
            tp._guide['firaks_rules'] = False
            self.assertEqual(tp._track_steps_table(me), tp.MJ_TRACK_STEPS['Firaks'])
            tp._guide['firaks_rules'] = True
            self.assertEqual(tp._track_steps_table(player('Terrans')), tp.TRACK_STEPS.get('Terrans', ()))
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertEqual(tp._track_steps_table(me), (*tp.TRACK_STEPS['Firaks'], *fr.GAIA_STEPS))

    def test_gaia_steps_in_plan_and_targets(self):
        me = player(economy=4, navigation=2)
        with mock.patch.object(tp, '_part', return_value=True):
            plan = tp._plan_tracks(snap([], me=me, rnd=3)['state'], 0)
            self.assertEqual(plan[0], ('gaia', 1))
            self.assertEqual(tp._plan_tracks(snap([], me=me, rnd=4)['state'], 0)[0], ('gaia', 1))
            later = player(economy=4, navigation=2, gaia=1)
            self.assertEqual(tp._plan_tracks(snap([], me=later, rnd=4)['state'], 0)[0], ('gaia', 3))
            self.assertIn('GaiaProject', tp.track_step_targets(snap([], me=me, rnd=5)['state'], 0))
            self.assertNotIn('GaiaProject', tp.track_step_targets(snap([], me=me, rnd=2)['state'], 0))
            tp._guide['firaks_rules'] = False
            self.assertNotEqual(tp._plan_tracks(snap([], me=later, rnd=4)['state'], 0)[0], ('gaia', 3))
            self.assertNotIn('GaiaProject', tp.track_step_targets(snap([], me=me, rnd=5)['state'], 0))

    # A-3 AI track
    def test_guide_tracks(self):
        base = tp.FACTION_TRACKS['Firaks']
        self.assertEqual(fr.guide_tracks(player(economy=4)), base)
        self.assertEqual(fr.guide_tracks(player(economy=4), snap([], rnd=3)['state']), base)
        self.assertEqual(fr.guide_tracks(player(economy=3), snap([], rnd=4)['state']), base)
        self.assertEqual(fr.guide_tracks(player(economy=4), snap([], rnd=4)['state']), (*base, 'ai'))

    def test_prune_tracks_keeps_ai_past_two_track_cut(self):
        me = player(economy=4, navigation=2)                        # first two guide tracks below cap (E675, same cut)
        self.assertIn('ai', tp.prune_tracks(me, snap([], me=me, rnd=4)['state'], 0))
        self.assertNotIn('ai', tp.prune_tracks(me, snap([], me=me, rnd=3)['state'], 0))

    def test_prune_and_plan_tracks_hook(self):
        me = player(economy=4, navigation=2, gaia=5)
        state = snap([], me=me, rnd=4)['state']
        self.assertIn('ai', tp.prune_tracks(me, state, 0))
        tp._guide['firaks_rules'] = False
        self.assertNotIn('ai', tp.prune_tracks(me, state, 0))
        tp._guide['firaks_rules'] = True
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertIn('ai', [t for t, _ in tp._plan_tracks(state, 0)])
            tp._guide['firaks_rules'] = False
            self.assertNotIn('ai', [t for t, _ in tp._plan_tracks(state, 0)])

    # D-2 standard tiles
    def test_tile_preference(self):
        actions = [upgrade('ResearchLab', tile=3), upgrade('ResearchLab', tile=10), upgrade('ResearchLab', tile=5),
                   upgrade('ResearchLab', tile=2)]
        scores = [(9.0, 'three'), (4.0, 'ten'), (3.0, 'five'), (1.0, 'two')]
        with mock.patch.object(tp, '_part', return_value=False):
            out = tp.tile_prefs_scores(None, snap(actions, rnd=1), scores)
            self.assertEqual(values(out)[3], 9.0)
            only = tp.tile_prefs_scores(None, snap(actions[:3], rnd=1), scores[:3])
            self.assertEqual(values(only)[2], 9.0)
            avoid = tp.tile_prefs_scores(None, snap([actions[0], upgrade('ResearchLab', tile=6)], rnd=1),
                                         [(9.0, 'three'), (2.0, 'six')])
            self.assertEqual(values(avoid), [2.0, 9.0])
            tp._guide['firaks_rules'] = False
            self.assertIs(tp.tile_prefs_scores(None, snap(actions, rnd=1), scores), scores)

    def test_tile_preference_other_faction(self):
        actions = [upgrade('ResearchLab', tile=3), upgrade('ResearchLab', tile=2)]
        scores = [(9.0, 'three'), (1.0, 'two')]
        other = snap(actions, me=player('Terrans'), rnd=1)
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertIs(tp.tile_prefs_scores(None, other, scores), scores)

    def test_prune_good_tiles(self):
        me = player()
        state = snap([], me=me)['state']
        self.assertEqual({tp._tile_class(state, me, t) for t in (2, 5, 10, 4, 6)}, {'good'})
        self.assertEqual(tp._tile_class(state, me, 8), 'avoid')
        self.assertEqual(tp._tile_class(state, me, 3), 'ok')
        tp._guide['firaks_rules'] = False
        self.assertEqual(tp._tile_class(state, me, 5), 'ok')
        tp._guide['firaks_rules'] = True
        other = player('Terrans')
        with_on = tp._tile_class(snap([], me=other)['state'], other, 5)
        tp._guide['firaks_rules'] = False
        self.assertEqual(with_on, tp._tile_class(snap([], me=other)['state'], other, 5))

    # cut_bad
    def test_cut_bad_releases_trading_tile(self):
        me = player()
        state = snap([], me=me)['state']
        one = {'type': 'ResearchAdvance', 'tech_tile_choice': {'kind': 'Advanced', 'track': 'Science'}}
        self.assertIs(tp._bad_advanced(state, me, one), False)
        gaia = {'type': 'ResearchAdvance', 'tech_tile_choice': {'kind': 'Advanced', 'track': 'GaiaProject'}}
        self.assertIs(tp._bad_advanced(state, me, gaia), True)             # tile 5 stays cut
        nine = snap([], me=me, board=[11, 12, 19, 9, 16, 1])['state']
        self.assertIs(tp._bad_advanced(nine, me, gaia), True)              # tile 9 stays cut for Firaks
        tp._guide['firaks_rules'] = False
        self.assertIs(tp._bad_advanced(state, me, one), True)
        tp._guide['firaks_rules'] = True
        terrans = player('Terrans')
        self.assertIs(tp._bad_advanced(snap([], me=terrans)['state'], terrans, one), True)

    # A-6 the last trading station
    def test_last_trading_station_kept(self):
        actions = [upgrade('TradingStation'), {'type': 'RebellionFreeTradingStation', 'coord': '1,0'},
                   upgrade('ResearchLab', coord='2,0'), {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 'ts'), (8.0, 'free'), (7.0, 'lab'), (1.0, 'pass')]
        me = player(structures=('PlanetaryInstitute', 'ResearchLab', 'Mine', 'TradingStation', 'TradingStation',
                                'TradingStation'))
        out = fr.last_ts_scores(snap(actions, me=me), scores, me)
        self.assertEqual([blocked(s) for s in out], [True, True, False, False])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'firaks_rules')
        used = player(structures=me['structures'] and ('PlanetaryInstitute', 'ResearchLab', 'Mine', 'TradingStation',
                                                       'TradingStation', 'TradingStation'), used=True)
        self.assertIs(fr.last_ts_scores(snap(actions, me=used), scores, used), scores)
        two = player(structures=('PlanetaryInstitute', 'ResearchLab', 'Mine', 'TradingStation', 'TradingStation'))
        self.assertIs(fr.last_ts_scores(snap(actions, me=two), scores, two), scores)
        no_lab = player(structures=('PlanetaryInstitute', 'Mine', 'TradingStation', 'TradingStation', 'TradingStation'))
        self.assertIs(fr.last_ts_scores(snap(actions, me=no_lab), scores, no_lab), scores)
        no_pi = player(structures=('ResearchLab', 'Mine', 'TradingStation', 'TradingStation', 'TradingStation'))
        self.assertIs(fr.last_ts_scores(snap(actions, me=no_pi), scores, no_pi), scores)
        alone = [(1.0, 'ts')]
        self.assertIs(fr.last_ts_scores(snap(actions[:1], me=me), alone, me), alone)
        self.assertIs(fr.last_ts_scores(snap(actions, me=me, rnd=6), scores, me), scores)      # round 6: the search's
        self.assertIsNot(fr.last_ts_scores(snap(actions, me=me, rnd=5), scores, me), scores)

    def test_lab_upgrade_leads_without_trading_stations_left(self):
        actions = [upgrade({'Academy': 'Science'}, coord='0,0'), upgrade('PlanetaryInstitute', coord='1,0'),
                   upgrade('ResearchLab', coord='2,0'), {'type': 'TwilightFreeResearchLab', 'coord': '3,0'}]
        scores = [(9.0, 'academy'), (8.0, 'pi'), (3.0, 'lab'), (2.0, 'twilight')]
        full = player(structures=('TradingStation', 'TradingStation', 'TradingStation', 'TradingStation'))
        out = fr.lab_lead_scores(snap(actions, me=full), scores, full)
        self.assertEqual(values(out), [3.0, 8.0, 9.0, 2.0])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'firaks_rules')
        free = [(2.0, 'academy'), (8.0, 'pi'), (3.0, 'lab'), (9.0, 'twilight')]
        self.assertIs(fr.lab_lead_scores(snap(actions, me=full), free, full), free)   # Twilight's lab is the best already
        left = player(structures=('TradingStation', 'TradingStation', 'TradingStation', 'Mine'))
        self.assertIs(fr.lab_lead_scores(snap(actions, me=left), scores, left), scores)
        self.assertIs(fr.lab_lead_scores(snap(actions, me=full, rnd=6), scores, full), scores)  # round 6: the search's

    # A-7 the power actions
    def test_ore_action_first_in_rounds_one_and_two(self):
        actions = [{'type': 'Build', 'coord': '5,5'}, {'type': 'PowerAction', 'id': 3}, {'type': 'PowerAction', 'id': 4}]
        scores = [(9.0, 'build'), (2.0, 'ore'), (5.0, 'credits')]
        me = player()
        for rnd in (1, 2):
            out = fr.ore_action_scores(snap(actions, me=me, rnd=rnd), scores, me)
            self.assertEqual(values(out), [2.0, 9.0, 5.0])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'firaks_rules')
        self.assertIs(fr.ore_action_scores(snap(actions, me=me, rnd=3), scores, me), scores)
        few = player(bowls=(1, 0, 0))
        self.assertIs(fr.ore_action_scores(snap(actions, me=few, rnd=1), scores, few), scores)   # 1 token left only
        banned = tp._block_out(scores, {1}, 'test ban')
        self.assertTrue(blocked(banned[1]))
        self.assertIs(fr.ore_action_scores(snap(actions, me=me, rnd=1), banned, me), banned)

    def test_knowledge_action_fills_the_fourth_knowledge(self):
        actions = [{'type': 'Pass', 'booster_id': 1}, {'type': 'PowerAction', 'id': 5}, {'type': 'Build', 'coord': '5,5'}]
        scores = [(9.0, 'pass'), (2.0, 'knowledge'), (5.0, 'build')]
        for knowledge in (2, 3):
            me = player(knowledge=knowledge)
            out = fr.knowledge_scores(snap(actions, me=me, rnd=5), scores, me)
            self.assertEqual(values(out), [2.0, 9.0, 5.0])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'firaks_rules')
        for knowledge in (1, 4):
            me = player(knowledge=knowledge)
            self.assertIs(fr.knowledge_scores(snap(actions, me=me, rnd=5), scores, me), scores)
        me = player(knowledge=2)
        building = [(2.0, 'pass'), (3.0, 'knowledge'), (9.0, 'build')]
        self.assertIs(fr.knowledge_scores(snap(actions, me=me, rnd=5), building, me), building)   # the pass does not lead

    def test_scores_adjust_off_and_other_faction(self):
        actions = [{'type': 'Build', 'coord': '5,5'}, {'type': 'PowerAction', 'id': 3}]
        scores = [(9.0, 'build'), (2.0, 'ore')]
        snapshot = snap(actions, rnd=1)
        self.assertEqual(values(fr.scores_adjust(None, snapshot, scores)), [2.0, 9.0])
        tp._guide['firaks_rules'] = False
        self.assertIs(fr.scores_adjust(None, snapshot, scores), scores)
        tp._guide['firaks_rules'] = True
        self.assertIs(fr.scores_adjust(None, snap(actions, me=player('Terrans'), rnd=1), scores), scores)

    def test_switch_entry(self):
        entry = tp.SWITCHES['firaks_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E675', True))
        self.assertTrue(entry['what'].endswith('advanced tile order not coded'))


if __name__ == '__main__':
    unittest.main()
