"""E485 credit_paths: ship builds without credits are compared while credits are short (teacher_patches.credit_paths_slot)."""
import unittest
from unittest import mock

import teacher_patches as tp
from test_prune_convs import snapshot

PASS = {'type': 'Pass'}
PA3, PA4 = ({'type': 'PowerAction', 'id': n, 'coord': None} for n in (3, 4))
SHIP = {'type': 'RebellionFreeTradingStation', 'coord': 'h0'}
LAB = {'type': 'TwilightFreeResearchLab', 'coord': 'h0', 'tech_tile_choice': None}
UP = {'type': 'Upgrade', 'coord': 'h0', 'to': 'TradingStation'}


def snap(ore, credits, actions, structures=('Mine',), round=3, **player):
    s = snapshot({'ore': ore, 'credits': credits, 'knowledge': 0, 'qic': 0}, list(structures), actions, bowl3=4, round=round)
    s['state']['players'][0].update(player)
    return s


def scores(n):
    return [(float(10-i), 'x') for i in range(n)]


def pick(s, sc=None):
    return tp.credit_paths_index(s, sc or scores(len(s['candidates'])))


class Index(unittest.TestCase):
    def test_short_for_the_next_round(self):
        self.assertEqual(pick(snap(10, 0, [PASS, SHIP, PA4])), (1, 2))
        # the normal upgrade can be paid now, the next round is still short of credits (154 Itars round 4)
        s = snap(10, 3, [PASS, SHIP, UP, PA4])
        self.assertTrue(tp._credits_short_next(s['state'], s['state']['players'][0]))
        self.assertEqual(pick(s), (1, 3))

    def test_income_does_not_hide_a_shortage_now(self):
        with mock.patch('four_factions.value.production', return_value=[0, 50, 0, 0, 0, 0, 0]):
            self.assertEqual(pick(snap(2, 2, [PASS, SHIP, PA4])), (1, 2))      # 2 credits now, 52 next round

    def test_cost_of_each_path(self):
        with mock.patch.object(tp, '_credits_short_next', return_value=False):
            self.assertEqual(pick(snap(2, 3, [PASS, SHIP, UP])), (None, None))     # normal path payable: not short
            self.assertEqual(pick(snap(2, 5, [PASS, SHIP])), (1, None))            # alone: 6 credits
            self.assertEqual(pick(snap(1, 5, [PASS, SHIP])), (None, None))         # short of ore, not shown to be credits
            self.assertEqual(pick(snap(9, 6, [PASS, SHIP])), (None, None))
            self.assertEqual(pick(snap(3, 4, [PASS, LAB], ('TradingStation',))), (1, None))
            self.assertEqual(pick(snap(3, 5, [PASS, LAB], ('TradingStation',))), (None, None))

    def test_round_six_has_no_next_round(self):
        self.assertEqual(pick(snap(10, 6, [PASS, SHIP], round=6)), (None, None))
        self.assertEqual(pick(snap(10, 2, [PASS, SHIP], round=6)), (1, None))

    def test_federated_blocked_and_other_phase(self):
        from current_actions.conservation import BLOCKED, PREFIX
        self.assertEqual(pick(snap(10, 0, [PASS, SHIP, PA4], federated_hexes=['h0'])), (None, None))
        self.assertEqual(pick(snap(10, 0, [PASS, SHIP, PA4]), [(1.0, 'x'), (BLOCKED, PREFIX+'x'), (0.0, 'x')]), (None, None))
        self.assertEqual(pick(snap(10, 0, [PASS, SHIP, PA4]), [(1.0, 'x'), (0.0, 'x'), (BLOCKED, PREFIX+'x')]), (1, None))
        s = snap(10, 0, [PASS, SHIP, PA4])
        s['state']['phase'] = {'Setup': {}}
        self.assertEqual(pick(s), (None, None))

    def test_best_ranked_ship_build_and_bescods(self):
        other = {**SHIP, 'coord': 'h1'}
        s = snap(10, 0, [PASS, SHIP, other, PA4], ('Mine', 'Mine'))
        self.assertEqual(pick(s, [(9.0, 'x'), (-8.0, 'x'), (-3.0, 'x'), (0.0, 'x')]), (2, 3))
        self.assertEqual(pick(snap(10, 0, [PASS, SHIP, PA4], faction='Bescods')), (1, None))

    def test_no_ship_build_nothing_for_the_power_action(self):
        self.assertEqual(pick(snap(10, 0, [PASS, PA4])), (None, None))


