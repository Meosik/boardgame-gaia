"""owner_bans: no 6-credit trading station, Navigation first instead of QIC range (owner 2026-12-13, E688)."""
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import owner_bans
from current_actions.conservation import BLOCKED, PREFIX, blocked


def hexes(*mine, theirs=()):
    cells = {f'{q},0': {'planet': None, 'structures': []} for q in range(-1, 5)}
    for coord in mine:
        cells[coord]['structures'].append({'owner': 0, 'hex': coord})
    for coord in theirs:
        cells[coord]['structures'].append({'owner': 1, 'hex': coord})
    return cells


def snap(actions, cells, knowledge=4, navigation=1, faction='Xenos'):
    me = {'player_id': 0, 'faction': faction, 'tech_tiles': [], 'covered_tech_tiles': [],
          'research_tracks': {'navigation': navigation}, 'resources': {'knowledge': knowledge}}
    other = {'player_id': 1, 'faction': 'Terrans', 'tech_tiles': [], 'covered_tech_tiles': [],
             'research_tracks': {'navigation': 0}, 'resources': {'knowledge': 0}}
    return {'player': 0, 'steps': 1,
            'state': {'phase': 'ActionPhase', 'players': [me, other], 'board': {'hexes': cells}},
            'candidates': [{'action': a} for a in actions]}


def ts(coord):
    return {'type': 'Upgrade', 'to': 'TradingStation', 'coord': coord}


NAV = {'type': 'ResearchAdvance', 'track': 'Navigation'}
PASS = {'type': 'Pass'}


def live(scores):
    return [not blocked(s) for s in scores]


class TradingStationTests(unittest.TestCase):
    def test_six_credit_blocked_three_credit_kept(self):
        # 0,0 has no opponent within 2; 3,0 has one at 4,0 (distance 1)
        cells = hexes('0,0', '3,0', theirs=('4,0',))
        s = snap([ts('0,0'), ts('3,0'), PASS], cells)
        scores = [(1.0, 'a'), (1.0, 'b'), (0.5, 'c')]
        out = owner_bans.ts_cheap_scores(None, s, scores)
        self.assertEqual(live(out), [False, True, True])
        self.assertTrue(out[0][1].startswith(PREFIX))

    def test_distance_two_neighbour_counts(self):
        cells = hexes('0,0', theirs=('2,0',))
        s = snap([ts('0,0'), PASS], cells)
        scores = [(1.0, 'a'), (0.5, 'b')]
        self.assertIs(owner_bans.ts_cheap_scores(None, s, scores), scores)

    def test_menu_never_emptied(self):
        cells = hexes('0,0')
        s = snap([ts('0,0')], cells)
        scores = [(1.0, 'a')]
        self.assertIs(owner_bans.ts_cheap_scores(None, s, scores), scores)

    def test_not_in_action_phase(self):
        cells = hexes('0,0')
        s = snap([ts('0,0'), PASS], cells)
        s['state']['phase'] = 'IncomePhase'
        scores = [(1.0, 'a'), (0.5, 'b')]
        self.assertIs(owner_bans.ts_cheap_scores(None, s, scores), scores)


class NavFirstTests(unittest.TestCase):
    BUILD = {'type': 'Build', 'coord': '2,0'}

    def run_nav(self, **kw):
        cells = hexes('0,0')
        actions = [self.BUILD, NAV, PASS]
        scores = kw.pop('scores', [(1.0, 'a'), (0.8, 'b'), (0.1, 'c')])
        return owner_bans.nav_first_scores(None, snap(actions, cells, **kw), scores), scores

    def test_build_banned_with_knowledge_4(self):
        out, _ = self.run_nav(knowledge=4, navigation=1)
        self.assertEqual(live(out), [False, True, True])

    def test_not_banned_with_knowledge_3(self):
        out, scores = self.run_nav(knowledge=3, navigation=1)
        self.assertIs(out, scores)

    def test_not_banned_when_navigation_blocked(self):
        scores = [(1.0, 'a'), (BLOCKED, PREFIX + 'x'), (0.1, 'c')]
        out, _ = self.run_nav(knowledge=4, navigation=1, scores=scores)
        self.assertIs(out, scores)

    def test_not_banned_for_faction_without_navigation_track(self):
        out, scores = self.run_nav(knowledge=4, navigation=1, faction='Moweyds')
        self.assertIs(out, scores)

    def test_banned_for_navigation_faction(self):
        out, _ = self.run_nav(knowledge=4, navigation=1, faction='Terrans')
        self.assertEqual(live(out), [False, True, True])

    def test_not_banned_at_navigation_0(self):
        out, scores = self.run_nav(knowledge=4, navigation=0)
        self.assertIs(out, scores)


class SourceTracksTests(unittest.TestCase):
    """E809: research only on faction source tracks when an on-source step is offered in the same family."""

    def run_src(self, actions, scores=None, allowed=('economy', 'science')):
        import teacher_patches as tp
        from unittest import mock
        s = snap(actions, hexes('0,0'), faction='Taklons')
        s['state']['research_board'] = {'tech_tile_slots': []}
        player = s['state']['players'][0]
        player['research_tracks'] = {t: 0 for t in tp.TRACK_KEYS.values()}
        scores = scores or [(1.0 - 0.1 * i, str(i)) for i in range(len(actions))]
        with mock.patch.object(tp, '_faction_tracks', lambda p: tuple(allowed)), \
                mock.patch.object(tp, '_track_caps', lambda p, table=True, state=None: {}), \
                mock.patch.object(tp, 'prune_tracks', lambda p, state=None, actor=None: set()):
            return owner_bans.source_tracks_scores(None, s, scores), scores

    def test_research_advance_off_track_blocked(self):
        acts = [{'type': 'ResearchAdvance', 'track': 'ArtificialIntelligence'},
                {'type': 'ResearchAdvance', 'track': 'Economy'}, PASS]
        out, _ = self.run_src(acts)
        self.assertEqual(live(out), [False, True, True])
        self.assertTrue(out[0][1].startswith(PREFIX))

    def test_only_off_track_family_untouched(self):
        acts = [{'type': 'ResearchAdvance', 'track': 'ArtificialIntelligence'},
                {'type': 'ResearchAdvance', 'track': 'Navigation'}, PASS]
        out, scores = self.run_src(acts)
        self.assertIs(out, scores)

    def test_blocked_on_track_does_not_count(self):
        acts = [{'type': 'ResearchAdvance', 'track': 'ArtificialIntelligence'},
                {'type': 'ResearchAdvance', 'track': 'Economy'}, PASS]
        scores = [(1.0, 'a'), (BLOCKED, PREFIX + 'x'), (0.1, 'c')]
        out, _ = self.run_src(acts, scores=scores)
        self.assertIs(out, scores)

    def test_rebellion_different_tiles_untouched(self):
        """E369: a good tile on an off-source column vs another tile on a source column is the tile prune's call."""
        acts = [{'type': 'RebellionGainTechTile', 'tile': 2, 'track': 'ArtificialIntelligence'},
                {'type': 'RebellionGainTechTile', 'tile': 4, 'track': 'Economy'}, PASS]
        out, scores = self.run_src(acts)
        self.assertIs(out, scores)

    def test_same_tile_track_choice(self):
        """A free-track tile: the same tile on AI or Economy -> Economy."""
        tile = {'kind': 'Standard', 'tile': 13}
        acts = [{'type': 'Upgrade', 'coord': '0,0', 'tech_tile_choice': dict(tile, advance_track='ArtificialIntelligence')},
                {'type': 'Upgrade', 'coord': '0,0', 'tech_tile_choice': dict(tile, advance_track='Economy')}, PASS]
        out, _ = self.run_src(acts)
        self.assertEqual(live(out), [False, True, True])

    def test_separate_families_independent(self):
        acts = [{'type': 'ResearchAdvance', 'track': 'ArtificialIntelligence'},
                {'type': 'EclipseResearchBoost', 'track': 'Economy'}, PASS]
        out, scores = self.run_src(acts)
        self.assertIs(out, scores)

    def test_candidate_without_track_untouched(self):
        acts = [{'type': 'Build', 'coord': '1,0'}, {'type': 'ResearchAdvance', 'track': 'Economy'}, PASS]
        out, scores = self.run_src(acts)
        self.assertIs(out, scores)

    def test_prune_tracks_extend_allowed(self):
        import teacher_patches as tp
        from unittest import mock
        acts = [{'type': 'ResearchAdvance', 'track': 'ArtificialIntelligence'},
                {'type': 'ResearchAdvance', 'track': 'Economy'}, PASS]
        s = snap(acts, hexes('0,0'), faction='Taklons')
        s['state']['players'][0]['research_tracks'] = {'ai': 0, 'economy': 0}
        scores = [(1.0, 'a'), (0.8, 'b'), (0.1, 'c')]
        with mock.patch.object(tp, '_faction_tracks', lambda p: ('economy',)), \
                mock.patch.object(tp, '_track_caps', lambda p, table=True, state=None: {}), \
                mock.patch.object(tp, 'prune_tracks', lambda p, state=None, actor=None: {'ai'}):
            out = owner_bans.source_tracks_scores(None, s, scores)
        self.assertIs(out, scores)

    def test_cap_applies_to_prune_extras(self):
        """Taklons Economy at the mj01 cap 2: prune_tracks still lists it, the cap removes it."""
        import teacher_patches as tp
        from unittest import mock
        acts = [{'type': 'ResearchAdvance', 'track': 'Economy'},
                {'type': 'ResearchAdvance', 'track': 'Science'}, PASS]
        s = snap(acts, hexes('0,0'), faction='Taklons')
        s['state']['players'][0]['research_tracks'] = {'economy': 2, 'science': 1}
        scores = [(1.0, 'a'), (0.8, 'b'), (0.1, 'c')]
        with mock.patch.object(tp, '_faction_tracks', lambda p: ('economy', 'science')), \
                mock.patch.object(tp, '_track_caps', lambda p, table=True, state=None: {'economy': 2}), \
                mock.patch.object(tp, 'prune_tracks', lambda p, state=None, actor=None: {'economy', 'science'}):
            out = owner_bans.source_tracks_scores(None, s, scores)
        self.assertEqual(live(out), [False, True, True])


