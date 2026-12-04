"""fed_queue (E535): the first federation's queue on the two positions of lab 159 that it was made for, played on the engine from
their saved states (no rollouts): found, kept to the declaration, conversions closed, dropped when broken."""
import gzip
import json
import os
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest import mock

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import teacher_patches as tp
import fed_queue

SEED = 'e362-20388@factions=Bescods,Itars,BalTaks,Xenos'
STATES = Path(__file__).resolve().parent/'fixtures'/'fed_queue_159.json.gz'     # rows 78 = Bescods round 2, 107 = Itars round 3


class FedQueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))     # the factory's switches end with this class
        name = next(n for n in dir(tp) if n.endswith('_fedpower_fedqueue'))
        cls.teacher = getattr(tp, name)(SEED, bgg_openings=True, shared_factions=True)

    def setUp(self):
        self.teacher.memory, self.teacher.prefix, self.teacher.last_audit = {}, [], None

    def scene(self, row):
        return self.rebuilt(json.loads(gzip.decompress(STATES.read_bytes()))[str(row)])

    @staticmethod
    def rebuilt(state):
        from gaia_rl import Environment
        env = Environment.from_state_json(json.dumps(state), 2000)
        return env, json.loads(env.snapshot_json())

    def rank(self, env, snap):
        from four_factions.preparation import Policies, PolicyCache
        return Policies(self.teacher.memory, cache=PolicyCache(), shared_factions=True).rank(env, snap)

    def goal(self, env, snap):
        goals = []
        tp.fed_queue_slot(snap, self.rank(env, snap), goals)
        return goals[0] if goals else None

    def step(self, env, snap, index):
        env.step(snap['decision_id'], index)
        after = json.loads(env.snapshot_json())
        self.teacher.observe(snap, index, after)
        return after

    def win(self, snap, goal, value=5.0, other=4.0):
        self.teacher.last_audit = {'decision_id': snap['decision_id'], 'plans': [
            {'goal': 'current-choice', 'first': 0, 'complete': True, 'value': other},
            {'goal': goal.name, 'first': goal.first, 'complete': True, 'value': value, 'goal_spec': json.loads(json.dumps(asdict(goal)))}]}

    def play(self, env, snap, me):
        """The kept queue to its declaration; the others take the first of the ranking. Returns (our moves, snapshot)."""
        from current_actions.conservation import blocked
        from four_factions.preparation import best_index
        ours = []
        for _ in range(40):
            if not self.teacher.memory.get('_fed_queue'):
                return ours, snap
            scores = self.rank(env, snap)
            index = best_index(scores, range(len(scores)))
            action = snap['candidates'][index]['action']
            if snap['player'] == me and fed_queue.action_phase(snap):
                live = [c['action'] for c, s in zip(snap['candidates'], scores) if not blocked(s)]
                self.assertEqual({a['type'] for a in live}, {action['type']})       # no conversion, no pass, nothing else
                ours.append((action['type'], action.get('coord') or (len(action['hexes']), len(action['satellite_hexes']))))
            snap = self.step(env, snap, index)
        self.fail('the queue did not end')

    def test_bescods_station_then_declaration(self):
        env, snap = self.scene(78)
        goal = self.goal(env, snap)
        self.assertEqual([s.name for s in goal.steps], ['station@-2,-4', 'declare'])
        self.win(snap, goal)
        me = snap['player']
        snap = self.step(env, snap, goal.first)
        self.assertIn(str(me), self.teacher.memory['_fed_queue'])
        self.assertNotEqual(snap['player'], me)                                      # kept through the opponents' turns
        ours, snap = self.play(env, snap, me)
        self.assertEqual(ours, [('FormFederation', (5, 2))])
        self.assertIsNone(self.goal(env, snap) if snap['player'] == me else None)

    def itars(self):
        env, snap = self.scene(107)
        goal = self.goal(env, snap)
        self.assertEqual([s.name for s in goal.steps], ['mine@-6,0', 'mine@-7,0', 'declare'])
        self.win(snap, goal)
        return env, snap, goal, snap['player']

    def test_itars_two_mines_then_declaration(self):
        env, snap, goal, me = self.itars()
        snap = self.step(env, snap, goal.first)
        ours, snap = self.play(env, snap, me)
        self.assertEqual(ours, [('Build', '-7,0'), ('FormFederation', (5, 3))])
        player = snap['state']['players'][me]
        self.assertEqual(sum(s['hex'] not in player['federated_hexes'] for s in player['structures']), 2)

    def test_conversions_open_without_the_queue_and_closed_with_it(self):
        from current_actions.conservation import blocked
        env, snap = self.scene(78)
        goal = self.goal(env, snap)

        def conversions():
            return [c for c, s in zip(snap['candidates'], self.rank(env, snap)) if c['action']['type'] == 'FreeAction' and not blocked(s)]
        self.assertTrue(conversions())
        self.teacher.memory['_fed_queue'] = {str(snap['player']): asdict(goal)}
        self.assertEqual(conversions(), [])

    def test_taken_planet_drops_the_queue_and_opens_the_turn(self):
        from current_actions.conservation import blocked
        env, snap, goal, me = self.itars()
        for taken in ('-7,0', '-6,0'):                                               # the second step, the next step
            with self.subTest(taken=taken):
                self.setUp()
                self.teacher.memory['_fed_queue'] = {str(me): asdict(goal)}
                state = json.loads(json.dumps(snap['state']))
                other = (me+1) % 4
                state['board']['hexes'][taken]['planet']['owner'] = other
                state['board']['hexes'][taken]['structures'] = [{'owner': other, 'kind': 'Mine', 'hex': taken}]
                state['players'][other]['structures'].append({'hex': taken, 'kind': 'Mine'})
                env2, snap2 = self.rebuilt(state)
                held = self.rank(env2, snap2)
                self.teacher.memory = {}
                free = self.rank(env2, snap2)
                self.assertEqual([blocked(s) for s in held], [blocked(s) for s in free])
                self.teacher.memory['_fed_queue'] = {str(me): asdict(goal)}
                new = self.goal(env2, snap2)                                         # thought over again, without the planet
                self.assertFalse(new and any(s.coord == taken for s in new.steps))
                index = next(i for i, c in enumerate(snap2['candidates']) if c['action']['type'] == 'FormFederation' and not blocked(free[i]))
                self.step(env2, snap2, index)
                self.assertNotIn('_fed_queue', self.teacher.memory)

    def test_the_declaration_keeps_its_satellites(self):
        env, snap, goal, me = self.itars()
        for step in goal.steps[:-1]:
            index = next(i for i, c in enumerate(snap['candidates']) if fed_queue.matches(step, c['action']))
            env, snap = fed_queue.after(env, snap, index)
        hexes, places = fed_queue.declared(goal.steps[-1])
        action = next(c['action'] for c in snap['candidates'] if fed_queue.matches(goal.steps[-1], c['action']))
        self.assertEqual((set(action['hexes']), set(action['satellite_hexes'])), (hexes, places))
        # The same buildings by a route of the same length that touches one of ours outside: not the planned declaration, and not looked at.
        mine = next(str(s['hex']) for s in snap['state']['players'][me]['structures'] if str(s['hex']) not in hexes)
        touching = {**action, 'satellite_hexes': [*sorted(places)[1:], str(tp._hex_neighbors(mine)[0])]}
        self.assertFalse(fed_queue.matches(goal.steps[-1], touching))
        snap['candidates'] = [{'action': touching}, {'action': action}]
        (_, count, _, routes), = fed_queue._shapes(snap)
        self.assertEqual((count, set(routes[0])), (len(places), places))              # the one that touches none of ours is looked at first

    def test_routes_that_close_other_spaces_are_kept(self):
        """Two routes of one length that touch the same buildings but close other spaces: both are valued, the better one is planned."""
        _, snap = self.scene(107)
        player, board = snap['state']['players'][snap['player']], snap['state']['board']['hexes']
        home = str(player['structures'][0]['hex'])
        mine = {str(s['hex']) for s in player['structures']}
        space = [h for h, c in board.items() if not c.get('planet') and not (mine & {str(n) for n in tp._hex_neighbors(h)})][:2]
        snap['candidates'] = [{'action': {'type': 'FormFederation', 'hexes': [home], 'satellite_hexes': [h]}} for h in (*space, space[0])]
        (_, count, _, routes), = fed_queue._shapes(snap)
        self.assertEqual((count, {min(r) for r in routes}, len(routes)), (1, set(space), 2))

    def test_a_shared_power_action_stays_used(self):
        env, snap = self.scene(78)
        index = next((i for i, c in enumerate(snap['candidates']) if c['action']['type'] == 'PowerAction'), None)
        if index is None:                                                            # enough power for one, and for a second one after it
            snap['state']['players'][snap['player']]['resources']['power']['bowl3'] += 14
            env, snap = self.rebuilt(snap['state'])
            index = next(i for i, c in enumerate(snap['candidates']) if c['action']['type'] == 'PowerAction')
        used = snap['candidates'][index]['action']['id']
        _, later = fed_queue.after(env, snap, index)
        self.assertEqual(later['player'], snap['player'])
        self.assertIn(used, later['state']['used_power_actions'])
        self.assertFalse([c for c in later['candidates'] if c['action']['type'] == 'PowerAction' and c['action']['id'] == used])

    def test_round_end_drops_the_queue(self):
        env, snap, goal, me = self.itars()
        self.assertEqual(len(fed_queue.pending(snap['state'], me, goal)), 3)
        later = {**snap['state'], 'round': snap['state']['round']+1}
        self.assertEqual(fed_queue.pending(later, me, goal), [])

    def test_kept_only_when_it_won(self):
        env, snap, goal, me = self.itars()
        self.assertIsNotNone(fed_queue.won(self.teacher.last_audit, snap, goal.first))
        self.win(snap, goal, value=4.0)                                              # a tie, its first step played
        self.assertIsNotNone(fed_queue.won(self.teacher.last_audit, snap, goal.first))
        self.assertIsNone(fed_queue.won(self.teacher.last_audit, snap, goal.first+1))
        self.win(snap, goal, value=3.0)
        self.assertIsNone(fed_queue.won(self.teacher.last_audit, snap, goal.first))
        self.win(snap, goal)
        self.assertIsNone(fed_queue.won(self.teacher.last_audit, {**snap, 'decision_id': -1}, goal.first))

    def test_not_after_the_first_federation_and_not_for_ivits(self):
        _, snap = self.scene(107)
        live, player = set(range(len(snap['candidates']))), snap['state']['players'][snap['player']]
        for change in ({'federated_hexes': ['-8,-1']}, {'faction': 'Ivits'}):
            with mock.patch.dict(player, change):
                self.assertIsNone(fed_queue.find(snap, live, lambda *a: None))


if __name__ == '__main__':
    unittest.main()