class Order(unittest.TestCase):
    """The first places of search's task list: current choice, goals[0], roots[0]."""

    def setUp(self):
        import four_factions.preparation as p
        self.p = p
        for name in ('goals_for', 'interleave_families', 'scoring_pairs'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        self.addCleanup(tp._credit_root.__setitem__, 0, None)
        p.goals_for = lambda snapshot, **kw: []
        p.scoring_pairs = lambda snapshot, scores, goals: []
        p.interleave_families = lambda items, family: list(items)
        tp.install_task_dedup()

    def order(self, s, sc, goals, on=True):
        p = self.p
        with mock.patch.dict(tp._guide), mock.patch.object(tp, 'setup_places', return_value=0), \
                mock.patch.object(tp, '_part', return_value=True):
            for key in ('target_mine', 'fed_seed', 'credit_paths'):
                tp._guide.pop(key, None)
            if on:
                tp._guide['credit_paths'] = True
            p.goals_for(s)
            goals = list(goals)
            p.scoring_pairs(s, sc, goals)
            current = p.best_index(sc, range(len(sc)))
            roots = [p.Goal(f'root-{i}', 'root', first=i) for i in sorted(range(len(sc)), key=lambda i: (-sc[i][0], i))
                     if i != current]
            roots = p.interleave_families(roots, lambda g: g.first)
        return current, [g.name for g in goals], [g.first for g in roots]

    def plan(self):
        return self.p.Goal('colony@9,9', 'colony', '9,9')

    def test_both_moves_get_a_place(self):
        s = snap(10, 0, [PASS, PA3, SHIP, PA4])
        self.assertEqual(self.order(s, scores(4), [self.plan()]), (0, ['credit-path@h0', 'colony@9,9'], [3, 1]))

    def test_power_action_already_current(self):
        s = snap(10, 0, [PA4, PA3, SHIP])
        self.assertEqual(self.order(s, scores(3), [self.plan()]), (0, ['credit-path@h0', 'colony@9,9'], [1]))

    def test_ship_build_already_current(self):
        s = snap(10, 0, [SHIP, PA3, PA4])
        self.assertEqual(self.order(s, scores(3), [self.plan()]), (0, ['colony@9,9'], [2, 1]))

    def test_federation_target_mine_and_fed_seed_keep_their_place(self):
        s = snap(10, 0, [PASS, PA3, SHIP, PA4, {'type': 'FormFederation'}])
        fed = self.p.Goal('federation-4', 'root', first=4)
        self.assertEqual(self.order(s, scores(5), [fed])[1:], (['federation-4'], [2, 1, 3]))
        for name in ('target-mine@1,1', 'fed-seed@1,1'):
            kept = self.p.Goal(name, 'root', first=1)
            self.assertEqual(self.order(s, scores(5), [kept])[1:], ([name], [2, 3, 4]))

    def test_off_by_default(self):
        s = snap(10, 0, [PASS, PA3, SHIP, PA4])
        self.assertEqual(self.order(s, scores(4), [self.plan()], on=False), (0, ['colony@9,9'], [1, 2, 3]))

    def test_nothing_left_for_the_next_decision(self):
        self.order(snap(10, 0, [PASS, PA3, SHIP, PA4]), scores(4), [])
        self.assertEqual(self.order(snap(10, 0, [PASS, PA3, PA4]), scores(3), [self.plan()])[2], [1, 2])

    def test_factory_sets_the_switch(self):
        base = next(n for n in dir(tp) if n.endswith('_fedreach_formtokens'))
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, base, return_value=sentinel) as made:
            tp._guide.pop('credit_paths', None)
            self.assertIs(getattr(tp, base + '_creditpaths')('seed', x=1), sentinel)
            made.assert_called_once_with('seed', x=1)
            self.assertIs(tp._guide['credit_paths'], True)


if __name__ == '__main__':
    unittest.main()