class OreCreditTests(unittest.TestCase):
    """E816: the free conversion ore to credits is never chosen."""

    def test_ore_to_credit_blocked_other_kept(self):
        acts = [{'type': 'FreeAction', 'kind': 'OreToCredit'},
                {'type': 'FreeAction', 'kind': 'PowerToCredit'}, PASS]
        s = snap(acts, hexes('0,0'))
        scores = [(1.0, 'a'), (0.8, 'b'), (0.1, 'c')]
        out = owner_bans.ore_credit_scores(None, s, scores)
        self.assertEqual(live(out), [False, True, True])
        self.assertTrue(out[0][1].startswith(PREFIX))

    def test_no_ore_to_credit_untouched(self):
        acts = [{'type': 'FreeAction', 'kind': 'PowerToCredit'}, PASS]
        s = snap(acts, hexes('0,0'))
        scores = [(1.0, 'a'), (0.1, 'c')]
        self.assertIs(owner_bans.ore_credit_scores(None, s, scores), scores)


def fed(n):
    return {'type': 'FormFederation', 'satellite_hexes': [f'{q},1' for q in range(n)]}


def fed_snap(actions, formed):
    s = snap(actions, hexes('0,0'))
    s['state']['players'][0]['federation_tokens'] = [1]*formed
    return s


class FedSat5Tests(unittest.TestCase):
    def test_six_satellites_blocked(self):
        s = fed_snap([fed(6), PASS], 1)
        scores = [(1.0, 'a'), (0.5, 'b')]
        out = owner_bans.fed_sat5_scores(None, s, scores)
        self.assertEqual(live(out), [False, True])
        self.assertTrue(out[0][1].startswith(PREFIX))

    def test_five_satellites_kept_after_first(self):
        s = fed_snap([fed(5), PASS], 1)
        scores = [(1.0, 'a'), (0.5, 'b')]
        self.assertIs(owner_bans.fed_sat5_scores(None, s, scores), scores)

    def test_first_federation_five_satellites_blocked(self):
        s = fed_snap([fed(5), PASS], 0)
        scores = [(1.0, 'a'), (0.5, 'b')]
        out = owner_bans.fed_sat5_scores(None, s, scores)
        self.assertEqual(live(out), [False, True])

    def test_first_federation_four_satellites_kept(self):
        s = fed_snap([fed(4), PASS], 0)
        scores = [(1.0, 'a'), (0.5, 'b')]
        self.assertIs(owner_bans.fed_sat5_scores(None, s, scores), scores)

    def test_menu_never_emptied(self):
        s = fed_snap([fed(6), fed(7)], 1)
        scores = [(1.0, 'a'), (0.9, 'b')]
        self.assertIs(owner_bans.fed_sat5_scores(None, s, scores), scores)

    def test_remembered_federation_ranking_banned_too(self):
        import teacher_patches as tp
        s = fed_snap([fed(6), PASS], 1)
        scores = [(1.0, 'a'), (0.5, 'b')]
        tp._fed_scores[id(s)] = list(scores)
        try:
            owner_bans.fed_sat5_scores(None, s, scores)
            self.assertEqual(live(tp._fed_scores[id(s)]), [False, True])
        finally:
            tp._fed_scores.pop(id(s), None)

    def test_owner_ban_scores_helper_follows_guide(self):
        import teacher_patches as tp
        s = fed_snap([fed(6), PASS], 1)
        scores = [(1.0, 'a'), (0.5, 'b')]
        saved = tp._guide.get('fed_sat5')
        try:
            tp._guide['fed_sat5'] = True
            self.assertEqual(live(tp._owner_ban_scores(None, s, scores)), [False, True])
            tp._guide['fed_sat5'] = False
            self.assertIs(tp._owner_ban_scores(None, s, scores), scores)
        finally:
            if saved is None:
                tp._guide.pop('fed_sat5', None)
            else:
                tp._guide['fed_sat5'] = saved


class FedSatOkTests(unittest.TestCase):
    def ok(self, n, formed):
        s = fed_snap([PASS], formed)
        return owner_bans.fed_sat_ok(s['state'], 0, fed(n))

    def test_first_federation(self):
        self.assertTrue(self.ok(4, 0))
        self.assertFalse(self.ok(5, 0))

    def test_later_federation(self):
        self.assertTrue(self.ok(5, 1))
        self.assertFalse(self.ok(6, 1))

    def test_other_actions_ok(self):
        s = fed_snap([PASS], 0)
        self.assertTrue(owner_bans.fed_sat_ok(s['state'], 0, PASS))


