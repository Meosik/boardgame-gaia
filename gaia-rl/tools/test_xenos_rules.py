"""xenos_rules (E669): the Xenos rules as bans and orders; off in the base, Xenos only."""
import unittest
from unittest import mock

import teacher_patches as tp
import xenos_rules as xr
from current_actions.conservation import blocked

SLOTS = [5, 6, 7, 9, 2, 3, 4, 8, 10]        # TF, Nav, AI, Gaia, Eco, Sci column tiles, then 3 free
BOARD = [11, 12, 19, 9, 4, 16]
ACADEMY = {'Academy': 'Science'}


def player(faction='Xenos', structures=('Mine',), gaia=0, eco=0, sci=0, nav=1, ai=0, tiles=(), qic=1, hexes=None,
           ships=()):
    hexes = hexes or [f'{n},0' for n in range(len(structures))]
    return {'faction': faction, 'player_id': 0,
            'research_tracks': {'navigation': nav, 'gaia': gaia, 'ai': ai, 'terraforming': 0, 'economy': eco,
                                'science': sci},
            'structures': [{'kind': k, 'hex': h} for k, h in zip(structures, hexes)],
            'tech_tiles': list(tiles), 'covered_tech_tiles': [], 'advanced_tech_tiles': [],
            'federation_tokens': [], 'passed': False, 'explored_ships': list(ships),
            'resources': {'power': {'bowl1': 4, 'bowl2': 4, 'bowl3': 0}, 'qic': qic,
                          'credits': 10, 'ore': 4, 'knowledge': 4}}


def snap(actions, me=None, rnd=2, rivals=('Geodens',), round_tiles=None, phase=None, board=None, actor=0):
    players = [me or player()] + [player(r, hexes=[f'{9 + n},9']) for n, r in enumerate(rivals)]
    state = {'round': rnd, 'phase': phase or {'ActionPhase': {}}, 'players': players,
             'board': {'hexes': {}, 'spaceship_tiles': {}}, 'round_tiles': round_tiles or [],
             'research_board': {'advanced_tech_tiles': board or BOARD, 'tech_tile_slots': SLOTS}}
    return {'player': actor, 'state': state, 'steps': 1, 'decision_id': 7,
            'candidates': [{'action': a} for a in actions]}


def tiles(*conditions):
    return [{'condition': c} for c in conditions]


