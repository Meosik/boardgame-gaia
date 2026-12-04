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
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))     # the factory's switches end with this class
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
            with self.subTest(charges=charges), mock.patch.object(idle_credit, 'opening', lambda env, snapshot, convs: set()):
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

    def test_credits_beyond_the_need_are_banned(self):
        """1 credit, 8 ore: the mine lacks 1, a station 2 or 5 more; with enough for everything nothing is needed."""
        env, snap = self.scene('259', (0, 4, 4))
        opened, seen = [], idle_credit._actions(snap)
        for n in range(1, 5):           # the engine, one credit after the other
            j = next(j for j, c in enumerate(snap['candidates']) if c['action'].get('kind') == 'PowerToCredit' and c['action']['count'] == 1)
            env2 = (env if n == 1 else env2).fork(snap['decision_id'], j)
            snap = json.loads(env2.snapshot_json())
            opened += [n] if idle_credit._actions(snap)-seen else []
            seen |= idle_credit._actions(snap)
        banned = self.banned(*self.scene('259', (0, 4, 4)))
        self.assertEqual({n for n, v in banned.items() if not v}, {n for n in banned if n <= max(opened)})
        self.assertTrue(all(self.banned(*self.scene('259', (0, 4, 4), resources={'credits': 25})).values()))

    def stone(self, normal, credits):
        """Scene 259 with the Brainstone and `normal` tokens in bowl III, every power action free."""
        state = copy.deepcopy(SCENES['259'])
        me = state['players'][idle_credit._position(state)[1]['player']]['resources']
        me['power'].update(bowl1=0, bowl2=2, bowl3=normal, brainstone='Area3')
        me['credits'] = credits
        return idle_credit._position({**state, 'used_power_actions': []})

    @staticmethod
    def power_mines(found):
        return {a for a in found if json.loads(a)['type'] == 'PowerAction' and json.loads(a).get('coord')}

    def test_the_brainstone_is_spent_as_the_engine_spends_it(self):
        """1 token + the stone, no credits: 2 credits take the stone, so the mine of power action 6 (3 power, 2 credits) does not open."""
        self.assertTrue(self.power_mines(idle_credit._actions(self.stone(1, 2)[1])))         # with the stone still there it would
        env, snap = self.stone(1, 0)
        convs = {i: c['action']['count'] for i, c in enumerate(snap['candidates']) if c['action'].get('kind') == 'PowerToCredit'}
        two = next(i for i, n in convs.items() if n == 2)
        after = json.loads(env.fork(snap['decision_id'], two).snapshot_json())
        self.assertEqual(after['state']['players'][snap['player']]['resources']['power']['brainstone'], 'Area1')
        self.assertFalse(self.power_mines(idle_credit._actions(after)))
        real = idle_credit._actions
        with mock.patch.object(idle_credit, '_actions', lambda s: self.power_mines(real(s))):        # only these mines count
            self.assertEqual(idle_credit.opening(env, snap, convs), set())
            env, snap = self.stone(2, 0)            # two ordinary tokens pay the 2 credits, the stone stays for the action
            convs = {i: c['action']['count'] for i, c in enumerate(snap['candidates']) if c['action'].get('kind') == 'PowerToCredit'}
            self.assertEqual({convs[i] for i in idle_credit.opening(env, snap, convs)}, {1, 2})

    def nevlas(self, bowls, credits):
        """Scene 259 (an institute stands) played by Nevlas."""
        state = copy.deepcopy(SCENES['259'])
        me = state['players'][idle_credit._position(state)[1]['player']]
        me['faction'] = 'Nevlas'
        me['resources'].update(credits=credits)
        me['resources']['power'].update(zip(('bowl1', 'bowl2', 'bowl3'), bowls))
        return idle_credit._position(state)

    def test_nevlas_pays_a_mine_with_one_token(self):
        """No credits, one token in bowl III: 2 credits at once pay the mine, 1 credit takes the same token and pays nothing."""
        env, snap = self.nevlas((3, 4, 1), 0)
        self.assertTrue(idle_credit.double(snap['state']['players'][snap['player']]))
        self.assertFalse([a for a in idle_credit._actions(snap) if json.loads(a)['type'] == 'Build'])
        convs = {c['action']['count']: i for i, c in enumerate(snap['candidates']) if c['action'].get('kind') == 'PowerToCredit'}
        after = json.loads(env.fork(snap['decision_id'], convs[2]).snapshot_json())
        self.assertEqual(after['state']['players'][snap['player']]['resources']['power']['bowl3'], 0)
        self.assertTrue([a for a in idle_credit._actions(after) if json.loads(a)['type'] == 'Build'])
        self.assertEqual(idle_credit.opening(env, snap, {i: n for n, i in convs.items()}), {convs[2]})
        self.assertFalse(self.banned(env, snap)[2])

    def test_nevlas_one_token_when_everything_is_in_bowl_3(self):
        env, snap = self.nevlas((0, 0, 5), 25)
        banned = self.banned(env, snap)
        self.assertEqual((banned[1], banned[2]), (False, False))

    def test_the_brainstone_is_not_one_power(self):
        """Only the stone, in bowl III: the 2 charges of the income bring it back, so the credits are free; without a charge the
        exception for one power does not hold."""
        env, snap = self.scene('194', (0, 0, 0))
        me = snap['state']['players'][snap['player']]['resources']['power']
        me['brainstone'] = 'Area3'
        self.assertFalse(any(self.banned(*idle_credit._position(snap['state'])).values()))

        def no_charge(state, actor, booster):
            power = state['players'][actor]['resources']['power']
            return power['bowl3']+3*(power['brainstone'] == 'Area3')
        idle_credit._memo.clear()
        with mock.patch.object(idle_credit, 'bowl3_after_income', no_charge):
            banned = self.banned(*idle_credit._position(snap['state']))
        idle_credit._memo.clear()
        self.assertTrue(banned and all(banned.values()), banned)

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