class ProtoTfOkTests(unittest.TestCase):
    def state(self, terraforming, planet_type='ProtoPlanet'):
        return {'board': {'hexes': {'3,4': {'planet': {'planet_type': planet_type}}}},
                'players': [{'research_tracks': {'terraforming': terraforming}}]}

    def test_build_on_proto_level_0_banned(self):
        self.assertFalse(owner_bans.proto_tf_ok(self.state(0), 0, {'type': 'Build', 'coord': '3,4'}))

    def test_build_on_proto_level_1_ok(self):
        self.assertTrue(owner_bans.proto_tf_ok(self.state(1), 0, {'type': 'Build', 'coord': '3,4'}))

    def test_form_federation_ok(self):
        self.assertTrue(owner_bans.proto_tf_ok(self.state(0), 0, {'type': 'FormFederation', 'coord': '3,4'}))

    def test_build_on_other_planet_ok(self):
        self.assertTrue(owner_bans.proto_tf_ok(self.state(0, 'Terra'), 0, {'type': 'Build', 'coord': '3,4'}))

    def test_power_action_with_coord_banned(self):
        self.assertFalse(owner_bans.proto_tf_ok(self.state(0), 0, {'type': 'PowerAction', 'coord': '3,4'}))

    def test_upgrade_on_proto_ok(self):
        self.assertTrue(owner_bans.proto_tf_ok(self.state(0), 0, {'type': 'Upgrade', 'coord': '3,4'}))

    def test_missing_hex_ok(self):
        self.assertTrue(owner_bans.proto_tf_ok(self.state(0), 0, {'type': 'Build', 'coord': '9,9'}))

    def upgrade(self):
        return {'type': 'Upgrade', 'coord': '1,1',
                'tech_tile_choice': {'kind': 'Standard', 'tile': 3, 'advance_track': None, 'bonus_build_coord': '3,4'}}

    def test_tech_tile_free_mine_on_proto_level_0_banned(self):
        self.assertFalse(owner_bans.proto_tf_ok(self.state(0), 0, self.upgrade()))

    def test_tech_tile_free_mine_on_proto_level_1_ok(self):
        self.assertTrue(owner_bans.proto_tf_ok(self.state(1), 0, self.upgrade()))

    def form(self, ship):
        return {'type': 'FormFederation', 'token': {'source': 'Spaceship', 'ship': ship}, 'bonus_build_coord': '3,4'}

    def test_eclipse_token_free_mine_ok(self):
        self.assertTrue(owner_bans.proto_tf_ok(self.state(0), 0, self.form('Eclipse')))

    def test_twilight_token_free_mine_banned(self):
        self.assertFalse(owner_bans.proto_tf_ok(self.state(0), 0, self.form('Twilight')))

    def test_form_federation_without_bonus_ok(self):
        action = {'type': 'FormFederation', 'token': {'source': 'Supply', 'kind': 5}, 'bonus_build_coord': None}
        self.assertTrue(owner_bans.proto_tf_ok(self.state(0), 0, action))

    def test_replay_token_kind_14_ok(self):
        action = {'type': 'TwilightReplayFederationToken', 'token_kind': 14, 'bonus_build_coord': '3,4'}
        self.assertTrue(owner_bans.proto_tf_ok(self.state(0), 0, action))


class FedAdjacentOkTests(unittest.TestCase):
    def setUp(self):
        import teacher_patches
        self.tp = teacher_patches
        self.saved = teacher_patches._formed_gaia_hexes
        self.formed = []
        teacher_patches._formed_gaia_hexes = lambda state, actor: self.formed

    def tearDown(self):
        self.tp._formed_gaia_hexes = self.saved

    def state(self, rnd=2, faction='Terrans'):
        return {'round': rnd, 'players': [{'faction': faction, 'federated_hexes': ['3,4']}]}

    def build(self, coord):
        return {'type': 'Build', 'coord': coord}

    def test_adjacent_build_banned(self):
        self.assertFalse(owner_bans.fed_adjacent_ok(self.state(), 0, self.build('4,4')))

    def test_distance_two_ok(self):
        self.assertTrue(owner_bans.fed_adjacent_ok(self.state(), 0, self.build('5,4')))

    def test_round_6_ok(self):
        self.assertTrue(owner_bans.fed_adjacent_ok(self.state(6), 0, self.build('4,4')))

    def test_formed_gaia_planet_no_exception(self):
        self.formed = ['4,4']
        self.assertFalse(owner_bans.fed_adjacent_ok(self.state(), 0, self.build('4,4')))

    def test_ivits_ok(self):
        self.assertTrue(owner_bans.fed_adjacent_ok(self.state(faction='Ivits'), 0, self.build('4,4')))

    def test_bonus_free_mine_banned(self):
        action = {'type': 'Upgrade', 'coord': '9,9', 'tech_tile_choice': {'bonus_build_coord': '4,4'}}
        self.assertFalse(owner_bans.fed_adjacent_ok(self.state(), 0, action))


class _Branch:
    def __init__(self, snapshot, children=None):
        self.snapshot, self.children = snapshot, children or {}

    def snapshot_json(self):
        import json
        return json.dumps(self.snapshot)

    def fork(self, decision_id, index):
        return self.children[(decision_id, index)]


class ConservationFollowUpTests(unittest.TestCase):
    def setUp(self):
        from current_actions import conservation
        import resource_plans.funding as funding
        import four_factions.teacher as native
        self.conservation, self.funding, self.native = conservation, funding, native
        self.saved = (conservation.critical_paths, funding.critical_paths, native.critical_proofs)

    def tearDown(self):
        (self.conservation.critical_paths, self.funding.critical_paths, self.native.critical_proofs) = self.saved

    def capped(self, env, start):
        return owner_bans._capped(self.saved[0], '')(env, start, 0)

    def build(self, satellites):
        def player(ore, qic):
            return {'resources': {'ore': ore, 'qic': qic, 'knowledge': 0}}
        qic_to_ore = {'type': 'FreeAction', 'kind': 'QicToOre', 'count': 1}
        to_power = {'type': 'FreeAction', 'kind': 'OreToPowerBowl3', 'count': 1}
        start = fed_snap([qic_to_ore, PASS], 0)
        start.update(decision_id='d0')
        start['state']['players'][0].update(player(0, 2))
        after = fed_snap([to_power, PASS], 0)
        after.update(decision_id='d1')
        after['state']['players'][0].update(player(1, 1))
        last = fed_snap([fed(satellites), PASS], 0)
        last.update(decision_id='d2')
        last['state']['players'][0].update(player(0, 1))
        env = _Branch(None, {('d0', 0): _Branch(after, {('d1', 0): _Branch(last)})})
        return env, start

    def test_over_cap_follow_up_is_no_path_when_capped(self):
        env, start = self.build(10)
        self.assertEqual(self.capped(env, start), {})

    def test_over_cap_follow_up_is_a_path_in_the_unchanged_baseline(self):
        env, start = self.build(10)
        self.assertEqual(len(self.saved[0](env, start, 0)), 2)

    def test_in_cap_follow_up_kept_when_capped(self):
        env, start = self.build(3)
        self.assertEqual(self.capped(env, start), self.saved[0](env, start, 0))

    def test_free_conversions_wrapper_answers_allowed_not_blocked(self):
        env, start = self.build(10)
        base = self.saved[0]
        def free(env, snapshot, index):
            return base(env, snapshot, index) or {'': set()}
        free.__wrapped__ = base
        self.assertEqual(owner_bans._capped(free, '')(env, start, 0), {'': set()})

    def test_install_patches_conservation_funding_and_native(self):
        owner_bans.install_follow_up_cap()
        self.assertTrue(self.conservation.critical_paths._fed_sat5)
        self.assertIs(self.funding.critical_paths, self.conservation.critical_paths)
        self.assertTrue(self.native.critical_proofs._fed_sat5)
        once = self.conservation.critical_paths
        owner_bans.install_follow_up_cap()
        self.assertIs(self.conservation.critical_paths, once)

    def test_install_leech_a_and_charges_per_vp(self):
        import guide_value as gv
        import teacher_patches as tp
        saved_guide = dict(tp._guide)
        saved_ratio = dict(gv.CHARGES_PER_VP)

        def restore():
            tp._guide.clear()
            tp._guide.update(saved_guide)
            gv.CHARGES_PER_VP.clear()
            gv.CHARGES_PER_VP.update(saved_ratio)
        self.addCleanup(restore)
        owner_bans.install()
        self.assertEqual(tp._guide['leech_a'], 0.0)
        self.assertEqual(gv.charges_per_vp({'round': 1}), 1.0)
        self.assertEqual(gv.charges_per_vp({'round': 6}), 2.0)