def upgrade(to, tile=None, coord='1,0'):
    action = {'type': 'Upgrade', 'coord': coord, 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Standard', 'tile': tile, 'advance_track': 'Economy'}
    return action


def planet(kind, formed=False, owner=None):
    return {'planet': {'planet_type': kind, 'owner': owner, 'is_gaia_formed': formed}, 'structures': []}


def values(scores):
    return [s[0] for s in scores]


FED_GAME = tiles('BuildMine', 'BuildMine', 'BuildMine', 'FormFederation', 'BuildMine', 'BuildMine')


class XenosRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['xenos_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(xr.ours(snapshot))
        self.assertIsNone(xr.ours(snap([], me=player('Geodens'))))
        tp._guide['xenos_rules'] = False
        self.assertIsNone(xr.ours(snapshot))

    # D-1 R4-8/R4-9 the Gaia lead and the Gaia set
    def test_gaia_lead(self):
        state = snap([])['state']
        state['board']['hexes'] = {'2,0': planet('Transdim')}
        self.assertTrue(xr.gaia_lead(state, 0))                              # range 1 + 1 reaches 2,0 from 0,0
        self.assertTrue(xr.gaia_lead(snap([], rivals=('Gleens',))['state'] | {'board': state['board']}, 0))
        self.assertFalse(xr.gaia_lead(snap([], rivals=('Ivits',))['state'] | {'board': state['board']}, 0))
        state['players'][1]['research_tracks']['gaia'] = 1                   # (ㄱ) an opponent at Gaia 1
        self.assertFalse(xr.gaia_lead(state, 0))
        far = snap([])['state']
        far['board']['hexes'] = {'3,0': planet('Transdim')}                  # (ㄴ) beyond range + 1
        self.assertFalse(xr.gaia_lead(far, 0))

    def test_niche_gaia_lead(self):
        actions = [{'type': 'ResearchAdvance', 'track': 'Economy'}, {'type': 'ResearchAdvance', 'track': 'GaiaProject'}]
        scores = [(9.0, 'e'), (2.0, 'g')]
        snapshot = snap(actions)
        with mock.patch.object(tp, '_part', return_value=True):
            self.assertEqual(values(tp.niche_tracks_scores(None, snapshot, scores)), [9.0, 2.0])   # no Transdim near
            snapshot['state']['board']['hexes'] = {'1,1': planet('Transdim')}
            self.assertEqual(values(tp.niche_tracks_scores(None, snapshot, scores)), [2.0, 9.0])
            gleens = snap(actions, rivals=('Gleens',))
            tp._guide['xenos_rules'] = False
            self.assertEqual(values(tp.niche_tracks_scores(None, gleens, scores)), [9.0, 2.0])   # old set: Gleens

    def test_gaia_rival_set(self):
        self.assertTrue(xr.gaia_rival(snap([], rivals=('Ivits',))['state'], 0))
        self.assertFalse(xr.gaia_rival(snap([], rivals=('Gleens',))['state'], 0))

    # D-2 R4-8 Gaia mine tile 8; D-3 R5-3 power-4 tile 6
    def test_prune_tiles(self):
        state = snap([])['state']
        self.assertEqual(tp._tile_class(state, player(gaia=1, tiles=(3,)), 8), 'ok')
        self.assertEqual(tp._tile_class(state, player(gaia=1), 8), 'avoid')           # first tile: still avoided
        self.assertEqual(tp._tile_class(state, player(gaia=0, tiles=(3,)), 8), 'avoid')
        self.assertEqual(tp._tile_class(state, player(), 6), 'ok')
        fed = snap([], round_tiles=FED_GAME)['state']
        self.assertEqual(tp._tile_class(fed, player(), 6), 'good')
        two = player()
        two['federation_tokens'] = [1, 2]
        self.assertEqual(tp._tile_class(fed, two, 6), 'ok')
        tp._guide['xenos_rules'] = False
        self.assertEqual(tp._tile_class(state, player(gaia=1, tiles=(3,)), 8), 'avoid')

    # D-4 R6-1/R6-3 no tech-federation institute opening
    def test_tech_federation_openings(self):
        with mock.patch.object(tp, '_part', return_value=True), \
                mock.patch.object(tp, 'tech_federation_reachable', return_value=True):
            self.assertEqual(tp._guide_opening_labels('Xenos', snap([])), tp.RESOLVED_OPENINGS['Xenos'])
            tp._guide['xenos_rules'] = False
            self.assertEqual(tp._guide_opening_labels('Xenos', snap([])), tp.TECH_FEDERATION_OPENINGS['Xenos'])

    # D-5 R8-4a no range QIC on a natural Gaia planet
    def test_natural_gaia_qic(self):
        state = snap([])['state']
        state['board']['hexes'] = {'4,0': planet('Gaia')}
        build = {'type': 'Build', 'coord': '4,0'}
        me = player(qic=3)
        with mock.patch('economy.teacher.path_distance', return_value=3):          # range 1: one range QIC
            self.assertTrue(tp._prune_mine(state, me, build))
            tp._guide['xenos_rules'] = False
            self.assertFalse(tp._prune_mine(state, me, build))
        tp._guide['xenos_rules'] = True
        with mock.patch('economy.teacher.path_distance', return_value=1):
            self.assertFalse(tp._prune_mine(state, me, build))
        self.assertFalse(xr.natural_gaia_ban({'planet_type': 'Gaia', 'is_gaia_formed': True}, 1))

    # A-1 R1-1 third start mine beside an orange / brown rival
    def test_third_mine(self):
        me = player(structures=('Mine', 'Mine'))
        state = snap([], me=me, rivals=('Firaks', 'Taklons'), rnd=0)['state']   # Taklons: Swamp home at 10,9
        self.assertEqual(xr.third_mine_pref(state, 0, '11,9', 5), 105)
        self.assertEqual(xr.third_mine_pref(state, 0, '13,9', 5), 5)            # distance 3
        self.assertEqual(xr.third_mine_pref(state, 0, '7,9', 5), 5)             # Firaks (Oxide) only at 9,9
        state['players'][0] = player(structures=('Mine',))
        self.assertEqual(xr.third_mine_pref(state, 0, '11,9', 5), 5)            # not the third mine
        with mock.patch.object(tp, '_planets_near', return_value=5):
            state['players'][0] = me
            self.assertEqual(tp.place_pref(state, 0, '11,9', 'Desert'), 105)

    # A-2 R2-1 starting booster
    def test_boosters(self):
        snapshot = snap([], rivals=('Geodens', 'Firaks', 'Ivits'))
        self.assertEqual(tp._faction_first_boosters(snapshot, snapshot['state']['players'][0]), (9,))
        last = snap([], rivals=('Geodens', 'Firaks', 'Ivits'), actor=3)
        last['state']['players'][3] = player()
        self.assertEqual(tp._faction_first_boosters(last, last['state']['players'][3]), (12, 8))
        picks = snap([{'type': 'SelectStartingBooster', 'booster_id': b} for b in (7, 9)])
        with mock.patch.dict(tp._guide, {'booster_tier': True}), mock.patch.object(tp, '_setup_booster', return_value=True), \
                mock.patch.object(tp, 'booster_tier_key', side_effect=lambda s, b: (b == 7,)):
            self.assertEqual(tp.booster_tier_pick(picks), 1)
            tp._guide['xenos_rules'] = False
            self.assertEqual(tp.booster_tier_pick(picks), 0)
        tp._guide['xenos_rules'] = True
        out = xr.booster_scores(picks, [(9.0, '7'), (2.0, '9')])
        self.assertEqual([blocked(s) for s in out], [True, False])

    # A-3 R3-1 the round-1 tech QIC action before a Gaia mine
    def test_tech_qic_first(self):
        actions = [{'type': 'Build', 'coord': '1,1'},
                   {'type': 'RebellionGainTechTile', 'tile': 3, 'track': 'Economy'},
                   {'type': 'RebellionGainTechTile', 'tile': 6, 'track': 'Navigation'},
                   {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 'g'), (5.0, 'e'), (4.0, 'n'), (1.0, 'p')]
        me = player(qic=3)
        snapshot = snap(actions, me=me, rnd=1)
        snapshot['state']['board']['hexes'] = {'1,1': planet('Gaia')}
        patch = mock.patch('economy.teacher.path_distance', return_value=1)      # within range: the Gaia QIC only
        patch.start()
        self.addCleanup(patch.stop)
        out = xr.tech_qic_scores(snapshot, scores, me)
        self.assertTrue(blocked(out[0]))
        self.assertEqual(values(out)[1:3], [4.0, 5.0])                           # Navigation variant leads
        self.assertIs(xr.tech_qic_scores(snap(actions, me=me, rnd=2), scores, me), scores)
        rich = player(qic=4)
        snapshot['state']['players'][0] = rich
        self.assertFalse(blocked(xr.tech_qic_scores(snapshot, scores, rich)[0]))  # 4 - 1 keeps 3 QIC

    # A-4 R4-2 AI with the Rebellion; A-5 R4-6 Science with the research-step tile on AI; A-6 R4-7 Navigation 2
    def test_tracks(self):
        me = player(nav=2)
        state = snap([], me=me)['state']
        self.assertEqual(tp.prune_tracks(me, state, 0), {'gaia', 'economy'})      # Navigation capped at 2
        self.assertEqual(tp._track_caps(me, table=False)['navigation'], 2)
        with mock.patch.object(tp, 'rebellion_reachable', return_value=True):
            self.assertEqual(xr.extra_tracks(state, 0), ('ai',))
            self.assertEqual(tp.prune_tracks(me, state, 0), {'gaia', 'economy', 'ai'})
        step = snap([], me=me, board=[11, 12, 8, 9, 4, 16])['state']
        self.assertEqual(xr.extra_tracks(step, 0), ('science',))
        tp._guide['xenos_rules'] = False
        self.assertNotIn('navigation', tp._track_caps(me, table=False))

    def test_track_set_extra(self):
        actions = [{'type': 'ResearchAdvance', 'track': 'Terraforming'},
                   {'type': 'ResearchAdvance', 'track': 'ArtificialIntelligence'}]
        scores = [(9.0, 't'), (2.0, 'a')]
        with mock.patch.object(tp, '_part', side_effect=lambda p, n: n == 'track_set'), \
                mock.patch.object(tp, 'rebellion_reachable', return_value=True), \
                mock.patch.object(tp, '_asteroid_gaia', return_value=False):
            self.assertEqual(values(tp.track_set_scores(None, snap(actions, rnd=1), scores)), [2.0, 9.0])

    # A-8 R5-4 standard tile order
    def test_standard_tiles(self):
        lab = [upgrade('ResearchLab', t) for t in (3, 2, 5)]
        scores = [(1.0, '3'), (9.0, '2'), (5.0, '5')]
        self.assertEqual(values(xr.standard_tile_scores(snap(lab), scores, player())), [9.0, 1.0, 5.0])
        lab = [upgrade('ResearchLab', t) for t in (10, 2, 5)]
        scores = [(1.0, '10'), (2.0, '2'), (9.0, '5')]
        self.assertEqual(values(xr.standard_tile_scores(snap(lab), scores, player())), [1.0, 9.0, 2.0])
        self.assertEqual(values(xr.standard_tile_scores(snap(lab, round_tiles=FED_GAME), scores, player())),
                         [9.0, 2.0, 1.0])
        academy = [upgrade(ACADEMY, t) for t in (10, 5)]
        self.assertEqual(values(xr.standard_tile_scores(snap(academy), [(9.0, '10'), (2.0, '5')], player())),
                         [2.0, 9.0])
        rebel = player(ships=(tp.REBELLION,))
        lab = [upgrade('ResearchLab', t) for t in (2, 4)]
        self.assertEqual(values(xr.standard_tile_scores(snap(lab, me=rebel), [(9.0, '2'), (2.0, '4')], rebel)),
                         [2.0, 9.0])

    # A-9 R6-3 the institute
    def test_council(self):
        actions = [upgrade('PlanetaryInstitute'), {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 'pi'), (1.0, 'p')]
        self.assertTrue(blocked(xr.council_scores(snap(actions, rnd=5), scores)[0]))
        self.assertIs(xr.council_scores(snap(actions, rnd=6), scores), scores)
        self.assertTrue(blocked(xr.council_scores(snap(actions, rnd=2, round_tiles=FED_GAME), scores)[0]))
        self.assertIs(xr.council_scores(snap(actions, rnd=3, round_tiles=FED_GAME), scores), scores)

    # A-10 R8-2a/R9-1 a burn only when it opens a move
    def test_burns(self):
        actions = [{'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}, {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 'b'), (1.0, 'p')]
        pa = {'type': 'PowerAction', 'id': 3}
        with mock.patch.object(xr, '_now', return_value={'pass': {'type': 'Pass'}}), \
                mock.patch.object(xr, '_after_burn', return_value={'pass': {'type': 'Pass'}}):
            self.assertTrue(blocked(xr.burn_scores(object(), snap(actions), scores)[0]))
        with mock.patch.object(xr, '_now', return_value={}), \
                mock.patch.object(xr, '_after_burn', return_value={'pa': pa}):
            self.assertIs(xr.burn_scores(object(), snap(actions), scores), scores)
        self.assertIs(xr.burn_scores(None, snap(actions), scores), scores)

    def test_switch_entry(self):
        entry = tp.SWITCHES['xenos_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E669', True))
        self.assertFalse(self.saved.get('xenos_rules'))


if __name__ == '__main__':
    unittest.main()
