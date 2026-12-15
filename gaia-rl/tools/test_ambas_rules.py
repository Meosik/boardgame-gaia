"""ambas_rules (E667): the Ambas rules as bans and orders; off in the base, Ambas only."""
import unittest
from unittest import mock

import teacher_patches as tp
import ambas_rules as ar
from current_actions.conservation import blocked

SLOTS = [5, 6, 7, 9, 2, 3, 4, 8, 10]
BOARD = [11, 12, 19, 9, 4, 16]
BUILD = {'type': 'Build', 'coord': '3,0'}


def player(faction='Ambas', structures=('Mine',), nav=1, gaia=0, tiles=()):
    return {'faction': faction,
            'research_tracks': {'navigation': nav, 'gaia': gaia, 'ai': 0, 'terraforming': 0, 'economy': 0,
                                'science': 0},
            'structures': [{'kind': k, 'hex': f'{n},0'} for n, k in enumerate(structures)],
            'tech_tiles': list(tiles), 'covered_tech_tiles': [], 'passed': False,
            'resources': {'power': {'bowl1': 2, 'bowl2': 2, 'bowl3': 2}, 'qic': 1}}


def snap(actions, me=None, rnd=2, hexes=None, round_tiles=None):
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [me or player(), player('Geodens')],
             'board': {'hexes': hexes or {}}, 'round_tiles': round_tiles or [],
             'research_board': {'advanced_tech_tiles': BOARD, 'tech_tile_slots': SLOTS}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7, 'candidates': [{'action': a} for a in actions]}


