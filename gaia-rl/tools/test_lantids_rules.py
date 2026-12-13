"""lantids_rules (E670): the Lantids rules as bans and orders; off in the base, Lantids only."""
import unittest
from unittest import mock

import teacher_patches as tp
import lantids_rules as lr
from current_actions.conservation import blocked

SLOTS = [5, 6, 7, 9, 2, 3, 4, 8, 10]        # TF, Nav, AI, Gaia, Eco, Sci column tiles, then 3 free
BOARD = [11, 12, 19, 9, 16, 1]              # Economy top 16: not a good advanced tile
GOOD_ECO = [11, 12, 19, 9, 7, 1]            # Economy top 7: good


def player(faction='Lantids', structures=('Mine',), hexes=None, eco=0, sci=0, nav=0, tiles=(), bowls=(4, 4, 0),
           pid=0):
    hexes = hexes or [f'{n},0' for n in range(len(structures))]
    return {'faction': faction, 'player_id': pid,
            'research_tracks': {'navigation': nav, 'gaia': 0, 'ai': 0, 'terraforming': 0, 'economy': eco,
                                'science': sci},
            'structures': [{'kind': k, 'hex': h} for k, h in zip(structures, hexes)],
            'tech_tiles': list(tiles), 'covered_tech_tiles': [], 'advanced_tech_tiles': [],
            'federation_tokens': [], 'passed': False, 'explored_ships': [],
            'resources': {'power': dict(zip(('bowl1', 'bowl2', 'bowl3'), bowls)), 'qic': 1,
                          'credits': 10, 'ore': 4, 'knowledge': 4}}


def snap(actions, me=None, rnd=2, rival_hex='9,9', phase=None, board=None, hexes=None):
    rival = player('Geodens', hexes=[rival_hex], pid=1)
    state = {'round': rnd, 'phase': phase or {'ActionPhase': {}}, 'players': [me or player(), rival],
             'board': {'hexes': hexes or {}, 'spaceship_tiles': {}}, 'round_tiles': [], 'used_power_actions': [],
             'research_board': {'advanced_tech_tiles': board or BOARD, 'tech_tile_slots': list(SLOTS)}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7,
            'candidates': [{'action': a} for a in actions]}


