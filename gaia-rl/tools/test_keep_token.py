"""keep_token (E558) on saved positions of lab 162 (tools/fixtures/keep_token_162.json.gz): 99 and 172 Nevlas with one token in bowl III,
126 Nevlas 0/1/0 at the Eclipse, 147 Bescods 2/4/0 at an artifact."""
import copy
import gzip
import json
import os
import unittest
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import round_queue
import teacher_patches as tp

SCENES = json.loads(gzip.decompress((Path(__file__).resolve().parent/'fixtures/keep_token_162.json.gz').read_bytes()))


class KeepTokenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))     # the factory's switches end with this class
        cls.teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_idlecredit_keeptoken')))('test', bgg_openings=True, shared_factions=True)

    def scene(self, row, bowls=None, **changes):
        from gaia_rl import Environment
        state = {**copy.deepcopy(SCENES[row]), **changes}
        env = Environment.from_state_json(json.dumps(state), 2000)
        if bowls:
            me = json.loads(env.snapshot_json())['player']
            state['players'][me]['resources']['power'].update(zip(('bowl1', 'bowl2', 'bowl3'), bowls))
            env = Environment.from_state_json(json.dumps(state), 2000)
        return env, json.loads(env.snapshot_json())

    @staticmethod
    def banned(env, snap):
        scores = tp.keep_token_scores(env, snap, [(0.0, '')]*len(snap['candidates']))
        return [c['action'] for c, s in zip(snap['candidates'], scores) if tp.KEEP_TOKEN_WHY in str(s[1])]

    def test_the_moves_of_162_are_banned(self):
        for row, want in (('99', 'PowerToGaiaKnowledge'), ('172', 'PowerToGaiaKnowledge'), ('126', 'ExploreSpaceship'), ('147', 'ExamineArtifact')):
            with self.subTest(row=row):
                env, snap = self.scene(row)
                self.assertIn(want, {a.get('kind') or a['type'] for a in self.banned(env, snap)})

    def test_exactly_the_moves_that_empty_the_bowls(self):
        """Against the engine, every candidate, with one to seven tokens."""
        for row, bowls in (('99', None), ('99', (1, 0, 1)), ('99', (0, 0, 3)), ('126', None), ('126', (0, 2, 0)), ('147', None), ('147', (2, 5, 0))):
            with self.subTest(row=row, bowls=bowls):
                env, snap = self.scene(row, bowls)
                me = snap['player']
                empty = [c['action'] for i, c in enumerate(snap['candidates']) if c['action']['type'] != 'Pass' and not tp._bowl_tokens(
                    json.loads(env.preview_state_json(snap['decision_id'], i))['players'][me])]
                self.assertEqual(self.banned(env, snap), empty)

    def test_a_smaller_conversion_stays(self):
        env, snap = self.scene('99', (0, 0, 3))
        self.assertEqual([a['count'] for a in self.banned(env, snap) if a.get('kind') == 'PowerToGaiaKnowledge'], [3])

    def test_round_6_is_free(self):
        self.assertFalse(self.banned(*self.scene('99', round=6)))

    def test_bowls_that_are_empty_already_ban_nothing(self):
        self.assertFalse(self.banned(*self.scene('99', (0, 0, 0))))

    def test_a_kept_queue_does_not_get_around_it(self):
        from current_actions.conservation import blocked
        from four_factions.preparation import Policies, PolicyCache
        env, snap = self.scene('99')
        me = str(snap['player'])
        move = next(c['action'] for c in snap['candidates'] if c['action'].get('kind') == 'PowerToGaiaKnowledge')
        memory = {round_queue.KEY: {me: {'round': snap['state']['round'], 'todo': [move], 'fed': True, 'seen': []}}}
        scores = Policies(memory, cache=PolicyCache(), shared_factions=True).rank(env, snap)
        live = [c['action'] for c, s in zip(snap['candidates'], scores) if not blocked(s)]
        self.assertTrue(live)
        self.assertNotIn(move, live)


if __name__ == '__main__':
    unittest.main()
