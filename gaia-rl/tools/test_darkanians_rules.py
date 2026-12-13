"""darkanians_rules (E676): the Darkanians rules as bans and orders; off in the base, Darkanians only."""
import unittest
from unittest import mock

import teacher_patches as tp
import darkanians_rules as kr
from current_actions.conservation import blocked

BOARD_NONE = [12, 12, 12, 9, 16, 1]              # no pass or good tile above any track (slots TF, Nav, AI, Gaia, Eco, Sci)
BOARD_ECO7 = [12, 12, 12, 9, 7, 1]               # pass tile 7 above Economy
BOARD_NAV14 = [12, 14, 12, 9, 16, 1]             # pass tile 14 above Navigation
BOARD_AI_GOOD = [12, 12, 4, 9, 16, 1]            # GOOD_ADVANCED tile 4 above AI (slot 2)


def player(faction='Darkanians', structures=('Mine', 'Mine'), hexes=None, booster=None, explored=(), nav=0, eco=0,
           levels=None):
    hexes = hexes or [f'{n},0' for n in range(len(structures))]
    tracks = {'navigation': nav, 'gaia': 0, 'ai': 0, 'terraforming': 0, 'economy': eco, 'science': 0}
    tracks.update(levels or {})
    return {'faction': faction, 'player_id': 0, 'booster': booster, 'research_tracks': tracks,
            'structures': [{'kind': k, 'hex': h} for k, h in zip(structures, hexes)],
            'tech_tiles': [], 'covered_tech_tiles': [], 'advanced_tech_tiles': [], 'federation_tokens': [],
            'passed': False, 'explored_ships': list(explored), 'gaiaformers_total': 0, 'gaiaformers_deployed': 0,
            'gaiaformers_in_gaia_area': 0,
            'resources': {'power': {'bowl1': 5, 'bowl2': 4, 'bowl3': 0}, 'qic': 1, 'credits': 10, 'ore': 4,
                          'knowledge': 4, 'spent_gaia_formers': 0}}


def planet(kind, owner=None, gaia_formed=False):
    return {'planet': {'planet_type': kind, 'owner': owner, 'is_gaia_formed': gaia_formed}, 'structures': []}


def snap(actions, me=None, rnd=2, board=None, round_tiles=None, hexes=None, others=('Geodens',), mars=None):
    seats = [me or player(), *[player(f, hexes=['9,9']) for f in others]]
    state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': seats,
             'board': {'hexes': hexes or {}, 'spaceship_tiles': ({'TFMars': mars} if mars else {})},
             'round_tiles': round_tiles or [], 'final_scoring_tiles': [], 'used_power_actions': [],
             'research_board': {'advanced_tech_tiles': board or BOARD_NONE, 'tech_tile_slots': [5, 6, 7, 9, 2, 3, 4, 8, 10]}}
    return {'player': 0, 'state': state, 'steps': 1, 'decision_id': 7,
            'candidates': [{'action': a} for a in actions]}


def upgrade(to, tile=None, track='Economy'):
    action = {'type': 'Upgrade', 'coord': '1,0', 'to': to}
    if tile is not None:
        action['tech_tile_choice'] = {'kind': 'Standard', 'tile': tile, 'advance_track': track}
    return action


def values(scores):
    return [s[0] for s in scores]