def upgrade(to, tile=None, coord='1,0', track='Economy'):
    action = {'type': 'Upgrade', 'coord': coord, 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Standard', 'tile': tile, 'advance_track': track}
    return action


def shared(owner=1):
    """A hex with a rival's mine on its planet (a cohabiting mine goes there)."""
    return {'planet': {'planet_type': 'Terra', 'owner': owner}, 'structures': [{'owner': owner, 'kind': 'Mine'}]}


def values(scores):
    return [s[0] for s in scores]


class LantidsRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['lantids_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(lr.ours(snapshot))
        self.assertIsNone(lr.ours(snap([], me=player('Geodens'))))
        tp._guide['lantids_rules'] = False
        self.assertIsNone(lr.ours(snapshot))

    # D-1 R4-1/R4-2, R4-4: round targets by neighbour
    def test_track_steps_neighbour(self):
        state = snap([], rnd=1, rival_hex='1,0')['state']                 # rival 1 from our mine at 0,0
        self.assertTrue(lr.neighbour(state, 0))
        self.assertEqual(lr.track_steps(state, 0), [('economy', 2), ('science', 1)])
        self.assertEqual(tp.track_step_targets(state, 0), ['Economy', 'Science'])
        good = snap([], rnd=1, rival_hex='1,0', board=GOOD_ECO)['state']
        self.assertEqual(lr.track_steps(good, 0), [('economy', 2), ('economy', 3)])
        later = snap([], rnd=2, rival_hex='1,0')['state']
        self.assertEqual(lr.track_steps(later, 0), [('economy', 2)])      # the third advance is round 1 only

    def test_track_steps_no_neighbour(self):
        state = snap([], rnd=1, rival_hex='2,0')['state']
        self.assertFalse(lr.neighbour(state, 0))
        self.assertEqual(tp.track_step_targets(state, 0), ['Navigation', 'Economy'])
        pi = player(structures=('PlanetaryInstitute', 'Mine'), nav=1, eco=2)
        state = snap([], me=pi, rnd=1, rival_hex='5,5')['state']
        self.assertEqual(lr.track_steps(state, 0), [('navigation', 2)])
        # a cohabiting mine beside the rival does not make a neighbour
        co = player(structures=('Mine', 'Mine'), hexes=['0,0', '9,9'])
        state = snap([], me=co, rnd=1, hexes={'9,9': shared()})['state']
        self.assertFalse(lr.neighbour(state, 0))

    def test_plan_tracks_steps(self):
        state = snap([], rnd=1, rival_hex='2,0')['state']
        with mock.patch.object(tp, '_part', return_value=False):
            plan = tp._plan_tracks(state, 0)
        self.assertEqual(plan[:2], [('navigation', 1), ('economy', 2)])
        self.assertIn('science', [t for t, _ in plan])

    # D-2 R4-3/R4-4/R4-6 guide tracks and the Economy cap
    def test_guide_tracks_and_caps(self):
        me = player(nav=2)
        self.assertEqual(tp._faction_tracks(me), ('economy', 'science', 'ai'))
        state = snap([], me=me)['state']
        self.assertEqual(tp.prune_tracks(me, state, 0), {'economy', 'science'})
        two = player(nav=2, eco=2)
        self.assertEqual(tp.prune_tracks(two, snap([], me=two)['state'], 0), {'science', 'ai'})
        good = snap([], me=two, board=GOOD_ECO)['state']
        self.assertEqual(tp.prune_tracks(two, good, 0), {'economy', 'science'})
        with mock.patch.object(tp, '_part', side_effect=lambda p, n: n == 'mj01'):
            self.assertEqual(tp._track_caps(two, state=state)['economy'], 2)
            self.assertEqual(tp._track_caps(two, state=good)['economy'], 3)
        tp._guide['lantids_rules'] = False
        self.assertEqual(tp._faction_tracks(me), ('navigation', 'science', 'ai'))

    # D-3 R2-2 big-building booster
    def test_big_booster(self):
        snapshot = snap([], rnd=0)
        with mock.patch.object(tp, '_gaia_one_in_round_one', return_value=False), \
                mock.patch.object(tp, '_reach', return_value=1), \
                mock.patch.object(tp, '_opening_counts', return_value={}):
            on = tp.booster_tier_value(snapshot, 4)
            tp._guide['lantids_rules'] = False
            off = tp.booster_tier_value(snapshot, 4)
        self.assertAlmostEqual(on - off, 1.5)
        self.assertEqual(lr.booster_pref(3, 1.5), 1.5)

    # D-4 R5-3b charge-4 tile by condition
    def test_charge4_tile(self):
        state = snap([])['state']
        self.assertTrue(lr.charge4_ok(state, player(bowls=(4, 2, 0))))            # (ㄱ) 6 tokens
        self.assertTrue(lr.charge4_ok(state, player(bowls=(0, 4, 0))))            # (ㄴ) bowl 3 at 4 after the charge
        self.assertFalse(lr.charge4_ok(state, player(bowls=(1, 4, 0))))           # 1 + 3: bowl 3 at 3
        self.assertFalse(lr.charge4_ok(state, player(bowls=(4, 1, 0))))           # bowl 3 at 0
        state['used_power_actions'] = [4]
        self.assertFalse(lr.charge4_ok(state, player(bowls=(0, 4, 0))))          # 7-credit action taken
        weak, rich = player(bowls=(4, 1, 0)), player(bowls=(4, 2, 0))
        state = snap([])['state']
        self.assertEqual(tp._tile_class(state, weak, 10), 'avoid')
        self.assertEqual(tp._tile_class(state, rich, 10), 'ok')
        self.assertEqual(tp._tile_class(state, rich, 8), 'avoid')                 # R4-8 Gaia mine tile stays
        actions = [upgrade('ResearchLab', 10), upgrade('ResearchLab', 2)]
        scores = [(9.0, '10'), (2.0, '2')]
        with mock.patch.object(tp, '_part', side_effect=lambda p, n: n == 'tile_prefs'):
            self.assertEqual(values(tp.tile_prefs_scores(None, snap(actions, me=weak), scores)), [2.0, 9.0])
            self.assertEqual(values(tp.tile_prefs_scores(None, snap(actions, me=rich), scores)), [9.0, 2.0])

    # R5-3a the first 4-credit tile survives the prune (E667 lesson)
    def test_first_credit_tile_beats_prune(self):
        me = player(nav=2)
        actions = [upgrade('ResearchLab', 6, track='Economy'), upgrade('ResearchLab', 3, track='Terraforming')]
        snapshot = snap(actions, me=me)
        snapshot['state']['research_board']['tech_tile_slots'] = [3, 5, 7, 9, 6, 2, 4, 8, 10]   # 3 under Terraforming
        state, (six, three) = snapshot['state'], actions
        self.assertEqual(tp._prune_tile(state, me, six), 0)
        self.assertEqual(tp._prune_tile(state, me, three), 0)
        with mock.patch.object(tp, '_part', side_effect=lambda p, n: n == 'tile_prefs'):
            self.assertEqual(values(tp.tile_prefs_scores(None, snapshot, [(9.0, '6'), (2.0, '3')])), [2.0, 9.0])
        with mock.patch.object(lr, 'first_credit_tile', return_value=False):
            self.assertEqual(tp._prune_tile(state, me, three), 1)                 # the old tier without the hook
        held = player(nav=2, tiles=(5,))
        self.assertEqual(tp._prune_tile(state, held, three), 1)                   # not the first tile

    # A-1 R3-4 every round-1 charge
    def test_round1_charges(self):
        actions = [{'type': 'ChargePower', 'accept': True}, {'type': 'ChargePower', 'accept': False}]
        scores = [(1.0, 'y'), (9.0, 'n')]
        phase = {'ChargePowerPending': {'queue': []}}
        out = lr.charge_scores(snap(actions, rnd=1, phase=phase), scores)
        self.assertEqual([blocked(s) for s in out], [False, True])
        self.assertIs(lr.charge_scores(snap(actions, rnd=2, phase=phase), scores), scores)

    # A-2 R3-2b/R3-6/R8-1b round-1 power actions
    def test_power_order(self):
        actions = [{'type': 'PowerAction', 'id': 7}, {'type': 'PowerAction', 'id': 5}, {'type': 'PowerAction', 'id': 4},
                   {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 't'), (5.0, 'k'), (3.0, 'c'), (1.0, 'p')]
        self.assertEqual(values(lr.power_scores(snap(actions, rnd=1), scores)), [3.0, 5.0, 9.0, 1.0])
        no_credit = actions[:2] + [actions[3]]
        self.assertEqual(values(lr.power_scores(snap(no_credit, rnd=1), [(9.0, 't'), (5.0, 'k'), (1.0, 'p')])),
                         [5.0, 9.0, 1.0])
        self.assertIs(lr.power_scores(snap(actions, rnd=2), scores), scores)
        ore_top = [(2.0, 't'), (5.0, 'k'), (3.0, 'c'), (1.0, 'p')]
        actions[2] = {'type': 'PowerAction', 'id': 3}
        self.assertEqual(values(lr.power_scores(snap(actions, rnd=1), [(2.0, 't'), (1.0, 'k'), (9.0, 'o'), (0.5, 'p')])),
                         [2.0, 1.0, 9.0, 0.5])
        self.assertEqual(values(lr.power_scores(snap(actions, rnd=1), ore_top)), [2.0, 3.0, 5.0, 1.0])

    # A-4 R6-1/R6-2 six cohabiting mines
    def test_parasite_cap(self):
        mine_hexes = [f'{n},5' for n in range(6)]
        me = player(structures=('Mine',) * 7, hexes=['0,0'] + mine_hexes)
        hexes = {h: shared() for h in mine_hexes}
        hexes['7,7'] = shared()
        hexes['8,8'] = {'planet': {'planet_type': 'Terra', 'owner': None}, 'structures': []}
        actions = [{'type': 'Build', 'coord': '7,7'}, {'type': 'Build', 'coord': '8,8'}, {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 'co'), (5.0, 'own'), (1.0, 'p')]
        out = lr.parasite_scores(snap(actions, me=me, rnd=5, hexes=hexes), scores, me)
        self.assertEqual([blocked(s) for s in out], [True, False, False])
        self.assertIs(lr.parasite_scores(snap(actions, me=me, rnd=6, hexes=hexes), scores, me), scores)
        five = player(structures=('Mine',) * 6, hexes=['0,0'] + mine_hexes[:5])
        self.assertIs(lr.parasite_scores(snap(actions, me=five, rnd=5, hexes=hexes), scores, five), scores)

    # A-5 R7-2 / A-6 R7-5 federations
    def test_federations(self):
        me = player(structures=('Mine', 'TradingStation', 'Mine'), hexes=['0,0', '1,0', '5,5'])
        hexes = {'5,5': shared()}
        own = {'type': 'FormFederation', 'hexes': ['0,0', '1,0'], 'satellite_hexes': []}
        co = {'type': 'FormFederation', 'hexes': ['1,0', '5,5', '3,3'], 'satellite_hexes': ['3,3']}
        wide = {'type': 'FormFederation', 'hexes': ['1,0', '5,5', '3,3', '4,4'], 'satellite_hexes': ['3,3', '4,4']}
        actions = [own, co, wide, {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 'own'), (5.0, 'co'), (4.0, 'wide'), (1.0, 'p')]
        out = lr.federation_scores(snap(actions, me=me, hexes=hexes), scores, me)
        self.assertEqual([blocked(s) for s in out], [True, False, True, False])     # first federation: 1 satellite
        me['federation_tokens'] = [5]
        out = lr.federation_scores(snap(actions, me=me, hexes=hexes), scores, me)
        self.assertEqual([blocked(s) for s in out], [True, False, False, False])
        three = dict(wide, satellite_hexes=['3,3', '4,4', '6,6'])
        out = lr.federation_scores(snap([three, actions[3]], me=me, hexes=hexes), [(9.0, 'w'), (1.0, 'p')], me)
        self.assertTrue(blocked(out[0]))

    def test_first_token(self):
        fed = {'type': 'FormFederation', 'hexes': ['0,0', '1,0'], 'satellite_hexes': []}
        actions = [{**fed, 'token': {'source': 'Supply', 'kind': k}} for k in (1, 4, 5, 12)]
        scores = [(9.0, '1'), (5.0, '4'), (4.0, '5'), (2.0, '12')]
        me = player()
        self.assertEqual(values(lr.first_token_scores(snap(actions), scores, me)), [2.0, 5.0, 4.0, 9.0])
        self.assertEqual(values(lr.first_token_scores(snap(actions[:3]), scores[:3], me)), [4.0, 5.0, 9.0])
        self.assertEqual(values(lr.first_token_scores(snap(actions[:2]), scores[:2], me)), [5.0, 9.0])
        me['federation_tokens'] = [5]
        self.assertIs(lr.first_token_scores(snap(actions), scores, me), scores)

    # A-7 R6-4 QIC academy
    def test_academy(self):
        actions = [upgrade({'Academy': 'Science'}), upgrade({'Academy': 'Qic'})]
        out = tp.academy_kind_scores(None, snap(actions), [(9.0, 's'), (2.0, 'q')])
        self.assertEqual([blocked(s) for s in out], [True, False])

    # A-8 R7-8 token replay compared first
    def test_replay_first(self):
        actions = [{'type': 'Pass', 'booster_id': 1}, {'type': 'TwilightReplayFederationToken', 'token': 5}]
        snapshot = snap(actions)
        tp._fed_scores.clear()
        tp._fed_scores[id(snapshot)] = [(9.0, 'p'), (2.0, 'r')]
        try:
            goal = tp.replay_first_goal(snapshot)
            self.assertIsNotNone(goal)
            self.assertEqual(goal.first, 1)
            tp._guide['lantids_rules'] = False
            self.assertIsNone(tp.replay_first_goal(snapshot))
        finally:
            tp._fed_scores.clear()

    def test_scores_adjust_off(self):
        actions = [{'type': 'ChargePower', 'accept': True}, {'type': 'ChargePower', 'accept': False}]
        scores = [(1.0, 'y'), (9.0, 'n')]
        snapshot = snap(actions, rnd=1, phase={'ChargePowerPending': {'queue': []}})
        self.assertTrue(blocked(lr.scores_adjust(None, snapshot, scores)[1]))
        tp._guide['lantids_rules'] = False
        self.assertIs(lr.scores_adjust(None, snapshot, scores), scores)

    def test_switch_entry(self):
        entry = tp.SWITCHES['lantids_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E670', True))
        self.assertFalse(self.saved.get('lantids_rules'))


if __name__ == '__main__':
    unittest.main()
