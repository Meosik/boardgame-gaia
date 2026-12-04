"""keep_token (E558, floor 2 and filling up with ore E559) on saved positions of lab 162 (tools/fixtures/keep_token_162.json.gz): 99 and 172 Nevlas
with one token in bowl III (ore 0 and 4), 126 Nevlas 0/1/0 at the Eclipse, 147 Bescods 2/4/0 at an artifact."""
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

    def scene(self, row, bowls=None, ore=None, **changes):
        from gaia_rl import Environment
        state = {**copy.deepcopy(SCENES[row]), **changes}
        env = Environment.from_state_json(json.dumps(state), 2000)
        me = state['players'][json.loads(env.snapshot_json())['player']]['resources']
        if bowls:
            me['power'].update(zip(('bowl1', 'bowl2', 'bowl3'), bowls))
        if ore is not None:
            me['ore'] = ore
        env = Environment.from_state_json(json.dumps(state), 2000)
        return env, json.loads(env.snapshot_json())

    @staticmethod
    def keep(env, snap, scores=None):
        return tp.keep_token_scores(env, snap, scores or [(0.0, '')]*len(snap['candidates']))

    def banned(self, env, snap):
        return [c['action'] for c, s in zip(snap['candidates'], self.keep(env, snap)) if tp.KEEP_TOKEN_WHY in str(s[1])]

    @staticmethod
    def index(snap, **want):
        return next(i for i, c in enumerate(snap['candidates']) if all(c['action'].get(k) == v for k, v in want.items()))

    @staticmethod
    def rank(env, snap, memory=None):
        from current_actions.conservation import blocked
        from four_factions.preparation import Policies, PolicyCache
        scores = Policies(memory or {}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
        return scores, [c['action'] for c, s in zip(snap['candidates'], scores) if not blocked(s)]

    def test_the_moves_of_162_are_banned(self):
        for row, want in (('99', 'PowerToGaiaKnowledge'), ('172', 'PowerToGaiaKnowledge'), ('126', 'ExploreSpaceship'), ('147', 'ExamineArtifact')):
            with self.subTest(row=row):
                env, snap = self.scene(row)
                self.assertIn(want, {a.get('kind') or a['type'] for a in self.banned(env, snap)})

    def test_exactly_the_moves_that_go_below_two(self):
        """Against the engine, every candidate, with one to seven tokens and no ore to fill up with."""
        for row, bowls in (('99', None), ('99', (1, 0, 1)), ('99', (0, 0, 3)), ('126', None), ('126', (0, 2, 0)), ('126', (0, 3, 0)), ('147', None), ('147', (2, 5, 0)), ('147', (3, 5, 0))):
            with self.subTest(row=row, bowls=bowls):
                env, snap = self.scene(row, bowls, ore=0)
                me = snap['player']
                held = tp._bowl_tokens(snap['state']['players'][me])
                low = [c['action'] for i, c in enumerate(snap['candidates']) if c['action']['type'] != 'Pass' and tp._bowl_tokens(
                    json.loads(env.preview_state_json(snap['decision_id'], i))['players'][me]) < min(2, held)]
                self.assertEqual(self.banned(env, snap), low)

    def test_a_smaller_conversion_stays(self):
        env, snap = self.scene('99', (0, 0, 4), ore=0)
        self.assertEqual([a['count'] for a in self.banned(env, snap) if a.get('kind') == 'PowerToGaiaKnowledge'], [3, 4])

    def test_one_ore_opens_the_ship(self):
        """Two tokens and one ore: the entry waits, ore -> token stands in its place although the pruning tables had closed it, then the entry is open."""
        env, snap = self.scene('126', (0, 2, 0), ore=1)
        ship, fill = self.index(snap, type='ExploreSpaceship', ship='Eclipse'), self.index(snap, kind='OreToPower', count=1)
        from current_actions.conservation import BLOCKED, PREFIX
        scores = [(0.0, '')]*len(snap['candidates'])
        scores[ship], scores[fill] = (7.0, ''), (BLOCKED, PREFIX+'prune: pruning tables (E362)')
        after = self.keep(env, snap, scores)
        self.assertIn(tp.KEEP_TOKEN_WHY, after[ship][1])
        self.assertEqual(after[fill][:2], (7.0, tp.KEEP_TOKEN_FILL))
        scores[fill] = (BLOCKED, PREFIX+'big_first: another rule')
        self.assertEqual(self.keep(env, snap, scores)[fill], scores[fill])          # another rule's ban holds
        env = env.fork(snap['decision_id'], fill)
        snap = json.loads(env.snapshot_json())
        self.assertNotIn('ExploreSpaceship', {a['type'] for a in self.banned(env, snap)})

    def test_knowledge_is_not_paid_with_ore(self):
        env, snap = self.scene('99', (0, 0, 2), ore=3)
        after = self.keep(env, snap)
        self.assertIn(tp.KEEP_TOKEN_WHY, after[self.index(snap, kind='PowerToGaiaKnowledge', count=1)][1])
        self.assertFalse([s for s in after if tp.KEEP_TOKEN_FILL in str(s[1])])

    def test_the_pass_waits_for_the_filling(self):
        """162 row 172: one token, 4 ore; Nevlas passed."""
        env, snap = self.scene('172')
        live = self.rank(env, snap)[1]
        self.assertNotIn('Pass', {a['type'] for a in live})
        self.assertIn(('OreToPower', 1), {(a.get('kind'), a.get('count')) for a in live})
        env = env.fork(snap['decision_id'], self.index(snap, kind='OreToPower', count=1))
        self.assertIn('Pass', {a['type'] for a in self.rank(env, json.loads(env.snapshot_json()))[1]})

    def test_one_ore_is_used_when_two_tokens_are_missing(self):
        """No token and 1 ore: the ore becomes a token first; then, without ore, the pass is open.  With 2 ore both do."""
        for ore in (1, 2):
            with self.subTest(ore=ore):
                env, snap = self.scene('172', (0, 0, 0), ore=ore)
                live = self.rank(env, snap)[1]
                self.assertNotIn('Pass', {a['type'] for a in live})
                self.assertIn(('OreToPower', ore), {(a.get('kind'), a.get('count')) for a in live})
                me = snap['player']
                for a in live:          # nothing open gives the ore away for something else
                    q = json.loads(env.preview_state_json(snap['decision_id'], self.index(snap, **a)))['players'][me]
                    self.assertGreaterEqual(tp._bowl_tokens(q)+q['resources']['ore'], ore, a)
                env = env.fork(snap['decision_id'], self.index(snap, kind='OreToPower', count=ore))
                snap = json.loads(env.snapshot_json())
                self.assertEqual(tp._bowl_tokens(snap['state']['players'][me]), ore)
                self.assertIn('Pass', {a['type'] for a in self.rank(env, snap)[1]})

    def test_without_ore_the_pass_is_open(self):
        for bowls in (None, (0, 0, 0)):
            env, snap = self.scene('99', bowls, ore=0)
            self.assertIn('Pass', {a['type'] for a in self.rank(env, snap)[1]})

    def test_round_6_is_free(self):
        self.assertFalse(self.banned(*self.scene('172', round=6)))

    def test_a_kept_queue_does_not_get_around_it(self):
        env, snap = self.scene('99')
        move = snap['candidates'][self.index(snap, kind='PowerToGaiaKnowledge')]['action']
        memory = {round_queue.KEY: {str(snap['player']): {'round': snap['state']['round'], 'todo': [move], 'fed': True, 'seen': []}}}
        live = self.rank(env, snap, memory)[1]
        self.assertTrue(live)
        self.assertNotIn(move, live)


if __name__ == '__main__':
    unittest.main()
