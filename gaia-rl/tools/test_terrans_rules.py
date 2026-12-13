"""terrans_rules (E672): the Terrans rules as bans and orders; off in the base, Terrans only."""
import unittest
from unittest import mock

import teacher_patches as tp
import terrans_rules as kr
from current_actions.conservation import blocked

SLOTS = [5, 6, 7, 9, 2, 3, 4, 8, 10]            # TF, Nav, AI, Gaia, Eco, Sci column tiles, then 3 free
SLOTS_SCI10 = [5, 6, 7, 9, 2, 10, 4, 8, 3]      # the charge-4 tile under Science
BOARD = [11, 12, 19, 9, 16, 1]                  # advanced tile 9 under Gaia
BOARD_SCI9 = [11, 12, 19, 5, 16, 9]             # advanced tile 9 above Science


def player(faction='Terrans', structures=('Mine', 'Mine'), hexes=None, gaia=0, nav=0, bowls=(5, 4, 0), booster=None,
           formers=0, spent=0):
    hexes = hexes or [f'{n},0' for n in range(len(structures))]
    return {'faction': faction, 'player_id': 0, 'booster': booster,
            'research_tracks': {'navigation': nav, 'gaia': gaia, 'ai': 0, 'terraforming': 0, 'economy': 0,
                                'science': 0},
            'structures': [{'kind': k, 'hex': h} for k, h in zip(structures, hexes)],
            'tech_tiles': [], 'covered_tech_tiles': [], 'advanced_tech_tiles': [], 'federation_tokens': [],
            'passed': False, 'explored_ships': [], 'gaiaformers_total': formers, 'gaiaformers_deployed': 0,
            'gaiaformers_in_gaia_area': 0,
            'resources': {'power': dict(zip(('bowl1', 'bowl2', 'bowl3'), bowls)), 'qic': 1, 'credits': 10, 'ore': 4,
                          'knowledge': 4, 'spent_gaia_formers': spent}}


def planet(kind, owner=None, gaia_formed=False):
    return {'planet': {'planet_type': kind, 'owner': owner, 'is_gaia_formed': gaia_formed}, 'structures': []}


def snap(actions, me=None, rnd=2, slots=None, board=None, round_tiles=None, hexes=None, rival='Geodens'):
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [me or player(), player(rival, hexes=['9,9'])],
             'board': {'hexes': hexes or {}, 'spaceship_tiles': {}}, 'round_tiles': round_tiles or [],
             'final_scoring_tiles': [], 'used_power_actions': [],
             'research_board': {'advanced_tech_tiles': board or BOARD, 'tech_tile_slots': list(slots or SLOTS)}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7,
            'candidates': [{'action': a} for a in actions]}