class SatelliteLimitTests(unittest.TestCase):
    def limit(self, formed, round_=3):
        import teacher_patches as tp
        player = {'faction': 'Xenos', 'structures': [], 'research_tracks': {},
                  'federation_tokens': [1]*formed,
                  'resources': {'power': {'bowl1': 10, 'bowl2': 10, 'bowl3': 10}}}
        return tp._fed_satellite_limit({'round': round_, 'research_board': {}}, player)

    def test_first_federation_capped_at_4(self):
        self.assertEqual(self.limit(0), 4)
        self.assertEqual(self.limit(0, round_=4), 4)
        self.assertEqual(self.limit(0, round_=6), 4)

    def test_fed_sat_ok_first_federation(self):
        player = {'faction': 'Xenos', 'structures': [], 'research_tracks': {}, 'federation_tokens': []}
        four = {'type': 'FormFederation', 'hexes': ['0,0'], 'satellite_hexes': ['1,0', '2,0', '3,0', '4,0']}
        five = dict(four, satellite_hexes=four['satellite_hexes'] + ['5,0'])
        self.assertTrue(owner_bans.fed_sat_ok({'round': 3, 'players': [player]}, 0, four))
        self.assertFalse(owner_bans.fed_sat_ok({'round': 3, 'players': [player]}, 0, five))
        self.assertFalse(owner_bans.fed_sat_ok({'round': 6, 'players': [player]}, 0, five))

    def test_fed_buildings_at_most_5(self):
        player = {'faction': 'Xenos', 'structures': [], 'research_tracks': {}, 'federation_tokens': []}
        state = {'round': 3, 'players': [player]}
        five = {'type': 'FormFederation', 'hexes': [f'{q},0' for q in range(5)], 'satellite_hexes': ['0,1', '1,1']}
        six = dict(five, hexes=five['hexes'] + ['5,0'])
        self.assertTrue(owner_bans.fed_sat_ok(state, 0, five))
        self.assertFalse(owner_bans.fed_sat_ok(state, 0, six))

    def test_later_federation_capped_at_5(self):
        self.assertEqual(self.limit(1), 5)
        self.assertEqual(self.limit(1, round_=6), 5)


def art(n):
    return {'type': 'ExamineArtifact', 'artifact': n}


def art_snap(actions, bowls, gaia=1, knowledge=0, formed=0, round_=2):
    me = {'player_id': 0, 'faction': 'Ambas', 'structures': [], 'federation_tokens': [1]*formed,
          'research_tracks': {'gaia': gaia, 'terraforming': 0},
          'resources': {'knowledge': knowledge, 'power': dict(zip(('bowl1', 'bowl2', 'bowl3'), bowls))}}
    return {'player': 0, 'steps': 1, 'state': {'phase': 'ActionPhase', 'round': round_, 'players': [me]},
            'candidates': [{'action': a} for a in actions]}


class ArtifactRefillTests(unittest.TestCase):
    """Owner 2026-12-14 (E719): lab 186 Ambas R2 decision 105, bowls 5/2/1, Gaia 1, knowledge 0 -> 2 tokens left."""
    def run_(self, s):
        return live(owner_bans.artifact_refill_scores(None, s, [(1.0, 'a'), (0.5, 'b')]))

    def test_186_ambas_blocked(self):
        self.assertEqual(self.run_(art_snap([art(3), PASS], (5, 2, 1))), [False, True])

    def test_twelve_tokens_kept(self):
        # 12 - 6 = 6 left: exactly the keep threshold (E734)
        self.assertEqual(self.run_(art_snap([art(3), PASS], (5, 5, 2))), [True, True])

    def test_eleven_tokens_blocked(self):
        # 11 - 6 = 5 left: below the keep threshold 6
        self.assertEqual(self.run_(art_snap([art(3), PASS], (5, 4, 2))), [False, True])

    def test_gaia2_refill_counts(self):
        # 9 - 6 = 3 left, Gaia 1 -> 2 payable with 4 knowledge: 3 + 3 = 6
        self.assertEqual(self.run_(art_snap([art(3), PASS], (5, 3, 1), knowledge=4)), [True, True])

    def test_gaia2_refill_short_by_one_blocked(self):
        # 8 - 6 = 2 left + 3 = 5 < 6
        self.assertEqual(self.run_(art_snap([art(3), PASS], (5, 2, 1), knowledge=4)), [False, True])

    def test_gaia2_unpayable_from_zero(self):
        self.assertEqual(self.run_(art_snap([art(3), PASS], (5, 2, 1), gaia=0, knowledge=4)), [False, True])

    def test_artifact_2_exempt(self):
        self.assertEqual(self.run_(art_snap([art(2), PASS], (5, 2, 1))), [True, True])

    def test_after_first_federation_free(self):
        self.assertEqual(self.run_(art_snap([art(3), PASS], (5, 2, 1), formed=1)), [True, True])

    def test_round_6_free(self):
        self.assertEqual(self.run_(art_snap([art(3), PASS], (5, 2, 1), round_=6)), [True, True])


class ApproachTests(unittest.TestCase):
    """Owner 2026-12-16 (E773 · E775): get closer to the opponents when no building is near one."""
    def setUp(self):
        import teacher_patches
        from four_factions.preparation import Goal
        self.Goal = Goal
        self.tp = teacher_patches
        self.saved = (teacher_patches.fed_plan_goals, teacher_patches._formed_gaia_hexes)
        self.plan = []
        teacher_patches.fed_plan_goals = lambda snapshot, menu=(): self.plan
        teacher_patches._formed_gaia_hexes = lambda state, actor: []

    def tearDown(self):
        self.tp.fed_plan_goals, self.tp._formed_gaia_hexes = self.saved

    def run_(self, coords, own='0,0', rnd=2):
        actions = [{'type': 'Build', 'coord': c} for c in coords] + [PASS]
        s = snap(actions, {})
        s['state']['round'] = rnd
        s['state']['players'][0]['structures'] = [{'hex': own}]
        s['state']['players'][1]['structures'] = [{'hex': '10,0'}]
        scores = [(1.0 - 0.1*i, 'x') for i in range(len(actions))]
        return live(owner_bans.approach_scores(None, s, scores))

    def test_far_candidate_banned_when_one_within_two(self):
        self.assertEqual(self.run_(['8,0', '5,0']), [True, False, True])

    def test_keep_closest_when_none_within_two(self):
        self.assertEqual(self.run_(['7,0', '5,0']), [True, False, True])

    def test_already_near_nothing_banned(self):
        self.assertEqual(self.run_(['8,0', '5,0'], own='9,0'), [True, True, True])

    def test_round_5_nothing_banned(self):
        self.assertEqual(self.run_(['8,0', '5,0'], rnd=5), [True, True, True])

    def test_fed_plan_coordinate_exempt(self):
        self.plan = [self.Goal('federation-plan-x', 'ordered', steps=(self.Goal('colony@5,0', 'colony', '5,0'),))]
        self.assertEqual(self.run_(['7,0', '5,0', '3,0']), [True, True, False, True])


