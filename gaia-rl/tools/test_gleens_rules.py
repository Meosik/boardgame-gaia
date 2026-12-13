"""gleens_rules (E662): the Gleens rules as bans and orders; off in the base, Gleens only."""
import json
import unittest

import teacher_patches as tp
import gleens_rules as gr
from current_actions.conservation import blocked

STRUCTS = [{'kind': 'Mine', 'hex': '0,0'}]
BOARD = [11, 7, 19, 3, 4, 8]       # advanced tiles by TRACK_ORDER: TF, Nav, AI, Gaia, Eco, Sci
BURN = {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}


def player(faction='Gleens', navigation=2, gaia=0, **extra):
    base = {'faction': faction, 'research_tracks': {'navigation': navigation, 'gaia': gaia},
            'structures': list(STRUCTS), 'tech_tiles': [], 'covered_tech_tiles': [], 'resources': {}}
    base.update(extra)
    return base


def snap(actions, me=None, rival='Geodens', rnd=2, phase=None, board=None, round_tiles=None):
    me = me or player()
    state = {'round': rnd, 'phase': phase or {'ActionPhase': {}}, 'players': [me, player(rival)],
             'board': {'hexes': {}}, 'round_tiles': round_tiles or [],
             'research_board': {'advanced_tech_tiles': board or BOARD, 'tech_tile_slots': [5, 6, 7, 9, 2, 3, 4, 8, 10]}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7, 'candidates': [{'action': a} for a in actions]}


