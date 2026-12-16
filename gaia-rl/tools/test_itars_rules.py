"""itars_rules (E668): the Itars rules as bans and orders; off in the base, Itars only."""
import unittest
from unittest import mock

import teacher_patches as tp
import itars_rules as ir
from current_actions.conservation import blocked

SLOTS = [5, 6, 7, 9, 2, 3, 4, 8, 10]        # TF, Nav, AI, Gaia, Eco, Sci column tiles, then 3 free
BOARD = [11, 12, 19, 9, 4, 16]
ACADEMY = {'Academy': 'Science'}


def player(faction='Itars', structures=('Mine',), gaia=0, eco=0, sci=0, nav=1, tiles=(), advanced=(),
           bowls=(4, 4, 0), formers=0):
    return {'faction': faction,
            'research_tracks': {'navigation': nav, 'gaia': gaia, 'ai': 0, 'terraforming': 0, 'economy': eco,
                                'science': sci},
            'structures': [{'kind': k, 'hex': f'{n},0'} for n, k in enumerate(structures)],
            'tech_tiles': list(tiles), 'covered_tech_tiles': [], 'advanced_tech_tiles': list(advanced),
            'federation_tokens': [], 'passed': False, 'gaiaformers_total': formers, 'gaiaformers_deployed': 0,
            'gaiaformers_in_gaia_area': 0,
            'resources': {'power': {'bowl1': bowls[0], 'bowl2': bowls[1], 'bowl3': bowls[2]}, 'qic': 1,
                          'credits': 10, 'ore': 4, 'knowledge': 4}}


def snap(actions, me=None, rnd=2, rival='Geodens', round_tiles=None, phase=None):
    state = {'round': rnd, 'phase': phase or {'ActionPhase': {}}, 'players': [me or player(), player(rival)],
             'board': {'hexes': {}}, 'round_tiles': round_tiles or [],
             'research_board': {'advanced_tech_tiles': BOARD, 'tech_tile_slots': SLOTS}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7, 'candidates': [{'action': a} for a in actions]}


def tiles(*conditions):
    return [{'condition': c} for c in conditions]


