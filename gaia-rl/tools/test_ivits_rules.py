"""ivits_rules (E674): the Ivits rules as bans and orders; off in the base, Ivits only."""
import unittest
from unittest import mock

import ivits_rules as ir
import teacher_patches as tp
from current_actions.conservation import blocked

PLAIN = {'condition': 'BuildMine'}


def player(faction='Ivits', structures=('Mine', 'Mine'), science=0, economy=0, ai=0, gaia=0, navigation=0,
           tokens=(), tiles=()):
    return {'faction': faction, 'player_id': 0, 'booster': None,
            'research_tracks': {'navigation': navigation, 'gaia': gaia, 'ai': ai, 'terraforming': 0,
                                'economy': economy, 'science': science},
            'structures': [{'kind': k, 'hex': f'{n},0'} for n, k in enumerate(structures)],
            'tech_tiles': list(tiles), 'covered_tech_tiles': [], 'advanced_tech_tiles': [],
            'federation_tokens': list(tokens),
            'passed': False, 'explored_ships': [], 'gaiaformers_total': 0, 'gaiaformers_deployed': 0,
            'gaiaformers_in_gaia_area': 0,
            'resources': {'power': {'bowl1': 5, 'bowl2': 4, 'bowl3': 0}, 'qic': 1, 'credits': 10, 'ore': 4,
                          'knowledge': 4, 'spent_gaia_formers': 0}}


def planet(kind, owner=None):
    return {'planet': {'planet_type': kind, 'owner': owner, 'is_gaia_formed': False}, 'structures': []}


def snap(actions, me=None, rnd=2, hexes=None, used=(), fed_over_science=False, rival='Terrans'):
    advanced = [11, 12, 19, 5, 16, 1]
    if fed_over_science:
        advanced[5] = 11
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [me or player(), player(rival)],
             'board': {'hexes': hexes or {}, 'spaceship_tiles': {}}, 'round_tiles': [PLAIN] * 3,
             'final_scoring_tiles': [], 'used_power_actions': list(used),
             'research_board': {'advanced_tech_tiles': advanced,
                                'tech_tile_slots': [5, 6, 7, 9, 2, 3, 4, 8, 10]}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7,
            'candidates': [{'action': a} for a in actions]}