def upgrade(to, tile=None, track='Navigation'):
    action = {'type': 'Upgrade', 'coord': '1,0', 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Advanced', 'track': track} if tile == 'adv' else \
            {'kind': 'Standard', 'tile': tile, 'advance_track': 'Economy'}
    return action


def advance(track):
    return {'type': 'ResearchAdvance', 'track': track}


BUILD = {'type': 'Build', 'coord': '3,0'}


def values(scores):
    return [s[0] for s in scores]


class FakeFork:
    def __init__(self, payload):
        self.payload = payload

    def snapshot_json(self):
        if isinstance(self.payload, Exception):
            raise self.payload
        return json.dumps(self.payload)


class FakeEnv:
    def __init__(self, payload):
        self.payload = payload

    def fork(self, decision_id, index):
        return FakeFork(self.payload)


class GleensRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['gleens_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def run_rules(self, snapshot, scores, env=None):
        return gr.scores_adjust(env, snapshot, scores)

    def one_blocked(self, actions, snapshot_kwargs=None):
        scores = [(9.0, 'x')] + [(3.0, 'y')] * (len(actions) - 1)
        out = self.run_rules(snap(actions, **(snapshot_kwargs or {})), scores)
        return [blocked(s) for s in out]

    # 1 boosters
    def test_booster_nine_blocked(self):
        for kind in ('Pass', 'SelectStartingBooster'):
            actions = [{'type': kind, 'booster_id': 9}, {'type': kind, 'booster_id': 8}]
            self.assertEqual(self.one_blocked(actions), [True, False])
            self.assertIn('booster 9', self.run_rules(snap(actions), [(9.0, 'a'), (3.0, 'b')])[0][1])

    # 2 rounds 1-2 buildings
    def test_round_one_upgrades_blocked(self):
        actions = [upgrade('TradingStation'), upgrade('ResearchLab'), upgrade('Academy'), BUILD]
        self.assertEqual(self.one_blocked(actions, {'rnd': 1}), [True, True, True, False])

    def test_round_two_lab_blocked_trading_station_not(self):
        actions = [upgrade('TradingStation'), upgrade('ResearchLab'), BUILD]
        self.assertEqual(self.one_blocked(actions, {'rnd': 2}), [False, True, False])

    def test_round_two_with_gaia_level_not_blocked(self):
        actions = [upgrade('ResearchLab'), BUILD]
        self.assertEqual(self.one_blocked(actions, {'rnd': 2, 'me': player(gaia=1)}), [False, False])

    def test_round_three_no_building_ban(self):
        actions = [upgrade('ResearchLab'), upgrade('TradingStation'), upgrade('Academy'), BUILD]
        self.assertEqual(self.one_blocked(actions, {'rnd': 3}), [False] * 4)

    # 3 off tracks
    def test_economy_blocked_below_navigation_two(self):
        actions = [advance('Economy'), advance('Navigation')]
        self.assertEqual(self.one_blocked(actions, {'me': player(navigation=1)}), [True, False])
        self.assertEqual(self.one_blocked(actions, {'me': player(navigation=2)}), [False, False])

    def test_targets_met_reads_track_steps(self):
        self.assertEqual(tp.TRACK_STEPS['Gleens'], ((1, 'navigation', 2),))
        state = snap([], me=player(navigation=1))['state']
        self.assertFalse(gr.targets_met(state, 0))
        state['players'][0]['research_tracks']['navigation'] = 2
        self.assertTrue(gr.targets_met(state, 0))

    # 4 Gaia rival
    def test_gaia_blocked_with_gaia_rival(self):
        actions = [advance('GaiaProject'), advance('Navigation')]
        for rival in ('Terrans', 'Ivits'):
            self.assertEqual(self.one_blocked(actions, {'rival': rival}), [True, False])
        self.assertEqual(self.one_blocked(actions, {'rival': 'Geodens'}), [False, False])

    # 5 institute
    def test_institute_needs_a_reason(self):
        actions = [upgrade('PlanetaryInstitute'), BUILD]
        self.assertEqual(self.one_blocked(actions, {'rnd': 3}), [True, False])

    def test_institute_reasons(self):
        actions = [upgrade('PlanetaryInstitute'), BUILD]
        tiles = [{'condition': None}, {'condition': None}, {'condition': 'FormFederation'}]
        self.assertEqual(self.one_blocked(actions, {'rnd': 3, 'round_tiles': tiles}), [False, False])
        self.assertEqual(self.one_blocked(actions, {'rnd': 3, 'me': player(tech_tiles=[6])}), [False, False])
        self.assertEqual(self.one_blocked(actions, {'rnd': 3, 'me': player(navigation=4)}), [False, False])
        covered = player(tech_tiles=[6], covered_tech_tiles=[6])
        self.assertEqual(self.one_blocked(actions, {'rnd': 3, 'me': covered}), [True, False])

    # 6 burns
    def burn_case(self, payload, live_power=()):
        actions = [BURN, *live_power, BUILD]
        scores = [(5.0, 'burn')] + [(4.0, 'p')] * len(live_power) + [(3.0, 'b')]
        return self.run_rules(snap(actions, rnd=3), scores, env=FakeEnv(payload)), scores

    def test_burn_kept_when_it_opens_a_power_action(self):
        out, _ = self.burn_case({'candidates': [{'action': {'type': 'PowerAction', 'id': 4}}]})
        self.assertFalse(blocked(out[0]))

    def test_burn_blocked_when_no_new_power_action(self):
        power = {'type': 'PowerAction', 'id': 4}
        out, _ = self.burn_case({'candidates': [{'action': power}]}, live_power=[power])
        self.assertTrue(blocked(out[0]) and not blocked(out[1]))
        self.assertIn('R8-2', out[0][1])
        out, _ = self.burn_case({'candidates': []})
        self.assertTrue(blocked(out[0]))

    def test_burn_blocked_when_power_action_was_legal_but_blocked(self):
        from current_actions.conservation import BLOCKED, PREFIX
        power = {'type': 'PowerAction', 'id': 4}
        actions = [BURN, power, BUILD]
        scores = [(5.0, 'burn'), (BLOCKED, PREFIX + 'teacher ban'), (3.0, 'b')]
        out = self.run_rules(snap(actions, rnd=3), scores, env=FakeEnv({'candidates': [{'action': power}]}))
        self.assertTrue(blocked(out[0]))

    def test_off_track_tile_variant_not_blocked(self):
        actions = [upgrade('ResearchLab', tile=5), upgrade('ResearchLab', tile=9)]
        actions[1]['tech_tile_choice']['advance_track'] = 'Navigation'
        self.assertEqual(gr._variant_track(snap(actions)['state'], actions[0]['tech_tile_choice']), 'Economy')
        out = self.one_blocked(actions, {'rnd': 3, 'me': player(navigation=1)})
        self.assertEqual(out, [False, False])

    def test_burn_kept_when_fork_fails(self):
        out, scores = self.burn_case(RuntimeError('no fork'))
        self.assertFalse(blocked(out[0]))
        self.assertIs(out, scores)

    # 7 tile order
    def test_standard_tile_three_over_five(self):
        actions = [upgrade('ResearchLab', 5), upgrade('ResearchLab', 3)]
        out = self.run_rules(snap(actions, rnd=3), [(9.0, '5'), (3.0, '3')])
        self.assertEqual(values(out), [3.0, 9.0])
        self.assertIn('R5-1', out[1][1])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'gleens_rules')

    def advanced(self, board, scores, me=None):
        actions = [upgrade('Academy', 'adv', 'Navigation'), upgrade('Academy', 'adv', 'GaiaProject')]
        return self.run_rules(snap(actions, me=me, board=board, rnd=3), scores)

    def test_advanced_tile_eleven_over_three(self):
        board = [3, 11, 19, 3, 4, 8]                # Navigation holds 11, Gaia holds 3
        out = self.advanced(board, [(1.0, '11'), (9.0, '3')])
        self.assertEqual(values(out), [9.0, 1.0])
        self.assertIn('R5-4', out[0][1])

    def test_advanced_nine_replaced_without_gaia_kept_with_gaia(self):
        board = [11, 9, 19, 5, 4, 8]                # Navigation holds 9, Gaia holds 5 (not preferred)
        out = self.advanced(board, [(9.0, '9'), (2.0, '5')])
        self.assertEqual(values(out), [2.0, 9.0])
        started = player(gaia=1)
        scores = [(9.0, '9'), (2.0, '5')]
        self.assertIs(self.advanced(board, scores, me=started), scores)

    # 8 hooks
    def test_first_booster(self):
        snapshot = snap([])
        me = snapshot['state']['players'][0]
        self.assertEqual(tp._faction_first_boosters(snapshot, me), (8,))
        tp._guide['gleens_rules'] = False
        self.assertNotEqual(tp._faction_first_boosters(snapshot, me), (8,))

    def test_prune_good_tiles(self):
        state = snap([], rnd=3)['state']
        me = state['players'][0]
        self.assertEqual(tp._tile_class(state, me, 10), 'good')
        self.assertNotEqual(tp._tile_class(state, me, 8), 'good')
        tp._guide['gleens_rules'] = False
        self.assertEqual(tp._tile_class(state, me, 8), 'good')           # the old table: 3 and 8

    def test_switch_row(self):
        row = tp.SWITCHES['gleens_rules']
        self.assertEqual((row['flag'], row['status'], row['entry'], row['hits']), ('gleens_rules', 'trial', 'E662', True))

    # 9 off / other factions
    def test_switch_off_or_other_faction_changes_nothing(self):
        actions = [advance('Economy'), {'type': 'Pass', 'booster_id': 9}]
        scores = [(9.0, 'e'), (3.0, 'p')]
        me = player(navigation=0)
        tp._guide['gleens_rules'] = False
        self.assertIs(self.run_rules(snap(actions, me=me), scores), scores)
        tp._guide['gleens_rules'] = True
        self.assertIs(self.run_rules(snap(actions, me=player('Geodens', navigation=0)), scores), scores)
        self.assertEqual(tp.SWITCH_HITS, [])


if __name__ == '__main__':
    unittest.main()
