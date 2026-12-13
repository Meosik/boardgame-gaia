"""tinkeroids_rules (E679): the Tinkeroids rules as bans and orders; off in the base, Tinkeroids only."""
import unittest
from unittest import mock

import teacher_patches as tp
import tinkeroids_rules as kr
from current_actions.conservation import blocked

TERRAFORM_TILE = {'condition': 'TerraformingStep', 'vp_per_unit': 2}
OTHER_TILE = {'condition': 'BuildMine', 'vp_per_unit': 2}


def player(faction='Tinkeroids', structures=('Mine', 'Mine'), advanced=(), levels=None):
    tracks = {'navigation': 0, 'gaia': 0, 'ai': 0, 'terraforming': 0, 'economy': 0, 'science': 0}
    tracks.update(levels or {})
    return {'faction': faction, 'player_id': 0, 'booster': None, 'research_tracks': tracks,
            'structures': [{'kind': k, 'hex': f'{n},0'} for n, k in enumerate(structures)],
            'tech_tiles': [], 'covered_tech_tiles': [], 'advanced_tech_tiles': list(advanced), 'federation_tokens': [],
            'passed': False, 'explored_ships': [], 'gaiaformers_total': 0, 'gaiaformers_deployed': 0,
            'gaiaformers_in_gaia_area': 0,
            'resources': {'power': {'bowl1': 5, 'bowl2': 4, 'bowl3': 0}, 'qic': 1, 'credits': 10, 'ore': 4,
                          'knowledge': 4, 'spent_gaia_formers': 0}}


def snap(actions, me=None, rnd=1, round_tiles=None, phase=None):
    seats = [me or player(), player('Geodens')]
    state = {'round': rnd, 'phase': phase or {'TinkeroidsTileSelectionPending': {}}, 'players': seats,
             'board': {'hexes': {}, 'spaceship_tiles': {}},
             'round_tiles': round_tiles if round_tiles is not None else [], 'final_scoring_tiles': [],
             'used_power_actions': [],
             'research_board': {'advanced_tech_tiles': [12, 12, 12, 9, 16, 1],
                                'tech_tile_slots': [5, 6, 7, 9, 2, 3, 4, 8, 10]}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7,
            'candidates': [{'action': a} for a in actions]}


def tiles(*ids):
    return [{'type': 'SelectTinkeringTile', 'tile': t} for t in ids]


def values(scores):
    return [s[0] for s in scores]


def fed(token, hexes='a'):
    return {'type': 'FormFederation', 'hexes': hexes, 'satellite_hexes': [], 'token': {'kind': token}}


class TinkeroidsRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['tinkeroids_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(kr.ours(snapshot))
        self.assertIsNone(kr.ours(snap([], me=player('Terrans'))))
        tp._guide['tinkeroids_rules'] = False
        self.assertIsNone(kr.ours(snapshot))

    # D-1 AI joins the guide tracks from round 4
    def test_with_ai(self):
        base = ('science', 'terraforming')
        self.assertEqual(kr.with_ai(snap([], rnd=3)['state'], player(), base), base)
        self.assertEqual(kr.with_ai(snap([], rnd=4)['state'], player(), base), base + ('ai',))
        self.assertEqual(kr.with_ai(snap([], rnd=5)['state'], player(), base), base + ('ai',))
        self.assertEqual(kr.with_ai(None, player(), base), base)                       # no state: unchanged
        self.assertEqual(kr.with_ai(snap([], rnd=4)['state'], player(), base + ('ai',)), base + ('ai',))
        at_cap = player(levels={'ai': 2})
        self.assertEqual(kr.with_ai(snap([], rnd=4)['state'], at_cap, base, {'ai': 2}), base)
        self.assertEqual(kr.with_ai(snap([], rnd=4)['state'], at_cap, base, {'ai': 3}), base + ('ai',))

    def research(self, rnd):
        actions = [{'type': 'ResearchAdvance', 'track': 'ArtificialIntelligence'}, {'type': 'ResearchAdvance', 'track': 'Science'}]
        return snap(actions, rnd=rnd, phase={'ActionPhase': {}}), [(9.0, 'ai'), (3.0, 'sci')]

    def test_track_set_hook(self):
        def part(_player, name):
            return name == 'track_set'
        with mock.patch.object(tp, '_part', side_effect=part):
            snapshot, scores = self.research(4)
            self.assertEqual(values(tp.track_set_scores(None, snapshot, scores)), [9.0, 3.0])      # AI on the tracks
            snapshot, scores = self.research(3)
            self.assertEqual(values(tp.track_set_scores(None, snapshot, scores)), [3.0, 9.0])      # round 3: AI is off
            tp._guide['tinkeroids_rules'] = False
            snapshot, scores = self.research(4)
            self.assertEqual(values(tp.track_set_scores(None, snapshot, scores)), [3.0, 9.0])      # switch off: unchanged
            tp._guide['tinkeroids_rules'] = True
            other = snap(snapshot['candidates'] and [c['action'] for c in snapshot['candidates']], me=player('Terrans'),
                         rnd=4, phase={'ActionPhase': {}})
            with mock.patch.dict(tp.FACTION_TRACKS, {'Terrans': ('science',)}):
                self.assertEqual(values(tp.track_set_scores(None, other, scores)), [3.0, 9.0])

    def test_prune_tracks_hook(self):
        me = player(levels={'terraforming': 1, 'navigation': 2})
        capped = {'Tinkeroids': {'terraforming': 1}}
        with mock.patch.dict(tp.TRACK_CAPS, capped):
            self.assertEqual(tp.prune_tracks(me, snap([], me=me, rnd=4)['state'], 0), {'science', 'ai'})
            self.assertEqual(tp.prune_tracks(me, snap([], me=me, rnd=3)['state'], 0), {'science'})
            self.assertEqual(tp.prune_tracks(me, None, 0), {'science'})                           # no state: unchanged
            tp._guide['tinkeroids_rules'] = False
            self.assertEqual(tp.prune_tracks(me, snap([], me=me, rnd=4)['state'], 0), {'science'})

    def test_prune_tracks_keeps_ai_past_two_track_cut(self):
        me = player(levels={'navigation': 2})                       # Science and Terraforming both below cap (E679 debate 1/1)
        self.assertIn('ai', tp.prune_tracks(me, snap([], me=me, rnd=4)['state'], 0))
        self.assertNotIn('ai', tp.prune_tracks(me, snap([], me=me, rnd=3)['state'], 0))

    # D-2 good tiles
    def test_prune_good(self):
        good = {6, 11}
        for rnd, expected in ((1, {6, 11}), (2, {2, 3, 5, 11}), (3, {2, 3, 5, 11}), (4, {6, 11}), (6, {6, 11})):
            self.assertEqual(kr.prune_good(snap([], rnd=rnd)['state'], good), expected)

    def test_tile_class_hook(self):
        me = player()
        early = snap([], me=me, rnd=2)['state']
        late = snap([], me=me, rnd=4)['state']
        self.assertEqual([tp._tile_class(early, me, t) for t in (2, 3, 5, 6, 11)], ['good', 'good', 'good', 'ok', 'good'])
        self.assertEqual([tp._tile_class(late, me, t) for t in (2, 6, 11)], ['ok', 'good', 'good'])
        tp._guide['tinkeroids_rules'] = False
        self.assertEqual([tp._tile_class(early, me, t) for t in (2, 3, 5, 6, 11)], ['ok', 'ok', 'ok', 'good', 'good'])
        tp._guide['tinkeroids_rules'] = True
        other = player('Terrans')
        self.assertNotEqual(tp._tile_class(snap([], me=other, rnd=2)['state'], other, 5), 'good')   # another faction: not touched

    # A-1 starting boosters
    def test_first_boosters(self):
        snapshot = snap([], rnd=1, phase={'SetupBooster': {}})
        me = snapshot['state']['players'][0]
        with mock.patch.object(tp, '_first_opening_labels', return_value=('1PI+4M', '1PI+1TS+2M')):
            with mock.patch.object(tp, 'instant_gaia_spot', return_value=True):
                self.assertEqual(kr.first_boosters(snapshot, me), (12, 5))
                self.assertEqual(tp._faction_first_boosters(snapshot, me), (12, 5))
            with mock.patch.object(tp, 'instant_gaia_spot', return_value=False):
                self.assertEqual(kr.first_boosters(snapshot, me), (12,))
            tp._guide['tinkeroids_rules'] = False
            self.assertEqual(tp._faction_first_boosters(snapshot, me), ())
            tp._guide['tinkeroids_rules'] = True
            other = snap([], me=player('Terrans'), rnd=1)
            self.assertEqual(tp._faction_first_boosters(other, other['state']['players'][0]), ())
        with mock.patch.object(tp, '_first_opening_labels', return_value=('1PI+1TS+2M', '1PI+4M')):
            self.assertEqual(kr.first_boosters(snapshot, me), ())
            self.assertEqual(tp._faction_first_boosters(snapshot, me), ())
        with mock.patch.object(tp, '_first_opening_labels', return_value=()):
            self.assertEqual(kr.first_boosters(snapshot, me), ())

    def test_booster_order_12_before_5(self):
        snapshot = snap([], rnd=1, phase={'SetupBooster': {}})
        me = snapshot['state']['players'][0]
        with mock.patch.object(tp, '_first_opening_labels', return_value=('1PI+4M',)):
            with mock.patch.object(tp, 'instant_gaia_spot', return_value=True):
                self.assertEqual(kr.booster_pref(snapshot, me, 12, 0.5), 2000.5)
                self.assertEqual(kr.booster_pref(snapshot, me, 5, 0.5), 1000.5)
                self.assertEqual(kr.booster_pref(snapshot, me, 2, 0.5), 0.5)
            with mock.patch.object(tp, 'instant_gaia_spot', return_value=False):
                self.assertEqual(kr.booster_pref(snapshot, me, 5, 0.5), 0.5)                     # 5 only at an instant Gaia spot
            with mock.patch.object(tp, 'booster_tier_value', side_effect=lambda s, b: 0.0):
                with mock.patch.object(tp, 'opening_needs_boosters', return_value=()):
                    with mock.patch.object(tp, 'instant_gaia_spot', return_value=True):
                        keys = {b: tp.booster_tier_key(snapshot, b) for b in (12, 5, 2)}
                        self.assertGreater(keys[12], keys[2])
                        self.assertGreater(keys[5], keys[2])
    def test_booster_value_hook(self):
        snapshot = snap([], rnd=1, phase={'SetupBooster': {}})
        with mock.patch.object(tp, '_first_opening_labels', return_value=('1PI+4M',)):
            with mock.patch.object(tp, 'instant_gaia_spot', return_value=True):
                on = tp.booster_tier_value(snapshot, 5)
                tp._guide['tinkeroids_rules'] = False
                off = tp.booster_tier_value(snapshot, 5)
                self.assertEqual(on - off, 1000.0)
                tp._guide['tinkeroids_rules'] = True
                other = snap([], me=player('Terrans'), rnd=1, phase={'SetupBooster': {}})
                tp._guide['tinkeroids_rules'] = False
                base = tp.booster_tier_value(other, 5)
                tp._guide['tinkeroids_rules'] = True
                self.assertEqual(tp.booster_tier_value(other, 5), base)

    # A-2 round 1 tile 1
    def test_round_one_tile_one_first(self):
        snapshot = snap(tiles(1, 2, 3), rnd=1)
        scores = [(2.0, 'a'), (9.0, 'b'), (5.0, 'c')]
        out = kr.tile_scores(snapshot, scores, snapshot['state']['players'][0])
        self.assertEqual(values(out), [9.0, 2.0, 5.0])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'tinkeroids_rules')
        top = [(9.0, 'a'), (2.0, 'b'), (5.0, 'c')]
        self.assertIs(kr.tile_scores(snapshot, top, snapshot['state']['players'][0]), top)
        blocked_scores = [tp._block_out(scores, {0}, 'x')[0], scores[1], scores[2]]
        self.assertIs(kr.tile_scores(snapshot, blocked_scores, snapshot['state']['players'][0]), blocked_scores)
        later = snap(tiles(1, 2, 3), rnd=2)
        self.assertIs(kr.tile_scores(later, scores, later['state']['players'][0]), scores)       # rounds 2-3: left to the search

    # A-3 rounds 4-6 tile 5
    def late(self, rnd, round_tiles=None, me=None):
        tl = round_tiles if round_tiles is not None else [OTHER_TILE] * 3 + [OTHER_TILE, TERRAFORM_TILE, OTHER_TILE]
        return snap(tiles(4, 5, 6), rnd=rnd, round_tiles=tl, me=me)

    def test_tile_five_in_the_scoring_round(self):
        snapshot = self.late(5)
        scores = [(9.0, 'a'), (2.0, 'b'), (5.0, 'c')]
        out = kr.tile_scores(snapshot, scores, snapshot['state']['players'][0])
        self.assertEqual(values(out), [2.0, 9.0, 5.0])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'tinkeroids_rules')

    def test_tile_five_not_before_the_scoring_round(self):
        snapshot = self.late(4)
        scores = [(1.0, 'a'), (9.0, 'b'), (5.0, 'c')]
        out = kr.tile_scores(snapshot, scores, snapshot['state']['players'][0])
        self.assertEqual(values(out), [1.0, 5.0, 9.0])                                            # 5 off the top
        fine = [(9.0, 'a'), (2.0, 'b'), (5.0, 'c')]
        self.assertIs(kr.tile_scores(snapshot, fine, snapshot['state']['players'][0]), fine)
        held = self.late(4, me=player(advanced=[17]))
        self.assertIs(kr.tile_scores(held, scores, held['state']['players'][0]), scores)          # tile 17: any round
        scoring = self.late(5, me=player(advanced=[17]))
        self.assertEqual(values(kr.tile_scores(scoring, [(9.0, 'a'), (2.0, 'b'), (5.0, 'c')],
                                               scoring['state']['players'][0])), [2.0, 9.0, 5.0])

    def test_tile_five_condition(self):
        none = self.late(5, round_tiles=[OTHER_TILE] * 6)
        scores = [(9.0, 'a'), (2.0, 'b'), (5.0, 'c')]
        self.assertIs(kr.tile_scores(none, scores, none['state']['players'][0]), scores)
        self.assertIsNone(kr.terraform_round(none['state']))
        early_tile = [OTHER_TILE, TERRAFORM_TILE, OTHER_TILE, OTHER_TILE, OTHER_TILE, OTHER_TILE]    # a round 1-3 tile does not count
        self.assertIsNone(kr.terraform_round(snap([], round_tiles=early_tile)['state']))
        last = [OTHER_TILE] * 5 + [{'condition': 'TerraformingStep'}]                               # no vp field: counts
        self.assertEqual(kr.terraform_round(snap([], round_tiles=last)['state']), 6)
        weak = self.late(5, round_tiles=[OTHER_TILE] * 4 + [{'condition': 'TerraformingStep', 'vp_per_unit': 3}, OTHER_TILE])
        self.assertIs(kr.tile_scores(weak, scores, weak['state']['players'][0]), scores)

    # A-5 the tech federation token
    def test_tech_federation_token_first(self):
        actions = [fed(5), fed(12), fed(7, hexes='b')]
        snapshot = snap(actions, rnd=2, phase={'ActionPhase': {}})
        scores = [(9.0, 'a'), (2.0, 'b'), (5.0, 'c')]
        out = kr.fed_token_scores(snapshot, scores, snapshot['state']['players'][0])
        self.assertEqual(values(out), [2.0, 9.0, 5.0])                                            # only inside the same federation
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'tinkeroids_rules')
        for rnd in (1, 6):
            again = snap(actions, rnd=rnd, phase={'ActionPhase': {}})
            self.assertEqual(values(kr.fed_token_scores(again, scores, again['state']['players'][0])), [2.0, 9.0, 5.0])
        top = [(2.0, 'a'), (9.0, 'b'), (5.0, 'c')]
        self.assertIs(kr.fed_token_scores(snapshot, top, snapshot['state']['players'][0]), top)
        alone = snap([fed(12), fed(7, hexes='b')], phase={'ActionPhase': {}})
        two = [(2.0, 'a'), (9.0, 'b')]
        self.assertIs(kr.fed_token_scores(alone, two, alone['state']['players'][0]), two)

    def test_scores_adjust_off_and_other_actor(self):
        snapshot = snap(tiles(1, 2, 3), rnd=1)
        scores = [(2.0, 'a'), (9.0, 'b'), (5.0, 'c')]
        self.assertEqual(values(kr.scores_adjust(None, snapshot, scores)), [9.0, 2.0, 5.0])
        tp._guide['tinkeroids_rules'] = False
        self.assertIs(kr.scores_adjust(None, snapshot, scores), scores)
        tp._guide['tinkeroids_rules'] = True
        other = snap(tiles(1, 2, 3), me=player('Terrans'), rnd=1)
        self.assertIs(kr.scores_adjust(None, other, scores), scores)
        actions = [fed(5), fed(12)]
        two = [(9.0, 'a'), (2.0, 'b')]
        other = snap(actions, me=player('Moweyds'), phase={'ActionPhase': {}})
        self.assertIs(kr.scores_adjust(None, other, two), two)
        tp._guide['tinkeroids_rules'] = False
        mine = snap(actions, phase={'ActionPhase': {}})
        self.assertIs(kr.scores_adjust(None, mine, two), two)

    def test_cut_bad_unchanged(self):
        me = player()
        action = {'type': 'ResearchAdvance', 'tech_tile_choice': {'kind': 'Advanced', 'track': 'Economy'}}
        board = snap([], me=me)
        board['state']['research_board']['advanced_tech_tiles'] = [11, 12, 19, 9, 16, 1]
        self.assertIs(tp._bad_advanced(board['state'], me, action), True)
        tp._guide['tinkeroids_rules'] = False
        self.assertIs(tp._bad_advanced(board['state'], me, action), True)

    def test_switch_entry(self):
        entry = tp.SWITCHES['tinkeroids_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E679', True))
        self.assertTrue(entry['what'].endswith('advanced tile order not coded'))
        self.assertFalse(self.saved.get('tinkeroids_rules'))


if __name__ == '__main__':
    unittest.main()
