"""geodens_rules (E673): the Geodens rules as bans and orders; off in the base, Geodens only."""
import unittest
from types import SimpleNamespace
from unittest import mock

import geodens_rules as gr
import teacher_patches as tp
from current_actions.conservation import blocked

FINAL_TYPES = [{'condition': 'MostPlanetTypes'}]
BIG = {'condition': 'UpgradeLargeBuilding'}
PLAIN = {'condition': 'BuildMine'}


def player(faction='Geodens', structures=('Mine', 'Mine'), terraforming=0, navigation=0):
    return {'faction': faction, 'player_id': 0, 'booster': None,
            'research_tracks': {'navigation': navigation, 'gaia': 0, 'ai': 0, 'terraforming': terraforming,
                                'economy': 0, 'science': 0},
            'structures': [{'kind': k, 'hex': f'{n},0'} for n, k in enumerate(structures)],
            'tech_tiles': [], 'covered_tech_tiles': [], 'advanced_tech_tiles': [], 'federation_tokens': [],
            'passed': False, 'explored_ships': [], 'gaiaformers_total': 0, 'gaiaformers_deployed': 0,
            'gaiaformers_in_gaia_area': 0,
            'resources': {'power': {'bowl1': 5, 'bowl2': 4, 'bowl3': 0}, 'qic': 1, 'credits': 10, 'ore': 4,
                          'knowledge': 4, 'spent_gaia_formers': 0}}


def planet(kind, owner=None, gaia_formed=False):
    return {'planet': {'planet_type': kind, 'owner': owner, 'is_gaia_formed': gaia_formed}, 'structures': []}


def snap(actions, me=None, rnd=2, round_tiles=None, hexes=None, final=None):
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [me or player(), player('Terrans')],
             'board': {'hexes': hexes or {}, 'spaceship_tiles': {}}, 'round_tiles': round_tiles or [],
             'final_scoring_tiles': final or [], 'used_power_actions': [],
             'research_board': {'advanced_tech_tiles': [11, 12, 19, 5, 16, 1],
                                'tech_tile_slots': [5, 6, 7, 9, 2, 3, 4, 8, 10]}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7,
            'candidates': [{'action': a} for a in actions]}