class RangeSiteTests(unittest.TestCase):
    """Owner 2026-12-21 (E858): a QIC range jump must land on a federation-plan site."""
    def setUp(self):
        import teacher_patches
        import economy.teacher as et
        self.tp = teacher_patches
        self.et = et
        self.saved = (teacher_patches._formed_gaia_hexes, owner_bans._fed_plan_moves, et.range_qic)
        self.plan = {}
        self.qic = {}
        teacher_patches._formed_gaia_hexes = lambda state, actor: []
        owner_bans._fed_plan_moves = lambda tp, snapshot: self.plan
        self.bonuses = []

        def fake_qic(state, player, coord, bonus=0):
            self.bonuses.append(bonus)
            return max(0, self.qic.get(str(coord), 0) - bonus)
        et.range_qic = fake_qic

    def tearDown(self):
        self.tp._formed_gaia_hexes, owner_bans._fed_plan_moves, self.et.range_qic = self.saved

    def run_(self, coords, kind='Build'):
        actions = [{'type': kind, 'coord': c} for c in coords] + [PASS]
        s = snap(actions, {})
        scores = [(1.0 - 0.1*i, 'x') for i in range(len(actions))]
        return live(owner_bans.range_site_scores(None, s, scores))

    def test_range_mine_off_plan_banned(self):
        self.qic = {'5,0': 2}
        self.assertEqual(self.run_(['5,0', '3,0']), [False, True, True])

    def test_range_mine_on_plan_coordinate_kept(self):
        self.qic = {'5,0': 2}
        self.plan = {'5,0': None}
        self.assertEqual(self.run_(['5,0', '3,0']), [True, True, True])

    def test_mine_without_range_qic_kept(self):
        self.assertEqual(self.run_(['5,0', '3,0']), [True, True, True])

    def test_booster_range_bonus_passed_and_kept(self):
        self.qic = {'5,0': 3}
        for kind in ('RoundBoosterRangeBuild', 'TwilightRangeBuild'):
            self.bonuses = []
            self.assertEqual(self.run_(['5,0'], kind), [True, True])
            self.assertIn(3, self.bonuses)
        self.qic = {'5,0': 4}
        self.assertEqual(self.run_(['5,0'], 'RoundBoosterRangeBuild'), [False, True])

    def test_plain_build_gets_no_bonus(self):
        self.qic = {'5,0': 3}
        self.assertEqual(self.run_(['5,0']), [False, True])
        self.assertEqual(set(self.bonuses), {0})

    def test_spaceship_and_eclipse_off_plan_banned(self):
        self.qic = {'5,0': 2}
        for kind in ('SpaceshipCreditTerraform', 'EclipseAsteroidMine'):
            self.assertEqual(self.run_(['5,0', '3,0'], kind), [False, True, True])


class MineFirstFedGatherBase(unittest.TestCase):
    def setUp(self):
        import teacher_patches
        self.tp = teacher_patches
        self.saved = (teacher_patches.fed_plan_goals, teacher_patches._formed_gaia_hexes)
        teacher_patches.fed_plan_goals = lambda snapshot, menu=(): []
        teacher_patches._formed_gaia_hexes = lambda state, actor: []

    def tearDown(self):
        self.tp.fed_plan_goals, self.tp._formed_gaia_hexes = self.saved

    def make(self, fn, actions, faction, own, rnd=1, formed=0):
        s = snap(actions, {}, faction=faction)
        s['state']['round'] = rnd
        s['state']['players'][0]['structures'] = own
        s['state']['players'][0]['federation_tokens'] = [1] * formed
        s['state']['players'][1]['structures'] = [{'hex': '10,0', 'kind': 'Mine'}]
        return live(fn(None, s, [(1.0 - 0.1*i, 'x') for i in range(len(actions))]))


class OreTerraformTests(unittest.TestCase):
    """Owner 2026-12-16: at most 2 terraform ore per mine, every level."""
    # ore_now 6: mine 0 -> 1 spent (kept), mine 1 -> 4 spent (banned), power action with coord -> 5 spent (banned)
    ACTS = [{'type': 'Build', 'coord': '8,0'}, {'type': 'Build', 'coord': '5,0'},
            {'type': 'PowerAction', 'coord': '3,0'}, PASS]
    AFTER = {0: 5, 1: 2, 2: 1, 3: 6}

    def run_(self, level=0, faction='Xenos', supply=0, rnd=1, after=None):
        after = after or self.AFTER
        s = snap(self.ACTS, {}, faction=faction)
        s['state']['round'] = rnd
        s['state']['players'][0]['research_tracks']['terraforming'] = level
        s['state']['players'][0]['resources']['ore'] = 6
        scores = [(1.0 - 0.1 * i, 'x') for i in range(len(self.ACTS))]
        out = owner_bans._ore_terraform_banned(s['state'], 0, s, scores, lambda i: after[i], lambda: supply)
        return sorted(out)

    def test_level_0_four_ore_banned_one_ore_kept(self):
        self.assertEqual(self.run_(0), [1, 2])
        self.assertEqual(self.run_(1), [1, 2])

    def test_level_2_one_step_allowed_two_steps_banned(self):
        # spent: cand 0 -> 3 (1 step of 2 + mine), cand 1 -> 5, cand 2 -> 4
        after = {0: 3, 1: 1, 2: 2, 3: 6}
        self.assertEqual(self.run_(2, after=after), [1, 2])
        self.assertEqual(self.run_(2), [1, 2])

    def test_level_3_three_ore_allowed_four_banned(self):
        after = {0: 3, 1: 2, 2: 6, 3: 6}  # spent 3, 4, 0
        self.assertEqual(self.run_(3, after=after), [1])
        self.assertEqual(self.run_(5, after=after), [1])

    def test_darkanians_without_supply_nothing_banned(self):
        self.assertEqual(self.run_(0, 'Darkanians', 0), [])
        self.assertEqual(self.run_(0, 'Darkanians', 1), [1, 2])

    def test_darkanians_exception_round_1_only(self):
        self.assertEqual(self.run_(0, 'Darkanians', 0, rnd=1), [])
        self.assertEqual(self.run_(0, 'Darkanians', 0, rnd=2), [1, 2])


class OreTerraformSupplyTests(unittest.TestCase):
    """E793: no allowed mine left in rounds 1-2 -> pass with the terraform or range booster."""
    def run_(self, acts, out, rnd=1):
        s = snap(acts, {})
        s['state']['round'] = rnd
        scores = [(1.0 - 0.1 * i, 'x') for i in range(len(acts))]
        return sorted(owner_bans._supply_pass_banned(s['state'], s, scores, set(out)))

    def passes(self, *ids):
        return [{'type': 'Pass', 'booster_id': b} for b in ids]

    def test_all_mines_banned_other_pass_banned(self):
        acts = [{'type': 'Build', 'coord': '8,0'}, {'type': 'Build', 'coord': '5,0'}] + self.passes(12, 3)
        self.assertEqual(self.run_(acts, [0, 1]), [3])

    def test_allowed_mine_left_nothing(self):
        acts = [{'type': 'Build', 'coord': '8,0'}, {'type': 'Build', 'coord': '5,0'}] + self.passes(12, 3)
        self.assertEqual(self.run_(acts, [1]), [])

    def test_round_3_nothing(self):
        acts = [{'type': 'Build', 'coord': '8,0'}] + self.passes(12, 3)
        self.assertEqual(self.run_(acts, [0], rnd=3), [])

    def test_no_terraform_or_range_pass_nothing(self):
        acts = [{'type': 'Build', 'coord': '8,0'}] + self.passes(3, 4)
        self.assertEqual(self.run_(acts, [0]), [])


class TfReserveTests(unittest.TestCase):
    """E797: no allowed mine left in rounds 1-3 -> bowl III stays at 3 or more."""
    MINE = {'type': 'Build', 'coord': '8,0'}

    def run_(self, act, after, out=(0,), rnd=2, extra_mine=False):
        acts = [self.MINE, act] + ([{'type': 'Build', 'coord': '5,0'}] if extra_mine else [])
        s = snap(acts, {})
        s['state']['round'] = rnd
        s['state']['players'][0]['resources']['power'] = {'bowl1': 0, 'bowl2': 0, 'bowl3': 4}
        scores = [(1.0 - 0.1 * i, 'x') for i in range(len(acts))]
        return sorted(owner_bans._tf_reserve_banned(s['state'], 0, s, scores, set(out), lambda i: after))

    def test_power_action_leaving_bowl3_low_banned(self):
        self.assertEqual(self.run_({'type': 'PowerAction', 'id': 3, 'coord': None}, 0), [1])

    def test_terraform_power_action_kept(self):
        self.assertEqual(self.run_({'type': 'PowerAction', 'id': 6, 'coord': '3,0'}, 1), [])

    def test_power_to_credit_leaving_three_kept(self):
        self.assertEqual(self.run_({'type': 'FreeAction', 'kind': 'PowerToCredit'}, 3), [])

    def test_allowed_mine_left_nothing(self):
        self.assertEqual(self.run_({'type': 'PowerAction', 'id': 3, 'coord': None}, 0, extra_mine=True), [])

    def test_round_4_nothing(self):
        self.assertEqual(self.run_({'type': 'PowerAction', 'id': 3, 'coord': None}, 0, rnd=4), [])

    def test_burn_power_kept(self):
        self.assertEqual(self.run_({'type': 'FreeAction', 'kind': 'BurnPower'}, 0), [])


