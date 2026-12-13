"""nevlas_rules (E664): the Nevlas rules as bans and orders; off in the base, Nevlas only."""
import json
import unittest
from unittest import mock

import teacher_patches as tp
import nevlas_rules as nr
from current_actions.conservation import blocked

SLOTS = [5, 6, 7, 9, 2, 3, 4, 8, 10]
BOARD = [11, 12, 19, 3, 4, 8]       # advanced tiles by TRACK_ORDER: TF, Nav, AI, Gaia, Eco, Sci
BURN = {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}
BUILD = {'type': 'Build', 'coord': '3,0'}


def player(faction='Nevlas', structures=('Mine',), gaia=0, bowls=(2, 2, 2), passed=False):
    return {'faction': faction, 'research_tracks': {'navigation': 1, 'gaia': gaia},
            'structures': [{'kind': k, 'hex': f'{n},0'} for n, k in enumerate(structures)],
            'tech_tiles': [], 'covered_tech_tiles': [], 'passed': passed,
            'resources': {'power': {'bowl1': bowls[0], 'bowl2': bowls[1], 'bowl3': bowls[2]}}}


def snap(actions, me=None, rival=None, rnd=2, board=None, slots=None, boosters=None, hexes=None):
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [me or player(), rival or player('Geodens')],
             'board': {'hexes': hexes or {}}, 'boosters': boosters or [],
             'research_board': {'advanced_tech_tiles': board or BOARD, 'tech_tile_slots': slots or SLOTS}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7, 'candidates': [{'action': a} for a in actions]}