def upgrade(to, tile=None, advanced=None):
    action = {'type': 'Upgrade', 'coord': '1,0', 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Standard', 'tile': tile, 'advance_track': 'Economy'}
    if advanced is not None:
        action['tech_tile_choice'] = {'kind': 'Advanced', 'track': advanced}
    return action


ACADEMY = {'Academy': 'Science'}


def values(scores):
    return [s[0] for s in scores]


class IvitsRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['ivits_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(ir.ours(snapshot))
        self.assertIsNone(ir.ours(snap([], me=player('Terrans'))))
        tp._guide['ivits_rules'] = False
        self.assertIsNone(ir.ours(snapshot))

    # D-3 openings
    def test_openings_without_the_mineless_one(self):
        snapshot = snap([], rnd=1)
        self.assertEqual(tp._guide_opening_labels('Ivits', snapshot), ('1PI+1RL+1M', '1PI+1RL+2M'))
        tp._guide['ivits_rules'] = False
        self.assertEqual(tp._guide_opening_labels('Ivits', snapshot), tp.UIQOO_OPENINGS['Ivits'])
        self.assertIn('1PI+1RL', tp.UIQOO_OPENINGS['Ivits'])
        tp._guide['ivits_rules'] = True
        self.assertNotEqual(tp._guide_opening_labels('Terrans', snapshot), ir.OPENINGS)

    # D-1 Navigation cap 0 and no Navigation 2 from the prune
    def test_navigation_cap_and_prune(self):
        me = player()
        state = snap([], me=me)['state']
        self.assertEqual(tp._track_caps(me, state=state)['navigation'], 0)
        self.assertEqual(tp._track_caps(me)['navigation'], 0)
        self.assertNotIn('navigation', tp.prune_tracks(me, state, 0))
        self.assertEqual(tp.prune_tracks(me, state, 0), {'science', 'economy'})
        tp._guide['ivits_rules'] = False
        self.assertEqual(tp._track_caps(me, state=state)['navigation'], 2)
        self.assertIn('navigation', tp.prune_tracks(me, state, 0))
        tp._guide['ivits_rules'] = True
        other = player('Terrans')
        with_on = tp.prune_tracks(other, snap([], me=other)['state'], 0)
        tp._guide['ivits_rules'] = False
        self.assertEqual(with_on, tp.prune_tracks(other, snap([], me=other)['state'], 0))

    # D-4 the Gaia cap
    def test_gaia_cap_lifted_by_condition(self):
        hexes = {c: planet('Transdim') for c in ('2,0', '3,0', '2,1')}
        far = {**hexes, '2,1': planet('Transdim')}
        far['2,1'] = planet('Oxide')
        me = player()
        free = snap([], me=me, hexes=hexes, rival='Nevlas')['state']
        self.assertTrue(ir.gaia_open(free, me))
        self.assertNotIn('gaia', tp._track_caps(me, state=free))
        rival = snap([], me=me, hexes=hexes)['state']                     # Terrans at the table
        self.assertFalse(ir.gaia_open(rival, me))
        self.assertEqual(tp._track_caps(me, state=rival)['gaia'], 1)
        few = snap([], me=me, hexes=far, rival='Nevlas')['state']
        self.assertFalse(ir.gaia_open(few, me))
        self.assertEqual(tp._track_caps(me, state=few)['gaia'], 1)
        tp._guide['ivits_rules'] = False
        self.assertEqual(tp._track_caps(me, state=free)['gaia'], 1)

    # A-2 guide tracks
    def test_guide_tracks(self):
        late = snap([], rnd=3)['state']
        self.assertEqual(ir.guide_tracks(player()), ('science', 'economy', 'ai'))
        self.assertEqual(ir.guide_tracks(player(science=5)), ('terraforming', 'economy', 'ai'))
        self.assertEqual(ir.guide_tracks(player(), late), ('gaia', 'science', 'economy', 'ai'))
        self.assertEqual(ir.guide_tracks(player(gaia=1), late), ('science', 'economy', 'ai'))
        self.assertEqual(ir.guide_tracks(player(), snap([], rnd=2)['state']), ('science', 'economy', 'ai'))
        self.assertEqual(tp._faction_tracks(player()), ('science', 'economy', 'ai'))
        tp._guide['ivits_rules'] = False
        self.assertEqual(tp._faction_tracks(player()), tp.FACTION_TRACKS['Ivits'])
        tp._guide['ivits_rules'] = True
        self.assertEqual(tp._faction_tracks(player('Terrans')), tp.FACTION_TRACKS['Terrans'])

    def test_gaia_stays_planned_past_one_when_the_cap_is_lifted(self):
        hexes = {c: planet('Transdim') for c in ('2,0', '3,0', '2,1')}
        me = player(gaia=1)
        free = snap([], me=me, hexes=hexes, rival='Nevlas', rnd=3)['state']
        self.assertIn('gaia', ir.guide_tracks(me, free))
        self.assertIn('gaia', tp.prune_tracks(me, free, 0))
        self.assertNotIn('gaia', ir.guide_tracks(player(gaia=5), free))
        shut = snap([], me=me, hexes=hexes, rnd=3)['state']                # Terrans at the table: cap stays
        self.assertNotIn('gaia', ir.guide_tracks(me, shut))

    def test_prune_tracks_follow_the_guide(self):
        top = player(science=5)
        state = snap([], me=top, rnd=3)['state']
        self.assertEqual(tp.prune_tracks(top, state, 0), {'gaia', 'terraforming'})
        late = player()
        self.assertEqual(tp.prune_tracks(late, snap([], me=late, rnd=3)['state'], 0), {'gaia', 'science'})

    def test_plan_tracks_hook(self):
        me = player()
        state = snap([], me=me, rnd=3)['state']
        with mock.patch.object(tp, '_part', return_value=False):
            plan = tp._plan_tracks(state, 0)
            self.assertEqual(plan[:2], [('economy', 2), ('ai', 1)])
            self.assertIn('gaia', [t for t, _ in plan])
            self.assertNotIn('navigation', [t for t, _ in plan])
            tp._guide['ivits_rules'] = False
            self.assertEqual(tp._plan_tracks(state, 0)[0], ('economy', 2))
            self.assertNotIn(('ai', 1), tp._plan_tracks(state, 0)[:2])

    # A-3 AI one step a round
    def test_ai_steps(self):
        steps = [('economy', 2)]
        self.assertEqual(ir.track_steps(snap([], rnd=1)['state'], player(), steps), steps)
        self.assertEqual(ir.track_steps(snap([], rnd=2)['state'], player(), steps), [('economy', 2), ('ai', 1)])
        self.assertEqual(ir.track_steps(snap([], rnd=3)['state'], player(ai=1), steps), [('economy', 2), ('ai', 2)])
        self.assertEqual(ir.track_steps(snap([], rnd=4)['state'], player(ai=3), steps), steps)
        self.assertEqual(ir.track_steps(snap([], rnd=2)['state'], player(), [('ai', 3)]), [('ai', 3)])

    def test_track_step_targets_hook(self):
        state = snap([], rnd=2)['state']
        with mock.patch.object(tp, '_part', return_value=True):
            self.assertIn('ArtificialIntelligence', tp.track_step_targets(state, 0))
            first = snap([], rnd=1)['state']
            self.assertNotIn('ArtificialIntelligence', tp.track_step_targets(first, 0))
            tp._guide['ivits_rules'] = False
            self.assertNotIn('ArtificialIntelligence', tp.track_step_targets(state, 0))
            tp._guide['ivits_rules'] = True
            terrans = snap([], me=player('Terrans'), rnd=2)['state']
            self.assertNotIn('ArtificialIntelligence', tp.track_step_targets(terrans, 0))

    # D-2 standard tiles
    def test_tile_preference(self):
        actions = [upgrade('ResearchLab', 9), upgrade('ResearchLab', 10), upgrade('ResearchLab', 4),
                   upgrade('ResearchLab', 3)]
        scores = [(9.0, 'nine'), (4.0, 'ten'), (2.0, 'four'), (3.0, 'three')]
        with mock.patch.object(tp, '_part', return_value=True):
            out = tp.tile_prefs_scores(None, snap(actions, rnd=1), scores)
            self.assertEqual(values(out)[2], 9.0)
            only = [(9.0, 'nine'), (4.0, 'ten'), (3.0, 'three')]
            out = tp.tile_prefs_scores(None, snap([actions[0], actions[1], actions[3]], rnd=1), only)
            self.assertEqual(values(out)[2], 9.0)
            tp._guide['ivits_rules'] = False
            out = tp.tile_prefs_scores(None, snap(actions, rnd=1), scores)
            self.assertEqual(values(out)[1], 9.0)

    def test_prune_good_tiles(self):
        me = player()
        state = snap([], me=me)['state']
        classes = {t: tp._tile_class(state, me, t) for t in (3, 2, 5, 6, 10, 4, 9)}
        self.assertEqual(set(classes.values()), {'good'})
        tp._guide['ivits_rules'] = False
        self.assertEqual(tp._tile_class(state, me, 3), 'ok')
        self.assertEqual(tp._tile_class(state, me, 9), 'later')
        tp._guide['ivits_rules'] = True
        other = player('Terrans')
        with_on = tp._tile_class(snap([], me=other)['state'], other, 3)
        tp._guide['ivits_rules'] = False
        self.assertEqual(with_on, tp._tile_class(snap([], me=other)['state'], other, 3))

    # A-1 no burn in round 1 before the first power action
    def test_burn_banned_in_round_one(self):
        actions = [{'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}, {'type': 'Pass', 'booster_id': 1},
                   {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': 1}]
        scores = [(9.0, 'b'), (8.0, 'p'), (7.0, 'c')]
        out = ir.burn_scores(snap(actions, rnd=1), scores)
        self.assertEqual([blocked(s) for s in out], [True, False, False])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'ivits_rules')
        again = ir.burn_scores(snap(actions, rnd=1, used=[3]), scores)      # key missing (old engine): still banned
        self.assertEqual([blocked(s) for s in again], [True, False, False])
        zero = snap(actions, rnd=1)
        zero['state']['players'][0]['power_actions_this_round'] = 0
        self.assertEqual([blocked(s) for s in ir.burn_scores(zero, scores)], [True, False, False])
        taken = snap(actions, rnd=1)
        taken['state']['players'][0]['power_actions_this_round'] = 1
        self.assertIs(ir.burn_scores(taken, scores), scores)
        self.assertIs(ir.burn_scores(snap(actions, rnd=2), scores), scores)
        setup = snap(actions, rnd=1)
        setup['state']['phase'] = {'SetupPlacement': {}}
        self.assertIs(ir.burn_scores(setup, scores), scores)
        alone = [(1.0, 'b')]
        self.assertIs(ir.burn_scores(snap(actions[:1], rnd=1), alone), alone)          # never empties the menu

    # A-6 the power-4 tile
    def test_power_four_tile(self):
        actions = [upgrade('ResearchLab', 6), upgrade('ResearchLab', 4)]
        scores = [(9.0, 'six'), (2.0, 'four')]
        out = ir.standard_tile_scores(snap(actions, rnd=1), scores, player())
        self.assertEqual(values(out), [2.0, 9.0])
        self.assertIs(ir.standard_tile_scores(snap(actions, rnd=2), scores, player()), scores)
        self.assertIs(ir.standard_tile_scores(snap(actions, rnd=1), scores, player(tiles=(4,))), scores)
        academy = [upgrade(ACADEMY, 4), upgrade(ACADEMY, 6)]
        back = [(9.0, 'four'), (2.0, 'six')]
        second = player(structures=('Academy', 'Mine'))
        out = ir.standard_tile_scores(snap(academy, rnd=3), back, second)
        self.assertEqual(values(out), [2.0, 9.0])
        self.assertIs(ir.standard_tile_scores(snap(academy, rnd=3), back, player()), back)

    # A-5 the academy with the federation tile
    def test_academy_with_federation_tile(self):
        actions = [{'type': 'Pass', 'booster_id': 1}, upgrade('ResearchLab', 4), upgrade(ACADEMY, advanced='Science'),
                   upgrade(ACADEMY, advanced='Economy')]
        scores = [(9.0, 'pass'), (5.0, 'lab'), (2.0, 'academy'), (1.0, 'other')]
        me = player(structures=('ResearchLab', 'Mine'), tokens=('fed',))
        out = ir.academy_fed_scores(snap(actions, me=me, rnd=3, fed_over_science=True), scores, me)
        self.assertEqual(values(out), [2.0, 5.0, 9.0, 1.0])
        self.assertIs(ir.academy_fed_scores(snap(actions, me=me, rnd=3), scores, me), scores)
        no_token = player(structures=('ResearchLab', 'Mine'))
        self.assertIs(ir.academy_fed_scores(snap(actions, me=no_token, rnd=3, fed_over_science=True), scores, no_token), scores)
        no_lab = player(structures=('Mine', 'Mine'), tokens=('fed',))
        self.assertIs(ir.academy_fed_scores(snap(actions, me=no_lab, rnd=3, fed_over_science=True), scores, no_lab), scores)
        early = snap(actions, me=me, rnd=2, fed_over_science=True)
        self.assertIs(ir.academy_fed_scores(early, scores, me), scores)
        early['state']['players'][1]['passed'] = True
        self.assertEqual(values(ir.academy_fed_scores(early, scores, me)), [2.0, 5.0, 9.0, 1.0])
        self.assertIs(ir.academy_fed_scores(snap(actions, me=me, rnd=1, fed_over_science=True), scores, me), scores)

    def test_scores_adjust_off_and_other_faction(self):
        actions = [{'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}, {'type': 'Pass', 'booster_id': 1}]
        scores = [(9.0, 'b'), (8.0, 'p')]
        snapshot = snap(actions, rnd=1)
        self.assertTrue(blocked(ir.scores_adjust(None, snapshot, scores)[0]))
        tp._guide['ivits_rules'] = False
        self.assertIs(ir.scores_adjust(None, snapshot, scores), scores)
        tp._guide['ivits_rules'] = True
        self.assertIs(ir.scores_adjust(None, snap(actions, me=player('Terrans'), rnd=1), scores), scores)

    def test_cut_bad_unchanged(self):
        me = player()
        state = snap([], me=me)['state']
        action = {'type': 'ResearchAdvance', 'tech_tile_choice': {'kind': 'Advanced', 'track': 'GaiaProject'}}
        on = tp._bad_advanced(state, me, action)
        tp._guide['ivits_rules'] = False
        self.assertEqual(on, tp._bad_advanced(state, me, action))

    def test_switch_entry(self):
        entry = tp.SWITCHES['ivits_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E674', True))
        self.assertTrue(entry['what'].endswith('advanced tile order not coded'))


if __name__ == '__main__':
    unittest.main()
