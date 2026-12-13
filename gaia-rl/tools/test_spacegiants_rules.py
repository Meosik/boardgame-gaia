"""spacegiants_rules (E678): the Space Giants rules as bans and orders; off in the base, SpaceGiants only."""
import unittest
from unittest import mock

import teacher_patches as tp
import spacegiants_rules as kr
from current_actions.conservation import blocked


def player(faction='SpaceGiants', qic=3, levels=None):
    tracks = {'navigation': 0, 'gaia': 0, 'ai': 0, 'terraforming': 0, 'economy': 0, 'science': 0}
    tracks.update(levels or {})
    return {'faction': faction, 'player_id': 0, 'booster': None, 'research_tracks': tracks,
            'structures': [{'kind': 'Mine', 'hex': '0,0'}], 'tech_tiles': [], 'covered_tech_tiles': [],
            'advanced_tech_tiles': [], 'federation_tokens': [], 'passed': False, 'explored_ships': [1, 3],
            'resources': {'power': {'bowl1': 5, 'bowl2': 4, 'bowl3': 0}, 'qic': qic, 'credits': 10, 'ore': 4,
                          'knowledge': 4}}


def snap(actions, me=None, rnd=1):
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [me or player(), player('Geodens')],
             'board': {'hexes': {}, 'spaceship_tiles': {}}, 'round_tiles': [], 'final_scoring_tiles': [],
             'used_power_actions': [],
             'research_board': {'advanced_tech_tiles': [12, 12, 12, 9, 16, 1], 'tech_tile_slots': []}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7, 'candidates': [{'action': a} for a in actions]}


def values(scores):
    return [s[0] for s in scores]


class SpaceGiantsRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['spacegiants_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        self.assertIsNotNone(kr.ours(snap([])))
        self.assertIsNone(kr.ours(snap([], me=player('Terrans'))))
        tp._guide['spacegiants_rules'] = False
        self.assertIsNone(kr.ours(snap([])))

    # D-1 caps and guide tracks
    def test_terraforming_cap_lifted_through_hook(self):
        me = player()
        self.assertEqual(kr.track_caps({'economy': 2, 'terraforming': 0}), {'economy': 2})
        self.assertEqual(kr.track_caps({'terraforming': 2}), {'terraforming': 2})
        with mock.patch.object(tp, '_part', return_value=True):
            caps = tp._track_caps(me)
            self.assertNotIn('terraforming', caps)
            self.assertEqual(caps['economy'], 2)
            tp._guide['spacegiants_rules'] = False
            self.assertEqual(tp._track_caps(me)['terraforming'], 0)
            tp._guide['spacegiants_rules'] = True
            self.assertEqual(tp._track_caps(player('Darkanians'))['terraforming'], 0)

    def test_guide_tracks_with_mj01(self):
        me = player()
        with mock.patch.object(tp, '_part', return_value=True):
            self.assertEqual(tp._faction_tracks(me), ('navigation', 'terraforming', 'gaia'))
            self.assertNotIn('gaia', tp._track_caps(me))
            tp._guide['spacegiants_rules'] = False
            self.assertEqual(tp._faction_tracks(me), ('navigation', 'gaia'))
            tp._guide['spacegiants_rules'] = True
            self.assertEqual(tp._faction_tracks(player('Terrans')), tp.MJ_FACTION_TRACKS['Terrans'])
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertEqual(tp._faction_tracks(me), tp.FACTION_TRACKS['SpaceGiants'])

    # A-1 Rebellion tech tile in round 1
    def rebellion(self, **kwargs):
        actions = [{'type': 'Build', 'coord': '5,5'}, {'type': 'RebellionGainTechTile', 'tile': 3, 'track': 'Economy'},
                   {'type': 'RebellionGainTechTile', 'tile': 4, 'track': 'Science'}, {'type': 'Pass', 'booster_id': 3}]
        return snap(actions, **kwargs), [(9.0, 'build'), (2.0, 'r1'), (3.0, 'r2'), (1.0, 'pass')]

    def test_rebellion_leads_in_round_one(self):
        snapshot, scores = self.rebellion()
        out = kr.rebellion_scores(snapshot, scores, snapshot['state']['players'][0])
        self.assertEqual(values(out), [3.0, 2.0, 9.0, 1.0])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'spacegiants_rules')

    def test_rebellion_not_after_round_one_or_without_qic_or_blocked(self):
        for kwargs in ({'rnd': 2}, {'me': player(qic=2)}):
            snapshot, scores = self.rebellion(**kwargs)
            self.assertIs(kr.rebellion_scores(snapshot, scores, snapshot['state']['players'][0]), scores)
        snapshot, scores = self.rebellion()
        gone = tp._block_out(scores, {1, 2}, 'x')
        self.assertIs(kr.rebellion_scores(snapshot, gone, snapshot['state']['players'][0]), gone)
        top = [(1.0, 'build'), (2.0, 'r1'), (9.0, 'r2'), (1.0, 'pass')]
        self.assertIs(kr.rebellion_scores(snapshot, top, snapshot['state']['players'][0]), top)

    # A-3 Eclipse actions
    def eclipse(self, **kwargs):
        actions = [{'type': 'Build', 'coord': '5,5'}, {'type': 'EclipseResearchBoost', 'track': 'Science'},
                   {'type': 'EclipseResearchBoost', 'track': 'Navigation'}, {'type': 'EclipsePlanetTypeBonus'},
                   {'type': 'Pass', 'booster_id': 3}]
        return snap(actions, **kwargs), [(9.0, 'build'), (6.0, 'sci'), (2.0, 'nav'), (3.0, 'types'), (1.0, 'pass')]

    def test_eclipse_research_boost_on_planned_track_every_round(self):
        for rnd in (1, 2, 3, 4):
            snapshot, scores = self.eclipse(rnd=rnd)
            out = kr.eclipse_scores(snapshot, scores, snapshot['state']['players'][0])
            self.assertEqual(values(out), [2.0, 6.0, 9.0, 3.0, 1.0])         # Navigation is planned, Science is not
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'spacegiants_rules')

    def test_eclipse_planet_type_action_in_rounds_five_and_six(self):
        for rnd in (5, 6):
            snapshot, scores = self.eclipse(rnd=rnd)
            actions = [c['action'] for c in snapshot['candidates']][:1] + [{'type': 'EclipsePlanetTypeBonus'}]
            snapshot = snap(actions, rnd=rnd)
            out = kr.eclipse_scores(snapshot, [(9.0, 'build'), (3.0, 'types')], snapshot['state']['players'][0])
            self.assertEqual(values(out), [3.0, 9.0])
        snapshot = snap([{'type': 'Build'}, {'type': 'EclipsePlanetTypeBonus'}], rnd=4)
        scores = [(9.0, 'build'), (3.0, 'types')]
        self.assertIs(kr.eclipse_scores(snapshot, scores, snapshot['state']['players'][0]), scores)

    def test_eclipse_not_when_blocked_or_already_first(self):
        snapshot, scores = self.eclipse()
        gone = tp._block_out(scores, {2}, 'x')
        self.assertIs(kr.eclipse_scores(snapshot, gone, snapshot['state']['players'][0]), gone)
        top = [(1.0, 'build'), (6.0, 'sci'), (9.0, 'nav'), (3.0, 'types'), (1.0, 'pass')]
        self.assertIs(kr.eclipse_scores(snapshot, top, snapshot['state']['players'][0]), top)

    # A-4 council mine before the pass
    def mine(self, rnd=2):
        actions = [{'type': 'Build', 'coord': '5,5'}, {'type': 'SpaceGiantsBuildMine', 'coord': '6,5'},
                   {'type': 'Pass', 'booster_id': 3}, {'type': 'Pass', 'booster_id': 7}]
        return snap(actions, rnd=rnd), [(5.0, 'build'), (2.0, 'mine'), (9.0, 'p3'), (8.0, 'p7')]

    def test_pass_banned_while_the_mine_is_live(self):
        for rnd in (1, 2, 4, 6):
            snapshot, scores = self.mine(rnd)
            out = kr.mine_pass_scores(snapshot, scores, snapshot['state']['players'][0])
            self.assertEqual([blocked(s) for s in out], [False, False, True, True])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'spacegiants_rules')

    def test_pass_free_when_mine_gone_or_blocked(self):
        snapshot, scores = self.mine()
        no_mine = snap([{'type': 'Build'}, {'type': 'Pass', 'booster_id': 3}])
        s2 = [(5.0, 'b'), (1.0, 'p')]
        self.assertIs(kr.mine_pass_scores(no_mine, s2, no_mine['state']['players'][0]), s2)
        gone = tp._block_out(scores, {1}, 'x')
        self.assertIs(kr.mine_pass_scores(snapshot, gone, snapshot['state']['players'][0]), gone)
        only = snap([{'type': 'SpaceGiantsBuildMine', 'coord': '6,5'}, {'type': 'Pass', 'booster_id': 3}])
        out = kr.mine_pass_scores(only, [(2.0, 'm'), (9.0, 'p')], only['state']['players'][0])
        self.assertEqual([blocked(s) for s in out], [False, True])

    def test_scores_adjust_off_and_other_faction(self):
        snapshot, scores = self.mine()
        out = kr.scores_adjust(None, snapshot, scores)
        self.assertEqual([blocked(s) for s in out], [False, False, True, True])
        tp._guide['spacegiants_rules'] = False
        self.assertIs(kr.scores_adjust(None, snapshot, scores), scores)
        tp._guide['spacegiants_rules'] = True
        other = snap([c['action'] for c in snapshot['candidates']], me=player('Terrans'), rnd=2)
        self.assertIs(kr.scores_adjust(None, other, scores), scores)
        rebellion, rscores = self.rebellion()
        tp._guide['spacegiants_rules'] = False
        self.assertIs(kr.scores_adjust(None, rebellion, rscores), rscores)

    def test_cut_bad_unchanged(self):
        me = player()
        action = {'type': 'ResearchAdvance', 'tech_tile_choice': {'kind': 'Advanced', 'track': 'Economy'}}
        board = snap([], me=me)
        board['state']['research_board']['advanced_tech_tiles'] = [11, 12, 19, 9, 16, 1]
        self.assertIs(tp._bad_advanced(board['state'], me, action), True)
        tp._guide['spacegiants_rules'] = False
        self.assertIs(tp._bad_advanced(board['state'], me, action), True)

    def test_switch_entry(self):
        entry = tp.SWITCHES['spacegiants_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E678', True))
        self.assertTrue(entry['what'].endswith('advanced tile order not coded'))
        self.assertFalse(self.saved.get('spacegiants_rules'))


if __name__ == '__main__':
    unittest.main()