def upgrade(to, tile=None, coord='1,0'):
    action = {'type': 'Upgrade', 'coord': coord, 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Standard', 'tile': tile, 'advance_track': 'Economy'}
    return action


def values(scores):
    return [s[0] for s in scores]


class AmbasRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['ambas_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def no_cheap(self, cheap, fn, *args):
        with mock.patch.object(ar, '_cheap_in_reach', return_value=cheap):
            return fn(*args)

    def test_on_and_ours(self):
        snapshot = snap([BUILD])
        self.assertIsNotNone(ar.ours(snapshot))
        self.assertIsNone(ar.ours(snap([BUILD], me=player('Geodens'))))
        tp._guide['ambas_rules'] = False
        self.assertIsNone(ar.ours(snapshot))

    # D-1 R4-1/R4-2/R4-3 guide tracks
    def test_guide_tracks(self):
        me = player()
        self.assertEqual(tp._faction_tracks(me), ('navigation', 'terraforming', 'science'))
        self.assertEqual(tp.prune_tracks(me), {'navigation', 'terraforming'})
        tp._guide['ambas_rules'] = False
        self.assertEqual(tp._faction_tracks(me), ('terraforming', 'economy', 'science'))

    # D-2 R3-2 the trading-station opening
    def test_openings(self):
        import bgg_openings.catalog as catalog
        tp.install_opening_only()
        labels = {r.label for r in catalog.load_catalog()['Ambas']}
        self.assertEqual(labels, set(ar.OPENINGS))
        self.assertIn('1TS+6M', labels)
        self.assertNotIn('1RL+1TS+2M', labels)

    # D-3 R4-4/R10-3 Gaia cap by condition
    def test_gaia_cap(self):
        state = snap([])['state']
        me = player()
        self.assertEqual(self.no_cheap(True, tp._track_caps, me, True, state)['gaia'], 1)
        self.assertEqual(self.no_cheap(False, tp._track_caps, me, True, state)['gaia'], 3)
        self.assertEqual(self.no_cheap(False, tp.prune_tracks, me, state, 0), {'navigation', 'terraforming', 'gaia'})
        tiles = [{'condition': 'BuildMine'}] * 2 + [{'condition': 'BuildMineOnGaia'}] + [{'condition': 'BuildMine'}] * 3
        self.assertTrue(self.no_cheap(True, ar.gaia_open, snap([], round_tiles=tiles)['state'], me))     # next round
        self.assertFalse(self.no_cheap(True, ar.gaia_open, snap([], rnd=4, round_tiles=tiles)['state'], me))
        last = [{'condition': 'BuildMine'}] * 5 + [{'condition': 'BuildMineOnGaia'}]
        self.assertTrue(self.no_cheap(True, ar.gaia_open, snap([], rnd=1, round_tiles=last)['state'], me))
        self.assertEqual(self.no_cheap(False, ar.with_gaia, state, player(gaia=3), ('navigation',)), ('navigation',))

    def test_cheap_in_reach(self):
        hexes = {'5,5': {'planet': {'planet_type': 'Swamp', 'owner': None}, 'structures': []}}
        state = snap([], hexes=hexes)['state']
        with mock.patch.object(tp, '_home_type', return_value='Swamp'), mock.patch.object(tp, '_reach', return_value=1), \
                mock.patch('strategy_teacher.distance', return_value=3):
            self.assertTrue(ar._cheap_in_reach(state, player()))
        with mock.patch.object(tp, '_home_type', return_value='Swamp'), mock.patch.object(tp, '_reach', return_value=1), \
                mock.patch('strategy_teacher.distance', return_value=4):
            self.assertFalse(ar._cheap_in_reach(state, player()))

    # A-1 R3-1 Navigation 2 in round 1 on every plan
    def test_navigation_two_first(self):
        state = snap([], rnd=1)['state']
        self.assertEqual(tp.track_step_targets(state, 0), ['Navigation'])
        state['players'][0] = player(nav=2)
        self.assertEqual(tp.track_step_targets(state, 0), [])
        research = [{'type': 'ResearchAdvance', 'track': 'Economy'}, {'type': 'ResearchAdvance', 'track': 'Navigation'}]
        snapshot = snap(research, rnd=1)
        scores = [(9.0, 'e'), (1.0, 'n')]
        self.assertIs(tp.ambas_nav2_scores(snapshot, scores, None), scores)       # stands down for track_steps

    # A-2 R5-2/R5-3/R5-4 standard tiles
    def test_first_lab_four_credits(self):
        actions = [upgrade('ResearchLab', 6), upgrade('ResearchLab', 3)]
        out = ar.standard_tile_scores(snap(actions), [(9.0, '6'), (2.0, '3')], player())
        self.assertEqual(values(out), [2.0, 9.0])
        out = ar.standard_tile_scores(snap(actions), [(2.0, '6'), (9.0, '3')], player(structures=('ResearchLab',)))
        self.assertEqual(values(out), [9.0, 2.0])                                  # later lab: power 4 first

    def prune_state(self, structures):
        # slots follow TRACK_ORDER: tile 6 under Navigation, tile 3 under Economy
        me = player(structures=structures)
        actions = [upgrade('ResearchLab', 6), upgrade('ResearchLab', 3)]
        actions[0]['tech_tile_choice']['advance_track'] = 'Navigation'
        snapshot = snap(actions, me=me)
        snapshot['state']['research_board']['tech_tile_slots'] = [5, 6, 7, 9, 3, 2, 4, 8, 10]
        return snapshot, me

    def test_first_lab_credit_tile_beats_prune(self):
        snapshot, me = self.prune_state(('Mine', 'TradingStation'))
        state, (six, three) = snapshot['state'], [c['action'] for c in snapshot['candidates']]
        self.assertEqual(tp._prune_tile(state, me, six), 0)
        self.assertEqual(tp._prune_tile(state, me, three), 0)
        out = ar.standard_tile_scores(snapshot, [(9.0, '6'), (2.0, '3')], me)
        self.assertEqual(values(out), [2.0, 9.0])                                  # tile 3 ranked first
        with mock.patch.object(ar, 'first_building_credit_tile', return_value=False):
            self.assertEqual(tp._prune_tile(state, me, three), 1)                  # the old tier without the hook

    def test_track_first_spares_credit_tile(self):
        # R5-2 PG20-S24, E754: tile 3 at the first lab is not blocked by track_first; off-target tile 6 is
        actions = [upgrade('ResearchLab', 5), upgrade('ResearchLab', 3), upgrade('ResearchLab', 6)]
        snapshot = snap(actions, me=player(structures=('Mine', 'TradingStation')), rnd=1)
        tracks = {5: 'Navigation', 3: 'Economy', 6: 'Science'}
        scores = [(1.0, '5'), (2.0, '3'), (3.0, '6')]
        with mock.patch.object(tp, 'track_step_targets', return_value=['Navigation']), \
                mock.patch.object(tp, '_tile_track', side_effect=lambda state, choice: tracks[choice['tile']]):
            out = tp.track_first_scores(None, snapshot, scores)
            self.assertEqual([blocked(s) for s in out], [False, False, True])
            with mock.patch.object(ar, 'first_building_credit_tile', return_value=False):
                out = tp.track_first_scores(None, snapshot, scores)
                self.assertEqual([blocked(s) for s in out], [False, True, True])

    def test_second_lab_credit_tile_keeps_prune_tier(self):
        snapshot, me = self.prune_state(('Mine', 'ResearchLab', 'TradingStation'))
        state, (six, three) = snapshot['state'], [c['action'] for c in snapshot['candidates']]
        self.assertEqual(tp._prune_tile(state, me, six), 0)
        self.assertEqual(tp._prune_tile(state, me, three), 1)

    def test_tile_order_avoid_and_round_five(self):
        actions = [upgrade('ResearchLab', 2), upgrade('ResearchLab', 7)]
        me = player(structures=('ResearchLab',))
        self.assertEqual(values(ar.standard_tile_scores(snap(actions), [(9.0, '2'), (2.0, '7')], me)), [2.0, 9.0])
        actions = [upgrade('ResearchLab', 6), upgrade('ResearchLab', 9)]
        self.assertEqual(values(ar.standard_tile_scores(snap(actions, rnd=5), [(9.0, '6'), (2.0, '9')], me)),
                         [2.0, 9.0])
        scores = [(9.0, '6'), (2.0, '9')]
        self.assertIs(ar.standard_tile_scores(snap(actions, rnd=4), scores, me), scores)
        self.assertIs(tp.tile_prefs_scores(None, snap(actions), scores), scores)     # tile_prefs stands down

    def test_prune_tile_class(self):
        state, me = snap([])['state'], player()
        for tile in (3, 6, 5, 4, 7):
            self.assertEqual(tp._tile_class(state, me, tile), 'good', tile)
        for tile in (2, 10, 8):
            self.assertEqual(tp._tile_class(state, me, tile), 'avoid', tile)
        self.assertEqual(tp._tile_class(state, me, 9), 'later')
        state['round'] = 5
        self.assertEqual(tp._tile_class(state, me, 9), 'good')
        tp._guide['ambas_rules'] = False
        self.assertEqual(tp._tile_class(state, me, 5), 'ok')

    # A-4 R6-1/R6-3 institute due round
    def test_institute_due(self):
        actions = [upgrade('ResearchLab'), upgrade('PlanetaryInstitute', coord='2,0')]
        scores = [(9.0, 'rl'), (2.0, 'pi')]
        me = player(structures=('Mine', 'TradingStation', 'TradingStation'), tiles=(6,))
        self.assertEqual(values(tp.building_due_scores(None, snap(actions, me=me, rnd=3), scores)), [2.0, 9.0])
        bare = player(structures=('Mine', 'TradingStation', 'TradingStation'))
        self.assertIs(tp.building_due_scores(None, snap(actions, me=bare, rnd=3), scores), scores)
        self.assertEqual(values(tp.building_due_scores(None, snap(actions, me=bare, rnd=4), scores)), [2.0, 9.0])

    # A-5 R7-5b the power-4 tile stays uncovered
    def test_cover_ban(self):
        base = {'type': 'Upgrade', 'coord': '1,0', 'to': 'ResearchLab'}
        actions = [{**base, 'tech_tile_choice': {'kind': 'Advanced', 'track': 'Science', 'covered_tile': 6}},
                   {**base, 'tech_tile_choice': {'kind': 'Advanced', 'track': 'Science', 'covered_tile': 3}}]
        out = ar.cover_scores(snap(actions), [(9.0, '6'), (2.0, '3')])
        self.assertEqual([blocked(s) for s in out], [True, False])
        alone = actions[:1] + [BUILD]
        scores = [(9.0, '6'), (2.0, 'b')]
        self.assertIs(ar.cover_scores(snap(alone), scores), scores)

    # A-6 R8-2 the last trading station stays in rounds 2-5
    def test_trading_station_kept(self):
        actions = [upgrade('ResearchLab'), upgrade('PlanetaryInstitute'), BUILD]
        scores = [(9.0, 'rl'), (8.0, 'pi'), (1.0, 'b')]
        one = player(structures=('Mine', 'TradingStation'))
        out = ar.trading_station_scores(snap(actions, me=one), scores, one)
        self.assertEqual([blocked(s) for s in out], [True, True, False])
        self.assertIs(ar.trading_station_scores(snap(actions, me=one, rnd=1), scores, one), scores)
        self.assertIs(ar.trading_station_scores(snap(actions, me=one, rnd=6), scores, one), scores)
        two = player(structures=('Mine', 'TradingStation', 'TradingStation'))
        self.assertIs(ar.trading_station_scores(snap(actions, me=two), scores, two), scores)

    # A-7 R8-4 power action order
    def test_power_order(self):
        actions = [{'type': 'PowerAction', 'id': 5}, {'type': 'PowerAction', 'id': 4}]
        scores = [(9.0, 'k'), (2.0, 'c')]
        self.assertEqual(values(tp.power_prefs_scores(None, snap(actions, rnd=3), scores)), [2.0, 9.0])
        self.assertIs(tp.power_prefs_scores(None, snap(actions, rnd=2), scores), scores)
        flipped = [(2.0, 'k'), (9.0, 'c')]
        self.assertEqual(values(tp.power_prefs_scores(None, snap(actions, rnd=2), flipped)), [9.0, 2.0])

    # A-8 R2-4b/R10-3 knowledge academy only, none in round 6
    def test_academy_rules(self):
        actions = [upgrade({'Academy': 'Qic'}), upgrade({'Academy': 'Science'}), BUILD]
        scores = [(9.0, 'q'), (5.0, 's'), (1.0, 'b')]
        out = tp.academy_kind_scores(None, snap(actions), scores)
        self.assertEqual([blocked(s) for s in out], [True, False, False])
        out = ar.academy_round6_scores(snap(actions, rnd=6), scores)
        self.assertEqual([blocked(s) for s in out], [True, True, False])
        self.assertIs(ar.academy_round6_scores(snap(actions, rnd=5), scores), scores)

    def test_switch_entry(self):
        entry = tp.SWITCHES['ambas_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E667', True))
        self.assertFalse(self.saved.get('ambas_rules'))


if __name__ == '__main__':
    unittest.main()
