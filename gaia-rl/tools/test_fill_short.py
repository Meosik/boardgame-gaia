"""fill_short (E581) on the Nevlas position of round 2 (tools/fixtures/nevlas_tracks.json.gz) with other resources."""
import copy
import gzip
import json
import os
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import teacher_patches as tp

SCENES = json.loads(gzip.decompress((Path(__file__).resolve().parent/'fixtures/nevlas_tracks.json.gz').read_bytes()))


class FillShortTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))     # the factory's switches end with this class
        cls.teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_pinow_fillshort')))('test', bgg_openings=True, shared_factions=True)

    def setUp(self):
        for box in (tp._credit_root, tp._big_root, tp._pass_alt):
            self.addCleanup(box.__setitem__, 0, box[0])
        self.addCleanup(tp._task_seen.clear)

    def scene(self, ore, credits, round_=2):
        """(snapshot, {action id: candidate}): both power actions open, ore and credits with the next income as given."""
        from four_factions.value import production
        from gaia_rl import Environment
        state = copy.deepcopy(SCENES['R2'])
        state['used_power_actions'] = []
        me = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())['player']
        player = state['players'][me]
        player['resources']['power'].update(bowl1=0, bowl2=0, bowl3=8)
        player['resources'].update(ore=9, credits=9, knowledge=0, qic=0)
        snap = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())
        income = production(snap['state'], snap['state']['players'][me], include_booster=False)
        snap['state']['players'][me]['resources'].update(ore=ore-income[0], credits=credits-income[1])
        snap['state']['round'] = round_
        found = {c['action']['id']: i for i, c in enumerate(snap['candidates']) if c['action']['type'] == 'PowerAction'}
        self.assertLessEqual({3, 4}, set(found))
        return snap, found

    @staticmethod
    def scores(snap):
        out = [(-1.0, '')]*len(snap['candidates'])
        out[next(i for i, c in enumerate(snap['candidates']) if c['action']['type'] == 'Pass')] = (9.0, '')
        return out

    def compared(self, snap, scores, slot=None):
        """(goals, roots, pairs) as search builds them, with `slot` in the place of credit_paths_slot."""
        import four_factions.preparation as p
        goals = []
        nothing = lambda *args: None
        with mock.patch.object(tp, 'credit_paths_slot', slot or nothing), mock.patch.object(tp, 'big_first_slot', nothing), \
                mock.patch.object(tp, 'fed_queue_slot', nothing), mock.patch.object(tp, 'qic_ore_slot', nothing):
            p.goals_for(snap, shared_factions=True)
            pairs = p.scoring_pairs(snap, scores, goals)
            roots = p.interleave_families([p.Goal(f'root-{i}', 'root', first=i) for i in range(len(scores)) if scores[i][0] < 9], lambda g: g.name)
        return goals, roots, pairs

    def test_what_is_short(self):
        for ore, credits, action in ((10, 9, 4), (10, 10, None), (10, 20, None), (10, 21, 3)):
            with self.subTest(ore=ore, credits=credits):
                snap, found = self.scene(ore, credits)
                goal = tp.fill_short_goal(snap, self.scores(snap))
                self.assertEqual(goal and (goal.name, goal.first), action and (tp.FILL_SHORT, found[action]))

    def test_no_comparison(self):
        from current_actions.conservation import BLOCKED, PREFIX
        snap, found = self.scene(10, 21)
        scores = self.scores(snap)
        for value in ((BLOCKED, PREFIX+'test'), (10.0, '')):         # banned; the first choice already
            with self.subTest(value=value):
                changed = list(scores)
                changed[found[3]] = value
                self.assertIsNone(tp.fill_short_goal(snap, changed))
        self.assertIsNone(tp.fill_short_goal(self.scene(10, 21, round_=6)[0], scores))
        gone = {**snap, 'candidates': [c for i, c in enumerate(snap['candidates']) if i != found[3]]}
        self.assertIsNone(tp.fill_short_goal(gone, self.scores(gone)))
        with mock.patch.dict(tp.BALANCE_SKIP, {'Nevlas': frozenset({'ore'})}):
            self.assertIsNone(tp.fill_short_goal(snap, scores))

    def test_the_fourth_comparison_from_round_2(self):
        snap, found = self.scene(10, 21)
        _, roots, pairs = self.compared(snap, self.scores(snap))
        self.assertEqual((pairs[0].name, pairs[0].first), (tp.FILL_SHORT, found[3]))
        self.assertNotIn(found[3], [g.first for g in roots])            # not compared twice
        with mock.patch.dict(tp._guide, {'fill_short': False}):
            _, roots, pairs = self.compared(snap, self.scores(snap))
        self.assertNotIn(tp.FILL_SHORT, [g.name for g in (*roots, *pairs)])
        self.assertIn(found[3], [g.first for g in roots])

    def test_the_first_root_in_round_1(self):
        snap, found = self.scene(10, 21, round_=1)
        _, roots, pairs = self.compared(snap, self.scores(snap))
        self.assertEqual((roots[0].name, roots[0].first), (tp.FILL_SHORT, found[3]))
        self.assertEqual([g.first for g in (*roots, *pairs)].count(found[3]), 1)

    def test_among_the_four_comparisons_of_the_search(self):
        import parallel_search
        from four_factions.preparation import Policies, PolicyCache
        for round_ in (1, 2):
            with self.subTest(round=round_):
                snap, found = self.scene(10, 21, round_=round_)
                policies = Policies({}, cache=PolicyCache(), shared_factions=True)
                tasks, _ = parallel_search._planned_tasks(None, snap, {}, self.scores(snap), policies, {'bgg_openings': True, 'shared_factions': True})
                self.assertIn((tp.FILL_SHORT, found[3]), [(g.name, g.first) for g in tasks[:4]], [g.name for g in tasks[:6]])
                self.assertEqual([g.first for g in tasks].count(found[3]), 1)

    def test_another_rule_keeps_its_place(self):
        for round_ in (1, 2):
            for taken, fills in ((4, True), (3, False)):        # another move leads the roots; the same one does
                with self.subTest(round=round_, taken=taken):
                    snap, found = self.scene(10, 21, round_=round_)
                    _, roots, pairs = self.compared(snap, self.scores(snap), lambda *args: tp._credit_root.__setitem__(0, found[taken]))
                    self.assertEqual(roots[0].first, found[taken])
                    self.assertEqual(bool(pairs) and pairs[0].name == tp.FILL_SHORT, fills)


if __name__ == '__main__':
    unittest.main()