def upgrade(to, tile=None, track='Economy'):
    action = {'type': 'Upgrade', 'coord': '1,0', 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Standard', 'tile': tile, 'advance_track': track}
    return action


def values(scores):
    return [s[0] for s in scores]


TWO_TRANSDIM = {'2,0': planet('Transdim'), '1,1': planet('Transdim')}
ONE_TRANSDIM = {'2,0': planet('Transdim'), '4,0': planet('Transdim')}      # '4,0': 3 from '1,0', beyond range 1
OTHERS = {'0,1': planet('Oxide'), '-1,1': planet('Ice'), '3,0': planet('Swamp'), '2,-1': planet('Volcanic')}


class TerransRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['terrans_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(kr.ours(snapshot))
        self.assertIsNone(kr.ours(snap([], me=player('Geodens'))))
        tp._guide['terrans_rules'] = False
        self.assertIsNone(kr.ours(snapshot))

    # D-1 openings
    def test_council_opening_condition(self):
        with mock.patch.object(tp, '_reach', return_value=1), mock.patch.object(tp, '_rival_near', return_value=True):
            good = snap([], rnd=1, hexes={**TWO_TRANSDIM, **OTHERS})
            self.assertEqual(kr.openings(good)[:2], kr.COUNCIL_OPENINGS)
            self.assertEqual(tp._guide_opening_labels('Terrans', good)[:2], kr.COUNCIL_OPENINGS)
            one = snap([], rnd=1, hexes={**ONE_TRANSDIM, **OTHERS})                # 1 near + 1 a QIC reaches
            self.assertEqual(kr.openings(one)[:2], kr.COUNCIL_OPENINGS)
            alone = snap([], rnd=1, hexes={'2,0': planet('Transdim'), **OTHERS})
            self.assertEqual(kr.openings(alone)[-2:], kr.COUNCIL_OPENINGS)
            poor = snap([], me=player(bowls=(4, 4, 0)), rnd=1, hexes={**TWO_TRANSDIM, **OTHERS})   # 8 + 3 < 12
            self.assertEqual(kr.openings(poor)[-2:], kr.COUNCIL_OPENINGS)
        with mock.patch.object(tp, '_reach', return_value=1), mock.patch.object(tp, '_rival_near', return_value=False):
            self.assertEqual(kr.openings(good)[-2:], kr.COUNCIL_OPENINGS)

    def test_lab_openings_by_planets_and_round_tile(self):
        with mock.patch.object(tp, '_reach', return_value=1), mock.patch.object(tp, '_rival_near', return_value=False):
            four = snap([], rnd=1, hexes={'2,0': planet('Oxide'), '0,1': planet('Ice'), '3,0': planet('Swamp'),
                                          '2,-1': planet('Volcanic')})
            self.assertEqual(kr.openings(four), (*kr.LAB_OPENINGS_FOUR, *kr.ACADEMY_OPENINGS, *kr.COUNCIL_OPENINGS))
            five = snap([], rnd=1, hexes={**OTHERS, '2,0': planet('Oxide')})
            self.assertEqual(kr.openings(five)[:2], kr.LAB_OPENINGS_FIVE)
            bad = snap([], rnd=1, hexes={'2,0': planet('Oxide'), '0,1': planet('Ice')})
            self.assertEqual(kr.openings(bad)[0], '1AC+1M')
            mine = snap([], rnd=1, hexes={'2,0': planet('Oxide')}, round_tiles=[{'condition': 'BuildMine'}])
            self.assertEqual(kr.openings(mine)[:2], kr.LAB_OPENINGS_FOUR)
            big = snap([], rnd=1, hexes={**OTHERS, '2,0': planet('Oxide')}, round_tiles=[{'condition': 'UpgradeLargeBuilding'}])
            self.assertEqual(kr.openings(big)[:2], ('1AC+1M', '1PI+1RL'))
            asteroid = snap([], rnd=1, hexes={'2,0': planet('Asteroid')})
            self.assertEqual(kr._planets_in_reach(asteroid['state'], 0, 3), [])

    def test_openings_off_and_other_faction(self):
        snapshot = snap([], rnd=1, hexes=TWO_TRANSDIM)
        tp._guide['terrans_rules'] = False
        self.assertNotEqual(tp._guide_opening_labels('Terrans', snapshot), kr.openings(snapshot))
        self.assertIn(tp._guide_opening_labels('Terrans', snapshot), (tp.RESOLVED_OPENINGS['Terrans'],
                      tp.UIQOO_OPENINGS['Terrans'], tp.TECH_FEDERATION_OPENINGS['Terrans']))
        tp._guide['terrans_rules'] = True
        self.assertEqual(tp._guide_opening_labels('Geodens', snapshot), tp.UIQOO_OPENINGS['Geodens'])

    # D-2 early Gaia research
    def test_early_gaia_released_on_council_start(self):
        with mock.patch.object(tp, '_part', return_value=True):
            labs = snap([], rnd=1)['state']
            self.assertTrue(tp._early_terrans_gaia(labs, 0))
            council = snap([], me=player(structures=('PlanetaryInstitute', 'Mine')), rnd=1)['state']
            self.assertFalse(tp._early_terrans_gaia(council, 0))
            tp._guide['terrans_rules'] = False
            self.assertTrue(tp._early_terrans_gaia(council, 0))

    # D-3 tracks, A-4 caps
    def test_guide_tracks_by_rival(self):
        self.assertEqual(kr.guide_tracks(snap([])['state'], player()), ('gaia', 'ai', 'navigation', 'economy'))
        self.assertEqual(kr.guide_tracks(None, player()), kr.TRACKS_NO_RIVAL)
        for rival in ('BalTaks', 'Gleens', 'Itars'):
            self.assertEqual(kr.guide_tracks(snap([], rival=rival)['state'], player()),
                             ('terraforming', 'ai', 'navigation', 'economy'))

    def test_science_condition(self):
        early = snap([], rnd=2, slots=SLOTS_SCI10)['state']
        self.assertEqual(kr.guide_tracks(early, player())[-1], 'science')
        late = snap([], rnd=4, slots=SLOTS_SCI10)['state']
        self.assertNotIn('science', kr.guide_tracks(late, player()))
        advanced = snap([], rnd=5, board=BOARD_SCI9)['state']
        self.assertEqual(kr.guide_tracks(advanced, player())[-1], 'science')
        rival = snap([], rnd=2, slots=SLOTS_SCI10, rival='Itars')['state']
        self.assertNotIn('science', kr.guide_tracks(rival, player()))

    def test_plan_tracks_prune_and_caps(self):
        me = player()
        state = snap([], me=me)['state']
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertEqual([t for t, _ in tp._plan_tracks(state, 0)], ['gaia', 'ai', 'navigation', 'economy'])
            self.assertEqual(tp._track_caps(me, state=state).get('terraforming'), 1)
            self.assertNotIn('gaia', tp._track_caps(me, state=state))
            self.assertEqual(tp.prune_tracks(me, state, 0), {'gaia', 'ai', 'navigation'})
            rival = snap([], me=me, rival='BalTaks')['state']
            self.assertEqual([t for t, _ in tp._plan_tracks(rival, 0)][0], 'terraforming')
            self.assertEqual(tp._track_caps(me, state=rival).get('gaia'), 1)
            self.assertNotIn('terraforming', tp._track_caps(me, state=rival))
            self.assertEqual(tp.prune_tracks(me, rival, 0), {'terraforming', 'ai', 'navigation'})
            tp._guide['terrans_rules'] = False
            self.assertEqual(tp.prune_tracks(me, state, 0), {'navigation', 'gaia'})
            self.assertNotEqual(tp._track_caps(me, state=state).get('terraforming'), 1)

    def test_caps_override_mj01_gaia_cap(self):
        caps = kr.track_caps(snap([])['state'], player(), {'gaia': 1, 'economy': 3})
        self.assertEqual(caps, {'economy': 3, 'terraforming': 1})

    # A-3 knowledge academy
    def test_knowledge_academy_only(self):
        actions = [upgrade({'Academy': 'Qic'}), upgrade({'Academy': 'Science'}), upgrade('ResearchLab')]
        scores = [(9.0, 'q'), (8.0, 's'), (7.0, 'r')]
        out = tp.academy_kind_scores(None, snap(actions), scores)
        self.assertEqual([blocked(s) for s in out], [True, False, False])
        tp._guide['terrans_rules'] = False
        self.assertEqual([blocked(s) for s in tp.academy_kind_scores(None, snap(actions), scores)], [False] * 3)

    # A-5 tiles
    def test_tile_classes(self):
        me = player()
        state = snap([], me=me)['state']
        self.assertEqual([tp._tile_class(state, me, t) for t in (10, 8, 3, 9)], ['good', 'good', 'good', 'later'])
        tp._guide['terrans_rules'] = False
        self.assertEqual([tp._tile_class(state, me, t) for t in (10, 8, 3, 9)], ['good', 'good', 'ok', 'later'])

    def test_tile_prefs_ten_over_nine(self):
        actions = [upgrade('ResearchLab', 9), upgrade('ResearchLab', 10)]
        scores = [(9.0, 'nine'), (2.0, 'ten')]
        snapshot = snap(actions)
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertEqual(values(tp.tile_prefs_scores(None, snapshot, scores)), [2.0, 9.0])
            tp._guide['terrans_rules'] = False
            self.assertIs(tp.tile_prefs_scores(None, snapshot, scores), scores)

    # cut_bad
    def test_cut_bad_releases_tile_nine(self):
        me = player()
        state = snap([], me=me)['state']
        action = {'type': 'ResearchAdvance', 'tech_tile_choice': {'kind': 'Advanced', 'track': 'GaiaProject'}}
        self.assertIs(tp._bad_advanced(state, me, action), False)
        other = {'type': 'ResearchAdvance', 'tech_tile_choice': {'kind': 'Advanced', 'track': 'Economy'}}
        self.assertIs(tp._bad_advanced(state, me, other), True)             # tile 16 stays cut
        board = snap([], me=me, board=[11, 12, 19, 12, 16, 1])['state']
        self.assertIs(tp._bad_advanced(board, me, action), True)           # a different bad tile stays cut
        tp._guide['terrans_rules'] = False
        self.assertIs(tp._bad_advanced(state, me, action), True)
        tp._guide['terrans_rules'] = True
        geodens = player('Geodens')
        self.assertIs(tp._bad_advanced(state, geodens, action), True)

    # D-4 booster preference
    def test_booster_pref(self):
        self.assertEqual(kr.booster_pref(2, -1.5), 0.0)
        self.assertEqual(kr.booster_pref(11, 1.5), 1.5)
        snapshot = snap([])
        base = tp.booster_tier_value(snapshot, 2)
        tp._guide['terrans_rules'] = False
        self.assertEqual(tp.booster_tier_value(snapshot, 2) + 1.5, base)
        self.assertEqual(tp.booster_tier_value(snapshot, 11), tp.booster_tier_value(snapshot, 11))

    # A-1 pass boosters
    def test_pass_boosters(self):
        actions = [{'type': 'Pass', 'booster_id': b} for b in (5, 3, 11)]
        scores = [(9.0, 'a'), (8.0, 'b'), (2.0, 'c')]
        me = player()
        self.assertEqual(values(kr.pass_scores(snap(actions), scores, me)), [2.0, 8.0, 9.0])
        council = player(structures=('PlanetaryInstitute', 'Mine'))
        self.assertEqual(values(kr.pass_scores(snap(actions), scores, council)), [2.0, 8.0, 9.0])
        pair = [{'type': 'Pass', 'booster_id': b} for b in (5, 3)]
        two = [(9.0, 'a'), (8.0, 'b')]
        self.assertIs(kr.pass_scores(snap(pair), two, me), two)                 # no council: 5 stays
        self.assertEqual(values(kr.pass_scores(snap(pair), two, council)), [8.0, 9.0])
        front = [(1.0, 'a'), (2.0, 'b'), (9.0, 'c')]
        self.assertIs(kr.pass_scores(snap(actions), front, council), front)

    # A-7 council
    def test_council_needs_a_former(self):
        actions = [upgrade('PlanetaryInstitute'), upgrade('ResearchLab')]
        scores = [(9.0, 'pi'), (2.0, 'rl')]
        out = kr.council_scores(snap(actions, rnd=2), scores, player())
        self.assertEqual([blocked(s) for s in out], [True, False])
        self.assertIs(kr.council_scores(snap(actions, rnd=1), scores, player()), scores)
        self.assertIs(kr.council_scores(snap(actions, rnd=2), scores, player(formers=1)), scores)
        spent = player(formers=1, spent=1)
        self.assertTrue(blocked(kr.council_scores(snap(actions, rnd=2), scores, spent)[0]))
        built = player(structures=('PlanetaryInstitute', 'Mine'))
        self.assertIs(kr.council_scores(snap(actions, rnd=2), scores, built), scores)

    # A-8 burns
    def test_burn_only_when_it_opens_a_move(self):
        actions = [{'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}, {'type': 'Pass'}]
        scores = [(9.0, 'burn'), (1.0, 'pass')]
        env = object()
        with mock.patch('nevlas_rules._with_conversions', return_value={'p': {'type': 'Pass'}}):
            with mock.patch('nevlas_rules._reachable', return_value={'p': {'type': 'Pass'}}):
                out = kr.burn_scores(env, snap(actions), scores)
                self.assertEqual([blocked(s) for s in out], [True, False])
                self.assertEqual(tp.SWITCH_HITS[-1][0], 'terrans_rules')
            with mock.patch('nevlas_rules._reachable', return_value={'p': {'type': 'Pass'}, 'b': {'type': 'Build'}}):
                self.assertIs(kr.burn_scores(env, snap(actions), scores), scores)
        self.assertIs(kr.burn_scores(None, snap(actions), scores), scores)

    # A-9 asteroid formers
    def test_asteroid_build_banned_through_round_four(self):
        hexes = {'5,5': planet('Asteroid'), '6,5': planet('Oxide'), '7,5': planet('Asteroid', gaia_formed=True)}
        actions = [{'type': 'Build', 'coord': c} for c in ('5,5', '6,5', '7,5')]
        scores = [(9.0, 'a'), (8.0, 'b'), (7.0, 'c')]
        out = kr.asteroid_scores(snap(actions, rnd=4, hexes=hexes), scores)
        self.assertEqual([blocked(s) for s in out], [True, False, False])
        self.assertIs(kr.asteroid_scores(snap(actions, rnd=5, hexes=hexes), scores), scores)

    def test_scores_adjust_off(self):
        actions = [upgrade('PlanetaryInstitute'), upgrade('ResearchLab')]
        scores = [(9.0, 'pi'), (2.0, 'rl')]
        snapshot = snap(actions, rnd=2)
        self.assertTrue(blocked(kr.scores_adjust(None, snapshot, scores)[0]))
        tp._guide['terrans_rules'] = False
        self.assertIs(kr.scores_adjust(None, snapshot, scores), scores)
        tp._guide['terrans_rules'] = True
        other = snap(actions, me=player('Geodens'), rnd=2)
        self.assertIs(kr.scores_adjust(None, other, scores), scores)

    def test_switch_entry(self):
        entry = tp.SWITCHES['terrans_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E672', True))
        self.assertTrue(entry['what'].endswith('advanced tile order not coded'))
        self.assertFalse(self.saved.get('terrans_rules'))


if __name__ == '__main__':
    unittest.main()
