"""big_first (E541): Itars round 1 on saved positions of lab 159 (tools/fixtures/big_first_159.json.gz; rows 15, 21, 26, 30)."""
import gzip
import json
import math
import os
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import big_first
import teacher_patches as tp

STATES = Path(__file__).resolve().parent/'fixtures'/'big_first_159.json.gz'


class BigFirstTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))     # the factory's switches end with this class
        name = next(n for n in dir(tp) if n.endswith('_roundqueue_bigfirst'))
        cls.teacher = getattr(tp, name)('test', bgg_openings=True, shared_factions=True)

    @staticmethod
    def position(state):
        from gaia_rl import Environment
        env = Environment.from_state_json(json.dumps(state), 2000)
        return env, json.loads(env.snapshot_json())

    def scene(self, row):
        return self.position(json.loads(gzip.decompress(STATES.read_bytes()))[str(row)])

    @staticmethod
    def policies(memory=None):
        from four_factions.preparation import Policies, PolicyCache
        return Policies(memory or {}, cache=PolicyCache(), shared_factions=True)

    def live(self, env, snap, memory=None):
        from current_actions.conservation import blocked
        scores = self.policies(memory).rank(env, snap)
        return scores, [i for i, s in enumerate(scores) if not blocked(s)]

    @staticmethod
    def types(snap, live):
        return {snap['candidates'][i]['action']['type'] for i in live}

    def test_what_can_be_paid(self):
        for row, expected in ((15, ['PlanetaryInstitute', 'Science']), (21, ['PlanetaryInstitute', 'Science']), (26, ['Science']), (30, [])):
            with self.subTest(row=row):
                self.assertEqual(big_first.open_targets(self.scene(row)[1]), expected)

    def test_the_mine_that_ended_the_academy_is_blocked(self):
        env, snap = self.scene(26)
        scores, live = self.live(env, snap)
        kinds = self.types(snap, live)
        self.assertNotIn('RoundBoosterTerraformBuild', kinds)
        self.assertNotIn('Pass', kinds)
        self.assertTrue(any(snap['candidates'][i]['action'].get('track') == 'Terraforming' for i in live))
        mine = next(i for i, c in enumerate(snap['candidates']) if c['action'].get('coord') == '-12,4'
                    and c['action']['type'] == 'RoundBoosterTerraformBuild')
        with mock.patch.object(tp, 'big_first_hold', lambda env, snapshot, scores, memory: scores):
            self.assertIn(mine, self.live(env, snap)[1])        # only this rule stops it

    def test_a_kept_queue_does_not_get_around_it(self):
        """The queue leaves one move; when this rule bans that move the queue is dropped and the turn is thought over again."""
        from dataclasses import asdict
        import fed_queue
        import round_queue
        env, snap = self.scene(26)
        me, free = str(snap['player']), self.live(env, snap)[1]
        mine = next(c['action'] for c in snap['candidates'] if c['action'].get('coord') == '-12,4'
                    and c['action']['type'] == 'RoundBoosterTerraformBuild')
        research = next(c['action'] for c in snap['candidates'] if c['action'].get('track') == 'Terraforming')
        entry = lambda todo: {round_queue.KEY: {me: {'round': 1, 'todo': todo, 'fed': True, 'seen': []}}}
        self.assertEqual(self.live(env, snap, entry([mine]))[1], free)
        self.assertEqual([snap['candidates'][i]['action'] for i in self.live(env, snap, entry([research]))[1]], [research])
        with mock.patch.object(tp, 'big_first_hold', lambda env, snapshot, scores, memory: scores):
            build = next(c['action'] for i, c in enumerate(snap['candidates']) if c['action']['type'] == 'Build'
                         and i in self.live(env, snap)[1] and i not in free)
        goal = asdict(fed_queue.as_goal(snap['state'], (fed_queue.step_of(build),)))
        self.assertEqual(self.live(env, snap, {'_fed_queue': {me: goal}})[1], free)

    def test_nothing_is_blocked_when_neither_can_be_paid(self):
        env, snap = self.scene(30)
        self.assertFalse([s for s in self.live(env, snap)[0] if tp.BIG_FIRST_WHY in str(s[1])])

    def test_not_for_others_or_later_or_with_one_built(self):
        _, snap = self.scene(21)
        me = snap['player']
        self.assertTrue(big_first.applies(snap))
        self.assertFalse(big_first.applies({**snap, 'state': {**snap['state'], 'round': 2}}))
        for change in ({'faction': 'Xenos'}, {'structures': [{'hex': '-9,4', 'kind': 'PlanetaryInstitute'}]},
                       {'structures': [{'hex': '-9,4', 'kind': {'Academy': 'Science'}}]}):
            players = list(snap['state']['players'])
            players[me] = {**players[me], **change}
            self.assertFalse(big_first.applies({**snap, 'state': {**snap['state'], 'players': players}}))

    def nevlas(self, name):
        return self.position(json.loads(gzip.decompress((STATES.parent/'big_first_nevlas.json.gz').read_bytes()))[name])

    def test_nevlas_keep_the_institute_payable(self):
        """E555: ore 4, credits 12 and one trading station; the teacher built the lab here and the institute never."""
        env, snap = self.nevlas('before_lab')
        self.assertEqual(big_first.open_targets(snap), ['PlanetaryInstitute'])
        ups = lambda live: {str(snap['candidates'][i]['action']['to']) for i in live if snap['candidates'][i]['action']['type'] == 'Upgrade'}
        live = self.live(env, snap)[1]
        self.assertIn('PlanetaryInstitute', ups(live))
        self.assertNotIn('ResearchLab', ups(live))
        self.assertNotIn('Pass', self.types(snap, live))
        with mock.patch.object(tp, 'big_first_hold', lambda env, snapshot, scores, memory: scores):
            self.assertIn('ResearchLab', ups(self.live(env, snap)[1]))      # only this rule stops it
        goals = []
        self.assertIsNone(tp.big_first_slot(snap, self.live(env, snap)[0], goals))      # one building, one comparison
        self.assertEqual([g.target for g in goals], ['PlanetaryInstitute'])

    def test_nevlas_end_with_the_institute_not_with_an_academy(self):
        self.assertFalse(big_first.applies(self.nevlas('built')[1]))
        _, snap = self.nevlas('start')
        self.assertTrue(big_first.applies(snap))
        players = list(snap['state']['players'])
        me = snap['player']
        players[me] = {**players[me], 'structures': players[me]['structures']+[{'hex': '0,0', 'kind': {'Academy': 'Science'}}]}
        self.assertTrue(big_first.applies({**snap, 'state': {**snap['state'], 'players': players}}))

    def test_a_banned_terraforming_step_is_no_way_to_the_institute(self):
        """E557 (lab 162 row 43): Nevlas, ore 3, credits 10, power 0/2/4, Terraforming 0.  3 power -> 1 ore pays the institute.  After
        4 power -> 4 knowledge only Terraforming 0->1 (+2 ore) would, and track_first_scores bans that research: the knowledge move is banned."""
        states = json.loads(gzip.decompress((STATES.parent/'big_first_162.json.gz').read_bytes()))
        env, snap = self.position(states['43'])
        me = snap['player']
        self.assertEqual(snap['state']['players'][me]['research_tracks']['terraforming'], 0)
        self.assertTrue(big_first.payable(snap['state'], me, 'PlanetaryInstitute'))
        before = json.dumps(snap['state'], sort_keys=True)

        def find(**want):
            return next(i for i, c in enumerate(snap['candidates'])
                        if c['action']['type'] == 'FreeAction' and all(c['action'].get(k) == v for k, v in want.items()))
        knowledge, ore = find(kind='PowerToGaiaKnowledge', count=4), find(kind='PowerToOre', count=1)
        scores, live = self.live(env, snap)
        self.assertNotIn(knowledge, live)
        self.assertIn(tp.BIG_FIRST_WHY, str(scores[knowledge][1]))
        self.assertIn(ore, live)
        with mock.patch.object(big_first, '_terraforming_banned', lambda state, actor: False):
            self.assertIn(knowledge, self.live(env, snap)[1])       # only this part stops it
        self.assertEqual(json.dumps(snap['state'], sort_keys=True), before)

    def test_each_building_gets_a_comparison(self):
        env, snap = self.scene(21)
        goals = []
        second = tp.big_first_slot(snap, self.live(env, snap)[0], goals)
        to = [snap['candidates'][g.first]['action']['to'] for g in (goals[0], second)]
        self.assertEqual([g.target for g in (goals[0], second)], list(big_first.TARGETS))
        self.assertEqual(to, ['PlanetaryInstitute', 'ResearchLab'])

    def test_its_rollout_builds_it_in_round_1(self):
        import four_factions.preparation as p
        for row in (15, 21):
            env, snap = self.scene(row)
            goals = []
            second = tp.big_first_slot(snap, self.live(env, snap)[0], goals)
            for goal in (goals[0], second):
                with self.subTest(row=row, goal=goal.name):
                    plan = p.rollout(env, snap, goal.first, goal, self.policies(), math.inf)
                    built = [e['action']['to'] for e in plan['actions'] if e['round'] == 1 and e['action']['type'] == 'Upgrade']
                    self.assertIn(big_first.STEPS[goal.target][0], built)


if __name__ == '__main__':
    unittest.main()
