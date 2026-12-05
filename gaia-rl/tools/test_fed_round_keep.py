"""fed_round_keep (E584): a won first-federation queue is kept by round_queue alone; the comparisons still play its steps to the declaration.
Saved positions of lab 159 (tools/fixtures/fed_queue_159.json.gz): rows 78 = Bescods round 2, 107 = Itars round 3."""
import gzip
import json
import math
import os
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest import mock

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import fed_queue
import round_queue
import teacher_patches as tp

STATES = Path(__file__).resolve().parent/'fixtures'/'fed_queue_159.json.gz'


class FedRoundKeepTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))     # the factory's switches end with this class
        cls.teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_qicore_fedround')))('test', bgg_openings=True, shared_factions=True)

    def setUp(self):
        self.teacher.memory, self.teacher.prefix, self.teacher.last_audit = {}, [], None

    @staticmethod
    def scene(row):
        from gaia_rl import Environment
        env = Environment.from_state_json(json.dumps(json.loads(gzip.decompress(STATES.read_bytes()))[str(row)]), 2000)
        return env, json.loads(env.snapshot_json())

    def rank(self, env, snap):
        from four_factions.preparation import Policies, PolicyCache
        return Policies(self.teacher.memory, cache=PolicyCache(), shared_factions=True).rank(env, snap)

    @staticmethod
    def to_declaration(actions):
        out = []
        for a in actions:
            out.append(a)
            if a['type'] == 'FormFederation':
                return out
        return None

    def queue_rollout(self, row, keep):
        """(env, snap, goal, plan): the first-federation queue's comparison, as the search plays it."""
        import four_factions.preparation as p
        env, snap = self.scene(row)
        goals = []
        tp.fed_queue_slot(snap, self.rank(env, snap), goals)
        goal = goals[0]
        self.assertEqual(goal.name, fed_queue.NAME)
        with mock.patch.dict(tp._guide, {'fed_round_keep': keep}):
            plan = p.rollout(env, snap, goal.first, goal, p.Policies({}, cache=p.PolicyCache(), shared_factions=True), math.inf)
        return env, snap, goal, plan

    def test_the_comparison_plays_the_steps_to_the_declaration_either_way(self):
        for row in (78, 107):
            with self.subTest(row=row):
                _, snap, _, off = self.queue_rollout(row, False)
                _, _, _, on = self.queue_rollout(row, True)
                rnd = snap['state']['round']
                before = self.to_declaration(round_queue.moves(off, rnd))
                self.assertIsNotNone(before)
                self.assertEqual(self.to_declaration(round_queue.moves(on, rnd)), before)
                self.assertEqual(on['value'], off['value'])

    def play(self, row, keep):
        """The won queue played on the real board to its declaration: (our moves, memory keys seen at our turns)."""
        from current_actions.conservation import blocked
        from four_factions.preparation import best_index
        self.setUp()
        env, snap, goal, plan = self.queue_rollout(row, keep)
        me = snap['player']
        self.teacher.last_audit = {'decision_id': snap['decision_id'], 'scores': self.rank(env, snap), 'selected': goal.name, 'plans': [
            {'goal': 'current-choice', 'first': 0, 'complete': True, 'value': plan['value']-1, 'actions': []},
            {**plan, 'goal': goal.name, 'first': goal.first, 'goal_spec': json.loads(json.dumps(asdict(goal)))}]}
        ours, keys, index = [], set(), goal.first
        with mock.patch.dict(tp._guide, {'fed_round_keep': keep}):
            for _ in range(60):
                if snap['player'] == me and round_queue.ours(snap):
                    ours.append(snap['candidates'][index]['action'])
                    if ours[-1]['type'] == 'FormFederation':
                        return ours, keys, round_queue.moves(plan, snap['state']['round'])
                env.step(snap['decision_id'], index)
                after = json.loads(env.snapshot_json())
                self.teacher.observe(snap, index, after)
                snap = after
                scores = self.rank(env, snap)
                index = best_index(scores, range(len(scores)))
                if snap['player'] == me and fed_queue.action_phase(snap):
                    keys |= {k for k in ('_fed_queue', round_queue.KEY) if str(me) in (self.teacher.memory.get(k) or {})}
                    self.assertEqual([i for i, s in enumerate(scores) if not blocked(s)], [index])      # one move open: the queue's
        self.fail('no declaration')

    def test_round_queue_alone_keeps_the_same_moves(self):
        for row in (78, 107):
            with self.subTest(row=row):
                off, keys_off, _ = self.play(row, False)
                on, keys_on, planned = self.play(row, True)
                self.assertEqual(keys_off, {'_fed_queue', round_queue.KEY})
                self.assertEqual(keys_on, {round_queue.KEY})
                self.assertEqual(on, off)
                self.assertEqual(on, self.to_declaration(planned))

    def test_nothing_without_round_queue(self):
        env, snap, goal, plan = self.queue_rollout(78, True)
        self.teacher.last_audit = {'decision_id': snap['decision_id'], 'plans': [
            {'goal': goal.name, 'first': goal.first, 'complete': True, 'value': 5.0, 'goal_spec': json.loads(json.dumps(asdict(goal)))}]}
        env.step(snap['decision_id'], goal.first)
        with mock.patch.dict(tp._guide, {'fed_round_keep': True, 'round_queue': False}):
            self.teacher.observe(snap, goal.first, json.loads(env.snapshot_json()))
        self.assertIn(str(snap['player']), self.teacher.memory['_fed_queue'])


if __name__ == '__main__':
    unittest.main()
