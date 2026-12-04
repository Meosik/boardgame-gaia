"""fed_queue_wide (E578): resource actions, booster builds and conversions in the first federation's queue, and the cost of the next federation.
Position: lab 163 BalTaks round 2 (row 75), where the recorded game declared 4 buildings and 3 buildings were open in the same turns (E576)."""
import gzip
import json
import os
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest import mock

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import teacher_patches as tp
import fed_next_cost
import fed_queue

SEED = 'e362-20388@factions=Bescods,Itars,BalTaks,Xenos'
STATE = Path(__file__).resolve().parent/'fixtures'/'fed_queue_163_baltaks.json.gz'


class FedQueueWideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))
        cls.teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_qicore_fedwide')))(SEED, bgg_openings=True, shared_factions=True)

    def setUp(self):
        self.teacher.memory, self.teacher.prefix, self.teacher.last_audit = {}, [], None
        from gaia_rl import Environment
        self.env = Environment.from_state_json(gzip.decompress(STATE.read_bytes()).decode(), 2000)
        self.snap = json.loads(self.env.snapshot_json())
        self.me = self.snap['player']

    def find(self, snap, allowed=lambda *a: None):
        return fed_queue.find(snap, set(range(len(snap['candidates']))), allowed)

    def test_found_wide_and_not_narrow(self):
        steps = self.find(self.snap)
        self.assertEqual(len(fed_queue.declared(steps[-1])[0]), 3)
        self.assertLessEqual({s.coord for s in steps if s.coord}, fed_queue.declared(steps[-1])[0])     # nothing built that stays outside
        self.assertTrue({s.target for s in steps} & {'PowerAction', 'AcademyQicAction'})
        with mock.patch.dict(tp._guide, {'fed_queue_wide': False}):
            self.assertIsNone(self.find(self.snap))

    def test_played_to_the_declaration(self):
        """Opponents do not move: open_now names every move, conversions too, up to the planned declaration."""
        goal = fed_queue.as_goal(self.snap['state'], self.find(self.snap))
        env, snap, played = self.env, self.snap, []
        while fed_queue.pending(snap['state'], self.me, goal):
            now = fed_queue.open_now(env, snap, goal)
            self.assertTrue(now, played)
            action = snap['candidates'][now[0]]['action']
            self.assertTrue(action['type'] != 'FreeAction' or fed_queue.conversion(action))
            played.append(action['type'])
            self.assertLess(len(played), 12)
            env, snap = fed_queue.after(env, snap, now[0])
        self.assertEqual(played[-1], 'FormFederation')
        self.assertEqual({str(h) for h in snap['state']['players'][self.me]['federated_hexes']}, set.union(*fed_queue.declared(goal.steps[-1])))

    def test_other_way_to_the_same_buildings(self):
        """Codex debate 2026-12-05: when the bans close the cheapest way, another way to the same buildings is played."""
        best = self.find(self.snap)
        closed = next(s for s in best if not s.coord)

        def allowed(env, snap):
            return {i for i, c in enumerate(snap['candidates']) if not fed_queue.matches(closed, c['action'])}
        other = self.find_again(allowed)
        self.assertIsNotNone(other)
        self.assertNotIn(closed, other)
        self.assertEqual(*({(s.coord, s.target) for s in steps if s.coord} for steps in (best, other)))
        self.assertEqual(fed_queue.declared(best[-1]), fed_queue.declared(other[-1]))
        with mock.patch.object(fed_queue, 'WAYS', 1):       # only the cheapest way: this federation is lost
            lost = self.find_again(allowed)
        self.assertTrue(lost is None or fed_queue.declared(lost[-1]) != fed_queue.declared(best[-1]))

    def find_again(self, allowed):
        with mock.patch.dict(fed_queue._memo, clear=True):
            return self.find(self.snap, allowed)

    def test_ways_keep_the_tokens(self):
        """Conversions and resource actions move power tokens, they remove none: the same buildings have the same satellites to place."""
        def tokens(snap):
            power = snap['state']['players'][self.me]['resources']['power']
            return sum(power[b] for b in ('bowl1', 'bowl2', 'bowl3'))
        moves = [i for i, c in enumerate(self.snap['candidates']) if fed_queue.conversion(c['action']) or fed_queue.step_of(c['action'])]
        self.assertTrue(moves)
        for i in moves:
            self.assertEqual(tokens(fed_queue.after(self.env, self.snap, i)[1]), tokens(self.snap), self.snap['candidates'][i]['action'])

    def test_goal_of_search_and_observe_keep_it(self):
        from four_factions.preparation import Policies, PolicyCache
        goals = []
        tp.fed_queue_slot(self.snap, Policies({}, cache=PolicyCache(), shared_factions=True).rank(self.env, self.snap), goals)
        goal = goals[0]
        self.teacher.last_audit = {'decision_id': self.snap['decision_id'], 'plans': [
            {'goal': goal.name, 'first': goal.first, 'complete': True, 'value': 5.0, 'goal_spec': json.loads(json.dumps(asdict(goal)))}]}
        self.env.step(self.snap['decision_id'], goal.first)
        self.teacher.observe(self.snap, goal.first, json.loads(self.env.snapshot_json()))
        self.assertIn(str(self.me), self.teacher.memory['_fed_queue'])

    def test_next_cost(self):
        state, player = self.snap['state'], self.snap['state']['players'][self.me]
        fed = ['-9,2', '-6,1', '-4,0']
        free = fed_next_cost.cost(state, player, fed, ['-8,2', '-7,2', '-5,0'])              # the mine on -7,0 stays outside
        absorbed = fed_next_cost.cost(state, player, fed, ['-8,2', '-7,1', '-5,0'])          # and is touched here
        self.assertLess(max(free, absorbed), 1000)              # resources only: a move costs nothing by itself (E579)
        with mock.patch.object(fed_next_cost, 'MOVE', 1000):    # moves first (E578): the mine outside saves one
            self.assertLess(fed_next_cost.cost(state, player, fed, ['-8,2', '-7,2', '-5,0'])+900,
                            fed_next_cost.cost(state, player, fed, ['-8,2', '-7,1', '-5,0']))
        self.assertEqual(fed_next_cost.cost(state, player, fed, [], {}), fed_next_cost.NONE)

    def test_next_cost_does_not_depend_on_the_order(self):
        """The order of the board and of the neighbours differs from process to process; the kept tree must not."""
        state, player = self.snap['state'], self.snap['state']['players'][self.me]
        board, near = state['board'], tp._hex_neighbors
        turned = {**state, 'board': {**board, 'hexes': dict(reversed(board['hexes'].items()))}}
        feds = [(['-9,2', '-6,1', '-4,0'], ['-8,2', '-7,2', '-5,0']), (['-9,2', '-6,1', '-7,0'], ['-8,2', '-7,1']), ([], [])]
        costs = [fed_next_cost.cost(state, player, *f) for f in feds]
        with mock.patch.object(tp, '_hex_neighbors', lambda h: list(near(h))[::-1]):
            self.assertEqual([fed_next_cost.cost(turned, player, *f) for f in feds], costs)


if __name__ == '__main__':
    unittest.main()
