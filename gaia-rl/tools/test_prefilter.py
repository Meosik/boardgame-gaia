"""prefilter: drops banned, pruned and dominated candidates before ranking (owner 2026-12-15, E738)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import owner_bans
import prefilter
import teacher_patches
from current_actions.conservation import BLOCKED, PREFIX, blocked, identity

PASS = {'type': 'Pass'}


def fed(n, hexes=('0,0',), token='Credits', extra=None):
    a = {'type': 'FormFederation', 'hexes': list(hexes), 'token': token,
         'satellite_hexes': [f'{q},1' for q in range(n)]}
    a.update(extra or {})
    return a


def snap(actions, formed=1):
    me = {'player_id': 0, 'faction': 'Xenos', 'tech_tiles': [], 'covered_tech_tiles': [],
          'research_tracks': {'navigation': 0}, 'resources': {'knowledge': 0}, 'federation_tokens': [1]*formed}
    other = {'player_id': 1, 'faction': 'Terrans', 'tech_tiles': [], 'covered_tech_tiles': [],
             'research_tracks': {'navigation': 0}, 'resources': {'knowledge': 0}}
    return {'player': 0, 'steps': 7, 'decision_id': 'd',
            'state': {'phase': 'ActionPhase', 'round': 2, 'players': [me, other], 'board': {'hexes': {}}},
            'candidates': [{'action': a} for a in actions]}


class Base(unittest.TestCase):
    def setUp(self):
        self.guide = dict(teacher_patches._guide)
        for flag in ('prune', 'fed_sat5', 'artifact_refill', 'burn_floor', 'proto_tf'):
            teacher_patches._guide[flag] = False
        self.hits = list(teacher_patches.SWITCH_HITS)

    def tearDown(self):
        teacher_patches._guide.clear()
        teacher_patches._guide.update(self.guide)
        teacher_patches.SWITCH_HITS[:] = self.hits


class DropTests(Base):
    def test_dominance_keeps_min_satellites_per_group(self):
        s = snap([fed(3), fed(2), fed(2), fed(4, hexes=('1,0',)), fed(3, token='Ore'), PASS])
        self.assertEqual(sorted(prefilter.drops(s)), [0])
        s = snap([fed(3, hexes=('0,0', '1,0')), fed(2, hexes=('1,0', '0,0')), fed(1, extra={'bonus_build_coord': '5,5'}),
                  fed(2, extra={'bonus_build_coord': '5,5'}), PASS])
        d = prefilter.drops(s)
        self.assertEqual(sorted(d), [0, 3])
        self.assertEqual(d[0], prefilter.DOMINANCE_REASON)

    def test_fed_sat5_exact_reason(self):
        teacher_patches._guide['fed_sat5'] = True
        s = snap([fed(6, hexes=('9,9',)), PASS])
        d = prefilter.drops(s)
        self.assertEqual(d, {0: 'owner 2026-12-13/12-15: federation satellites at most 4 (first) / 5'})
        names = {n for n, _ in teacher_patches.SWITCH_HITS[len(self.hits):]}
        self.assertEqual(names, {'fed_sat5', 'prefilter'})

    def test_proto_tf_drops_proto_build_at_level_0(self):
        teacher_patches._guide['proto_tf'] = True
        build = {'type': 'Build', 'coord': '3,4'}
        s = snap([build, PASS])
        s['state']['board']['hexes']['3,4'] = {'planet': {'planet_type': 'ProtoPlanet'}}
        s['state']['players'][0]['research_tracks']['terraforming'] = 0
        self.assertEqual(prefilter.drops(s), {0: prefilter.REASON_PROTO_TF})
        self.assertEqual(prefilter.REASON_PROTO_TF, owner_bans.PROTO_TF_REASON)

    def test_formed_gaia_build_never_dropped(self):
        # owner 2026-12-16, E749: proto_tf would drop it; the formed-planet mine stays
        teacher_patches._guide['proto_tf'] = True
        build = {'type': 'Build', 'coord': '3,4'}
        other = {'type': 'Build', 'coord': '3,5'}
        s = snap([build, other, PASS])
        s['state']['board']['hexes']['3,4'] = {'planet': {'planet_type': 'ProtoPlanet'}}
        s['state']['board']['hexes']['3,5'] = {'planet': {'planet_type': 'ProtoPlanet'}}
        s['state']['players'][0]['research_tracks']['terraforming'] = 0
        saved = teacher_patches._formed_gaia_hexes
        teacher_patches._formed_gaia_hexes = lambda state, actor: ['3,4']
        try:
            self.assertEqual(prefilter.drops(s), {1: prefilter.REASON_PROTO_TF})
        finally:
            teacher_patches._formed_gaia_hexes = saved

    def test_flag_off_no_fed_sat_drop(self):
        self.assertEqual(prefilter.drops(snap([fed(6, hexes=('9,9',)), PASS])), {})

    def test_never_drops_all(self):
        teacher_patches._guide['fed_sat5'] = True
        self.assertEqual(prefilter.drops(snap([fed(6), fed(7)])), {})

    def test_setup_phase_no_drops(self):
        s = snap([fed(3), fed(2)])
        s['state']['phase'] = 'Setup'
        self.assertEqual(prefilter.drops(s), {})


class FakeNative:
    """Mimics NativeFactionTeacher.rank: commitments/required, one 'fork' per live candidate."""
    forks = 0
    fail = False

    def __init__(self, commitments=None):
        self.commitments = commitments or {}
        self.seen = []

    def rank(self, snapshot):
        required = self.commitments.get(identity(snapshot))
        if not required:
            self.commitments = {}
        self.seen.append(set(required or ()))
        scores = []
        for c in snapshot['candidates']:
            if required and identity(c['action']) not in required:
                scores.append((BLOCKED, PREFIX + 'preserve resource/verified-follow-up constraint'))
                continue
            type(self).forks += 1
            scores.append((1.0, 'fork'))
        if not any(not blocked(s) for s in scores):
            raise ValueError('No policy-eligible native action')
        if self.fail and required and len(self.seen) == 1:
            raise ValueError('boom')
        return scores


class NativeTests(Base):
    def setUp(self):
        super().setUp()
        FakeNative.forks = 0
        FakeNative.fail = False
        self.rank = prefilter._native_rank(FakeNative.rank)
        teacher_patches._guide['fed_sat5'] = True
        self.snap = snap([fed(6, hexes=('9,9',)), fed(7, hexes=('9,8',)), PASS, {'type': 'Other'}])

    def test_no_fork_for_dropped_and_commitments_restored(self):
        t = FakeNative()
        scores = self.rank(t, self.snap)
        self.assertEqual(FakeNative.forks, 2)
        self.assertEqual([blocked(s) for s in scores], [True, True, False, False])
        self.assertTrue(scores[0][1].startswith(PREFIX + 'owner 2026-12-13/12-15'))
        self.assertEqual(t.commitments, {})
        self.assertIs(t.last_scores, scores)

    def test_genuine_plan_kept(self):
        key = identity(self.snap)
        genuine = {identity(PASS), identity(fed(6, hexes=('9,9',)))}
        t = FakeNative({key: set(genuine)})
        scores = self.rank(t, self.snap)
        self.assertEqual(FakeNative.forks, 1)
        self.assertEqual([blocked(s) for s in scores], [True, True, False, True])
        self.assertEqual(t.commitments, {key: genuine})
        self.assertEqual(t.seen[0], {identity(PASS)})

    def test_all_plan_steps_dropped_is_popped(self):
        key = identity(self.snap)
        t = FakeNative({key: {identity(fed(6, hexes=('9,9',)))}})
        scores = self.rank(t, self.snap)
        self.assertEqual(FakeNative.forks, 2)
        self.assertEqual([blocked(s) for s in scores], [True, True, False, False])
        self.assertNotIn(key, t.commitments)

    def test_value_error_falls_back_and_restores(self):
        key = identity(self.snap)
        genuine = {identity(PASS)}
        saved = {key: genuine}
        FakeNative.fail = True
        t = FakeNative(saved)
        scores = self.rank(t, self.snap)
        self.assertIs(t.commitments, saved)
        self.assertEqual(t.commitments, {key: {identity(PASS)}})
        self.assertEqual([blocked(s) for s in scores], [True, True, False, True])

    def test_no_drops_calls_orig(self):
        teacher_patches._guide['fed_sat5'] = False
        t = FakeNative()
        self.rank(t, snap([PASS, {'type': 'Other'}]))
        self.assertEqual(FakeNative.forks, 2)


class BlockTests(Base):
    def test_block_rank(self):
        class P:
            def rank(self, snapshot):
                return [(1.0, 'a')]*len(snapshot['candidates'])
        rank = prefilter._block_rank(P.rank)
        out = rank(P(), snap([fed(3), fed(2), PASS]))
        self.assertEqual([blocked(s) for s in out], [True, False, False])


class InstallTests(unittest.TestCase):
    def test_install_idempotent(self):
        from current_actions.teacher import CurrentActionTeacher
        from four_factions.teacher import NativeFactionTeacher
        prefilter.install()
        first = (NativeFactionTeacher.rank, CurrentActionTeacher.rank)
        prefilter.install()
        self.assertIs(NativeFactionTeacher.rank, first[0])
        self.assertIs(CurrentActionTeacher.rank, first[1])
        self.assertTrue(first[0]._prefilter)
        self.assertTrue(first[1]._prefilter)


if __name__ == '__main__':
    unittest.main()
