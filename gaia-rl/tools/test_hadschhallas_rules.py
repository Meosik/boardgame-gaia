"""hadschhallas_rules (E660): the HadschHallas rules as bans and orders; off in the base, HadschHallas only."""
import unittest

import teacher_patches as tp
import hadschhallas_rules as hr
from current_actions.conservation import blocked

STRUCTS = [{'kind': 'Mine', 'hex': '0,0'}]
BOARD = [11, 7, 19, 3, 4, 8]       # advanced tiles by TRACK_ORDER: TF, Nav, AI, Gaia, Eco, Sci
EMPTY = {'planet': None, 'structures': []}


def player(faction='HadschHallas', **extra):
    base = {'faction': faction, 'research_tracks': {'navigation': 0, 'gaia': 0}, 'structures': list(STRUCTS),
            'tech_tiles': [], 'covered_tech_tiles': [], 'resources': {}}
    base.update(extra)
    return base


def planet(kind='Transdim'):
    return {**EMPTY, 'planet': {'planet_type': kind, 'owner': None}}


def snap(actions, me=None, rival='Geodens', rnd=2, phase=None, board=None, hexes=None, round_tiles=None):
    me = me or player()
    state = {'round': rnd, 'phase': phase or {'ActionPhase': {}}, 'players': [me, player(rival)],
             'board': {'hexes': hexes if hexes is not None else {}},
             'round_tiles': round_tiles or [],
             'research_board': {'advanced_tech_tiles': board or BOARD, 'tech_tile_slots': [5, 6, 7, 9, 2, 3, 4, 8, 10]}}
    return {'player': 0, 'state': state, 'steps': 1, 'candidates': [{'action': a} for a in actions]}


def values(scores):
    return [s[0] for s in scores]


class HadschHallasRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['hadschhallas_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def run_rules(self, snapshot, scores):
        return hr.scores_adjust(None, snapshot, scores)

    # 1 R4-2
    def test_guide_tracks(self):
        me = player()
        self.assertEqual(tp._faction_tracks(me), ('economy', 'navigation', 'terraforming'))
        tp._guide['hadschhallas_rules'] = False
        old = tp._faction_tracks(me)
        self.assertNotEqual(old, ('economy', 'navigation', 'terraforming'))
        self.assertIn(old, (tp.FACTION_TRACKS['HadschHallas'], tp.MJ_FACTION_TRACKS.get('HadschHallas')))

    def test_prune_tracks_uses_the_new_tuple(self):
        me = player(research_tracks={'economy': 0, 'navigation': 3, 'terraforming': 0, 'science': 0, 'gaia': 0, 'ai': 0})
        self.assertEqual(set(tp.prune_tracks(me)), {'economy', 'terraforming'})
        tp._guide['hadschhallas_rules'] = False
        self.assertNotEqual(set(tp.prune_tracks(me)), {'economy', 'terraforming'})

    # 2 gaia_ok
    def test_gaia_ok_needs_no_gaia_rival(self):
        near = {'1,0': planet()}
        self.assertTrue(hr.gaia_ok(snap([], hexes=near)['state'], 0))
        rival = next(iter(tp.GAIA_FACTIONS))
        self.assertFalse(hr.gaia_ok(snap([], rival=rival, hexes=near)['state'], 0))

    def test_gaia_ok_needs_a_transdim_in_reach(self):
        self.assertFalse(hr.gaia_ok(snap([], hexes={'5,0': planet()})['state'], 0))          # out of reach
        self.assertFalse(hr.gaia_ok(snap([], hexes={'1,0': planet('Desert')})['state'], 0))  # not Transdim
        taken = {**planet(), 'structures': [{'kind': 'Mine'}]}
        self.assertFalse(hr.gaia_ok(snap([], hexes={'1,0': taken})['state'], 0))            # not free

    # 3 track_targets
    def test_track_targets_gaia_first_in_round_1(self):
        near = {'1,0': planet()}
        state = snap([], rnd=1, hexes=near)['state']
        self.assertEqual(hr.track_targets(state, 0), ['GaiaProject'])
        self.assertEqual(tp.track_step_targets(state, 0), ['GaiaProject'])
        state['round'] = 3
        self.assertIsNone(hr.track_targets(state, 0))
        state['round'] = 1
        state['players'][0]['research_tracks']['gaia'] = 2
        self.assertIsNone(hr.track_targets(state, 0))
        none = snap([], rnd=1, hexes={})['state']
        self.assertIsNone(hr.track_targets(none, 0))

    # 4 R4-3
    def test_gaia_research_blocked_without_the_condition(self):
        actions = [{'type': 'ResearchAdvance', 'track': 'GaiaProject'}, {'type': 'ResearchAdvance', 'track': 'Science'}]
        scores = [(9.0, 'g'), (3.0, 's')]
        out = self.run_rules(snap(actions), scores)
        self.assertTrue(blocked(out[0]) and not blocked(out[1]))
        self.assertIn('R4-3', out[0][1])
        ok =snap(actions, hexes={'1,0': planet()})
        self.assertIs(self.run_rules(ok, scores), scores)
        started = snap(actions, me=player(research_tracks={'navigation': 0, 'gaia': 1}))
        self.assertIs(self.run_rules(started, scores), scores)

    def test_gaia_mine_tile_not_first(self):
        def tile(n):
            return {'type': 'Upgrade', 'coord': '1,0', 'to': 'ResearchLab',
                    'tech_tile_choice': {'kind': 'Standard', 'tile': n, 'advance_track': 'Economy'}}
        started = player(research_tracks={'navigation': 0, 'gaia': 1})
        scores = [(9.0, '8'), (3.0, '5')]
        out = self.run_rules(snap([tile(8), tile(5)], me=started), scores)
        self.assertTrue(blocked(out[0]) and not blocked(out[1]))
        has = player(research_tracks={'navigation': 0, 'gaia': 1}, tech_tiles=[5])
        self.assertIs(self.run_rules(snap([tile(8), tile(5)], me=has), scores), scores)

    # 5 R6-2
    def test_mine_before_trading_station(self):
        actions = [{'type': 'Upgrade', 'coord': '1,0', 'to': 'TradingStation'}, {'type': 'Build', 'coord': '3,0'}]
        scores = [(9.0, 'ts'), (5.0, 'mine')]
        out = self.run_rules(snap(actions), scores)
        self.assertEqual(values(out), [5.0, 9.0])
        self.assertIn('R6-2', out[1][1])
        cond =snap(actions, rnd=2, round_tiles=[{'condition': None}, {'condition': 'UpgradeTradingStation'}])
        self.assertIs(self.run_rules(cond, scores), scores)
        only = snap(actions[:1])
        single = scores[:1]
        self.assertIs(self.run_rules(only, single), single)                # no live build

    # 6 R5-3..R5-9
    def test_advanced_tile_lead(self):
        def adv(track):
            return {'type': 'Upgrade', 'coord': '1,0', 'to': 'Academy', 'tech_tile_choice': {'kind': 'Advanced', 'track': track}}
        board = [11, 21, 19, 3, 4, 8]
        started = player(research_tracks={'navigation': 0, 'gaia': 1})       # Gaia research itself is not banned
        out = self.run_rules(snap([adv('Navigation'), adv('GaiaProject')], me=started, board=board),
                             [(1.0, '21'), (9.0, '3')])
        self.assertEqual(values(out), [9.0, 1.0])                 # 21 lifted over 3
        self.assertIn('R5-3', out[0][1])
        self.assertEqual(tp.SWITCH_HITS and tp.SWITCH_HITS[-1][0], 'hadschhallas_rules')

    def test_advanced_tile_avoided_seven(self):
        def adv(track):
            return {'type': 'Upgrade', 'coord': '1,0', 'to': 'Academy', 'tech_tile_choice': {'kind': 'Advanced', 'track': track}}
        out = self.run_rules(snap([adv('Navigation'), adv('ArtificialIntelligence')]), [(9.0, '7'), (2.0, '19')])
        self.assertEqual(values(out), [2.0, 9.0])                 # 7 swaps with the non-avoided 19

    # 7 R7 / R8
    def test_replay_from_round_5(self):
        self.assertFalse(hr.replay_allowed({'round': 4}))
        self.assertTrue(hr.replay_allowed({'round': 5}))

    def test_balance_skip_until_the_institute(self):
        no = player()
        inst = player(structures=STRUCTS + [{'kind': 'PlanetaryInstitute', 'hex': '1,0'}])
        self.assertEqual(tp._balance_skip(no), frozenset())
        self.assertEqual(tp._balance_skip(inst), {'ore'})
        tp._guide['hadschhallas_rules'] = False
        self.assertEqual(tp._balance_skip(no), {'ore'})
        self.assertEqual(tp._balance_skip(inst), {'ore'})
        tp._guide['hadschhallas_rules'] = True
        self.assertEqual(tp._balance_skip(player('Bescods')), {'credits'})

    # 8 R6-1
    def test_academy_knowledge_only(self):
        actions = [{'type': 'Upgrade', 'coord': '1,0', 'to': {'Academy': 'Qic'}},
                   {'type': 'Upgrade', 'coord': '2,0', 'to': {'Academy': 'Science'}}]
        scores = [(9.0, 'qic'), (3.0, 'sci')]
        out = tp.academy_kind_scores(None, snap(actions), scores)
        self.assertTrue(blocked(out[0]) and not blocked(out[1]))
        tp._guide['hadschhallas_rules'] = False
        if not tp._part(player(), 'academy_kind') or 'HadschHallas' not in tp.ACADEMY_ONLY:
            self.assertIs(tp.academy_kind_scores(None, snap(actions), scores), scores)
        tp._guide['hadschhallas_rules'] = True
        single = scores[:1]
        self.assertIs(tp.academy_kind_scores(None, snap(actions[:1]), single), single)   # never every candidate

    # 9 R2-1
    def test_setup_booster(self):
        snapshot = snap([])
        me = snapshot['state']['players'][0]
        self.assertEqual(tp._faction_first_boosters(snapshot, me), (13,))
        tp._guide['hadschhallas_rules'] = False
        self.assertEqual(tp._faction_first_boosters(snapshot, me), ())

    # off / other factions
    def test_switch_off_or_other_faction_changes_nothing(self):
        actions = [{'type': 'ResearchAdvance', 'track': 'GaiaProject'}, {'type': 'ResearchAdvance', 'track': 'Science'}]
        scores = [(9.0, 'g'), (3.0, 's')]
        tp._guide['hadschhallas_rules'] = False
        self.assertIs(self.run_rules(snap(actions), scores), scores)
        tp._guide['hadschhallas_rules'] = True
        self.assertIs(self.run_rules(snap(actions, me=player('Geodens')), scores), scores)
        self.assertEqual(tp.SWITCH_HITS, [])

    def test_switch_row(self):
        row = tp.SWITCHES['hadschhallas_rules']
        self.assertEqual((row['flag'], row['status'], row['entry'], row['hits']), ('hadschhallas_rules', 'trial', 'E660', True))


if __name__ == '__main__':
    unittest.main()