def upgrade(to, tile=None):
    action = {'type': 'Upgrade', 'coord': '1,0', 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Standard', 'tile': tile, 'advance_track': 'Economy'}
    return action


def values(scores):
    return [s[0] for s in scores]


class GeodensRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['geodens_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(gr.ours(snapshot))
        self.assertIsNone(gr.ours(snap([], me=player('Terrans'))))
        tp._guide['geodens_rules'] = False
        self.assertIsNone(gr.ours(snapshot))

    # D-1 openings
    def test_openings(self):
        snapshot = snap([], rnd=1)
        self.assertEqual(tp._guide_opening_labels('Geodens', snapshot), ('1AC+2M', '1RL+1TS+2M', '1PI+1TS+2M'))
        tp._guide['geodens_rules'] = False
        self.assertIn(tp._guide_opening_labels('Geodens', snapshot), (tp.RESOLVED_OPENINGS['Geodens'],
                                                                      tp.UIQOO_OPENINGS['Geodens']))
        self.assertEqual(tp.UIQOO_OPENINGS['Geodens'], gr.OPENINGS)
        tp._guide['geodens_rules'] = True
        self.assertNotEqual(tp._guide_opening_labels('Terrans', snapshot), gr.OPENINGS)

    # D-2 boosters
    def test_booster_pref(self):
        self.assertEqual(gr.booster_pref(12, 1.0), -1.0)
        self.assertEqual(gr.booster_pref(8, 0.0), 1.0)
        self.assertEqual(gr.booster_pref(4, 1.5), 1.5)
        snapshot = snap([], rnd=1)
        on12, on8, on4 = (tp.booster_tier_value(snapshot, b) for b in (12, 8, 4))
        tp._guide['geodens_rules'] = False
        self.assertAlmostEqual(on12 - tp.booster_tier_value(snapshot, 12), -2.0)
        self.assertAlmostEqual(on8 - tp.booster_tier_value(snapshot, 8), 1.0)
        self.assertEqual(on4, tp.booster_tier_value(snapshot, 4))
        tp._guide['geodens_rules'] = True
        terrans = snap([], me=player('Terrans'), rnd=1)
        with_on = tp.booster_tier_value(terrans, 12)
        tp._guide['geodens_rules'] = False
        self.assertEqual(with_on, tp.booster_tier_value(terrans, 12))

    # D-3 track targets from the institute
    def test_menu_steps_wait_for_institute(self):
        steps = [('terraforming', 3), ('navigation', 2)]
        self.assertEqual(gr.menu_steps(player(), steps), [])
        self.assertEqual(gr.menu_steps(player(structures=('PlanetaryInstitute', 'Mine')), steps), steps)
        state = snap([], rnd=4)['state']
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertEqual(tp._menu_track_steps(state, 0, []), [] if tp.LAND_ROUNDS and 4 not in tp.LAND_ROUNDS
                             else tp._menu_track_steps(state, 0, []))
            self.assertNotIn(('terraforming', 3), tp._menu_track_steps(state, 0, []))
            tp._guide['geodens_rules'] = False
            self.assertEqual(tp._menu_track_steps(state, 0, []), [('terraforming', 3), ('navigation', 2)])
            tp._guide['geodens_rules'] = True
            council = snap([], me=player(structures=('PlanetaryInstitute', 'Mine')), rnd=4)['state']
            self.assertEqual(tp._menu_track_steps(council, 0, []), [('terraforming', 3), ('navigation', 2)])
            terrans = snap([], me=player('Terrans'), rnd=4)['state']
            self.assertNotIn(('terraforming', 3), tp._menu_track_steps(terrans, 0, []))

    def test_r1_goals_keep_late_research_before_institute(self):
        goals = [SimpleNamespace(name='Geodens-Terraforming-3'), SimpleNamespace(name='Geodens-Navigation-2'),
                 SimpleNamespace(name='colony'), SimpleNamespace(name='other')]
        names = lambda out: [g.name for g in out]
        saved = (tp._guide.get('plan_menu'),)
        tp._guide['plan_menu'] = True
        try:
            with mock.patch.object(tp, '_part', return_value=True), \
                    mock.patch.object(tp, '_target_coord', side_effect=lambda g: g.name == 'colony'):
                no_pi = snap([], me=player(structures=('Mine', 'Mine')), rnd=2)
                self.assertEqual(names(tp.geodens_r1_goals(no_pi, goals)),
                                 ['colony', 'Geodens-Terraforming-3', 'Geodens-Navigation-2', 'other'])
                pi = snap([], me=player(structures=('PlanetaryInstitute', 'Mine')), rnd=2)
                self.assertEqual(names(tp.geodens_r1_goals(pi, goals)), names(goals))
                tp._guide['geodens_rules'] = False
                self.assertEqual(names(tp.geodens_r1_goals(no_pi, goals)), names(goals))
        finally:
            tp._guide['plan_menu'] = saved[0]

    # A-2 / A-5 track plan order
    def test_track_steps_order(self):
        council = player(structures=('PlanetaryInstitute', 'Mine'))
        other = [('economy', 2)]
        self.assertEqual(gr.track_steps(snap([])['state'], player(), other), other)
        state = snap([])['state']
        self.assertEqual(gr.track_steps(state, council, other), [('economy', 2), ('terraforming', 3), ('navigation', 2)])
        final = snap([], final=FINAL_TYPES)['state']
        self.assertEqual(gr.track_steps(final, council, other), [('terraforming', 3), ('navigation', 2), ('economy', 2)])
        done = player(structures=('PlanetaryInstitute', 'Mine'), terraforming=3)
        self.assertEqual(gr.track_steps(final, done, other), [('navigation', 2), ('economy', 2)])

    def test_plan_tracks_hook(self):
        me = player(structures=('PlanetaryInstitute', 'Mine'))
        final = snap([], me=me, final=FINAL_TYPES)['state']
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertEqual(tp._plan_tracks(final, 0)[:2], [('terraforming', 3), ('navigation', 2)])
            tp._guide['geodens_rules'] = False
            self.assertNotEqual(tp._plan_tracks(final, 0)[:2], [('terraforming', 3), ('navigation', 2)])
            tp._guide['geodens_rules'] = True
            terrans = snap([], me=player('Terrans', structures=('PlanetaryInstitute', 'Mine')), final=FINAL_TYPES)['state']
            self.assertNotIn(('terraforming', 3), tp._plan_tracks(terrans, 0)[:1])

    # D-4 the knowledge-per-type tile late
    def test_tile_nine_late_from_round_six(self):
        me = player()
        classes = lambda rnd: tp._tile_class(snap([], me=me, rnd=rnd)['state'], me, 9)
        self.assertEqual([classes(r) for r in (4, 5, 6)], ['later', 'later', 'good'])
        tp._guide['geodens_rules'] = False
        self.assertEqual([classes(r) for r in (3, 4)], ['later', 'good'])

    def test_tile_prefs_late_from_round_six(self):
        actions = [upgrade('ResearchLab', 9), upgrade('ResearchLab', 10)]
        scores = [(9.0, 'nine'), (2.0, 'ten')]
        with mock.patch.object(tp, '_part', return_value=True):
            self.assertEqual(values(tp.tile_prefs_scores(None, snap(actions, rnd=5), scores)), [2.0, 9.0])
            self.assertIs(tp.tile_prefs_scores(None, snap(actions, rnd=6), scores), scores)
            tp._guide['geodens_rules'] = False
            self.assertIs(tp.tile_prefs_scores(None, snap(actions, rnd=5), scores), scores)

    # A-1 pass booster
    def test_pass_booster_leads_from_round_two(self):
        actions = [{'type': 'Pass', 'booster_id': b} for b in (5, 3, 11)]
        scores = [(9.0, 'a'), (2.0, 'b'), (8.0, 'c')]
        me = player()
        out = gr.pass_scores(snap(actions, rnd=2), scores, me)
        self.assertEqual(values(out), [2.0, 9.0, 8.0])
        self.assertIs(gr.pass_scores(snap(actions, rnd=1), scores, me), scores)
        front = [(1.0, 'a'), (9.0, 'b'), (2.0, 'c')]
        self.assertIs(gr.pass_scores(snap(actions, rnd=3), front, me), front)
        none = [{'type': 'Pass', 'booster_id': b} for b in (5, 11)]
        two = [(9.0, 'a'), (2.0, 'b')]
        self.assertIs(gr.pass_scores(snap(none, rnd=3), two, me), two)

    # A-4 no new planet type before the institute
    def test_new_type_mine_banned_before_institute(self):
        hexes = {'0,0': planet('Oxide', owner=0), '5,5': planet('Oxide'), '6,5': planet('Ice'),
                 '7,5': planet('Transdim', gaia_formed=True)}
        actions = [{'type': 'Build', 'coord': c} for c in ('5,5', '6,5', '7,5')] + [{'type': 'Pass'}]
        scores = [(9.0, 'a'), (8.0, 'b'), (7.0, 'c'), (1.0, 'p')]
        out = gr.new_type_scores(snap(actions, rnd=2, hexes=hexes), scores, player())
        self.assertEqual([blocked(s) for s in out], [False, True, True, False])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'geodens_rules')
        round_one = gr.new_type_scores(snap(actions, rnd=1, hexes=hexes), scores, player())
        self.assertEqual([blocked(s) for s in round_one], [False, True, True, False])
        shapes = [{'type': 'PowerAction', 'id': 6, 'coord': '6,5'}, {'type': 'PowerAction', 'id': 2, 'coord': '5,5'},
                  {'type': 'PowerAction', 'id': 1, 'coord': None}, {'type': 'RoundBoosterTerraformBuild', 'coord': '6,5'},
                  {'type': 'RoundBoosterRangeBuild', 'coord': '6,5'}, {'type': 'SpaceshipCreditTerraform', 'coord': '6,5'}]
        out = gr.new_type_scores(snap(shapes, rnd=3, hexes=hexes), [(9.0, str(n)) for n in range(6)], player())
        self.assertEqual([blocked(s) for s in out], [True, False, False, True, True, True])
        setup = snap(actions, rnd=1, hexes=hexes)
        setup['state']['phase'] = {'SetupPlacement': {}}
        self.assertIs(gr.new_type_scores(setup, scores, player()), scores)
        council = player(structures=('PlanetaryInstitute', 'Mine'))
        self.assertIs(gr.new_type_scores(snap(actions, rnd=2, hexes=hexes), scores, council), scores)

    # E779 Gaia mine and no pass before a home-type / Gaia mine
    def test_gaia_and_idle_mine_helpers(self):
        self.assertTrue(gr.gaia_mine_ok('Gaia', 0))
        self.assertTrue(gr.gaia_mine_ok('Gaia', 1))
        self.assertFalse(gr.gaia_mine_ok('Gaia', 2))
        self.assertFalse(gr.gaia_mine_ok('Gaia', None))
        self.assertFalse(gr.gaia_mine_ok('Ice', 0))
        owned = {'Oxide'}
        self.assertTrue(gr.idle_mine_ok('Oxide', owned, 0))
        self.assertFalse(gr.idle_mine_ok('Oxide', owned, 1))
        self.assertTrue(gr.idle_mine_ok('Gaia', owned, 1))
        self.assertFalse(gr.idle_mine_ok('Gaia', owned, 2))
        self.assertFalse(gr.idle_mine_ok('Ice', owned, 0))
        self.assertFalse(gr.idle_mine_ok('Oxide', owned, None))

    def test_gaia_mine_not_new_type_with_env(self):
        hexes = {'0,0': planet('Oxide', owner=0), '7,5': planet('Transdim', gaia_formed=True)}
        actions = [{'type': 'Build', 'coord': '7,5'}, {'type': 'Pass'}]
        scores = [(9.0, 'a'), (1.0, 'p')]
        with mock.patch.object(gr, '_qic_spent', return_value=1):
            out = gr.new_type_scores(snap(actions, rnd=2, hexes=hexes), scores, player(), object())
        self.assertFalse(blocked(out[0]))
        with mock.patch.object(gr, '_qic_spent', return_value=2):
            out = gr.new_type_scores(snap(actions, rnd=2, hexes=hexes), scores, player(), object())
        self.assertTrue(blocked(out[0]))

    def test_no_pass_while_open_mine(self):
        hexes = {'0,0': planet('Oxide', owner=0), '5,5': planet('Oxide'), '7,5': planet('Transdim', gaia_formed=True)}
        actions = [{'type': 'Build', 'coord': '5,5'}, {'type': 'Pass'}]
        scores = [(9.0, 'a'), (1.0, 'p')]
        with mock.patch.object(gr, '_qic_spent', return_value=0):
            out = gr.mine_before_pass_scores(object(), snap(actions, rnd=2, hexes=hexes), scores, player())
            self.assertEqual([blocked(s) for s in out], [False, True])
            late = gr.mine_before_pass_scores(object(), snap(actions, rnd=6, hexes=hexes), scores, player())
            self.assertIs(late, scores)
        self.assertIs(gr.mine_before_pass_scores(None, snap(actions, rnd=2, hexes=hexes), scores, player()), scores)
        with mock.patch.object(gr, '_qic_spent', return_value=1):
            self.assertIs(gr.mine_before_pass_scores(object(), snap(actions, rnd=2, hexes=hexes), scores, player()), scores)

    # A-6 institute round
    def test_institute_due_by_round_tiles(self):
        academy, lab = player(structures=('Academy', 'Mine')), player(structures=('ResearchLab', 'TradingStation'))
        plain = snap([], round_tiles=[PLAIN, PLAIN, PLAIN])['state']
        self.assertEqual(gr.institute_due(plain, academy), ('PlanetaryInstitute', 3))
        self.assertEqual(gr.institute_due(plain, lab), ('PlanetaryInstitute', 2))
        self.assertIsNone(gr.institute_due(plain, player()))
        for tiles in ([BIG, PLAIN, PLAIN], [PLAIN, BIG, PLAIN]):
            self.assertEqual(gr.institute_due(snap([], round_tiles=tiles)['state'], academy), ('PlanetaryInstitute', 2))
        third = snap([], round_tiles=[PLAIN, PLAIN, BIG])['state']
        self.assertEqual(gr.institute_due(third, lab), ('PlanetaryInstitute', 3))

    def test_building_due_hook(self):
        actions = [upgrade('ResearchLab'), upgrade('PlanetaryInstitute')]
        scores = [(9.0, 'rl'), (2.0, 'pi')]
        me = player(structures=('Academy', 'Mine'))
        self.assertIs(tp.building_due_scores(None, snap(actions, me=me, rnd=2, round_tiles=[PLAIN] * 3), scores), scores)
        out = tp.building_due_scores(None, snap(actions, me=me, rnd=3, round_tiles=[PLAIN] * 3), scores)
        self.assertEqual(values(out), [2.0, 9.0])
        out = tp.building_due_scores(None, snap(actions, me=me, rnd=2, round_tiles=[BIG, PLAIN, PLAIN]), scores)
        self.assertEqual(values(out), [2.0, 9.0])
        tp._guide['geodens_rules'] = False
        self.assertIs(tp.building_due_scores(None, snap(actions, me=me, rnd=3, round_tiles=[PLAIN] * 3), scores), scores)
        tp._guide['geodens_rules'] = True
        terrans = player('Terrans', structures=('Academy', 'Mine'))
        self.assertIs(tp.building_due_scores(None, snap(actions, me=terrans, rnd=3, round_tiles=[PLAIN] * 3), scores), scores)

    def test_institute_banned_before_round_three_big_tile(self):
        actions = [upgrade('PlanetaryInstitute'), upgrade('ResearchLab')]
        scores = [(9.0, 'pi'), (2.0, 'rl')]
        tiles = [PLAIN, PLAIN, BIG]
        out = gr.institute_scores(snap(actions, rnd=2, round_tiles=tiles), scores, player())
        self.assertEqual([blocked(s) for s in out], [True, False])
        self.assertIs(gr.institute_scores(snap(actions, rnd=3, round_tiles=tiles), scores, player()), scores)
        self.assertIs(gr.institute_scores(snap(actions, rnd=2, round_tiles=[BIG, PLAIN, BIG]), scores, player()), scores)
        self.assertIs(gr.institute_scores(snap(actions, rnd=2, round_tiles=[PLAIN] * 3), scores, player()), scores)

    def test_scores_adjust_off_and_other_faction(self):
        actions = [upgrade('PlanetaryInstitute'), upgrade('ResearchLab')]
        scores = [(9.0, 'pi'), (2.0, 'rl')]
        snapshot = snap(actions, rnd=2, round_tiles=[PLAIN, PLAIN, BIG])
        self.assertTrue(blocked(gr.scores_adjust(None, snapshot, scores)[0]))
        tp._guide['geodens_rules'] = False
        self.assertIs(gr.scores_adjust(None, snapshot, scores), scores)
        tp._guide['geodens_rules'] = True
        other = snap(actions, me=player('Terrans'), rnd=2, round_tiles=[PLAIN, PLAIN, BIG])
        self.assertIs(gr.scores_adjust(None, other, scores), scores)

    def test_cut_bad_unchanged(self):
        me = player()
        state = snap([], me=me)['state']
        action = {'type': 'ResearchAdvance', 'tech_tile_choice': {'kind': 'Advanced', 'track': 'GaiaProject'}}
        on = tp._bad_advanced(state, me, action)
        tp._guide['geodens_rules'] = False
        self.assertEqual(on, tp._bad_advanced(state, me, action))

    def test_switch_entry(self):
        entry = tp.SWITCHES['geodens_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E673', True))
        self.assertTrue(entry['what'].endswith('advanced tile order not coded'))
        self.assertFalse(self.saved.get('geodens_rules'))


if __name__ == '__main__':
    unittest.main()