class DarkaniansRulesTest(unittest.TestCase):
    def setUp(self):
        self.saved = dict(tp._guide)
        tp._guide['darkanians_rules'] = True
        tp.SWITCH_HITS.clear()

    def tearDown(self):
        tp._guide.clear()
        tp._guide.update(self.saved)
        tp.SWITCH_HITS.clear()

    def test_on_and_ours(self):
        snapshot = snap([])
        self.assertIsNotNone(kr.ours(snapshot))
        self.assertIsNone(kr.ours(snap([], me=player('Terrans'))))
        tp._guide['darkanians_rules'] = False
        self.assertIsNone(kr.ours(snapshot))

    # A-1 starting boosters, supply count
    def test_first_boosters_need_tfmars_near_and_no_moweyds(self):
        near = snap([], rnd=1, mars='2,0')
        me = near['state']['players'][0]
        self.assertEqual(kr.first_boosters(near, me), (12, 5))
        self.assertEqual(tp._faction_first_boosters(near, me), (12, 5))
        far = snap([], rnd=1, mars='9,9')
        self.assertEqual(kr.first_boosters(far, far['state']['players'][0]), ())
        self.assertEqual(kr.first_boosters(snap([], rnd=1), me), ())
        moweyds = snap([], rnd=1, mars='2,0', others=('Moweyds',))
        self.assertEqual(kr.first_boosters(moweyds, me), ())

    def test_first_boosters_order_in_tier_key(self):
        near = snap([], rnd=1, mars='2,0')
        keys = {b: tp.booster_tier_key(near, b) for b in (12, 5, 2, 8)}
        self.assertGreater(keys[12], keys[5])
        self.assertGreater(keys[5], keys[2])
        self.assertGreater(keys[5], keys[8])
        tp._guide['darkanians_rules'] = False
        self.assertEqual(tp._faction_first_boosters(near, near['state']['players'][0]), ())
        self.assertEqual(tp.booster_tier_value(near, 12) + 0.0, tp.booster_tier_value(near, 12))
        self.assertLess(tp.booster_tier_value(near, 12), 1000.0)
        tp._guide['darkanians_rules'] = True
        other = snap([], me=player('Terrans'), rnd=1, mars='2,0')
        self.assertLess(tp.booster_tier_value(other, 12), 1000.0)
        self.assertEqual(tp._faction_first_boosters(other, other['state']['players'][0]), ())

    def test_instant_booster_counts_as_supply(self):
        held = snap([], me=player(booster=5), rnd=1)
        self.assertEqual(tp.darkanian_terraforming(held), 1)
        tp._guide['darkanians_rules'] = False
        self.assertEqual(tp.darkanian_terraforming(held), 0)
        tp._guide['darkanians_rules'] = True
        terraform = snap([], me=player(booster=12), rnd=1)
        self.assertEqual(tp.darkanian_terraforming(terraform), 1)

    # D-1 Economy 4, D-2 Terraforming cap, A-2 cap 3
    def test_economy_cap_lifted_when_it_pays(self):
        base = {'economy': 2, 'terraforming': 0}
        state = snap([], board=BOARD_ECO7)['state']
        caps = kr.track_caps(state, player(), base)
        self.assertEqual(caps['economy'], 4)
        self.assertNotIn('terraforming', caps)
        stays = kr.track_caps(snap([])['state'], player(), base)
        self.assertEqual(stays['economy'], 2)
        self.assertNotIn('terraforming', stays)
        research = snap([], rnd=2, round_tiles=[{'condition': 'X'}, {'condition': 'ResearchAdvance'}])['state']
        self.assertEqual(kr.track_caps(research, player(), base)['economy'], 4)
        later = snap([], rnd=1, round_tiles=[{'condition': 'X'}, {'condition': 'ResearchAdvance'}])['state']
        self.assertEqual(kr.track_caps(later, player(), base)['economy'], 2)
        self.assertNotIn('economy', kr.track_caps(state, player(), {}))

    def test_economy_counted_reached_level(self):
        empty = snap([])['state']                      # tile slot empty, no research round
        self.assertEqual(kr.economy_counted(empty, player(levels={'economy': 4}), 2), 4)
        self.assertEqual(kr.economy_counted(empty, player(levels={'economy': 3}), 2), 3)
        self.assertEqual(kr.economy_counted(empty, player(levels={'economy': 5}), 2), 4)
        self.assertEqual(kr.economy_counted(empty, player(levels={'economy': 2}), 2), 2)
        self.assertEqual(kr.economy_counted(empty, player(levels={'economy': 1}), 2), 2)
        self.assertEqual(kr.economy_counted(snap([], board=BOARD_ECO7)['state'], player(), 2), 4)
        self.assertEqual(kr.track_caps(empty, player(levels={'economy': 4}), {'economy': 2})['economy'], 2)

    def test_caps_through_hooks_and_off(self):
        me = player()
        state = snap([], me=me, board=BOARD_ECO7)['state']
        with mock.patch.object(tp, '_part', return_value=True):
            caps = tp._track_caps(me, state=state)
            self.assertEqual(caps['economy'], 4)
            self.assertNotIn('terraforming', caps)
            self.assertEqual(tp._track_caps(me)['economy'], 2)               # no state: unchanged mj01 cap
            tp._guide['darkanians_rules'] = False
            caps = tp._track_caps(me, state=state)
            self.assertEqual((caps['economy'], caps['terraforming']), (2, 0))
            other = player('Terrans')
            tp._guide['darkanians_rules'] = True
            self.assertEqual(tp._track_caps(other, state=state)['economy'], 2)

    def test_income_counted_to_four_when_it_pays(self):
        me = player(eco=4)
        paid = snap([], me=me, board=BOARD_ECO7)['state']
        paid['research_board']['economy_research_tile_side'] = 'Power'
        unpaid = snap([], me=me)['state']
        unpaid['research_board']['economy_research_tile_side'] = 'Power'
        with mock.patch.object(tp, '_part', return_value=True):
            self.assertEqual(sum(tp._track_income_excess(paid, me)), 0)
            self.assertEqual(sum(tp._track_income_excess(unpaid, me)), 0)     # Economy 4 reached: counted although the slot is empty
            self.assertNotEqual(tp._track_income_excess(unpaid, player(eco=5)), tp._track_income_excess(unpaid, me))
            tp._guide['darkanians_rules'] = False
            self.assertGreater(sum(tp._track_income_excess(paid, me)), 0)

    def test_academy_without_institute_caps_other_tracks_at_three(self):
        academy = player(structures=('Academy', 'Mine'))
        state = snap([], me=academy)['state']
        caps = kr.track_caps(state, academy, {})
        self.assertEqual({t: caps[t] for t in kr.CAPPED_TRACKS}, {t: 3 for t in kr.CAPPED_TRACKS})
        self.assertNotIn('navigation', caps)
        self.assertNotIn('economy', caps)
        council = player(structures=('Academy', 'PlanetaryInstitute'))
        self.assertEqual(kr.track_caps(state, council, {}), {})
        self.assertEqual(kr.track_caps(state, player(), {}), {})
        good = snap([], me=academy, board=BOARD_AI_GOOD)['state']
        self.assertNotIn('ai', kr.track_caps(good, academy, {}))
        self.assertEqual(kr.track_caps(good, academy, {})['gaia'], 3)
        self.assertEqual(kr.track_caps(state, academy, {'ai': 2})['ai'], 2)

    def test_prune_tracks_hook(self):
        academy = player(structures=('Academy', 'Mine'), levels={'economy': 4, 'ai': 3})
        state = snap([], me=academy)['state']
        with mock.patch.dict(tp.FACTION_TRACKS, {'Darkanians': ('ai', 'economy')}):
            self.assertEqual(tp.prune_tracks(academy, state, 0), {'economy', 'navigation'})     # AI 3 is at the academy cap
            tp._guide['darkanians_rules'] = False
            self.assertEqual(tp.prune_tracks(academy, state, 0), {'ai', 'economy', 'navigation'})

    # A-3 academy
    def test_academy_kind(self):
        actions = [upgrade({'Academy': 'Qic'}), upgrade({'Academy': 'Science'}), upgrade('ResearchLab')]
        scores = [(9.0, 'q'), (8.0, 's'), (7.0, 'r')]
        out = tp.academy_kind_scores(None, snap(actions), scores)
        self.assertEqual([blocked(s) for s in out], [True, False, False])
        rebel = snap(actions, me=player(explored=[1]))
        out = tp.academy_kind_scores(None, rebel, scores)
        self.assertEqual([blocked(s) for s in out], [False, True, False])
        tp._guide['darkanians_rules'] = False
        self.assertEqual([blocked(s) for s in tp.academy_kind_scores(None, snap(actions), scores)], [False] * 3)
        tp._guide['darkanians_rules'] = True
        other = snap(actions, me=player('Terrans'))
        self.assertEqual([blocked(s) for s in tp.academy_kind_scores(None, other, scores)], [False] * 3)

    # A-4 research under a pass tile
    def research(self, board, nav=0, eco=0):
        actions = [{'type': 'ResearchAdvance', 'track': t} for t in ('Navigation', 'Economy', 'Science')]
        return snap(actions, me=player(nav=nav, eco=eco), board=board), [(9.0, 'nav'), (5.0, 'eco'), (8.0, 'sci')]

    def test_research_leads_the_track_under_a_pass_tile(self):
        snapshot, scores = self.research(BOARD_ECO7)
        out = kr.research_scores(snapshot, scores, snapshot['state']['players'][0])
        self.assertEqual(values(out), [5.0, 9.0, 8.0])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'darkanians_rules')
        snapshot, scores = self.research(BOARD_NAV14)
        self.assertEqual(values(kr.research_scores(snapshot, scores, snapshot['state']['players'][0])), [9.0, 5.0, 8.0])
        snapshot, scores = self.research(BOARD_NONE)
        self.assertIs(kr.research_scores(snapshot, scores, snapshot['state']['players'][0]), scores)
        snapshot, scores = self.research(BOARD_ECO7, eco=4)
        self.assertIs(kr.research_scores(snapshot, scores, snapshot['state']['players'][0]), scores)

    def test_research_economy_before_navigation_and_tile_variants(self):
        both = [12, 14, 12, 9, 7, 1]
        snapshot, scores = self.research(both)
        self.assertEqual(values(kr.research_scores(snapshot, scores, snapshot['state']['players'][0])), [5.0, 9.0, 8.0])
        variants = [upgrade('ResearchLab', 3, 'Navigation'), upgrade('ResearchLab', 3, 'Economy')]
        pair = snap(variants, board=BOARD_ECO7)
        out = kr.research_scores(pair, [(9.0, 'n'), (2.0, 'e')], pair['state']['players'][0])
        self.assertEqual(values(out), [2.0, 9.0])

    def test_research_off_and_other_faction(self):
        snapshot, scores = self.research(BOARD_ECO7)
        tp._guide['darkanians_rules'] = False
        self.assertIs(kr.scores_adjust(None, snapshot, scores), scores)
        tp._guide['darkanians_rules'] = True
        other_snap = snap(snapshot['candidates'] and [c['action'] for c in snapshot['candidates']], me=player('Terrans'),
                          board=BOARD_ECO7)
        self.assertIs(kr.scores_adjust(None, other_snap, scores), scores)

    # A-5 T F Mars action first
    def tfmars(self, **kwargs):
        actions = [{'type': 'Build', 'coord': '5,5'}, {'type': 'TFMarsGaiaFormation', 'coord': '6,5'},
                   {'type': 'SpaceshipCreditTerraform', 'coord': '7,5'}, {'type': 'Pass', 'booster_id': 3}]
        return snap(actions, **kwargs), [(9.0, 'build'), (2.0, 'form'), (3.0, 'credit'), (1.0, 'pass')]

    def test_tfmars_action_leads(self):
        snapshot, scores = self.tfmars(me=player(explored=[2]))
        out = kr.tfmars_scores(snapshot, scores, snapshot['state']['players'][0])
        self.assertEqual(values(out), [3.0, 2.0, 9.0, 1.0])            # the better of the two T F Mars moves takes the top
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'darkanians_rules')

    def test_tfmars_action_not_when_unexplored_blocked_or_moweyds(self):
        snapshot, scores = self.tfmars()
        self.assertIs(kr.tfmars_scores(snapshot, scores, snapshot['state']['players'][0]), scores)
        snapshot, scores = self.tfmars(me=player(explored=[2]))
        blocked_scores = [scores[0], tp._block_out(scores, {1, 2}, 'x')[1], tp._block_out(scores, {1, 2}, 'x')[2], scores[3]]
        self.assertIs(kr.tfmars_scores(snapshot, blocked_scores, snapshot['state']['players'][0]), blocked_scores)
        rival = snap(snapshot['candidates'] and [c['action'] for c in snapshot['candidates']], me=player(explored=[2]),
                     others=('Moweyds',))
        rival['state']['players'][1]['explored_ships'] = [2]
        self.assertIs(kr.tfmars_scores(rival, scores, rival['state']['players'][0]), scores)
        rival['state']['players'][1]['explored_ships'] = [0]           # a Moweyds seat that explored another ship: still on
        self.assertEqual(values(kr.tfmars_scores(rival, scores, rival['state']['players'][0])), [3.0, 2.0, 9.0, 1.0])
        top = [(1.0, 'build'), (9.0, 'form'), (3.0, 'credit'), (2.0, 'pass')]
        self.assertIs(kr.tfmars_scores(snapshot, top, snapshot['state']['players'][0]), top)

    # A-6 planet types booster
    def passes(self, rnd=2, owners=4):
        kinds = ['Oxide', 'Ice', 'Swamp', 'Volcanic', 'Desert'][:owners]
        hexes = {f'{n},5': planet(k, owner=0) for n, k in enumerate(kinds)}
        actions = [{'type': 'Pass', 'booster_id': b} for b in (3, 10, 7)]
        return snap(actions, rnd=rnd, hexes=hexes), [(9.0, 'a'), (2.0, 'b'), (8.0, 'c')]

    def test_planet_types_pass_booster(self):
        snapshot, scores = self.passes()
        out = kr.pass_scores(snapshot, scores, snapshot['state']['players'][0])
        self.assertEqual(values(out), [2.0, 9.0, 8.0])
        self.assertEqual(tp.SWITCH_HITS[-1][0], 'darkanians_rules')
        snapshot, scores = self.passes(owners=3)
        self.assertIs(kr.pass_scores(snapshot, scores, snapshot['state']['players'][0]), scores)
        snapshot, scores = self.passes(rnd=1)
        self.assertIs(kr.pass_scores(snapshot, scores, snapshot['state']['players'][0]), scores)
        snapshot, scores = self.passes()
        snapshot['state']['board']['hexes']['9,5'] = planet('Transdim', owner=0, gaia_formed=True)
        self.assertEqual(kr.planet_types(snapshot['state'], 0), 5)
        self.assertEqual(kr.planet_types(self.passes(owners=3)[0]['state'], 0), 3)

    def test_scores_adjust_off(self):
        snapshot, scores = self.passes()
        self.assertEqual(values(kr.scores_adjust(None, snapshot, scores)), [2.0, 9.0, 8.0])
        tp._guide['darkanians_rules'] = False
        self.assertIs(kr.scores_adjust(None, snapshot, scores), scores)
        tp._guide['darkanians_rules'] = True
        other = snap([c['action'] for c in snapshot['candidates']], me=player('Terrans'), rnd=2,
                     hexes=snapshot['state']['board']['hexes'])
        self.assertIs(kr.scores_adjust(None, other, scores), scores)

    def test_cut_bad_unchanged(self):
        me = player()
        state = snap([], me=me)['state']
        action = {'type': 'ResearchAdvance', 'tech_tile_choice': {'kind': 'Advanced', 'track': 'Economy'}}
        board = snap([], me=me, board=[11, 12, 19, 9, 16, 1])['state']
        self.assertIs(tp._bad_advanced(board, me, action), True)
        tp._guide['darkanians_rules'] = False
        self.assertIs(tp._bad_advanced(board, me, action), True)

    def test_switch_entry(self):
        entry = tp.SWITCHES['darkanians_rules']
        self.assertEqual((entry['status'], entry['entry'], entry['hits']), ('trial', 'E676', True))
        self.assertTrue(entry['what'].endswith('advanced tile order not coded'))
        self.assertFalse(self.saved.get('darkanians_rules'))


if __name__ == '__main__':
    unittest.main()
