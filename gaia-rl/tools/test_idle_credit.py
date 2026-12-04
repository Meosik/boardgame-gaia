"""idle_credit (E551) on saved positions of lab 161 (tools/fixtures/idle_credit_161.json.gz): 73 Itars round 1, 194 BalTaks round 4,
259 Bescods round 5 (one credit short of a mine)."""
import copy
import gzip
import json
import os
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import idle_credit
import queue_order
import round_queue
import teacher_patches as tp

SCENES = json.loads(gzip.decompress((Path(__file__).resolve().parent/'fixtures/idle_credit_161.json.gz').read_bytes()))
WHY = 'idle_credit'


class IdleCreditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_order_idlecredit')))('test', bgg_openings=True, shared_factions=True)

    def scene(self, row, bowls=None, **changes):
        state = copy.deepcopy(SCENES[row])
        env, snap = idle_credit._position(state)
        me = state['players'][snap['player']]
        if bowls:
            me['resources']['power'].update(zip(('bowl1', 'bowl2', 'bowl3'), bowls))
        me['resources'].update(changes.pop('resources', {}))
        return idle_credit._position({**state, **changes})

    @staticmethod
    def scores(snap, booster):
        """Every move equally good, the pass with this booster the best."""
        return [(float(c['action'].get('booster_id') == booster), '') for c in snap['candidates']]

    def banned(self, env, snap, booster=6):
        """{n: is the conversion of n banned?}"""
        scores = tp.idle_credit_scores(env, snap, self.scores(snap, booster))
        return {c['action'].get('count', 1): WHY in str(s[1]) for c, s in zip(snap['candidates'], scores)
                if c['action'].get('kind') == 'PowerToCredit'}

    def test_baltaks_round_4_keeps_the_power(self):
        env, snap = self.scene('194')
        banned = self.banned(env, snap)
        self.assertTrue(banned and all(banned.values()), banned)

    def test_the_income_is_the_engines(self):
        """Booster 6 as in the game: 2 charges (4/4/0 became 2/6/0).  Booster 4 gives 4 more: from 0/4/4 2 charges are lost, one credit is free."""
        for bowls, six, four in (((4, 4, 0), 0, 2), ((0, 4, 4), 6, 8), ((1, 4, 3), 4, 8), ((2, 4, 2), 2, 6)):
            _, snap = self.scene('194', bowls)
            self.assertEqual([idle_credit.bowl3_after_income(snap['state'], snap['player'], b) for b in (6, 4)], [six, four], bowls)
        self.assertEqual(self.banned(*self.scene('194'), booster=4), {1: False, 2: True, 3: True, 4: True})

    def test_charges_that_would_overflow_are_used(self):
        """Second model's counterexample: 0/0/4 and 8 charges.  Here the income is found with the engine, the bowls follow from it."""
        for charges, tokens in ((8, 4), (4, 4), (0, 4)):
            with self.subTest(charges=charges), mock.patch.object(idle_credit, 'needed', lambda snapshot, most: 0):
                def after(state, actor, booster):
                    power = dict(state['players'][actor]['resources']['power'])
                    for a, b, n in (('bowl1', 'bowl2', charges),):
                        one = min(n, power[a])
                        two = min(n-one, power[b]+one)
                    return power['bowl3']+two
                with mock.patch.object(idle_credit, 'bowl3_after_income', after):
                    idle_credit._memo.clear()
                    banned = self.banned(*self.scene('194', (0, 0, tokens)))
                idle_credit._memo.clear()
                free = charges//2
                self.assertEqual(banned, {n: n > free and n != 1 for n in banned})

    def test_overflow_with_the_engines_income(self):
        """A power needs 2 charges to come back.  1/0/7 and 6 charges (booster 4): 4 are lost, 2 credits are free; 2 charges (booster 6): none."""
        env, snap = self.scene('194', (1, 0, 7), resources={'credits': 14})
        for booster, free in ((4, 2), (6, 0)):
            banned = self.banned(env, snap, booster)
            self.assertEqual(banned, {n: n > free for n in banned})
            self.assertGreaterEqual(len(banned), 3)

    def test_a_credit_that_pays_for_a_mine_stays(self):
        env, snap = self.scene('259')
        self.assertFalse(self.banned(env, snap)[1])
        self.assertGreaterEqual(idle_credit.needed(snap, 1), 1)

    def test_credits_beyond_the_need_are_banned(self):
        env, snap = self.scene('259', (0, 4, 4))
        need, banned = idle_credit.needed(snap, 4), self.banned(env, snap)
        self.assertEqual({n for n, v in banned.items() if not v}, {n for n in banned if n <= need})

    def test_the_users_one_credit_before_something_urgent_stays(self):
        env, snap = self.scene('194', (0, 0, 8))
        self.assertFalse(self.banned(env, snap)[queue_order.ONE_CREDIT['count']])

    def test_round_6_and_the_switch(self):
        env, snap = self.scene('194', round=6)
        self.assertFalse(any(self.banned(env, snap).values()))
        env, snap = self.scene('194')
        with mock.patch.dict(tp._guide, {'idle_credit': False}):
            self.assertFalse(any(self.banned(env, snap).values()))

    def test_a_kept_queue_does_not_play_it(self):
        env, snap = self.scene('194')
        conv = next(c['action'] for c in snap['candidates'] if c['action'].get('kind') == 'PowerToCredit')
        saved = {'round': snap['state']['round'], 'todo': [conv], 'fed': True, 'seen': []}
        memory = {round_queue.KEY: {str(snap['player']): saved}}
        tp.round_queue_hold(env, snap, self.scores(snap, 6), memory)
        self.assertEqual(memory[round_queue.KEY][str(snap['player'])]['todo'], [])       # thought over again


if __name__ == '__main__':
    unittest.main()
