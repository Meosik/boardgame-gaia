"""baltaks_rules (E666): the BalTaks rules as bans and orders; off in the base, BalTaks only."""
import unittest
from unittest import mock

import teacher_patches as tp
import baltaks_rules as br
from current_actions.conservation import BLOCKED, PREFIX, blocked

SLOTS = [5, 6, 7, 9, 2, 3, 4, 8, 10]
BOARD = [11, 12, 19, 9, 4, 16]      # advanced tiles by TRACK_ORDER: TF, Nav, AI, Gaia, Eco, Sci
BUILD = {'type': 'Build', 'coord': '3,0'}


def player(faction='BalTaks', structures=('Mine',), gaia=0, tiles=()):
    return {'faction': faction, 'research_tracks': {'navigation': 1, 'gaia': gaia, 'ai': 0, 'terraforming': 0},
            'structures': [{'kind': k, 'hex': f'{n},0'} for n, k in enumerate(structures)],
            'tech_tiles': list(tiles), 'covered_tech_tiles': [], 'passed': False,
            'resources': {'power': {'bowl1': 2, 'bowl2': 2, 'bowl3': 2}}}


def snap(actions, me=None, rival=None, rnd=2, board=None, hexes=None, round_tiles=None):
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [me or player(), rival or player('Geodens')],
             'board': {'hexes': hexes or {}}, 'round_tiles': round_tiles or [],
             'research_board': {'advanced_tech_tiles': board or BOARD, 'tech_tile_slots': SLOTS}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7, 'candidates': [{'action': a} for a in actions]}


def academy(kind, tile=None, coord='1,0'):
    action = {'type': 'Upgrade', 'coord': coord, 'to': {'Academy': kind}}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Standard', 'tile': tile, 'advance_track': 'Economy'}
    return action


def values(scores):
    return [s[0] for s in scores]


def transdims(n):
    return {f'9,{k}': {'planet': {'planet_type': 'Transdim'}} for k in range(n)}


class BalTaksRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['baltaks_rules'] = True
        tp.SWITCH_HITS.clear()
        br.COACH_KIND.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()
        br.COACH_KIND.clear()

    def in_reach(self, fn, *args):
        with mock.patch.object(tp, '_reach', return_value=3), mock.patch.object(tp, '_free_planet', return_value=True), \
                mock.patch('strategy_teacher.distance', return_value=2):
            return fn(*args)

    # 1 on / ours
    def test_on_and_ours(self):
        snapshot = snap([BUILD])
        self.assertIsNotNone(br.ours(snapshot))
        self.assertIsNone(br.ours(snap([BUILD], me=player('Geodens'))))
        tp._guide['baltaks_rules'] = False
        self.assertIsNone(br.ours(snapshot))

    # 2 D-1 guide tracks (R4-1/R4-2)
    def test_guide_tracks(self):
        me = player()
        self.assertEqual(tp._faction_tracks(me), ('gaia', 'ai', 'terraforming'))
        self.assertEqual(tp.prune_tracks(me), {'gaia', 'ai', 'navigation'})
        me['research_tracks']['ai'] = 4                       # AI cap 4: the pair becomes gaia, terraforming
        self.assertEqual(tp.prune_tracks(me), {'gaia', 'terraforming', 'navigation'})
        tp._guide['baltaks_rules'] = False
        self.assertIn('economy', tp._faction_tracks(me))

    # 3 D-2 prune good tiles (R5-1/R5-3/R5-4/R5-5)
    def test_prune_good(self):
        state = snap([])['state']
        me = player()
        for tile in (5, 4, 3, 6, 7):
            self.assertEqual(tp._tile_class(state, me, tile), 'good', tile)
        state['round'] = 4
        self.assertEqual(tp._tile_class(state, me, 12), 'good')     # navigation +1 kept for BalTaks after round 2
        self.assertEqual(tp._tile_class(state, me, 8), 'ok')
        tp._guide['baltaks_rules'] = False
        self.assertEqual(tp._tile_class(state, me, 5), 'ok')
        self.assertEqual(tp._tile_class(state, me, 12), 'avoid')

    def test_gaia_mine_tile_by_round_tiles(self):
        tiles = [{'condition': 'BuildMine'}, {'condition': 'BuildMineOnGaia'}, {'condition': 'BuildMineOnGaia'},
                 {'condition': 'ResearchAdvance'}]
        self.assertTrue(br.gaia_mine_tile_ok(snap([], round_tiles=tiles)['state'], player()))
        self.assertFalse(br.gaia_mine_tile_ok(snap([], rnd=3, round_tiles=tiles)['state'], player()))

    def test_gaia_mine_tile_by_gaia_plan(self):
        six = snap([], hexes=transdims(6))['state']
        self.assertTrue(self.in_reach(br.gaia_mine_tile_ok, six, player(gaia=4)))
        self.assertFalse(self.in_reach(br.gaia_mine_tile_ok, six, player(gaia=3)))
        five = snap([], hexes=transdims(5))['state']
        self.assertFalse(self.in_reach(br.gaia_mine_tile_ok, five, player(gaia=4)))
        self.assertIn(8, self.in_reach(br.prune_good, six, player(gaia=4)))

    # 4 D-3 cut_bad releases tile 9 without a Gaia rival (Q-cutbad-1)
    def test_cut_bad_tile_nine(self):
        on_gaia = {'type': 'Upgrade', 'coord': '1,0', 'to': 'ResearchLab',
                   'tech_tile_choice': {'kind': 'Advanced', 'track': 'GaiaProject'}}
        on_sci = {**on_gaia, 'tech_tile_choice': {'kind': 'Advanced', 'track': 'Science'}}
        state = snap([])['state']
        self.assertFalse(tp._bad_advanced(state, player(), on_gaia))
        self.assertTrue(tp._bad_advanced(state, player(), on_sci))            # 16 stays cut
        rival = snap([], rival=player('Terrans'))['state']
        self.assertTrue(tp._bad_advanced(rival, player(), on_gaia))
        self.assertTrue(tp._bad_advanced(state, player('Geodens'), on_gaia))
        tp._guide['baltaks_rules'] = False
        self.assertTrue(tp._bad_advanced(state, player(), on_gaia))

    # 5 D-4 coach kind (R6-2)
    def test_coach_kind(self):
        with mock.patch.object(tp, '_faction_parts', return_value=frozenset({'qic_academy'})):
            self.assertEqual(br.set_coach_kind(player()), ('Qic', True))
            self.assertEqual(tp.academy_target('BalTaks'), 'Qic')
            self.assertEqual(br.set_coach_kind(player(tiles=(3,))), ('Science', False))
            self.assertEqual(tp.academy_target('BalTaks'), 'Science')
            built = player()
            built['structures'].append({'kind': {'Academy': 'Science'}, 'hex': '5,0'})
            self.assertEqual(br.set_coach_kind(built), ('Science', False))

    def test_coach_both_restores_other_kind(self):
        actions = [academy('Qic', 5), academy('Science', 5), academy('Science', 3, coord='2,0'), BUILD]
        before = [(5.0, 'q'), (4.0, 's'), (3.0, 's2'), (2.0, 'b')]
        after = [(5.0, 'q'), (BLOCKED, PREFIX + 'fixed opening takes priority'), (3.0, 's2'),
                 (BLOCKED, PREFIX + 'fixed opening takes priority')]
        out = br.coach_both(snap(actions), before, after, 'Qic')
        self.assertEqual(out[1], (4.0, 's'))
        self.assertTrue(blocked(out[3]))
        self.assertIs(br.coach_both(snap(actions), before, after, 'Science'), after)

    # 6 D-4 knowledge academy with the 4-credit tile (R6-2)
    def test_academy_ban_with_credit_tile(self):
        actions = [academy('Qic', 5), academy('Science', 5), academy('Qic', 3)]
        scores = [(9.0, 'q'), (5.0, 's'), (4.0, 'q3')]
        out = br.academy_scores(snap(actions), scores, player())
        self.assertEqual([blocked(s) for s in out], [False, False, True])
        out = br.academy_scores(snap(actions), scores, player(tiles=(3,)))
        self.assertEqual([blocked(s) for s in out], [True, False, True])

    # 7 D-2 tile 5 first at the academy (R5-3)
    def test_academy_tile_five_first(self):
        actions = [academy('Science', 3), academy('Science', 5)]
        out = br.academy_tile_scores(snap(actions), [(9.0, '3'), (2.0, '5')])
        self.assertEqual(values(out), [2.0, 9.0])
        self.assertIn('R5-3', out[1][1])
        lab = [{**a, 'to': 'ResearchLab'} for a in actions]
        scores = [(9.0, '3'), (2.0, '5')]
        self.assertIs(br.academy_tile_scores(snap(lab), scores), scores)

    # 8 A-1 pass boosters (R2-2)
    def passes(self, rnd=2, me=None, hexes=None):
        actions = [{'type': 'Pass', 'booster_id': 4}, {'type': 'Pass', 'booster_id': 2},
                   {'type': 'Pass', 'booster_id': 7}]
        snapshot = snap(actions, me=me, rnd=rnd, hexes=hexes)
        return values(self.in_reach(br.pass_scores, snapshot, [(9.0, '4'), (8.0, '2'), (1.0, '7')],
                                    me or player()))

    def test_pass_big_booster_only_into_round_six(self):
        self.assertEqual(self.passes(), [1.0, 8.0, 9.0])
        self.assertEqual(self.passes(rnd=5), [9.0, 8.0, 1.0])

    def test_pass_token_booster_with_three_formers(self):
        self.assertEqual(self.passes(rnd=5)[:2], [9.0, 8.0])
        actions = [{'type': 'Pass', 'booster_id': 2}, {'type': 'Pass', 'booster_id': 7}]
        scores = [(9.0, '2'), (1.0, '7')]
        bare = snap(actions, me=player(gaia=4), hexes=transdims(2))
        self.assertEqual(values(self.in_reach(br.pass_scores, bare, scores, player(gaia=4))), [1.0, 9.0])
        ready = snap(actions, me=player(gaia=4), hexes=transdims(3))
        self.assertEqual(values(self.in_reach(br.pass_scores, ready, scores, player(gaia=4))), [9.0, 1.0])

    # 9 A-3 no former on an Asteroid through round 6 (R9-2)
    def test_asteroid_blocked_through_round_six(self):
        hexes = {'4,4': {'planet': {'planet_type': 'Asteroid', 'is_gaia_formed': False}}}
        actions = [{'type': 'Build', 'coord': '4,4'}, {'type': 'EclipseAsteroidMine', 'coord': '4,4'}, BUILD]
        scores = [(9.0, 'a'), (5.0, 'e'), (3.0, 'b')]
        out = br.asteroid_scores(snap(actions, rnd=6, hexes=hexes), scores)
        self.assertEqual([blocked(s) for s in out], [True, False, False])
        self.assertIs(br.asteroid_scores(snap(actions, rnd=7, hexes=hexes), scores), scores)
        self.assertEqual(br.asteroid_hold_last(player()), 6)

    # 10 switch entry
    def test_switch_entry(self):
        entry = tp.SWITCHES['baltaks_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E666', True))
        self.assertFalse(self.saved.get('baltaks_rules'))


if __name__ == '__main__':
    unittest.main()