def upgrade(to, tile=None, coord='1,0'):
    action = {'type': 'Upgrade', 'coord': coord, 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Standard', 'tile': tile, 'advance_track': 'Economy'}
    return action


def values(scores):
    return [s[0] for s in scores]


class ItarsRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['itars_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(ir.ours(snapshot))
        self.assertIsNone(ir.ours(snap([], me=player('Geodens'))))
        tp._guide['itars_rules'] = False
        self.assertIsNone(ir.ours(snapshot))

    # D-2 R4-1 guide tracks by plan
    def test_guide_tracks(self):
        council = player(structures=('Mine', 'PlanetaryInstitute'), nav=2)
        academy = player(structures=('Mine', ACADEMY), nav=2)
        self.assertEqual(tp._faction_tracks(council), ir.COUNCIL_TRACKS)
        self.assertEqual(tp._faction_tracks(academy), ir.ACADEMY_TRACKS)
        self.assertEqual(tp._faction_tracks(player()), ir.COUNCIL_TRACKS)
        self.assertEqual(tp.prune_tracks(council), {'gaia', 'science'})
        self.assertEqual(tp.prune_tracks(academy), {'economy', 'science'})
        tp._guide['itars_rules'] = False
        self.assertEqual(tp._faction_tracks(council), ('gaia', 'economy', 'terraforming'))

    # A-1 R3-4a/R10-6/R10-7 one opening pair
    def test_opening_side(self):
        none = ['BuildMine'] * 6
        with mock.patch.object(ir, 'gaia_ok', return_value=True):
            late_terra = snap([], round_tiles=tiles(*none[:4], 'TerraformingStep', 'BuildMine'))
            self.assertEqual(ir.openings(late_terra), ir.ACADEMY_OPENINGS)                     # R10-7
            early_terra = snap([], round_tiles=tiles('TerraformingStep', *none[:5]))
            self.assertEqual(ir.openings(early_terra), ir.COUNCIL_OPENINGS)                    # round 1: not late
            big34 = snap([], round_tiles=tiles(*none[:2], 'UpgradeLargeBuilding', *none[:3]))
            self.assertEqual(ir.openings(big34), ir.ACADEMY_OPENINGS)                          # R10-6
            both = snap([], round_tiles=tiles(*none[:4], 'UpgradeLargeBuilding', 'TerraformingStep'))
            self.assertEqual(ir.openings(both), ir.ACADEMY_OPENINGS)                           # R10-7 first
        with mock.patch.object(ir, 'gaia_ok', return_value=False):
            big56 = snap([], round_tiles=tiles(*none[:4], 'UpgradeLargeBuilding', 'BuildMine'))
            self.assertEqual(ir.openings(big56), ir.COUNCIL_OPENINGS)
            self.assertEqual(ir.openings(snap([], round_tiles=tiles(*none))), ir.ACADEMY_OPENINGS)   # R3-4
            self.assertEqual(tp._guide_opening_labels('Itars', snap([])), ir.ACADEMY_OPENINGS)
        with mock.patch.object(ir, 'gaia_ok', return_value=True):
            self.assertEqual(ir.openings(snap([], round_tiles=tiles(*none))), ir.COUNCIL_OPENINGS)

    def test_opening_goals(self):
        goal = lambda label: mock.Mock(target=label)
        goals = [goal('1PI+2M'), goal('1AC+1M'), goal('1PI+1M')]
        with mock.patch.object(ir, 'gaia_ok', return_value=True):
            self.assertEqual([g.target for g in ir.filter_goals(snap([]), goals)], ['1PI+2M', '1PI+1M'])
            only_ac = [goal('1AC+1M')]
            self.assertIs(ir.filter_goals(snap([]), only_ac), only_ac)          # nothing of the side: all stay

    def test_gaia_ok(self):
        hexes = {'5,5': {'planet': {'planet_type': 'Transdim', 'owner': None}, 'structures': []}}
        state = snap([])['state']
        state['board']['hexes'] = hexes
        with mock.patch.object(tp, '_reach', return_value=2), mock.patch('strategy_teacher.distance', return_value=2):
            self.assertTrue(ir.gaia_ok(state, player(bowls=(4, 4, 0))))
            self.assertFalse(ir.gaia_ok(state, player(bowls=(3, 4, 0))))       # 7 - 6 < 2
        with mock.patch.object(tp, '_reach', return_value=2), mock.patch('strategy_teacher.distance', return_value=3):
            self.assertFalse(ir.gaia_ok(state, player()))

    # A-2 R4-7/R4-8 Gaia 1 on the academy plan from round 2
    def test_academy_gaia_one(self):
        state = snap([], rnd=1, me=player(structures=('Mine', ACADEMY)))['state']
        self.assertEqual(tp.track_step_targets(state, 0), ['Economy'])
        state['round'] = 2
        self.assertEqual(tp.track_step_targets(state, 0), ['Economy', 'GaiaProject'])
        state['players'][0] = player(structures=('Mine', ACADEMY), eco=2, gaia=1)
        self.assertEqual(tp.track_step_targets(state, 0), [])
        state['players'][0] = player(structures=('Mine', 'PlanetaryInstitute'))
        self.assertEqual(tp.track_step_targets(state, 0), ['GaiaProject'])

    # A-3 R4-8b Gaia cap 1 with BalTaks
    def test_gaia_cap_baltaks(self):
        me = player(structures=('PlanetaryInstitute',), gaia=1, nav=2)
        state = snap([], me=me, rival='BalTaks')['state']
        self.assertEqual(tp._track_caps(me, True, state)['gaia'], 1)
        self.assertEqual(tp.prune_tracks(me, state, 0), {'science', 'economy'})
        other = snap([], me=me)['state']
        self.assertNotIn('gaia', tp._track_caps(me, True, other))

    # D-1 R3-7/R4-8a/R5-9 institute tile order; D-3 R6-4
    def test_ability_order(self):
        council = player(structures=('Mine', 'PlanetaryInstitute'), gaia=1)
        state = snap([], me=council, rnd=1, rival='Terrans')['state']
        with mock.patch.object(tp, '_credits_short_next', return_value=False):
            order = tp.itars_ability_order(state, council)
            self.assertEqual(order[:3], [frozenset({8}), frozenset({10, 3}), frozenset({2})])
            self.assertIn(frozenset({8}), order[3:])                         # Terrans no longer drop tile 8
            baltaks = snap([], me=council, rnd=4, rival='BalTaks')['state']
            self.assertNotIn(frozenset({8}), tp.itars_ability_order(baltaks, council))
            sci = player(structures=('Mine', 'PlanetaryInstitute', ACADEMY), gaia=0, eco=2, sci=1)
            order = tp.itars_ability_order(snap([], me=sci, rnd=1)['state'], sci)
            self.assertEqual(order[0], frozenset({2, 3}))
            self.assertEqual(order[-1], frozenset({5}))                      # D-3: after the late tiles
            tp._guide['itars_rules'] = False
            self.assertEqual(tp.itars_ability_order(state, council)[0], frozenset({2, 3}))

    # D-1 (ㄷ) the round-1 academy takes tile 8
    def test_round1_academy_tile(self):
        actions = [upgrade(ACADEMY, 3), upgrade(ACADEMY, 8)]
        scores = [(9.0, '3'), (2.0, '8')]
        self.assertEqual(values(ir.academy_tile_scores(snap(actions, rnd=1), scores, player())), [2.0, 9.0])
        self.assertIs(ir.academy_tile_scores(snap(actions, rnd=2), scores, player()), scores)

    # cut_bad Q-cutbad-1: advanced 9 released
    def test_cut_bad_release(self):
        action = {'type': 'Upgrade', 'to': 'ResearchLab',
                  'tech_tile_choice': {'kind': 'Advanced', 'track': 'GaiaProject', 'covered_tile': 5}}
        state = snap([])['state']
        self.assertFalse(tp._bad_advanced(state, player(), action))
        self.assertTrue(tp._bad_advanced(state, player('Geodens'), action))
        tp._guide['itars_rules'] = False
        self.assertTrue(tp._bad_advanced(state, player(), action))

    # A-4 R4-6a no paid research below an untaken column tile
    def test_research_ban(self):
        actions = [{'type': 'ResearchAdvance', 'track': 'Navigation'},
                   {'type': 'ResearchAdvance', 'track': 'Economy'}, {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 'n'), (8.0, 'e'), (1.0, 'p')]
        me = player(structures=('Mine',), tiles=(6,))             # holds the Navigation column tile
        out = ir.research_scores(snap(actions, me=me, rnd=3), scores, me)
        self.assertEqual([blocked(s) for s in out], [False, True, False])
        lead = player(structures=('Mine', ACADEMY), tiles=(6,))   # academy plan: Economy 2 leads
        self.assertIs(ir.research_scores(snap(actions, me=lead, rnd=1), scores, lead), scores)
        race = player(structures=('Mine',), tiles=(6,), eco=3)
        race['federation_tokens'] = [1]
        self.assertIs(ir.research_scores(snap(actions, me=race, rnd=3), scores, race), scores)

    def test_research_terraforming_one_in_round_one(self):
        actions = [{'type': 'ResearchAdvance', 'track': 'Terraforming'}, {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 't'), (1.0, 'p')]
        me = player(structures=('Mine',))
        self.assertIs(ir.research_scores(snap(actions, me=me, rnd=1), scores, me), scores)
        out = ir.research_scores(snap(actions, me=me, rnd=2), scores, me)
        self.assertEqual([blocked(s) for s in out], [True, False])
        built = player(structures=('Mine', ACADEMY))
        out = ir.research_scores(snap(actions, me=built, rnd=1), scores, built)
        self.assertEqual([blocked(s) for s in out], [True, False])

    # A-6 R6-3 a 5th institute tile after finishing
    def test_fifth_tile(self):
        actions = [{'type': 'ItarsGaiaTechChoice', 'choice': {'kind': 'Standard', 'tile': 2}},
                   {'type': 'FinishGaiaDecision'}]
        scores = [(9.0, 't'), (2.0, 'f')]
        phase = {'GaiaDecisionPending': {}}
        four = player(structures=('PlanetaryInstitute', 'ResearchLab'), tiles=(2, 3, 4, 5, 6))
        self.assertEqual(ir.ability_uses(four), 4)
        self.assertEqual(values(ir.ability_count_scores(snap(actions, me=four, phase=phase), scores, four)), [2.0, 9.0])
        three = player(structures=('PlanetaryInstitute', 'ResearchLab'), tiles=(2, 3, 4, 5))
        self.assertIs(ir.ability_count_scores(snap(actions, me=three, phase=phase), scores, three), scores)

    # an academy counts as two building tile gains (lab then academy)
    def test_academy_counts_twice(self):
        actions = [{'type': 'ItarsGaiaTechChoice', 'choice': {'kind': 'Standard', 'tile': 2}},
                   {'type': 'FinishGaiaDecision'}]
        scores = [(9.0, 't'), (2.0, 'f')]
        phase = {'GaiaDecisionPending': {}}
        one = player(structures=('PlanetaryInstitute', 'Academy'), tiles=(2, 3, 4, 5, 6))
        self.assertEqual(ir.ability_uses(one), 3)
        self.assertIs(ir.ability_count_scores(snap(actions, me=one, phase=phase), scores, one), scores)
        both = player(structures=('Academy', 'ResearchLab'), tiles=(2, 3, 4, 5, 6, 7, 8))
        self.assertEqual(ir.ability_uses(both), 4)
        self.assertEqual(values(ir.ability_count_scores(snap(actions, me=both, phase=phase), scores, both)), [2.0, 9.0])

    # the engine's exact counter wins over the tile formula
    def test_exact_engine_counter(self):
        exact = player(structures=('PlanetaryInstitute',), tiles=(2, 3, 4, 5, 6, 7, 8))
        exact['itars_ability_uses'] = 2
        self.assertEqual(ir.ability_uses(exact), 2)

    def test_zero_uses_with_rebellion_tiles(self):
        # 4 Rebellion tiles over four rounds, no ability use: the engine's 0 is read as 0, not the tile estimate 4.
        rebel = player(structures=('PlanetaryInstitute',), tiles=(2, 3, 4, 5))
        rebel['itars_ability_uses'] = 0
        self.assertEqual(ir.ability_uses(rebel), 0)

    # A-7 R8-1a burns keep the next formation + 2 tokens
    def test_burn_floor(self):
        actions = [{'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1},
                   {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 2}, {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 'b1'), (8.0, 'b2'), (1.0, 'p')]
        me = player(gaia=1, formers=1, bowls=(1, 6, 2))            # 9 tokens, floor 6 + 2
        out = ir.burn_scores(snap(actions, me=me), scores, me)
        self.assertEqual([blocked(s) for s in out], [False, True, False])
        self.assertIs(ir.burn_scores(snap(actions, me=me, rnd=6), scores, me), scores)
        idle = player(gaia=1, formers=0, bowls=(1, 6, 2))
        self.assertIs(ir.burn_scores(snap(actions, me=idle), scores, idle), scores)
        three = player(gaia=3, formers=1, bowls=(1, 6, 0))         # 7 tokens, floor 4 + 2
        out = ir.burn_scores(snap(actions, me=three), scores, three)
        self.assertEqual([blocked(s) for s in out], [False, True, False])

    # A-8 E817 fill the Gaia area to a multiple of 4 before passing
    def _fill(self, gaia_forming, bowl2, structures=('Mine', 'PlanetaryInstitute'), best_pass=True):
        actions = [{'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}, {'type': 'Pass', 'booster_id': 1}]
        scores = [(1.0, 'b'), (5.0, 'p')] if best_pass else [(9.0, 'b'), (5.0, 'p')]
        if best_pass:                                        # else the live burn (9.0) is the best move
            scores = tp._block_out(scores, {0}, 'blocked burn')
        me = player(structures=structures, bowls=(0, bowl2, 0))
        me['resources']['power']['gaia_forming'] = gaia_forming
        return scores, ir.gaia_fill_scores(snap(actions, me=me), scores, me)

    def test_gaia_fill(self):
        scores, out = self._fill(3, 2)
        self.assertEqual(max(range(2), key=lambda i: out[i][0]), 0)
        self.assertFalse(blocked(out[0]))
        self.assertEqual(out[1], scores[1])

    def test_gaia_fill_unchanged(self):
        scores, out = self._fill(2, 2)                       # need 2, bowl II 2 < 4
        self.assertIs(out, scores)
        scores, out = self._fill(3, 2, structures=('Mine',))  # no institute
        self.assertIs(out, scores)
        scores, out = self._fill(3, 2, best_pass=False)       # best is not Pass
        self.assertIs(out, scores)

    def test_switch_entry(self):
        entry = tp.SWITCHES['itars_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E668', True))
        self.assertFalse(self.saved.get('itars_rules'))


if __name__ == '__main__':
    unittest.main()
