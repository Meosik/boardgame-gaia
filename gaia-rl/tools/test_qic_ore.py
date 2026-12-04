"""qic_ore (E563) on the Nevlas position of round 2 (tools/fixtures/nevlas_tracks.json.gz) with other resources."""
import copy
import gzip
import json
import math
import os
import unittest
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import qic_ore as qo
import teacher_patches as tp

SCENES = json.loads(gzip.decompress((Path(__file__).resolve().parent/'fixtures/nevlas_tracks.json.gz').read_bytes()))


class QicOreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))     # the factory's switches end with this class
        cls.teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_nevlastracks_qicore')))('test', bgg_openings=True, shared_factions=True)

    def setUp(self):
        tp._guide['qic_ore'] = True

    def scene(self, bowls=(2, 2, 0), federated=False, **resources):
        """Institute and three mines, outside a federation unless `federated` (the real position: federated, one of the mines a station)."""
        from gaia_rl import Environment
        state = copy.deepcopy(SCENES['R2'])
        me = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())['player']
        for s in state['players'][me]['structures']+state['board']['hexes']['-11,3']['structures']:
            if s['kind'] == 'TradingStation':
                s['kind'] = 'Mine'
        if not federated:
            state['players'][me]['federated_hexes'] = []
        r = state['players'][me]['resources']
        r.update({'ore': 1, 'credits': 6, 'knowledge': 0, 'qic': 1, **resources})
        r['power'].update(zip(('bowl1', 'bowl2', 'bowl3'), bowls))
        env = Environment.from_state_json(json.dumps(state), 2000)
        return env, json.loads(env.snapshot_json())

    @staticmethod
    def policies():
        from four_factions.preparation import Policies, PolicyCache
        return Policies({}, cache=PolicyCache(), shared_factions=True)

    def pruned(self, snap):
        return qo.conversion(snap) in tp._prune_convs(snap['state'], snap['state']['players'][snap['player']], snap['candidates'])

    def test_last_ore(self):
        player = lambda **r: {'resources': {'ore': 1, 'credits': 3, 'knowledge': 0, 'qic': 1, **r}}
        station = {'ore': 2, 'credits': 3}
        self.assertTrue(qo.last_ore(player(), station))
        for r in ({'ore': 0}, {'ore': 2}, {'credits': 2}, {'qic': 0}):       # two short, not short, no credits, no QIC
            with self.subTest(r=r):
                self.assertFalse(qo.last_ore(player(**r), station))
        self.assertFalse(qo.last_ore(player(ore=0), {'ore': 1, 'credits': 2, 'qic': 1}))     # the mine needs the QIC itself

    def test_the_switch_keeps_the_conversion(self):
        _, snap = self.scene()
        self.assertFalse(self.pruned(snap))
        tp._guide['qic_ore'] = False
        self.assertTrue(self.pruned(snap))

    def test_power_action_first(self):
        _, snap = self.scene()
        player = snap['state']['players'][snap['player']]
        self.assertTrue(tp._qic_last_ore(snap['state'], player, snap['candidates']))
        action = [{'action': {'type': 'PowerAction', 'id': 3}}]
        self.assertFalse(tp._qic_last_ore(snap['state'], player, snap['candidates']+action))

    def test_last_in_the_ranking_and_one_comparison(self):
        from current_actions.conservation import blocked
        env, snap = self.scene()
        scores, index = self.policies().rank(env, snap), qo.conversion(snap)
        self.assertFalse(blocked(scores[index]))
        self.assertEqual(min((s[0], i) for i, s in enumerate(scores) if not blocked(s))[1], index)
        goal = tp.qic_ore_slot(snap, scores)
        self.assertEqual((goal.name, goal.first), (qo.NAME, index))

    def test_the_kept_qic_is_compared_when_the_conversion_leads(self):
        env, snap = self.scene()
        scores, index = list(self.policies().rank(env, snap)), qo.conversion(snap)
        best = max((s[0], -i) for i, s in enumerate(scores))
        scores[index] = (best[0]+1, 'test')
        goal = tp.qic_ore_slot(snap, scores)
        self.assertEqual((goal.name, goal.first), (qo.KEEP_NAME, -best[1]))

    def test_the_search_compares_it_first_of_the_roots(self):
        import four_factions.preparation as p
        env, snap = self.scene()
        scores = self.policies().rank(env, snap)
        saved = tp._credit_root[0], tp._big_root[0]
        self.addCleanup(lambda: (tp._credit_root.__setitem__(0, saved[0]), tp._big_root.__setitem__(0, saved[1])))
        p.goals_for(snap, shared_factions=True)
        p.scoring_pairs(snap, scores, [])
        roots = p.interleave_families([p.Goal(f'root-{i}', 'root', first=i) for i in range(len(scores))], lambda g: g.name)
        self.assertEqual(roots[0].name, qo.NAME)

    def test_its_rollout_builds_at_once(self):
        import four_factions.preparation as p
        env, snap = self.scene()
        policies = self.policies()
        goal = tp.qic_ore_slot(snap, policies.rank(env, snap))
        plan = p.rollout(env, snap, goal.first, goal, policies, math.inf)
        self.assertTrue(plan['complete'])
        mine = [e['action'] for e in plan['actions'] if 'Charge' not in e['action']['type']]
        self.assertEqual(mine[0]['kind'], 'QicToOre')
        self.assertTrue(qo._builds(mine[1]), mine[1])
        self.assertNotIn(qo.KEY, policies.memory)

    def test_no_place_or_a_pruned_one_no_conversion(self):
        from current_actions.conservation import blocked
        # 3 credits: a station beside another player, which this position has not; no station in a federation (fed_up_cap)
        for resources, opens in (({'credits': 3}, False), ({'federated': True}, True)):
            with self.subTest(resources=resources):
                env, snap = self.scene(**resources)
                index = qo.conversion(snap)
                scores = self.policies().rank(env, snap)
                self.assertEqual(bool(qo.opened(env, snap, index)[1]), opens)
                self.assertTrue(blocked(scores[index]))
                self.assertIsNone(tp.qic_ore_slot(snap, scores))

    def test_no_building_no_comparison(self):
        for resources in ({'ore': 5, 'credits': 0}, {'qic': 0}, {'credits': 0}):
            with self.subTest(resources=resources):
                env, snap = self.scene(**resources)
                self.assertIsNone(tp.qic_ore_slot(snap, self.policies().rank(env, snap)))


if __name__ == '__main__':
    unittest.main()
