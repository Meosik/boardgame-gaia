"""moweyds_rules (E677): the Moweyds rules as bans and orders; off in the base, Moweyds only."""
import unittest
from unittest import mock

import teacher_patches as tp
import moweyds_rules as kr
from current_actions.conservation import blocked


def player(faction='Moweyds', structures=('Mine', 'Mine'), booster=None, bowls=(5, 4, 0)):
    tracks = {'navigation': 0, 'gaia': 0, 'ai': 0, 'terraforming': 0, 'economy': 0, 'science': 0}
    return {'faction': faction, 'player_id': 0, 'booster': booster, 'research_tracks': tracks,
            'structures': [{'kind': k, 'hex': f'{n},0'} for n, k in enumerate(structures)],
            'tech_tiles': [], 'covered_tech_tiles': [], 'advanced_tech_tiles': [], 'federation_tokens': [],
            'passed': False, 'explored_ships': [],
            'resources': {'power': {'bowl1': bowls[0], 'bowl2': bowls[1], 'bowl3': bowls[2]}, 'qic': 1, 'credits': 10,
                          'ore': 4, 'knowledge': 4}}


def snap(actions, me=None, rnd=2):
    seats = [me or player(), player('Geodens')]
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': seats, 'board': {'hexes': {}},
             'round_tiles': [], 'final_scoring_tiles': [], 'used_power_actions': [],
             'research_board': {'advanced_tech_tiles': [12, 12, 12, 9, 16, 1]}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7,
            'candidates': [{'action': a} for a in actions]}


def values(scores):
    return [s[0] for s in scores]


def fed(token, hexes='a'):
    return {'type': 'FormFederation', 'hexes': hexes, 'satellite_hexes': 's', 'token': {'kind': token}}


class MoweydsRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['moweyds_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(kr.ours(snapshot))
        self.assertIsNone(kr.ours(snap([], me=player('Terrans'))))
        tp._guide['moweyds_rules'] = False
        self.assertIsNone(kr.ours(snapshot))

    # D-1 guide tracks by the opening
    def test_guide_tracks_by_opening(self):
        self.assertEqual(kr.guide_tracks(player(structures=('Mine', 'ResearchLab'))), ('navigation', 'gaia', 'ai'))
        self.assertEqual(kr.guide_tracks(player(structures=('Mine', 'Academy'))), ('navigation', 'gaia', 'ai'))
        self.assertEqual(kr.guide_tracks(player(structures=('PlanetaryInstitute', 'Mine'))), ('science', 'ai'))
        self.assertEqual(kr.guide_tracks(player(structures=('PlanetaryInstitute', 'ResearchLab'))), ('science', 'ai'))
        self.assertEqual(kr.guide_tracks(player()), ('science', 'ai'))

    def test_lab_start_floor_and_institute_due(self):
        lab = player(structures=('Mine', 'Academy'))
        council = player(structures=('PlanetaryInstitute', 'Academy'))
        self.assertEqual((kr.nav_floor(lab), kr.nav_floor(council)), (2, 0))
        self.assertEqual(kr.institute_due(lab), ('PlanetaryInstitute', 3))
        self.assertIsNone(kr.institute_due(council))

    def test_tracks_through_hooks_and_off(self):
        lab = player(structures=('Mine', 'ResearchLab'))
        council = player(structures=('PlanetaryInstitute', 'Mine'))
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertEqual(tp._faction_tracks(lab), ('navigation', 'gaia', 'ai'))
            self.assertEqual(tp._faction_tracks(council), ('science', 'ai'))
        self.assertEqual(tp.prune_tracks(lab), {'navigation', 'gaia'})
        self.assertEqual(tp.prune_tracks(council), {'science', 'ai', 'navigation'})
        tp._guide['moweyds_rules'] = False
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertEqual(tp._faction_tracks(lab), ('science', 'ai'))
        self.assertEqual(tp.prune_tracks(lab), {'science', 'ai', 'navigation'})
        tp._guide['moweyds_rules'] = True
        other = player('Terrans', structures=('Mine', 'ResearchLab'))
        with mock.patch.object(tp, '_part', return_value=False):
            self.assertEqual(tp._faction_tracks(other), tp.FACTION_TRACKS.get('Terrans', ()))

    # D-2 artifact floor
    def artifact(self, me):
        snapshot = snap([{'type': 'ExamineArtifact'}, {'type': 'Build', 'coord': '5,5'}], me=me)
        return snapshot, [(9.0, 'artifact'), (5.0, 'build')]

    def run_artifact(self, me):
        snapshot, scores = self.artifact(me)
        with mock.patch.object(tp, '_part', return_value=True):
            return values(tp.artifact_tokens_scores(None, snapshot, scores))

    def test_artifact_floor_two_with_income(self):
        self.assertEqual(self.run_artifact(player(bowls=(5, 4, 0))), [9.0, 5.0])     # 3 left, 3 + 0 = 3? no income: 3 left
        self.assertEqual(self.run_artifact(player(bowls=(4, 4, 0), structures=('PlanetaryInstitute', 'Mine'))), [9.0, 5.0])
        self.assertEqual(self.run_artifact(player(bowls=(4, 4, 0))), [5.0, 9.0])     # 2 left, no income: 2 < 3
        self.assertEqual(self.run_artifact(player(bowls=(4, 4, 0), booster=2)), [5.0, 9.0])   # booster tokens are not sure income
        self.assertEqual(self.run_artifact(player(bowls=(4, 4, 0), booster=2, structures=('PlanetaryInstitute',))), [9.0, 5.0])  # 2 + 1
        self.assertEqual(self.run_artifact(player(bowls=(3, 4, 0), structures=('PlanetaryInstitute',))), [5.0, 9.0])  # 1 left
        self.assertEqual(self.run_artifact(player(bowls=(6, 4, 0))), [9.0, 5.0])     # 4 left: the usual floor

    def test_artifact_floor_off_and_other_faction(self):
        me = player(bowls=(4, 4, 0), structures=('PlanetaryInstitute', 'Mine'))
        tp._guide['moweyds_rules'] = False
        self.assertEqual(self.run_artifact(me), [5.0, 9.0])
        tp._guide['moweyds_rules'] = True
        other = player('Darkanians', bowls=(4, 4, 0), structures=('PlanetaryInstitute', 'Mine'))
        self.assertEqual(self.run_artifact(other), [5.0, 9.0])
        self.assertEqual(kr.artifact_ok(me, 1), False)
        self.assertEqual(kr.artifact_ok(me, 2), True)

    # A-2 tech federation token first
    def test_tech_federation_token_leads_same_federation(self):
        snapshot = snap([fed(1), fed(12), fed(5)])
        scores = [(9.0, 'a'), (2.0, 'b'), (3.0, 'c')]
        out = kr.scores_adjust(None, snapshot, scores)
        self.assertEqual(values(out), [2.0, 9.0, 3.0])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'moweyds_rules')

    def test_tech_federation_token_keeps_other_federations_apart(self):
        snapshot = snap([fed(1, 'a'), fed(12, 'b'), fed(5, 'b')])
        scores = [(9.0, 'a'), (2.0, 'b'), (3.0, 'c')]
        self.assertEqual(values(kr.scores_adjust(None, snapshot, scores)), [9.0, 3.0, 2.0])
        alone = snap([fed(12, 'a'), fed(1, 'b')])
        scores = [(1.0, 'a'), (9.0, 'b')]
        self.assertIs(kr.scores_adjust(None, alone, scores), scores)

    def test_tech_federation_token_blocked_and_leading(self):
        snapshot = snap([fed(1), fed(12)])
        base = [(9.0, 'a'), (2.0, 'b')]
        blocked_scores = tp._block_out(base, {1}, 'x')
        self.assertIs(kr.scores_adjust(None, snapshot, blocked_scores), blocked_scores)
        self.assertTrue(blocked(blocked_scores[1]))
        top = [(2.0, 'a'), (9.0, 'b')]
        self.assertIs(kr.scores_adjust(None, snapshot, top), top)

    # A-3 ship 3 QIC actions
    def ships(self, rnd):
        actions = [{'type': 'TFMarsTechBonus'}, {'type': 'RebellionGainTechTile'}, {'type': 'EclipsePlanetTypeBonus'},
                   {'type': 'TwilightReplayFederationToken'}, {'type': 'Build', 'coord': '5,5'}]
        return snap(actions, rnd=rnd), [(9.0, 'mars'), (2.0, 'reb'), (4.0, 'eclipse'), (3.0, 'twi'), (8.0, 'build')]

    def test_rebellion_first_in_rounds_one_to_three(self):
        for rnd in (1, 2, 3):
            snapshot, scores = self.ships(rnd)
            out = kr.scores_adjust(None, snapshot, scores)
            self.assertEqual(values(out), [2.0, 9.0, 4.0, 3.0, 8.0])
            self.assertEqual(tp.SWITCH_HITS[-1][0], 'moweyds_rules')

    def test_rebellion_behind_from_round_four(self):
        snapshot, scores = self.ships(4)
        self.assertIs(kr.scores_adjust(None, snapshot, scores), scores)              # Rebellion already behind
        raised = [(2.0, 'mars'), (9.0, 'reb'), (4.0, 'eclipse'), (3.0, 'twi'), (8.0, 'build')]
        out = kr.scores_adjust(None, snapshot, raised)
        self.assertEqual(values(out), [2.0, 4.0, 9.0, 3.0, 8.0])                       # the best other ship takes the lead
        later = self.ships(6)[0]
        self.assertEqual(values(kr.scores_adjust(None, later, raised)), [2.0, 4.0, 9.0, 3.0, 8.0])

    def test_ships_blocked_or_alone(self):
        snapshot, scores = self.ships(2)
        gone = tp._block_out(scores, {0, 2, 3}, 'x')
        self.assertIs(kr.scores_adjust(None, snapshot, gone), gone)                   # only Rebellion live
        no_reb = snap([{'type': 'TFMarsTechBonus'}, {'type': 'EclipsePlanetTypeBonus'}], rnd=2)
        pair = [(9.0, 'a'), (2.0, 'b')]
        self.assertIs(kr.scores_adjust(None, no_reb, pair), pair)

    def test_switch_off_and_other_faction(self):
        snapshot, scores = self.ships(2)
        fedsnap = snap([fed(1), fed(12)])
        tp._guide['moweyds_rules'] = False
        self.assertIs(kr.scores_adjust(None, snapshot, scores), scores)
        pair_off = [(9.0, 'a'), (2.0, 'b')]
        self.assertIs(kr.scores_adjust(None, fedsnap, pair_off), pair_off)
        tp._guide['moweyds_rules'] = True
        other = snap([c['action'] for c in snapshot['candidates']], me=player('Terrans'), rnd=2)
        self.assertIs(kr.scores_adjust(None, other, scores), scores)
        other_fed = snap([fed(1), fed(12)], me=player('Terrans'))
        pair = [(9.0, 'a'), (2.0, 'b')]
        self.assertIs(kr.scores_adjust(None, other_fed, pair), pair)

    def test_cut_bad_unchanged(self):
        me = player()
        action = {'type': 'ResearchAdvance', 'tech_tile_choice': {'kind': 'Advanced', 'track': 'Economy'}}
        board = snap([], me=me)['state']
        board['research_board']['advanced_tech_tiles'] = [11, 12, 19, 9, 16, 1]
        before = tp._bad_advanced(board, me, action)
        tp._guide['moweyds_rules'] = False
        self.assertEqual(tp._bad_advanced(board, me, action), before)

    def test_switch_entry(self):
        entry = tp.SWITCHES['moweyds_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E677', True))
        self.assertTrue(entry['what'].endswith('advanced tile order not coded'))
        self.assertFalse(self.saved.get('moweyds_rules'))


if __name__ == '__main__':
    unittest.main()