def upgrade(to, tile=None, track='Navigation'):
    action = {'type': 'Upgrade', 'coord': '1,0', 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Advanced', 'track': track} if tile == 'adv' else \
            {'kind': 'Standard', 'tile': tile, 'advance_track': 'Economy'}
    return action


def values(scores):
    return [s[0] for s in scores]


class FakeFork:
    """A forked env: snapshot_json() gives `payload`; fork() gives the conversion level `later`."""
    def __init__(self, payload, later=None):
        self.payload = payload
        self.later = later

    def snapshot_json(self):
        return json.dumps(self.payload)

    def fork(self, decision_id, index):
        return FakeFork(self.later if self.later is not None else {'candidates': []})


class FakeEnv:
    def __init__(self, payload, later=None):
        self.payload, self.later = payload, later

    def fork(self, decision_id, index):
        return FakeFork(self.payload, self.later)


def after(*actions):
    return {'decision_id': 8, 'candidates': [{'action': a} for a in actions]}


class NevlasRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['nevlas_rules'] = True
        tp.SWITCH_HITS.clear()
        patcher = mock.patch('nevlas_tracks.next_step', return_value=None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def run_rules(self, snapshot, scores, env=None):
        return nr.scores_adjust(env, snapshot, scores)

    # 1 on / ours
    def test_on_and_ours(self):
        snapshot = snap([BUILD])
        self.assertIsNotNone(nr.ours(snapshot))
        self.assertTrue(nr.on(snapshot['state']['players'][0]))
        other = snap([BUILD], me=player('Geodens'))
        self.assertIsNone(nr.ours(other))
        tp._guide['nevlas_rules'] = False
        self.assertIsNone(nr.ours(snapshot))

    # 2 science_first
    def test_science_first(self):
        state = snap([])['state']
        self.assertTrue(nr.science_first(state, player()))
        self.assertFalse(nr.science_first(state, player(structures=('Mine', 'Academy'))))
        self.assertTrue(nr.science_first(state, player(structures=('Academy', 'PlanetaryInstitute'))))
        economy = tp.TRACK_ORDER.index('Economy')
        self.assertEqual(economy, 4)
        board = list(BOARD)
        board[economy] = 7
        self.assertFalse(nr.science_first(snap([], board=board)['state'], player()))

    # 3-5 council_scores
    def council(self, me=None, rnd=1, pi=True):
        actions = [{'type': 'PowerAction', 'id': 4}, {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1},
                   {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': 1},
                   {'type': 'FreeAction', 'kind': 'PowerToGaiaKnowledge', 'count': 1}, BUILD]
        scores = [(9.0, 'a')] * 5
        with mock.patch.object(tp, '_opening_builds_pi', return_value=pi):
            out = nr.council_scores(snap(actions, me=me, rnd=rnd), scores, me or player())
        return [blocked(s) for s in out]

    def test_council_blocks_power_in_round_one(self):
        self.assertEqual(self.council(), [True, True, True, False, False])

    def test_council_no_institute_opening_blocks_nothing(self):
        self.assertEqual(self.council(pi=False), [False] * 5)

    def test_council_not_blocked_with_institute_or_round_two(self):
        self.assertEqual(self.council(me=player(structures=('Mine', 'PlanetaryInstitute'))), [False] * 5)
        self.assertEqual(self.council(rnd=2), [False] * 5)

    # 6 academy first
    def test_academy_swapped_above_research_lab(self):
        actions = [upgrade('ResearchLab'), upgrade({'Academy': 'Science'})]
        out = nr.academy_first_scores(snap(actions), [(9.0, 'lab'), (3.0, 'acad')])
        self.assertEqual(values(out), [3.0, 9.0])
        self.assertIn('R6-1', out[1][1])
        scores = [(3.0, 'lab'), (9.0, 'acad')]
        self.assertIs(nr.academy_first_scores(snap(actions), scores), scores)

    # 7 standard tiles
    def test_standard_tile_two_over_six(self):
        actions = [upgrade('ResearchLab', 6), upgrade('ResearchLab', 2)]
        out = nr.standard_tile_scores(snap(actions), [(9.0, '6'), (3.0, '2')], player())
        self.assertEqual(values(out), [3.0, 9.0])
        self.assertIn('R5-5', out[1][1])

    def test_standard_tile_first_academy_keeps_six(self):
        actions = [upgrade({'Academy': 'Science'}, 6), upgrade({'Academy': 'Science'}, 2)]
        scores = [(9.0, '6'), (3.0, '2')]
        self.assertIs(nr.standard_tile_scores(snap(actions), scores, player()), scores)

    # 8 advanced tiles
    def test_advanced_tile_seven_over_three(self):
        board = [3, 12, 19, 7, 4, 8]                # Terraforming holds 3, Gaia holds 7
        actions = [upgrade('ResearchLab', 'adv', 'Terraforming'), upgrade('ResearchLab', 'adv', 'GaiaProject')]
        out = nr.advanced_tile_scores(snap(actions, board=board), [(9.0, '3'), (1.0, '7')])
        self.assertEqual(values(out), [1.0, 9.0])
        self.assertIn('R5-6', out[1][1])

    # 9 burns
    def burn(self, payload, rnd=2, rival=None, boosters=None, later=None):
        actions = [BURN, BUILD]
        scores = [(9.0, 'burn'), (3.0, 'b')]
        snapshot = snap(actions, rnd=rnd, rival=rival, boosters=boosters)
        return blocked(self.run_rules(snapshot, scores, env=FakeEnv(payload, later))[0])

    def test_burn_blocked_when_it_opens_nothing(self):
        self.assertTrue(self.burn(after(BUILD)))
        self.assertTrue(self.burn(after(BUILD, {'type': 'Pass', 'booster_id': 3})))

    def test_burn_kept_for_research_step(self):
        self.assertFalse(self.burn(after(BUILD, {'type': 'ResearchAdvance', 'track': 'Science'})))

    def test_burn_kept_via_conversion_level(self):
        convert = {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': 2}
        payload = after(BUILD, convert)
        self.assertFalse(self.burn(payload, later=after({'type': 'ResearchAdvance', 'track': 'Science'})))
        self.assertTrue(self.burn(payload, later=after(BUILD)))

    def test_burn_kept_for_lab_with_advanced_tile(self):
        lab = upgrade('ResearchLab', 'adv', 'Science')
        self.assertFalse(self.burn(after(BUILD, lab)))
        self.assertTrue(self.burn(after(BUILD, upgrade('ResearchLab', 5))))

    @mock.patch.object(tp, '_opening_builds_pi', return_value=False)
    def test_burn_kept_for_last_mine_of_round_one(self, _pi):
        new = {'type': 'Build', 'coord': '5,5'}
        rivals_done = player('Geodens', passed=True)
        self.assertFalse(self.burn(after(BUILD, new), rnd=1, rival=rivals_done))
        self.assertTrue(self.burn(after(BUILD, new), rnd=1))
        self.assertTrue(self.burn(after(BUILD, new), rnd=2, rival=rivals_done))

    def test_booster_in_pool_is_no_burn_exception(self):
        power = {'type': 'PowerAction', 'id': 4}
        self.assertTrue(self.burn(after(BUILD, power), boosters=[4, 5]))     # debate 1/1: no burn path grabs it

    def test_burn_blocked_when_the_conversion_alone_opens_it(self):
        convert = {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': 2}
        research = {'type': 'ResearchAdvance', 'track': 'Science'}

        class IndexEnv:
            def __init__(self, by_index):
                self.by_index = by_index

            def fork(self, decision_id, index):
                return FakeFork(self.by_index[index])
        snapshot = snap([BURN, BUILD, convert])
        scores = [(9.0, 'burn'), (3.0, 'b'), (2.0, 'c')]
        both = IndexEnv({0: after(BUILD, research), 2: after(BUILD, research)})
        self.assertTrue(blocked(self.run_rules(snapshot, scores, env=both)[0]))
        burn_only = IndexEnv({0: after(BUILD, research), 2: after(BUILD)})
        self.assertFalse(blocked(self.run_rules(snapshot, scores, env=burn_only)[0]))

    # 10 burn index of the 4th knowledge
    def test_burn_of_next_step_kept(self):
        with mock.patch('nevlas_tracks.next_step', return_value=0):
            self.assertFalse(self.burn(after(BUILD)))

    # 11 charge-4 tile under Gaia
    def charge4(self, rnd=1, slots=None, bowls=(4, 2, 2), gaia=0):
        me = player(gaia=gaia, bowls=bowls)
        hexes = {'9,9': {'planet': {'planet_type': 'Transdim'}}}
        state = snap([], me=me, rnd=rnd, slots=slots or [5, 6, 7, 10, 2, 3, 4, 8, 9], hexes=hexes)['state']
        with mock.patch.object(tp, '_reach', return_value=3), mock.patch.object(tp, '_free_planet', return_value=True), \
                mock.patch('strategy_teacher.distance', return_value=2):
            return nr.charge4_under_gaia_ok(state, 0)

    def test_charge4_under_gaia(self):
        self.assertTrue(self.charge4())
        self.assertFalse(self.charge4(bowls=(3, 2, 2)))
        self.assertFalse(self.charge4(rnd=3))
        self.assertFalse(self.charge4(slots=[5, 6, 7, 9, 2, 3, 4, 8, 10]))
        self.assertFalse(self.charge4(gaia=1))

    # 12 hooks
    def test_hooks(self):
        me = player()
        self.assertEqual(nr.guide_tracks(me), ('science', 'terraforming', 'economy'))
        self.assertEqual(nr.first_boosters(me), (4,))
        self.assertEqual(nr.academy_only(me), 'Science')


if __name__ == '__main__':
    unittest.main()
