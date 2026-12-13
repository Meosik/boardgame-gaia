"""advanced_lead (E682): faction advanced tile order, B grade and above only; off in the base."""
import unittest

import advanced_lead as al
import teacher_patches as tp
import bescods_rules

# TRACK_ORDER: Terraforming, Navigation, ArtificialIntelligence, GaiaProject, Economy, Science
BOARD = [17, 22, 8, 9, 10, 4]


def player(faction, structures=('Mine',), levels=None, ships=()):
    tracks = {'navigation': 0, 'gaia': 0, 'ai': 0, 'terraforming': 0, 'economy': 0, 'science': 0}
    tracks.update(levels or {})
    return {'faction': faction, 'player_id': 0, 'research_tracks': tracks,
            'structures': [{'kind': k, 'hex': f'{n},0'} for n, k in enumerate(structures)],
            'explored_ships': list(ships), 'tech_tiles': [], 'covered_tech_tiles': [], 'federation_tokens': []}


def snap(me, tracks, rnd=3, board=None, opponent='Geodens'):
    actions = [{'type': 'Upgrade', 'hex': '0,0', 'target': 'ResearchLab',
                'tech_tile_choice': {'kind': 'Advanced', 'track': t, 'covered_tile': 5}} for t in tracks]
    actions.append({'type': 'Pass', 'booster_id': 3})
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [me, player(opponent)],
             'research_board': {'advanced_tech_tiles': board or BOARD}}
    return {'player': 0, 'state': state, 'steps': 1, 'candidates': [{'action': a} for a in actions]}


def flat(n, top=0):
    return [(10.0 if i == top else 1.0 - 0.1 * i, 'base') for i in range(n)]


def top(scores):
    return max(range(len(scores)), key=lambda i: scores[i][0])


class AdvancedLeadTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['advanced_lead'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_switch_registered_and_off_by_default(self):
        self.assertIn('advanced_lead', tp.SWITCHES)
        tp._guide.pop('advanced_lead')
        s = snap(player('BalTaks'), ['Science', 'GaiaProject'])
        scores = flat(3, top=1)
        self.assertIs(al.scores_adjust(None, s, scores), scores)

    def test_grades(self):
        me = player('BalTaks')
        for t in (11, 7, 4, 8, 22, 17, 21, 20, 3, 19, 13, 10, 2):
            self.assertTrue(al.b_plus(t, me), t)
        for t in (1, 5, 6, 9, 12, 15, 16, 14):
            self.assertFalse(al.b_plus(t, me), t)
        self.assertTrue(al.b_plus(14, player('BalTaks', ships=(tp.ECLIPSE_SHIP,))))

    def test_lifts_lead_over_c_top(self):
        # BalTaks lead starts with 4 (Science column); top is 9 (Gaia column, C)
        s = snap(player('BalTaks'), ['GaiaProject', 'Science'])
        out = al.scores_adjust(None, s, flat(3, top=0))
        self.assertEqual(top(out), 1)
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'advanced_lead')

    def test_c_tiles_never_lead_or_replace(self):
        # Gleens avoid 3 only; board with C tiles everywhere but one avoided 3: top 3 has no B+ replacement
        board = [9, 3, 12, 16, 1, 6]
        s = snap(player('Gleens'), ['Navigation', 'Terraforming'], board=board)
        scores = flat(3, top=0)
        self.assertEqual(top(al.scores_adjust(None, s, scores)), 0)

    def test_avoid_moves_to_b_plus(self):
        # BalTaks avoid 7; 7 on top, 17 (A, not in lead) and 9 (C) present -> 17, never 9
        board = [7, 17, 9, 12, 16, 1]
        s = snap(player('BalTaks'), ['Terraforming', 'GaiaProject', 'Navigation'], board=board)
        out = al.scores_adjust(None, s, flat(4, top=0))
        self.assertEqual(top(out), 2)

    def test_immediate_tiles_wait_for_round_5(self):
        # Terrans lead (4, 10, 2): board without 4; 10 (Economy) vs 8 (AI) on top
        board = [17, 22, 8, 9, 10, 12]
        s = snap(player('Terrans', levels={'science': 3}), ['ArtificialIntelligence', 'Economy'], rnd=3, board=board)
        self.assertEqual(top(al.scores_adjust(None, s, flat(3, top=0))), 0)
        s = snap(player('Terrans', levels={'science': 3}), ['ArtificialIntelligence', 'Economy'], rnd=5, board=board)
        self.assertEqual(top(al.scores_adjust(None, s, flat(3, top=0))), 1)

    def test_avoid_replacement_respects_round_5(self):
        # Terrans avoid 7 (and 11); round 3, 7 on top, only other tile 10 (immediate) -> unchanged; round 5 -> 10
        board = [7, 10, 9, 12, 16, 1]
        me = player('Terrans', levels={'science': 3})
        s = snap(me, ['Terraforming', 'Navigation'], rnd=3, board=board)
        self.assertEqual(top(al.scores_adjust(None, s, flat(3, top=0))), 0)
        s = snap(me, ['Terraforming', 'Navigation'], rnd=5, board=board)
        self.assertEqual(top(al.scores_adjust(None, s, flat(3, top=0))), 1)

    def test_ambas_22_only_on_navigation(self):
        me = player('Ambas')
        lead, _ = al.orders(snap(me, [])['state'], 0, me)
        self.assertIn(22, lead)
        board = [22, 17, 8, 9, 10, 4]
        lead, _ = al.orders(snap(me, [], board=board)['state'], 0, me)
        self.assertNotIn(22, lead)

    def test_xenos_drops_11_against_ivits(self):
        me = player('Xenos')
        self.assertIn(11, al.orders(snap(me, [])['state'], 0, me)[0])
        self.assertNotIn(11, al.orders(snap(me, [], opponent='Ivits')['state'], 0, me)[0])

    def test_tinkeroids_science_column_first(self):
        board = [17, 22, 8, 9, 10, 19]
        me = player('Tinkeroids')
        self.assertEqual(al.orders(snap(me, [], board=board)['state'], 0, me)[0][0], 19)

    def test_darkanians_untouched(self):
        s = snap(player('Darkanians'), ['GaiaProject', 'Science'])
        scores = flat(3, top=0)
        self.assertIs(al.scores_adjust(None, s, scores), scores)

    def test_older_hooks_step_aside(self):
        tp._guide['bescods_rules'] = True
        s = snap(player('Bescods'), ['GaiaProject', 'Economy'])
        scores = flat(3, top=0)
        self.assertIs(bescods_rules.advanced_tile_scores(s, scores, s['state']['players'][0]), scores)

    def test_every_faction_table_is_b_plus_after_filter(self):
        for f in ('Bescods', 'Nevlas', 'Gleens', 'HadschHallas', 'BalTaks', 'Ambas', 'Itars', 'Xenos', 'Lantids',
                  'Taklons', 'Terrans', 'Geodens', 'Ivits', 'Firaks', 'Moweyds', 'SpaceGiants', 'Tinkeroids'):
            me = player(f)
            for rnd in (1, 3, 5, 6):
                lead, avoid = al.orders(snap(me, [], rnd=rnd)['state'], 0, me)
                self.assertTrue(lead or avoid, (f, rnd))
                self.assertTrue(all(al.b_plus(t, me) for t in lead + avoid), (f, rnd))


if __name__ == '__main__':
    unittest.main()