class FedGatherTests(MineFirstFedGatherBase):
    """Owner 2026-12-16: Ambas and Itars gather their mines for the first federation."""
    OWN = [{'hex': '0,0', 'kind': 'TradingStation'}, {'hex': '1,0', 'kind': 'Mine'}, {'hex': '8,0', 'kind': 'Mine'}]

    def run_(self, coords, faction='Ambas', rnd=2, formed=0):
        acts = [{'type': 'Build', 'coord': c} for c in coords] + [PASS]
        return self.make(owner_bans.fed_gather_scores, acts, faction, self.OWN, rnd, formed)

    def test_far_mine_banned_near_kept(self):
        self.assertEqual(self.run_(['2,0', '5,0']), [True, False, True])

    def test_itars_too(self):
        self.assertEqual(self.run_(['2,0', '5,0'], 'Itars'), [True, False, True])

    def test_main_group_beats_lone_mine(self):
        # 8,0 is a lone mine (power 1); 9,0 near it but far from the main group
        self.assertEqual(self.run_(['2,0', '9,0']), [True, False, True])

    def test_after_federation_nothing(self):
        self.assertEqual(self.run_(['2,0', '5,0'], formed=1), [True] * 3)

    def test_no_near_candidate_nothing(self):
        self.assertEqual(self.run_(['5,0', '6,0']), [True] * 3)

    def test_round_4_and_other_faction_nothing(self):
        self.assertEqual(self.run_(['2,0', '5,0'], rnd=4), [True] * 3)
        self.assertEqual(self.run_(['2,0', '5,0'], 'Terrans'), [True] * 3)


