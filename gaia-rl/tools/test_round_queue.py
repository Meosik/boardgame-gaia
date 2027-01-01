"""round_queue (E537): the chosen plan's moves of the round, on two saved positions of lab 159 (tools/fixtures/fed_queue_159.json.gz)."""
import gzip
import json
import math
import os
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import round_queue
import teacher_patches as tp

STATES = Path(__file__).resolve().parent/'fixtures'/'fed_queue_159.json.gz'     # rows 78 = Bescods round 2, 107 = Itars round 3
CHARGE = {'type': 'ChargePower', 'accept': True}
PASS = {'type': 'Pass', 'booster_id': 1}


class RoundQueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))     # the factory's switches end with this class
        name = next(n for n in dir(tp) if n.endswith('_fedqueue_roundqueue'))
        cls.teacher = getattr(tp, name)('test', bgg_openings=True, shared_factions=True)

    def setUp(self):
        self.teacher.memory, self.teacher.prefix, self.teacher.last_audit = {}, [], None

    @staticmethod
    def position(state):
        from gaia_rl import Environment
        env = Environment.from_state_json(json.dumps(state), 2000)
        return env, json.loads(env.snapshot_json())

    def scene(self, row, bowls=None):
        state = json.loads(gzip.decompress(STATES.read_bytes()))[str(row)]
        if bowls:
            me = self.position(state)[1]['player']
            state['players'][me]['resources']['power'].update(zip(('bowl1', 'bowl2', 'bowl3'), bowls))
        return self.position(state)

    def rank(self, env, snap):
        from four_factions.preparation import Policies, PolicyCache
        return Policies(self.teacher.memory, cache=PolicyCache(), shared_factions=True).rank(env, snap)

    @staticmethod
    def live(scores):
        from current_actions.conservation import blocked
        return [i for i, s in enumerate(scores) if not blocked(s)]

    @staticmethod
    def action(snap, kind, **fields):
        return next(c['action'] for c in snap['candidates'] if c['action']['type'] == kind
                    and all(c['action'].get(k) == v for k, v in fields.items()))

    @staticmethod
    def entry(snap, todo, fed=True):
        every = [[mines, satellites] for mines in range(10) for satellites in range(10)]        # no first-federation queue is new
        return {'round': snap['state']['round'], 'todo': todo, 'fed': fed, 'seen': every}

    def audit(self, snap, scores, *plans, selected='root-1'):
        return {'decision_id': snap['decision_id'], 'scores': scores, 'selected': selected, 'plans': list(plans)}

    def test_moves_leave_charges_the_pass_and_the_next_round_out(self):
        a, b, lost = {'type': 'Build'}, {'type': 'Upgrade'}, {'type': 'PlaceLostPlanet'}
        plan = {'actions': [{'round': 2, 'action': x} for x in (a, CHARGE, lost, b, PASS, a)]}
        self.assertEqual(round_queue.moves(plan, 2), [a, lost, b])
        self.assertEqual(round_queue.moves({'actions': [{'round': 2, 'action': a}, {'round': 3, 'action': b}]}, 2), [a])

    def test_chosen_is_the_plan_the_search_named(self):
        snap = {'decision_id': 4}
        one, two = ({'goal': g, 'first': 7, 'complete': True, 'value': v} for g, v in (('current-choice', 5.0), ('fed-queue', 5.0)))
        audit = self.audit(snap, [], one, two, selected='menu-tie fed-queue')
        self.assertIs(round_queue.chosen(audit, snap, 7), two)
        self.assertIsNone(round_queue.chosen(audit, snap, 8))
        self.assertIsNone(round_queue.chosen(audit, {'decision_id': 5}, 7))

    def test_chosen_is_the_best_plan_with_the_played_first_move(self):
        """E557 (lab 162 row 15): the named plan lost 224.1 to 235.6 with the same first move; another first move does not count."""
        snap = {'decision_id': 4}
        named, better, other = ({'goal': g, 'first': f, 'complete': True, 'value': v}
                                for g, f, v in (('current-choice', 7, 224.1), ('fed-queue', 7, 235.6), ('other', 8, 300.0)))
        audit = self.audit(snap, [], named, better, other, selected='menu-tie current-choice')
        self.assertIs(round_queue.chosen(audit, snap, 7), better)
        self.assertIs(round_queue.chosen(audit, snap, 8), other)

    def test_a_real_rollout_is_played_to_its_end(self):
        """The plan's own moves in order, one candidate open each time, whatever the opponents' turns and charges in between."""
        import four_factions.preparation as p
        env, snap = self.scene(78)
        me, scores, rnd = snap['player'], self.rank(env, snap), snap['state']['round']
        first = p.best_index(scores, range(len(scores)))
        goal = p.Goal('current-choice', first=first)
        plan = p.rollout(env, snap, first, goal, p.Policies({}, cache=p.PolicyCache(), shared_factions=True), math.inf)
        expected = round_queue.moves(plan, rnd)
        self.assertGreater(len(expected), 1)
        self.teacher.last_audit = self.audit(snap, scores, {'goal': 'current-choice', 'first': first, **plan}, selected='current-choice')
        played, index = [], first
        for _ in range(60):
            if snap['player'] == me and round_queue.ours(snap):
                played.append(snap['candidates'][index]['action'])
            env.step(snap['decision_id'], index)
            after = json.loads(env.snapshot_json())
            self.teacher.observe(snap, index, after)
            snap = after
            if not self.teacher.memory.get(round_queue.KEY):
                break
            scores = self.rank(env, snap)
            index = p.best_index(scores, range(len(scores)))
            if snap['player'] == me and round_queue.ours(snap):
                self.assertEqual(self.live(scores), [index])
                self.assertEqual(tp.round_queue_budget(snap, scores, 4), 1)
        self.assertEqual(played, expected)

    def test_conversions_are_closed(self):
        env, snap = self.scene(78)
        me, kinds = str(snap['player']), lambda: {snap['candidates'][i]['action']['type'] for i in self.live(self.rank(env, snap))}
        self.assertIn('FreeAction', kinds())
        self.teacher.memory = {round_queue.KEY: {me: self.entry(snap, [self.action(snap, 'Upgrade', coord='-2,-4')])}}
        self.assertEqual(kinds(), {'Upgrade'})

    def power_queue(self, bowls, **state):
        """Bescods: the trading station, then the 2-token power action (3 power), with these power bowls."""
        power = self.action(self.scene(78, (0, 0, 5))[1], 'PowerAction', id=7)
        env, snap = self.scene(78, bowls)
        if state:
            env, snap = self.position({**snap['state'], **state})
        return env, snap, self.action(snap, 'Upgrade', coord='-2,-4'), power

    def test_charges_other_than_expected(self):
        for bowls in ((0, 0, 5), (0, 2, 3), (5, 0, 0), (2, 3, 0)):     # more, as needed, none yet
            with self.subTest(bowls=bowls):
                env, snap, station, power = self.power_queue(bowls)
                self.assertTrue(round_queue.playable(env, snap, [station, power]))                  # it may still come
                self.assertEqual(round_queue.playable(env, snap, [power, station]), bowls[2] >= 3)  # its turn: it is here or not
        env, snap, station, power = self.power_queue((5, 0, 0))
        free = self.live(self.rank(env, snap))
        self.teacher.memory = {round_queue.KEY: {str(snap['player']): self.entry(snap, [power, station])}}
        self.assertEqual(self.live(self.rank(env, snap)), free)         # thought over again on this turn

    def test_power_action_taken_breaks_the_queue_at_once(self):
        env, snap, station, power = self.power_queue((0, 0, 5))
        me = str(snap['player'])
        for taken in (False, True):
            if taken:
                env, snap, station, power = self.power_queue((0, 0, 5), used_power_actions=[*snap['state']['used_power_actions'], 7])
            self.teacher.memory = {}
            free = self.live(self.rank(env, snap))
            self.teacher.memory = {round_queue.KEY: {me: self.entry(snap, [station, power])}}
            held = self.live(self.rank(env, snap))                      # the power action is the second move
            self.assertEqual([snap['candidates'][i]['action'] for i in held] == [station], not taken)
            self.assertEqual(held == free, taken)

    def test_ore_that_is_gone_breaks_the_queue(self):
        env, snap, station, _ = self.power_queue((0, 0, 5))
        second = {**station, 'coord': '-3,-6'}                          # 2 ore for one station only
        self.assertEqual(self.action(snap, 'Upgrade', coord='-3,-6'), second)
        self.assertFalse(round_queue.playable(env, snap, [station, second]))

    def test_new_federation_is_thought_over_once(self):
        env, snap = self.scene(107)
        mine, live = self.action(snap, 'Build', coord='-6,0'), self.live(self.rank(env, snap))
        declare = self.action(snap, 'FormFederation')
        self.assertTrue(round_queue.federation_open(snap, live))
        self.assertIsNone(round_queue.next_index(env, snap, self.entry(snap, [mine], fed=False), live))
        for entry in (self.entry(snap, [mine], fed=True), self.entry(snap, [mine, declare], fed=False)):
            index = round_queue.next_index(env, snap, entry, live)
            self.assertEqual(index is None, not round_queue.playable(env, snap, entry['todo']))
        self.assertIsNotNone(round_queue.next_index(env, snap, self.entry(snap, [mine], fed=True), live))

    def test_better_first_federation_is_thought_over_once(self):
        """Itars round 3: a queue with a worse federation is left for the one found now, not for one already compared or as good."""
        import fed_queue
        env, snap = self.scene(107)
        me, free = str(snap['player']), self.live(self.rank(env, snap))
        player = snap['state']['players'][snap['player']]
        steps = fed_queue.find(snap, set(free), tp._fed_queue_allowed)
        best = round_queue.queue_federation(player, steps)
        declare = self.action(snap, 'FormFederation')
        self.assertLess(best, round_queue.first_federation(player, [declare]))
        mine = self.action(snap, 'Build', coord=steps[0].coord)
        worse, lost = [best[0], best[1]+1], [0, 0]        # lost: better than the one found, compared in a position that is gone
        for seen, left in (([], True), ([worse], True), ([lost], True), ([lost, best], False)):
            with self.subTest(seen=seen):
                self.teacher.memory = {round_queue.KEY: {me: {**self.entry(snap, [mine]), 'seen': seen}}}
                held = self.live(self.rank(env, snap))
                self.assertEqual(held == free, left)
                if not left:
                    self.assertEqual([snap['candidates'][i]['action'] for i in held], [mine])
        memory = {round_queue.KEY: {me: {**self.entry(snap, [mine]), 'seen': [lost]}}}
        scores = [(0.0, '')]*len(snap['candidates'])
        for _ in range(2):                                  # the search may rank the root again: still open, what was compared kept
            self.assertIs(tp.round_queue_hold(env, snap, scores, memory), scores)
            self.assertEqual((memory[round_queue.KEY][me]['todo'], memory[round_queue.KEY][me]['seen']), ([], [lost]))
        hexes, places = map(sorted, fed_queue.declared(steps[-1]))
        entry = self.entry(snap, [mine, {**declare, 'hexes': hexes, 'satellite_hexes': places}])
        self.assertFalse(round_queue.better_federation(snap, {**entry, 'seen': []}, steps))         # its own federation is as good

    def test_what_was_compared_stays_known(self):
        import fed_queue
        from dataclasses import asdict
        env, snap = self.scene(107)
        scores = self.rank(env, snap)
        steps = fed_queue.find(snap, set(self.live(scores)), tp._fed_queue_allowed)
        best = round_queue.queue_federation(snap['state']['players'][snap['player']], steps)
        actions = [c['action'] for c in snap['candidates']]
        plan = {'goal': 'root-1', 'first': 1, 'complete': True, 'value': 2.0, 'actions': [{'round': 3, 'action': a} for a in actions[1:3]]}
        lost = {'goal': fed_queue.NAME, 'first': 0, 'complete': True, 'value': 1.0, 'actions': [],
                'goal_spec': json.loads(json.dumps(asdict(fed_queue.as_goal(snap['state'], steps, 0))))}
        for saved, plans, seen in ((None, [plan], []), (None, [plan, lost], [best]),
                                   ({**self.entry(snap, []), 'seen': [[0, 0]]}, [plan, lost], [[0, 0], best]),
                                   ({**self.entry(snap, []), 'seen': [best]}, [plan, lost], [best])):
            self.assertEqual(round_queue.after_move(saved, self.audit(snap, scores, *plans), snap, 1)['seen'], seen)

    def test_entry_after_our_move(self):
        _, snap = self.scene(78)
        actions = [c['action'] for c in snap['candidates']]
        saved = self.entry(snap, actions[:3])
        self.assertEqual(round_queue.after_move(saved, None, snap, 0)['todo'], actions[1:3])
        self.assertIsNone(round_queue.after_move(saved, None, snap, 1))                  # another move was played
        self.assertIsNone(round_queue.after_move({**saved, 'round': 1}, None, snap, 0))
        plan = {'goal': 'root-1', 'first': 1, 'complete': True, 'value': 1.0,
                'actions': [{'round': 2, 'action': a} for a in (actions[1], actions[4])]}
        new = round_queue.after_move(saved, self.audit(snap, [(0.0, '')]*len(actions), plan), snap, 1)
        self.assertEqual(new['todo'], [actions[4]])                                      # thought over: the new plan replaces it

    def test_rs_queue_free_drops_a_mineless_queue_when_range_site_bans_every_mine(self):
        """E909: queue with no mine + every live mine range_site-banned -> queue dropped, range_site lifted on this root only."""
        import owner_bans
        env, snap = self.scene(107)
        me = str(snap['player'])
        actions = [c['action'] for c in snap['candidates']]
        scores = [(0.0, '')]*len(actions)
        mines = {i for i, a in enumerate(actions) if tp._queue_mine(a)}
        other = next(a for a in actions if not tp._queue_mine(a) and round_queue.playable(env, snap, [a]))
        self.assertTrue(mines)
        for on, banned, dropped in ((False, mines, False), (True, mines, True), (True, set(list(mines)[1:]), False)):
            with self.subTest(on=on, banned=len(banned)):
                owner_bans._RS_FREE[0] = None
                memory = {round_queue.KEY: {me: self.entry(snap, [other])}}
                with mock.patch.dict(tp._guide, {'rs_queue_free': on, 'range_site': True}), \
                        mock.patch.object(owner_bans, '_range_site_banned', lambda *a, **k: set(banned)):
                    out = tp.round_queue_hold(env, snap, scores, memory)
                    self.assertEqual(out is scores, dropped)
                    self.assertEqual(memory[round_queue.KEY][me]['todo'] == [], dropped)
                    self.assertEqual(owner_bans._range_site_lifted(snap), dropped)
                    lifted = owner_bans.range_site_scores(env, snap, scores)
                    self.assertEqual(lifted is scores, dropped or not banned)
        child = json.loads(env.fork(snap['decision_id'], 0).snapshot_json())
        self.assertFalse(owner_bans._range_site_lifted(child))        # rollouts below the root keep range_site
        owner_bans._RS_FREE[0] = None
        memory = {round_queue.KEY: {me: self.entry(snap, [actions[min(mines)]])}}       # a queue with a mine is kept
        with mock.patch.dict(tp._guide, {'rs_queue_free': True, 'range_site': True}), \
                mock.patch.object(owner_bans, '_range_site_banned', lambda *a, **k: set(mines)):
            self.assertIsNot(tp.round_queue_hold(env, snap, scores, memory), scores)

    def test_off_in_the_factory_below(self):
        with mock.patch.dict(tp._guide, {'round_queue': False}):
            self.assertEqual(tp.round_queue_budget(None, [(1.0, 'x')], 4), 4)


if __name__ == '__main__':
    unittest.main()
