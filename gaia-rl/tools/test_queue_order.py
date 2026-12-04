"""queue_order (E543): the user's order of a round, on saved positions of lab 159 (tools/fixtures/fed_queue_159.json.gz, big_first_159.json.gz)."""
import gzip
import json
import math
import os
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import queue_order
import round_queue
import teacher_patches as tp

FIXTURES = Path(__file__).resolve().parent/'fixtures'


class QueueOrderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))     # the factory's switches end with this class
        name = next(n for n in dir(tp) if n.endswith('_bigfirst_order'))
        cls.teacher = getattr(tp, name)('test', bgg_openings=True, shared_factions=True)

    @staticmethod
    def position(state):
        from gaia_rl import Environment
        env = Environment.from_state_json(json.dumps(state), 2000)
        return env, json.loads(env.snapshot_json())

    def scene(self, bowls, file='fed_queue_159', row='78', **state):
        """Bescods round 2 (a station at -2,-4 or -3,-6 can be built: 2 ore, 3 credits) with these power bowls."""
        saved = {**json.loads(gzip.decompress((FIXTURES/f'{file}.json.gz').read_bytes()))[row], **state}
        me = self.position(saved)[1]['player']
        saved['players'][me]['resources']['power'].update(zip(('bowl1', 'bowl2', 'bowl3'), bowls))
        return self.position(saved)

    @staticmethod
    def action(snap, kind, **fields):
        return next(c['action'] for c in snap['candidates'] if c['action']['type'] == kind
                    and all(c['action'].get(k) == v for k, v in fields.items()))

    def moves(self, snap):
        return self.action(snap, 'Upgrade', coord='-2,-4'), self.action(snap, 'PowerAction', id=7)

    def order(self, env, snap, todo, taken=(), live=None):
        with mock.patch.object(queue_order, 'takeable', lambda snapshot: set(taken)):
            return queue_order.order(env, snap, todo, set(range(len(snap['candidates']))) if live is None else live)

    def test_groups(self):
        free, a, b, lost = {'type': 'FreeAction'}, {'type': 'Build'}, {'type': 'ResearchAdvance'}, {'type': 'PlaceLostPlanet'}
        self.assertEqual(queue_order.groups([free, free, a, b, lost, a, free]), [[free, free, a], [b, lost], [a], [free]])
        self.assertTrue(queue_order.forming({'type': 'GaiaFormation'}))
        self.assertFalse(queue_order.forming({'type': 'TFMarsGaiaFormation'}))

    def test_the_power_action_goes_first_when_power_is_ready(self):
        for bowls, ready in (((0, 0, 5), True), ((1, 1, 4), True), ((0, 0, 3), True), ((1, 1, 3), False)):
            with self.subTest(bowls=bowls):
                env, snap = self.scene(bowls)
                station, power = self.moves(snap)
                self.assertEqual(self.order(env, snap, [station, power]), [power, station] if ready else None)
                self.assertIsNone(self.order(env, snap, [power, station]))          # it has that order already

    def test_what_an_opponent_can_take_goes_before_the_power_action(self):
        env, snap = self.scene((1, 1, 4))
        station, power = self.moves(snap)
        research = self.action(snap, 'ResearchAdvance')
        self.assertEqual(self.order(env, snap, [research, station, power], [('power', 7)]), [power, research, station])
        with mock.patch.object(queue_order, 'urgent', lambda env, snapshot, todo: [1]):
            self.assertEqual(self.order(env, snap, [research, station, power]), [station, power, research])

    def test_an_urgent_move_that_cannot_come_first_does_not_hold_the_power_action_back(self):
        """2 ore: the second station cannot be paid before the power action's ore; the power action still goes first."""
        env, snap = self.scene((1, 1, 4))
        station, _ = self.moves(snap)
        ore, later = self.action(snap, 'PowerAction', id=3), {'type': 'Build', 'coord': '99,99'}
        real = round_queue.playable
        early = lambda env, snapshot, todo, strict=False: todo[0] != later and real(env, snapshot, [a for a in todo if a != later], strict)
        with mock.patch.object(queue_order, 'urgent', lambda env, snapshot, todo: [2]), mock.patch.object(round_queue, 'playable', early):
            self.assertEqual(self.order(env, snap, [station, ore, later]), [ore, station, later])

    def test_the_power_action_is_compared_when_the_first_roots_place_is_taken(self):
        import four_factions.preparation as p
        _, snap = self.scene((0, 0, 5))
        station, power = self.moves(snap)
        b, scores = round_queue._find(snap, power), [(-1.0, '')]*len(snap['candidates'])
        scores[round_queue._find(snap, station)], scores[b] = (9.0, ''), (3.0, '')
        roots = [p.Goal(f'root-{i}', 'root', first=i) for i in range(len(scores))]

        def lists(taken):
            def slot(snapshot, scores, goals):
                tp._credit_root[0] = taken
            with mock.patch.object(tp, 'credit_paths_slot', slot):
                paired = p.scoring_pairs(snap, scores, [])
            return paired, p.interleave_families(roots, lambda goal: snap['candidates'][goal.first]['action']['type'])
        paired, found = lists(None)
        self.assertEqual((found[0].first, [g.name for g in paired if g.name == 'power-first']), (b, []))
        other = round_queue._find(snap, station)
        paired, found = lists(other)
        self.assertEqual((found[0].first, paired[0].name, paired[0].first), (other, 'power-first', b))

    def test_one_power_becomes_a_credit_before_something_urgent(self):
        for bowls, todo_power, expected in (((0, 0, 5), False, True), ((0, 0, 5), True, True), ((0, 0, 3), True, False), ((1, 0, 4), False, False)):
            with self.subTest(bowls=bowls, power=todo_power):
                env, snap = self.scene(bowls)
                station, power = self.moves(snap)
                with mock.patch.object(queue_order, 'urgent', lambda env, snapshot, todo: [0]):
                    new = self.order(env, snap, [station, power] if todo_power else [station])
                self.assertEqual(bool(new) and new[0] == queue_order.ONE_CREDIT, expected)

    def test_an_order_that_cannot_be_played_or_is_banned_is_not_used(self):
        env, snap = self.scene((0, 0, 5))
        station, power = self.moves(snap)
        banned = set(range(len(snap['candidates'])))-{round_queue._find(snap, power)}
        self.assertIsNone(self.order(env, snap, [station, power], live=banned))
        with mock.patch.object(round_queue, 'playable', lambda *args: False):
            self.assertIsNone(self.order(env, snap, [station, power]))

    def test_takeable_is_what_the_opponents_can_do_now(self):
        env, snap = self.scene((0, 0, 5), row='107')
        players = [p if i == snap['player'] else {**p, 'resources': {**p['resources'], 'power': {**p['resources']['power'], **bowls}}}
                   for bowls in ({'bowl1': 0, 'bowl2': 8, 'bowl3': 0},) for i, p in enumerate(snap['state']['players'])]
        snap = {**snap, 'state': {**snap['state'], 'players': players}}         # power only after burning
        found = queue_order.takeable(snap)
        self.assertTrue(any(kind == 'planet' for kind, _ in found))
        state = {**snap['state'], 'players': [{**p, 'passed': i != snap['player']} for i, p in enumerate(snap['state']['players'])]}
        self.assertEqual(queue_order.takeable({**snap, 'state': state}), set())
        used = [k for kind, k in found if kind == 'power']
        self.assertTrue(used)
        state = {**snap['state'], 'used_power_actions': [*snap['state']['used_power_actions'], *used]}
        self.assertFalse([k for kind, k in queue_order.takeable({**snap, 'state': state}) if kind == 'power'])

    def asked(self, snap, turn_order, passed=()):
        """The seats `takeable` asks the engine about, with this turn order (the actor stays to move) and these seats passed."""
        import gaia_rl
        real, seats = gaia_rl.Environment, []

        class Spy:
            @staticmethod
            def from_state_json(text, *args):
                env = real.from_state_json(text, *args)
                seats.append(json.loads(env.snapshot_json())['player'])
                return env

        state = {**snap['state'], 'turn_order': list(turn_order), 'phase': {'ActionPhase': {'active_player': list(turn_order).index(snap['player'])}},
                 'players': [{**p, 'passed': i in passed} for i, p in enumerate(snap['state']['players'])]}
        queue_order._memo.clear()
        with mock.patch.object(gaia_rl, 'Environment', Spy):
            queue_order.takeable({**snap, 'state': state})
        return seats

    def test_takeable_asks_every_opponent_in_the_round_by_seat(self):
        env, snap = self.scene((0, 0, 5), row='107')
        me = snap['player']
        order = [(me+2) % 4, me, (me+3) % 4, (me+1) % 4]            # not the seat order
        self.assertEqual(sorted(self.asked(snap, order)), sorted(s for s in range(4) if s != me))
        gone = (me+1) % 4
        self.assertEqual(sorted(self.asked(snap, order, passed={gone})), sorted(s for s in range(4) if s not in (me, gone)))

    def test_takeable_does_not_mistake_a_seat_for_a_position_in_the_turn_order(self):
        env, snap = self.scene((0, 0, 5), row='107')
        me = snap['player']
        a, b = [s for s in range(4) if s != me][:2]                 # b passed, a is still in; a's seat number = b's position
        order = [s for s in range(4)]
        order[a], order[b] = b, a                                   # position a holds seat b
        self.assertEqual(order[me], me)
        self.assertEqual(sorted(self.asked(snap, order, passed={b})), sorted(s for s in range(4) if s not in (me, b)))

    def test_a_ship_space_is_claimed(self):
        env, snap = self.scene((0, 0, 7), row='107')
        ships = {c['action']['type']: i for i, c in enumerate(snap['candidates']) if queue_order._spaces(env, snap, i)}
        self.assertTrue(ships)
        kind, index = next(iter(ships.items()))
        space = queue_order._spaces(env, snap, index)
        with mock.patch.object(queue_order, 'takeable', lambda snapshot: space):
            self.assertEqual(queue_order.urgent(env, snap, [snap['candidates'][index]['action']]), [0])
        with mock.patch.object(queue_order, 'takeable', lambda snapshot: set()):
            self.assertEqual(queue_order.urgent(env, snap, [snap['candidates'][index]['action']]), [])

    def test_terrans_and_other_phases_are_left_alone(self):
        _, snap = self.scene((0, 0, 5))
        self.assertTrue(queue_order.applies(snap))
        players = list(snap['state']['players'])
        players[snap['player']] = {**players[snap['player']], 'faction': 'Terrans'}
        self.assertFalse(queue_order.applies({**snap, 'state': {**snap['state'], 'players': players}}))

    def test_one_comparison_starts_with_the_power_action(self):
        _, snap = self.scene((0, 0, 5))
        station, power = self.moves(snap)
        a, b = round_queue._find(snap, station), round_queue._find(snap, power)
        scores = [(0.0, '')]*len(snap['candidates'])
        scores[a], scores[b] = (9.0, ''), (3.0, '')
        self.assertEqual(queue_order.power_start(snap, scores, [a, b]), b)
        self.assertIsNone(queue_order.power_start(snap, scores, [b]))               # the first choice is one already
        self.assertIsNone(queue_order.power_start(self.scene((2, 2, 3))[1], scores, [a, b]))

    def test_the_plan_is_valued_in_the_order_it_is_played(self):
        """The value returned is the one of a rollout that plays the ordered moves; the kept queue is that order."""
        import four_factions.preparation as p
        env, snap = self.scene((0, 0, 5))
        station, power = self.moves(snap)
        first = round_queue._find(snap, station)
        goal = p.Goal('root-test', 'root', first=first)
        with mock.patch.object(queue_order, 'order', lambda env, snapshot, todo, live: [power, station]):
            plan = p.rollout(env, snap, first, goal, p.Policies({}, cache=p.PolicyCache(), shared_factions=True), math.inf)
        self.assertEqual(plan['order'], 'changed')
        self.assertEqual((plan['first'], plan['unordered_first']), (round_queue._find(snap, power), first))
        self.assertEqual(round_queue.moves(plan, 2)[:2], [power, station])
        self.assertNotEqual(plan['value'], None)
        audit = {'decision_id': snap['decision_id'], 'scores': [(0.0, '')]*len(snap['candidates']), 'selected': 'root-test',
                 'plans': [{'goal': 'root-test', 'first': first, **plan}]}
        self.assertEqual(round_queue.new(audit, snap, plan['first'])['todo'][0], station)
        tp._value_max(snap, audit)                  # the search publishes the old first move; the best plan's own one is played
        self.assertEqual(audit['index'], plan['first'])

    def test_a_broken_order_keeps_the_first_rollout(self):
        import four_factions.preparation as p
        env, snap = self.scene((0, 0, 5))
        station, power = self.moves(snap)
        first, gone = round_queue._find(snap, station), {'type': 'Build', 'coord': '99,99'}
        with mock.patch.object(queue_order, 'order', lambda env, snapshot, todo, live: [power, gone]):
            plan = p.rollout(env, snap, first, p.Goal('root-test', 'root', first=first),
                             p.Policies({}, cache=p.PolicyCache(), shared_factions=True), math.inf)
        self.assertEqual(plan['order'], 'broken')
        self.assertEqual(round_queue.moves(plan, 2)[0], station)


if __name__ == '__main__':
    unittest.main()