class FedByR3Tests(unittest.TestCase):
    """Owner 2026-12-14 (E720): first federation by round 3."""
    def setUp(self):
        import teacher_patches
        from four_factions.preparation import Goal
        self.tp, self.saved = teacher_patches, teacher_patches.fed_plan_goals
        self.plan = [Goal('federation-plan-up1', 'ordered', steps=(Goal('colony@2,0', 'colony', '2,0'),
                                                                    Goal('TradingStation@0,0', 'upgrade', '0,0', 'TradingStation')))]
        teacher_patches.fed_plan_goals = lambda snapshot, menu=(): self.plan
        self.saved_formed = teacher_patches._formed_gaia_hexes
        self.formed_hexes = []
        teacher_patches._formed_gaia_hexes = lambda state, actor: self.formed_hexes

    def tearDown(self):
        self.tp.fed_plan_goals = self.saved
        self.tp._formed_gaia_hexes = self.saved_formed

    def run_(self, actions, round_=3, formed=0):
        s = art_snap(actions, (2, 2, 2), formed=formed, round_=round_)
        return live(owner_bans.fed_by_r3_scores(None, s, [(1.0 - 0.1*i, 'x') for i in range(len(actions))]))

    def test_capped_federation_formed_now(self):
        acts = [fed(2), {'type': 'Build', 'coord': '2,0'}, {'type': 'FreeAction', 'kind': 'BurnPower'}, PASS]
        self.assertEqual(self.run_(acts), [True, False, True, False])

    def test_over_cap_federation_does_not_force(self):
        acts = [fed(5), {'type': 'Build', 'coord': '2,0'}, PASS]
        self.assertEqual(self.run_(acts)[1:], [True, False])

    def test_off_plan_building_and_artifact_banned(self):
        acts = [{'type': 'Build', 'coord': '4,0'}, {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab'},
                {'type': 'Upgrade', 'coord': '0,0', 'to': 'TradingStation'}, art(3), {'type': 'ResearchAdvance', 'track': 'Gaia'}, PASS]
        self.assertEqual(self.run_(acts), [False, False, True, False, True, False])

    def test_pass_kept_without_plan_move(self):
        # owner 2026-12-16, E749: no live plan move -> building moves are not blocked either
        acts = [{'type': 'Build', 'coord': '4,0'}, {'type': 'ResearchAdvance', 'track': 'Gaia'}, PASS]
        self.assertEqual(self.run_(acts), [True, True, True])

    def test_no_plan_move_blocks_only_artifact(self):
        acts = [{'type': 'Build', 'coord': '4,0'}, art(3), PASS]
        self.assertEqual(self.run_(acts), [True, False, True])

    def test_formed_gaia_build_never_blocked(self):
        self.formed_hexes = ['4,0']
        acts = [{'type': 'Build', 'coord': '4,0'}, {'type': 'Build', 'coord': '5,0'},
                {'type': 'Upgrade', 'coord': '0,0', 'to': 'TradingStation'}, PASS]
        self.assertEqual(self.run_(acts), [True, False, True, False])
        acts = [fed(2), {'type': 'Build', 'coord': '4,0'}, {'type': 'Build', 'coord': '5,0'}]
        self.assertEqual(self.run_(acts), [True, True, False])

    def test_round_1_plan_not_forced(self):
        acts = [{'type': 'Build', 'coord': '4,0'}, PASS]
        self.assertEqual(self.run_(acts, round_=1), [True, True])

    def test_round_4_and_after_first_free(self):
        acts = [{'type': 'Build', 'coord': '4,0'}, PASS]
        self.assertEqual(self.run_(acts, round_=4), [True, True])
        self.assertEqual(self.run_(acts, formed=1), [True, True])


def burn(n):
    return {'type': 'FreeAction', 'kind': 'BurnPower', 'count': n}


def faction_snap(actions, faction, bowls=(3, 2, 1), round_=2, structures=()):
    s = art_snap(actions, bowls, round_=round_)
    me = s['state']['players'][0]
    me['faction'] = faction
    me['structures'] = [{'kind': k} for k in structures]
    return s


class BurnFloorTests(unittest.TestCase):
    def run_(self, count, faction='Xenos', bowls=(3, 1, 2), round_=2):
        s = faction_snap([burn(count), PASS], faction, bowls, round_)
        return live(owner_bans.burn_floor_scores(None, s, [(1.0, 'a'), (0.5, 'b')]))

    def test_burn_leaving_bowl3_below_three_banned(self):
        self.assertEqual(self.run_(1, bowls=(3, 2, 1)), [False, True])

    def test_burn_leaving_bowl3_three_kept(self):
        self.assertEqual(self.run_(1, bowls=(2, 2, 2)), [True, True])

    def test_six_tokens_burn_one_kept(self):
        self.assertEqual(self.run_(1), [True, True])

    def test_six_tokens_burn_two_banned(self):
        self.assertEqual(self.run_(2), [False, True])

    def test_nevlas_six_tokens_burn_one_banned(self):
        self.assertEqual(self.run_(1, 'Nevlas'), [False, True])

    def test_taklons_six_tokens_burn_two_kept(self):
        self.assertEqual(self.run_(2, 'Taklons'), [True, True])

    def test_ivits_never_banned(self):
        self.assertEqual(self.run_(3, 'Ivits'), [True, True])

    def test_round_6_not_banned(self):
        self.assertEqual(self.run_(2, round_=6), [True, True])

    def follow_up(self, k, faction, bowls):
        reason = 'purpose: native-legal follow-up {"coord":null,"id":%d,"type":"PowerAction"}; net=51.600' % k
        s = faction_snap([burn(1), PASS], faction, bowls, 1)
        return live(owner_bans.burn_floor_scores(None, s, [(51.6, reason), (0.5, 'b')]))

    def test_follow_up_power_action_needing_more_burns_banned(self):
        self.assertEqual(self.follow_up(3, 'HadschHallas', (1, 3, 2)), [False, True])

    def test_follow_up_cheap_power_action_kept(self):
        self.assertEqual(self.follow_up(7, 'HadschHallas', (1, 3, 2)), [True, True])

    def test_follow_up_with_seven_tokens_kept(self):
        self.assertEqual(self.follow_up(3, 'HadschHallas', (1, 4, 2)), [True, True])

    def test_follow_up_ivits_kept(self):
        self.assertEqual(self.follow_up(3, 'Ivits', (1, 3, 2)), [True, True])

    def test_menu_never_emptied(self):
        s = faction_snap([burn(2)], 'Xenos')
        scores = [(1.0, 'a')]
        self.assertIs(owner_bans.burn_floor_scores(None, s, scores), scores)


def free(kind, n=None):
    action = {'type': 'FreeAction', 'kind': kind}
    if n is not None:
        action['count'] = n
    return action


POWER_ACTION = {'type': 'PowerAction', 'id': 1, 'coord': None}


class PaFirstTests(unittest.TestCase):
    def run_(self, actions):
        s = art_snap(actions, (0, 0, 6), round_=1)
        return live(owner_bans.pa_first_scores(None, s, [(1.0, 'a')] * len(actions)))

    def test_power_to_qic_blocked_with_power_action(self):
        self.assertEqual(self.run_([free('PowerToQic', 1), POWER_ACTION, PASS]), [False, True, True])

    def test_power_to_qic_kept_without_power_action(self):
        self.assertEqual(self.run_([free('PowerToQic', 1), PASS]), [True, True])

    def test_two_power_to_credit_kept(self):
        self.assertEqual(self.run_([free('PowerToCredit', 2), POWER_ACTION, PASS]), [True, True, True])

    def test_burn_power_kept(self):
        self.assertEqual(self.run_([burn(3), POWER_ACTION, PASS]), [True, True, True])

    def test_blocked_power_action_does_not_count(self):
        s = art_snap([free('PowerToOre'), POWER_ACTION, PASS], (0, 0, 6), round_=1)
        scores = [(1.0, 'a'), (BLOCKED, PREFIX + 'x'), (0.5, 'b')]
        self.assertEqual(live(owner_bans.pa_first_scores(None, s, scores)), [True, False, True])


class _PreviewEnv:
    def __init__(self, after):
        self.after = after       # candidate index -> resources after the move

    def preview_state_json(self, decision_id, index):
        return json.dumps({'players': [{'resources': self.after[index]}]})


class BurnRouteR1PaFirstTests(unittest.TestCase):
    """E919: the coach's PowerToOre step of a proven burn route is not banned by pa_first in round 1."""
    REASON = PREFIX + 'complete verified power spend'

    def run_(self, flag=True, round_=1, pa_after=None):
        actions = [free('PowerToOre', 1), free('QicToOre', 1), POWER_ACTION, PASS]
        s = art_snap(actions, (0, 0, 6), round_=round_)
        s['decision_id'] = 3
        s['state']['players'][0]['resources'].update({'ore': 1, 'credits': 5})
        scores = [(1.0, 'a'), (BLOCKED, self.REASON), (0.5, 'b'), (BLOCKED, self.REASON)]
        env = _PreviewEnv({2: pa_after or {'ore': 1, 'credits': 5}})
        tp = owner_bans._tp()
        saved = tp._guide.get('burn_route_r1')
        tp._guide['burn_route_r1'] = flag
        try:
            return live(owner_bans.pa_first_scores(env, s, scores))
        finally:
            if saved is None:
                tp._guide.pop('burn_route_r1', None)
            else:
                tp._guide['burn_route_r1'] = saved

    def test_exempt_with_switch_on(self):
        self.assertEqual(self.run_(), [True, False, True, False])

    def test_switch_off_blocks(self):
        self.assertEqual(self.run_(flag=False), [False, False, True, False])

    def test_round_2_blocks(self):
        self.assertEqual(self.run_(round_=2), [False, False, True, False])

    def test_power_action_giving_ore_blocks(self):
        self.assertEqual(self.run_(pa_after={'ore': 3, 'credits': 5}), [False, False, True, False])


UPGRADE_PI = {'type': 'Upgrade', 'coord': '0,0', 'to': 'PlanetaryInstitute'}
BUILD = {'type': 'Build', 'coord': '2,0'}
CONVERT = {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}


class HhPiR4Tests(unittest.TestCase):
    def run_(self, faction='HadschHallas', round_=4, structures=('Mine',), blocked_pi=False):
        s = faction_snap([BUILD, CONVERT, UPGRADE_PI, PASS], faction, round_=round_, structures=structures)
        scores = [(1.0, 'a'), (0.9, 'b'), (0.8, 'c'), (0.7, 'd')]
        if blocked_pi:
            scores[2] = (BLOCKED, PREFIX + 'x')
        return live(owner_bans.hh_pi_r4_scores(None, s, scores))

    def test_round_4_others_banned(self):
        self.assertEqual(self.run_(), [False, True, True, False])

    def test_round_3_nothing(self):
        self.assertEqual(self.run_(round_=3), [True, True, True, True])

    def test_already_has_institute(self):
        self.assertEqual(self.run_(structures=('Mine', 'PlanetaryInstitute')), [True, True, True, True])

    def test_other_faction(self):
        self.assertEqual(self.run_(faction='Xenos'), [True, True, True, True])

    def test_institute_not_legal(self):
        self.assertEqual(self.run_(blocked_pi=True), [True, True, False, True])


TS_OUT = {'type': 'Upgrade', 'coord': '-6,5', 'to': {'TradingStation': {}}}
TS_FED = {'type': 'Upgrade', 'coord': '-9,8', 'to': 'TradingStation'}


class FakeFork:
    def __init__(self, resources):
        self.resources = resources

    def snapshot_json(self):
        return json.dumps({'state': {'players': [{'resources': self.resources}]}})


class FakeEnv:
    def __init__(self, after):
        self.after = after       # candidate index -> resources after the move

    def fork(self, decision_id, index):
        return FakeFork(self.after[index])


class HhOutsideTsTests(unittest.TestCase):
    """E728: no live institute, no trading station outside the federations -> a fitting outside TS is forced."""

    def run_(self, after, faction='HadschHallas', round_=4, owned=('-9,8',), actions=None):
        actions = actions or [BUILD, CONVERT, TS_FED, TS_OUT, PASS]
        s = faction_snap(actions, faction, round_=round_)
        me = s['state']['players'][0]
        me['structures'] = [{'kind': 'TradingStation', 'hex': h} for h in owned] + [{'kind': 'Mine', 'hex': '-6,5'}]
        me['federated_hexes'] = ['-9,8']
        scores = [(1.0 - 0.1 * i, str(i)) for i in range(len(actions))]
        s['decision_id'] = 7
        return live(owner_bans.hh_pi_r4_scores(FakeEnv(after), s, scores))

    OK = {'ore': 5, 'credits': 8}

    def test_forced_when_affordable(self):
        self.assertEqual(self.run_({3: self.OK}), [False, True, False, True, False])

    def test_not_forced_when_ore_short(self):
        self.assertEqual(self.run_({3: {'ore': 3, 'credits': 20}}), [True] * 5)

    def test_not_forced_when_credits_short(self):
        self.assertEqual(self.run_({3: {'ore': 9, 'credits': 5}}), [True] * 5)

    def test_not_forced_when_outside_ts_exists(self):
        self.assertEqual(self.run_({3: self.OK}, owned=('-9,8', '1,1')), [True] * 5)

    def test_not_before_round_4(self):
        self.assertEqual(self.run_({3: self.OK}, round_=3), [True] * 5)

    def test_other_faction(self):
        self.assertEqual(self.run_({3: self.OK}, faction='Xenos'), [True] * 5)

    def test_federated_ts_upgrade_not_forced(self):
        self.assertEqual(self.run_({2: self.OK}, actions=[BUILD, CONVERT, TS_FED, PASS]), [True] * 4)


CPV = {0: 1.0, 1: 1.0, 2: 1.2, 3: 1.4, 4: 1.6, 5: 1.8, 6: 2.0}


def e871_player(faction='Terrans'):
    return {'player_id': 0, 'faction': faction,
            'research_tracks': {'terraforming': 0, 'gaia': 0},
            'resources': {'power': {'bowl1': 2, 'bowl2': 2, 'bowl3': 2}}}


def e871_snap(round_, tokens, hexes_by_action=None):
    actions = []
    for n, kind in enumerate(tokens):
        hx = (hexes_by_action or {}).get(n, ['0,0', '1,0'])
        actions.append({'type': 'FormFederation', 'hexes': hx, 'satellite_hexes': ['2,0'], 'token': {'kind': kind}})
    return {'player': 0, 'steps': 7,
            'state': {'phase': 'ActionPhase', 'round': round_, 'players': [e871_player()]},
            'candidates': [{'action': a} for a in actions]}


class FedTokenE871Tests(unittest.TestCase):
    def setUp(self):
        import teacher_patches
        self.tp = teacher_patches
        self.tp.SWITCH_HITS.clear()
        patcher = mock.patch.dict('guide_value.CHARGES_PER_VP', CPV)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_value_round_1(self):
        state = {'round': 1}
        player = e871_player()
        value = lambda kind: owner_bans.fed_token_value(state, player, kind, 2)
        self.assertAlmostEqual(value(1), 12)
        self.assertAlmostEqual(value(2), 15)
        self.assertAlmostEqual(value(3), 8 + 3.2)
        self.assertAlmostEqual(value(12), 30)
        self.assertIsNone(value(99))

    def _kind15(self, cells):
        hexes = {str(n): {'planet': {'planet_type': kind} if kind else None, 'structures': structures}
                 for n, (kind, structures) in enumerate(cells)}
        return owner_bans.fed_token_value({'round': 1, 'board': {'hexes': hexes}}, e871_player(), 15, 2)

    def test_kind15_home_type_site(self):
        self.assertAlmostEqual(self._kind15([('Terra', [])]), 18.0)

    def test_kind15_one_step_site(self):
        self.assertAlmostEqual(self._kind15([('Oxide', []), (None, [])]), 6.0)

    def test_kind15_gaia_only(self):
        self.assertAlmostEqual(self._kind15([('Gaia', []), ('Asteroid', [])]), 11.0)

    def test_kind15_occupied_home_skipped(self):
        self.assertAlmostEqual(self._kind15([('Terra', [{'kind': 'Mine'}]), ('Oxide', [])]), 6.0)

    def test_value_round_3_uses_charges_per_vp(self):
        self.assertAlmostEqual(owner_bans.fed_token_value({'round': 3}, e871_player(), 1, 2), 12*1.4)

    def test_ivits_satellites_cost_no_power(self):
        self.assertAlmostEqual(owner_bans.fed_token_value({'round': 1}, e871_player('Ivits'), 3, 2), 8)

    def test_lower_token_blocked(self):
        s = e871_snap(2, [1, 10])
        scores = [(5.0, 'a'), (3.0, 'b')]
        out = owner_bans.fed_token_e871_scores(None, s, scores)
        self.assertEqual(live(out), [False, True])
        self.assertIn(('fed_token_e871', 7), self.tp.SWITCH_HITS)
        key = owner_bans.fed_family_key(s['candidates'][0]['action'])
        self.assertIn('fed_token_e871 top ' + key, out[0][1])

    _OTHER_FLAGS = {k: False for k in ('artifact_refill', 'fed_sat5', 'burn_floor', 'ship_qic', 'nevlas_pi_knowledge',
                                       'fed_by_r3', 'hh_pi_r4')}

    def test_round_queue_applies_switch(self):
        s = e871_snap(2, [1, 10])
        scores = [(5.0, 'a'), (3.0, 'b')]
        with mock.patch.dict(self.tp._guide, dict(self._OTHER_FLAGS, fed_token_e871=True)):
            out = self.tp._owner_ban_scores(None, s, scores)
        self.assertEqual(live(out), [False, True])
        self.assertIn(('fed_token_e871', 7), self.tp.SWITCH_HITS)

    def _queue_hold(self, first_index):
        import round_queue
        s = e871_snap(2, [1, 10])
        scores = [(5.0, 'a'), (3.0, 'b')]
        player = s.get('player')
        memory = {round_queue.KEY: {str(player): {'round': 2, 'todo': [s['candidates'][first_index]['action'], {'type': 'Pass'}],
                                                  'fed': True, 'seen': []}}}
        flags = dict(self._OTHER_FLAGS, fed_token_e871=True, big_first=False, fed_queue=False)
        identity = lambda env, snap, sc: sc
        with mock.patch.dict(self.tp._guide, flags), mock.patch.object(round_queue, 'playable', return_value=True), \
                mock.patch.object(self.tp, 'keep_token_scores', identity), mock.patch.object(self.tp, 'idle_credit_scores', identity):
            out = self.tp.round_queue_hold(None, s, scores, memory)
        key = owner_bans.fed_family_key(s['candidates'][0]['action'])
        self.assertEqual(live(out), [False, True])
        self.assertIn('fed_token_e871 top ' + key, out[0][1])
        self.assertIn(('fed_token_e871', 7), self.tp.SWITCH_HITS)
        return memory[round_queue.KEY][str(player)]

    def test_round_queue_keeps_plan_with_best_token(self):
        saved = self._queue_hold(1)
        self.assertEqual(len(saved['todo']), 2)

    def test_round_queue_cancels_plan_with_banned_token(self):
        saved = self._queue_hold(0)
        self.assertEqual(saved['todo'], [])

    def test_round_queue_without_switch_unchanged(self):
        s = e871_snap(2, [1, 10])
        scores = [(5.0, 'a'), (3.0, 'b')]
        with mock.patch.dict(self.tp._guide, dict(self._OTHER_FLAGS, fed_token_e871=False)):
            out = self.tp._owner_ban_scores(None, s, scores)
        self.assertEqual(live(out), [True, True])

    def test_only_banned_top_family_tagged(self):
        X, Y = ['0,0', '1,0'], ['5,0', '6,0']
        s = e871_snap(2, [1, 10, 10, 1], {0: X, 1: X, 2: Y, 3: Y})
        scores = [(5.0, 'a'), (3.0, 'b'), (4.0, 'c'), (2.0, 'd')]
        out = owner_bans.fed_token_e871_scores(None, s, scores)
        self.assertEqual(live(out), [False, True, True, False])
        kx = owner_bans.fed_family_key(s['candidates'][0]['action'])
        ky = owner_bans.fed_family_key(s['candidates'][2]['action'])
        self.assertNotEqual(kx, ky)
        self.assertIn('fed_token_e871 top ' + kx, out[0][1])
        for i in (1, 2, 3):
            self.assertNotIn('fed_token_e871 top', str(out[i][1]))

    def test_other_families_not_compared(self):
        s = e871_snap(2, [1, 10], {0: ['0,0'], 1: ['5,0']})
        scores = [(5.0, 'a'), (3.0, 'b')]
        self.assertIs(owner_bans.fed_token_e871_scores(None, s, scores), scores)

    def test_round_6_unchanged(self):
        s = e871_snap(6, [1, 10])
        scores = [(5.0, 'a'), (3.0, 'b')]
        self.assertIs(owner_bans.fed_token_e871_scores(None, s, scores), scores)


if __name__ == '__main__':
    unittest.main()
