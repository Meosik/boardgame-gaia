"""taklons_rules (E671): the Taklons rules as bans and orders; off in the base, Taklons only."""
import unittest
from unittest import mock

import teacher_patches as tp
import taklons_rules as kr
from current_actions.conservation import blocked

SLOTS = [5, 6, 7, 9, 2, 3, 4, 8, 10]            # TF, Nav, AI, Gaia, Eco, Sci column tiles, then 3 free
SLOTS_ECO10 = [5, 6, 7, 9, 10, 3, 4, 8, 2]      # the charge-4 tile under Economy
SLOTS_GAIA10 = [5, 6, 7, 10, 2, 3, 4, 8, 9]     # the charge-4 tile under Gaia
BOARD = [11, 12, 19, 9, 16, 1]
BOARD_MINE_ECO = [11, 12, 19, 9, 4, 1]          # advanced tile 4 on Economy


def player(faction='Taklons', structures=('Mine',), hexes=None, eco=0, sci=0, gaia=0, nav=0, bowls=(4, 4, 0),
           booster=None, formers=0, knowledge=4):
    hexes = hexes or [f'{n},0' for n in range(len(structures))]
    return {'faction': faction, 'player_id': 0, 'booster': booster,
            'research_tracks': {'navigation': nav, 'gaia': gaia, 'ai': 0, 'terraforming': 0, 'economy': eco,
                                'science': sci},
            'structures': [{'kind': k, 'hex': h} for k, h in zip(structures, hexes)],
            'tech_tiles': [], 'covered_tech_tiles': [], 'advanced_tech_tiles': [], 'federation_tokens': [],
            'passed': False, 'explored_ships': [], 'gaiaformers_total': formers, 'gaiaformers_deployed': 0,
            'gaiaformers_in_gaia_area': 0,
            'resources': {'power': dict(zip(('bowl1', 'bowl2', 'bowl3'), bowls)), 'qic': 1, 'credits': 10, 'ore': 4,
                          'knowledge': knowledge, 'spent_gaia_formers': 0}}


def snap(actions, me=None, rnd=2, slots=None, board=None, round_tiles=None, finals=None, hexes=None):
    rival = player('Geodens', hexes=['9,9'])
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [me or player(), rival],
             'board': {'hexes': hexes or {}, 'spaceship_tiles': {}}, 'round_tiles': round_tiles or [],
             'final_scoring_tiles': finals or [], 'used_power_actions': [],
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


class TaklonsRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['taklons_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(kr.ours(snapshot))
        self.assertIsNone(kr.ours(snap([], me=player('Geodens'))))
        tp._guide['taklons_rules'] = False
        self.assertIsNone(kr.ours(snapshot))

    # D-1 guide tracks
    def test_guide_tracks(self):
        me = player()
        self.assertEqual(tp._faction_tracks(me), ('economy', 'science', 'terraforming'))
        self.assertEqual(tp.prune_tracks(me, snap([], me=me)['state'], 0), {'economy', 'science', 'navigation'})
        tp._guide['taklons_rules'] = False
        self.assertEqual(tp._faction_tracks(me), tp.FACTION_TRACKS['Taklons'])
        self.assertEqual(tp.prune_tracks(me, snap([], me=me)['state'], 0),
                         set(tp.FACTION_TRACKS['Taklons'][:2]) | {'navigation'})

    # D-2 charge-4 tile under Gaia
    def test_charge4_under_gaia(self):
        me = player()
        state = snap([], me=me, slots=SLOTS_GAIA10)['state']
        with mock.patch('nevlas_rules.charge4_under_gaia_ok', return_value=True):
            self.assertTrue(tp._nevlas_gaia_ok(state, 0))
            self.assertIn('gaia', tp.prune_tracks(me, state, 0))
            self.assertEqual(tp._tile_class(state, me, 10), 'good')
            tp._guide['taklons_rules'] = False
            self.assertFalse(tp._nevlas_gaia_ok(state, 0))
            self.assertEqual(tp._tile_class(state, me, 10), 'avoid')
            tp._guide['taklons_rules'] = True
        with mock.patch('nevlas_rules.charge4_under_gaia_ok', return_value=False):
            self.assertEqual(tp._tile_class(state, me, 10), 'avoid')
        actions = [upgrade('ResearchLab', 10, 'Gaia'), upgrade('ResearchLab', 5, 'Gaia')]
        scores = [(9.0, '10'), (2.0, '5')]
        snapshot = snap(actions, me=me, slots=SLOTS_GAIA10)
        with mock.patch.object(tp, '_part', side_effect=lambda p, n: n == 'tile_prefs'):
            with mock.patch('nevlas_rules.charge4_under_gaia_ok', return_value=True):
                self.assertEqual(values(tp.tile_prefs_scores(None, snapshot, scores)), [9.0, 2.0])
            with mock.patch('nevlas_rules.charge4_under_gaia_ok', return_value=False):
                self.assertEqual(values(tp.tile_prefs_scores(None, snapshot, scores)), [2.0, 9.0])

    def test_charge4_condition_is_nevlas_one(self):
        hexes = {'2,0': {'planet': {'planet_type': 'Transdim', 'owner': None}, 'structures': []}}
        with mock.patch.object(tp, '_reach', return_value=2):
            rich = snap([], me=player(bowls=(4, 4, 0)), slots=SLOTS_GAIA10, rnd=2, hexes=hexes)['state']
            self.assertTrue(kr.charge4_under_gaia_ok(rich, 0))
            poor = snap([], me=player(bowls=(4, 3, 0)), slots=SLOTS_GAIA10, rnd=2, hexes=hexes)['state']
            self.assertFalse(kr.charge4_under_gaia_ok(poor, 0))
            late = snap([], me=player(), slots=SLOTS_GAIA10, rnd=3, hexes=hexes)['state']
            self.assertFalse(kr.charge4_under_gaia_ok(late, 0))

    # A-1 boosters
    def test_first_boosters(self):
        snapshot = snap([])
        self.assertEqual(tp._faction_first_boosters(snapshot, snapshot['state']['players'][0]), (4, 1))
        tp._guide['taklons_rules'] = False
        self.assertEqual(tp._faction_first_boosters(snapshot, snapshot['state']['players'][0]), ())

    def test_pass_booster_order(self):
        actions = [{'type': 'Pass', 'booster_id': b} for b in (11, 12, 5, 7)]
        scores = [(9.0, 'a'), (8.0, 'b'), (3.0, 'c'), (7.0, 'd')]
        self.assertEqual(values(kr.pass_scores(snap(actions), scores)), [3.0, 8.0, 9.0, 7.0])
        mid_top = [(3.0, 'a'), (9.0, 'b'), (2.0, 'c'), (7.0, 'd')]
        self.assertEqual(values(kr.pass_scores(snap(actions), mid_top)), [3.0, 2.0, 9.0, 7.0])
        front_top = [(3.0, 'a'), (8.0, 'b'), (9.0, 'c'), (7.0, 'd')]
        self.assertIs(kr.pass_scores(snap(actions), front_top), front_top)
        back_only = [{'type': 'Pass', 'booster_id': b} for b in (11, 7)]
        self.assertIs(kr.pass_scores(snap(back_only), [(9.0, 'a'), (1.0, 'b')]).__class__, list)
        self.assertEqual(values(kr.pass_scores(snap(back_only), [(9.0, 'a'), (1.0, 'b')])), [9.0, 1.0])

    # A-2 track steps
    def test_track_steps(self):
        me = player()
        r1, r2 = snap([], me=me, rnd=1)['state'], snap([], me=me, rnd=2)['state']
        self.assertEqual(kr.track_steps(r1, 0), [('science', 3)])
        self.assertEqual(kr.track_steps(r2, 0), [('science', 3), ('economy', 2)])
        self.assertEqual(tp.track_step_targets(r2, 0), ['Science', 'Economy'])
        done = snap([], me=player(sci=3), rnd=2)['state']
        self.assertEqual(kr.track_steps(done, 0), [('economy', 2)])
        eco10 = snap([], me=me, rnd=2, slots=SLOTS_ECO10)['state']
        self.assertEqual(kr.track_steps(eco10, 0), [('economy', 2), ('science', 3)])
        self.assertEqual(kr.track_steps(snap([], me=me, rnd=1, slots=SLOTS_ECO10)['state'], 0), [('economy', 2)])
        mine = snap([], me=me, rnd=2, board=BOARD_MINE_ECO)['state']
        self.assertEqual(kr.track_steps(mine, 0), [('economy', 2), ('science', 3)])
        tp._guide['taklons_rules'] = False
        self.assertNotEqual(tp.track_step_targets(r2, 0), ['Science', 'Economy'])

    def test_plan_tracks_steps(self):
        state = snap([], rnd=1)['state']
        with mock.patch.object(tp, '_part', return_value=False):
            plan = tp._plan_tracks(state, 0)
        self.assertEqual(plan[0], ('science', 3))
        self.assertEqual([t for t, _ in plan if t == 'economy'], ['economy'])

    # A-5 council
    def test_council_ban_and_exceptions(self):
        actions = [upgrade('PlanetaryInstitute'), upgrade('ResearchLab')]
        scores = [(9.0, 'pi'), (2.0, 'rl')]
        out = kr.council_scores(snap(actions, rnd=2), scores, player())
        self.assertEqual([blocked(s) for s in out], [True, False])
        self.assertIs(kr.council_scores(snap(actions, rnd=4), scores, player()), scores)
        tiles = [{'condition': 'Mine'}, {'condition': 'UpgradeLargeBuilding'}]
        self.assertIs(kr.council_scores(snap(actions, rnd=2, round_tiles=tiles), scores, player()), scores)
        self.assertIs(kr.council_scores(snap(actions, rnd=2), scores, player(booster=4)), scores)
        self.assertIs(kr.council_scores(snap(actions, rnd=2), scores, player(gaia=1)), scores)
        self.assertIs(kr.council_scores(snap(actions, rnd=2), scores, player(formers=1)), scores)
        with mock.patch.object(tp, '_fed_refill_short', return_value=True):
            self.assertIs(kr.council_scores(snap(actions, rnd=2), scores, player()), scores)
        built = player(structures=('PlanetaryInstitute', 'Mine'))
        self.assertIs(kr.council_scores(snap(actions, rnd=2), scores, built), scores)

    def test_council_satellites_final(self):
        actions = [upgrade('ResearchLab'), upgrade('PlanetaryInstitute')]
        scores = [(9.0, 'rl'), (2.0, 'pi')]
        finals = [{'condition': 'MostSatellites'}]
        self.assertEqual(values(kr.council_scores(snap(actions, rnd=5, finals=finals), scores, player())), [2.0, 9.0])
        self.assertIs(kr.council_scores(snap(actions, rnd=4, finals=finals), scores, player()), scores)
        self.assertIs(kr.council_scores(snap(actions, rnd=5), scores, player()), scores)

    # A-6 burns
    def test_burn_floor_and_gaia_plan(self):
        actions = [{'type': 'FreeAction', 'kind': 'BurnPower', 'count': n} for n in (1, 2)] + [{'type': 'Pass'}]
        scores = [(9.0, 'b1'), (8.0, 'b2'), (1.0, 'p')]
        five = player(bowls=(2, 3, 0))                                        # 5 tokens: burn 1 -> 4, burn 2 -> 3
        out = kr.burn_scores(snap(actions), scores, five)
        self.assertEqual([blocked(s) for s in out], [False, False, False])
        four = player(bowls=(2, 2, 0))                                         # burn 1 -> 3 ok, burn 2 -> 2 blocked
        out = kr.burn_scores(snap(actions), scores, four)
        self.assertEqual([blocked(s) for s in out], [False, True, False])
        brain = player(bowls=(2, 1, 0))
        brain['resources']['power']['brainstone'] = 'Area3'                    # 3 + brainstone = 4
        out = kr.burn_scores(snap(actions), scores, brain)
        self.assertEqual([blocked(s) for s in out], [False, True, False])
        planned = player(bowls=(2, 5, 0), gaia=1)
        out = kr.burn_scores(snap(actions), scores, planned)
        self.assertEqual([blocked(s) for s in out], [True, True, False])
        built = player(structures=('PlanetaryInstitute',), bowls=(2, 2, 0), gaia=1)
        self.assertIs(kr.burn_scores(snap(actions), scores, built), scores)

    # A-6 exception: the burn that opens the 3-knowledge power action
    def test_burn_exception_for_knowledge_action(self):
        actions = [{'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}, {'type': 'Pass'}]
        scores = [(9.0, 'b'), (1.0, 'p')]
        me = player(bowls=(0, 6, 6), gaia=1, knowledge=2)          # bowl 3 = 6, burn 1 -> 7 = the action cost
        self.assertIs(kr.burn_scores(snap(actions), scores, me), scores)
        me = player(bowls=(0, 6, 6), gaia=1, knowledge=4)          # knowledge condition fails
        self.assertTrue(blocked(kr.burn_scores(snap(actions), scores, me)[0]))
        me = player(bowls=(0, 6, 5), gaia=1, knowledge=2)          # 5 + 1 < 7
        self.assertTrue(blocked(kr.burn_scores(snap(actions), scores, me)[0]))
        me = player(bowls=(0, 6, 7), gaia=1, knowledge=2)          # already affordable
        self.assertTrue(blocked(kr.burn_scores(snap(actions), scores, me)[0]))
        me = player(bowls=(2, 2, 0), knowledge=2)                  # no Gaia plan: floor 3 stays
        self.assertIs(kr.burn_scores(snap(actions), scores, me), scores)
        me = player(bowls=(1, 2, 0), knowledge=2)
        self.assertTrue(blocked(kr.burn_scores(snap(actions), scores, me)[0]))

    # A-4 R8-4 round-end research
    def test_knowledge_action_before_pass(self):
        actions = [{'type': 'Pass'}, {'type': 'PowerAction', 'id': 1}, {'type': 'PowerAction', 'id': 3}]
        scores = [(9.0, 'pass'), (5.0, 'k'), (6.0, 'ore')]
        out = kr.scores_adjust(None, snap(actions, me=player(knowledge=2)), scores)
        self.assertEqual(values(out), [5.0, 9.0, 6.0])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'taklons_rules')
        self.assertIs(kr.research_scores(snap(actions, me=player(knowledge=0)), scores, player(knowledge=0)), scores)
        top_k = [(5.0, 'pass'), (9.0, 'k'), (6.0, 'ore')]
        self.assertIs(kr.research_scores(snap(actions, me=player(knowledge=2)), top_k, player(knowledge=2)), top_k)
        blocked_k = tp._block_out(scores, {1}, 'x')
        self.assertTrue(blocked(blocked_k[1]))
        self.assertIs(kr.research_scores(snap(actions, me=player(knowledge=2)), blocked_k, player(knowledge=2)), blocked_k)
        full = player(knowledge=2, eco=5, sci=5, nav=5, gaia=5)
        full['research_tracks']['ai'] = full['research_tracks']['terraforming'] = 5
        self.assertIs(kr.research_scores(snap(actions, me=full), scores, full), scores)

    def test_research_step_before_pass(self):
        actions = [{'type': 'Pass'}, {'type': 'ResearchAdvance', 'track': 'Economy'},
                   {'type': 'ResearchAdvance', 'track': 'Science'}]
        scores = [(9.0, 'pass'), (3.0, 'e'), (5.0, 's')]
        me = player(knowledge=4)
        out = kr.scores_adjust(None, snap(actions, me=me), scores)
        self.assertEqual(values(out), [5.0, 3.0, 9.0])
        step_top = [(5.0, 'pass'), (9.0, 'e'), (3.0, 's')]
        self.assertIs(kr.research_scores(snap(actions, me=me), step_top, me), step_top)
        poor = player(knowledge=3)
        self.assertIs(kr.research_scores(snap(actions, me=poor), scores, poor), scores)

    # A-1 range booster second
    def test_range_booster_bonus(self):
        snapshot = snap([])
        me = snapshot['state']['players'][0]
        with mock.patch.object(tp, '_range_booster_target', return_value=True):
            self.assertEqual(kr.booster_pref(snapshot, me, 8, 0.5), 0.5 + kr.RANGE_BOOSTER_BONUS)
            self.assertEqual(kr.booster_pref(snapshot, me, 9, 0.5), 0.5)
            base = tp.booster_tier_value(snapshot, 8)
            tp._guide['taklons_rules'] = False
            self.assertEqual(tp.booster_tier_value(snapshot, 8) + kr.RANGE_BOOSTER_BONUS, base)
            tp._guide['taklons_rules'] = True
            others = max(tp.booster_tier_value(snapshot, b) for b in (2, 3, 5, 7, 9, 12, 13))
            self.assertGreater(base, others)
        with mock.patch.object(tp, '_range_booster_target', return_value=False):
            self.assertEqual(kr.booster_pref(snapshot, me, 8, 0.5), 0.5)
        key = tp.booster_tier_key(snapshot, 4)
        self.assertEqual(key[1], 1)                                  # a first booster still sorts ahead of 8
        with mock.patch.object(tp, '_range_booster_target', return_value=True):
            self.assertGreater(key[:3], tp.booster_tier_key(snapshot, 8)[:3])

    def test_scores_adjust_off(self):
        actions = [upgrade('PlanetaryInstitute'), upgrade('ResearchLab')]
        scores = [(9.0, 'pi'), (2.0, 'rl')]
        snapshot = snap(actions, rnd=2)
        self.assertTrue(blocked(kr.scores_adjust(None, snapshot, scores)[0]))
        tp._guide['taklons_rules'] = False
        self.assertIs(kr.scores_adjust(None, snapshot, scores), scores)
        other = snap(actions, me=player('Geodens'), rnd=2)
        tp._guide['taklons_rules'] = True
        self.assertIs(kr.scores_adjust(None, other, scores), scores)
        research = snap([{'type': 'Pass'}, {'type': 'PowerAction', 'id': 1}], me=player(knowledge=2))
        pair = [(9.0, 'pass'), (5.0, 'k')]
        self.assertEqual(values(kr.scores_adjust(None, research, pair)), [5.0, 9.0])
        tp._guide['taklons_rules'] = False
        self.assertIs(kr.scores_adjust(None, research, pair), pair)
        snapshot = snap([])
        with mock.patch.object(tp, '_range_booster_target', return_value=True):
            self.assertEqual(tp.booster_tier_value(snapshot, 8), tp.BOOSTER_CHARGES[8] + tp.RANGE_TARGET
                             + tp.FACTION_BOOSTER_PREFS.get('Taklons', {}).get(8, 0.0))

    def test_switch_entry(self):
        entry = tp.SWITCHES['taklons_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E671', True))
        self.assertTrue(entry['what'].endswith('advanced tile order not coded'))
        self.assertFalse(self.saved.get('taklons_rules'))


if __name__ == '__main__':
    unittest.main()
