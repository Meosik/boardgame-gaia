"""Switch table (E606): teacher_current with switches equals the old long-named factories; unknown switches stop the start."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
OLD = ('guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_'
       'fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_'
       'tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore')
SNIPPET = '''
import json, sys
sys.path[:0] = [{python!r}, {source!r}, {tools!r}]
import teacher_patches as tp
factory, kwargs = sys.argv[1], json.loads(sys.argv[2])
getattr(tp, factory)(1, bgg_openings=True, shared_factions=True, **kwargs)
import four_factions.preparation as p
wrapped = sorted(n for n in dir(p) if callable(getattr(p, n)) and hasattr(getattr(p, n), '__wrapped__'))
print(json.dumps({{'guide': {{k: repr(v) for k, v in tp._guide.items()}}, 'wrapped': wrapped}}))
'''


def state(factory, **kwargs):
    code = SNIPPET.format(python=str(ROOT/'python'), source=str(ROOT/'baseline-teacher-20260917'), tools=str(TOOLS))
    env = dict(os.environ, GAIA_ENGINE_FIXES_2='1')
    done = subprocess.run([sys.executable, '-c', code, factory, json.dumps(kwargs)], capture_output=True, text=True, env=env,
                          cwd=ROOT, timeout=300)
    if done.returncode:
        raise AssertionError(done.stderr[-2000:])
    result = json.loads(done.stdout.strip().splitlines()[-1])
    for name in ('ts_cheap', 'nav_first', 'fed_sat5', 'artifact_refill', 'fed_by_r3', 'burn_floor', 'hh_pi_r4'):      # owner_bans (E688, E719) are always on in teacher_current, not in the old factories
        result['guide'].pop(name, None)
    return result


class SwitchTest(unittest.TestCase):
    def test_base_equals_qicore(self):
        self.assertEqual(state('teacher_current'), state(OLD))

    def test_switches_equal_old_factories(self):
        self.assertEqual(state('teacher_current', switches=['pi_now']), state(OLD+'_pinow'))
        self.assertEqual(state('teacher_current', switches=['pi_now', 'fill_short']), state(OLD+'_pinow_fillshort'))
        self.assertEqual(state('teacher_current', switches=['fed_queue_wide']), state(OLD+'_fedwide'))

    def test_switch_changes_only_its_flag(self):
        base, on = state('teacher_current')['guide'], state('teacher_current', switches=['fill_short'])['guide']
        self.assertEqual({k for k in on if on[k] != base.get(k)}, {'fill_short'})

    def test_unknown_switch(self):
        sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(TOOLS)]
        import teacher_patches as tp
        with self.assertRaises(ValueError):
            tp.teacher_current(1, switches=['no_such_switch'])

    def test_root_hits_only(self):
        sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(TOOLS)]
        import teacher_patches as tp
        tp.SWITCH_HITS.clear()
        tp.switch_hit('fill_short', {'steps': 40})
        tp.switch_hit('pi_now', {'steps': 41})
        tp.switch_hit('fill_short', {'steps': 40})
        self.assertEqual(tp.root_switch_hits({'steps': 40}), ['fill_short'])
        tp.SWITCH_HITS.clear()

    def _reuse_env(self, on):
        """Counting fake rollout under install_reuse_dup; restores everything afterwards."""
        sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(TOOLS)]
        import budget_teacher
        import four_factions.preparation as p
        import teacher_patches as tp
        calls = []

        def fake(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            calls.append((goal.name, first))
            return {'complete': True, 'value': 10 + len(calls), 'actions': [first]}
        saved = (p.rollout, tp._guide.get('reuse_dup'), list(budget_teacher.comparisons), dict(tp._reuse_memo))
        def restore():
            p.rollout = saved[0]
            tp._guide.pop('reuse_dup', None)
            if saved[1] is not None:
                tp._guide['reuse_dup'] = saved[1]
            budget_teacher.comparisons[:] = saved[2]
            tp._reuse_memo.clear()
            tp._reuse_memo.update(saved[3])
        self.addCleanup(restore)
        p.rollout = fake
        budget_teacher.comparisons.clear()
        tp.install_reuse_dup()
        tp._guide['reuse_dup'] = on
        return p, tp, budget_teacher, calls

    def test_reuse_dup_on_sequential(self):
        p, tp, bt, calls = self._reuse_env(True)
        from four_factions.preparation import Goal
        a, b = Goal('plan-a', 'ordered', first=3), Goal('plan-b', 'ordered', first=4)
        snapshot, policies = {'decision_id': 'd', 'steps': 7}, object()
        order = [a, b, a, Goal('plan-a', 'ordered', first=3)]
        results = [p.rollout(None, snapshot, g.first, g, policies, 0) for g in order]
        self.assertEqual(calls, [('plan-a', 3), ('plan-b', 4)])               # the duplicates did not run
        self.assertEqual([r['value'] for r in results], [11, 12, 11, 11])     # same value, order and slots unchanged
        self.assertIsNot(results[0], results[2])                              # a copy: the plan row is not shared
        self.assertEqual([(c['goal'], c['status'], c['started'], c['ended']) for c in bt.comparisons],
                         [('plan-a', 'reused', None, None)] * 2)
        self.assertEqual(tp.root_switch_hits({'steps': 7}), ['reuse_dup'])
        tp.SWITCH_HITS.clear()
        p.rollout(None, snapshot, 3, a, object(), 0)                          # another search: not reused
        self.assertEqual(len(calls), 3)

    def test_reuse_dup_off_unchanged(self):
        p, tp, bt, calls = self._reuse_env(False)
        from four_factions.preparation import Goal
        a = Goal('plan-a', 'ordered', first=3)
        snapshot, policies = {'decision_id': 'd', 'steps': 7}, object()
        values = [p.rollout(None, snapshot, 3, a, policies, 0)['value'] for _ in range(2)]
        self.assertEqual((calls, values, bt.comparisons), ([('plan-a', 3)] * 2, [11, 12], []))

    def test_reuse_dup_parallel_prefetch(self):
        from unittest import mock
        p, tp, bt, calls = self._reuse_env(True)
        import parallel_search as ps
        from four_factions.preparation import Goal
        a, b, c = (Goal(n, 'ordered', first=i) for i, n in enumerate(('a', 'b', 'c')))
        pool = mock.Mock()
        pool.apply_async.side_effect = lambda fn, args: mock.Mock(ready=lambda: True, successful=lambda: True,
                                                                  get=lambda *_: ('first', {'v': 1}, 1.0, 2.0))
        saved = dict(ps._state)
        self.addCleanup(lambda: (ps._state.clear(), ps._state.update(saved)))
        snapshot = {'decision_id': 'd', 'steps': 7, 'state': {'phase': {'ActionPhase': {}}}}

        class Policies:
            delta_factions = ()
            def __init__(self, memory, **kwargs):
                self.memory = memory
            def rank(self, env, snap):
                return []
            rank.__wrapped__ = rank

        def run(on):
            tp._guide['reuse_dup'] = on
            pool.reset_mock()
            bt.comparisons.clear()
            ps._state.update(pool=pool, started=None)
            with mock.patch.object(p, 'Policies', Policies), mock.patch.object(bt, 'budget_for', lambda s, sc, b: b), \
                    mock.patch.object(ps, '_planned_tasks', lambda *args: ([a, b, c, a, c], False)):
                ps._prefetch(None, snapshot, {}, 5, {})
            ps._record_prefetch()
            return pool.apply_async.call_count, [(e['goal'], e['status']) for e in bt.comparisons]
        n, rows = run(True)
        self.assertEqual(n, 3)                                           # a, b, c submitted once each
        self.assertEqual(rows, [('a', 'done'), ('b', 'done'), ('c', 'done'), ('a', 'reused'), ('c', 'reused')])
        n, rows = run(False)
        self.assertEqual(n, 5)                                           # off: every task submitted as before
        self.assertEqual([s for _, s in rows], ['done'] * 3)             # the dict still holds one row per goal

    def _own_env(self):
        sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(TOOLS)]
        import teacher_patches as tp
        saved = (dict(tp._guide), tp._own['ctx'], list(tp.SWITCH_HITS))

        def restore():
            tp._guide.clear()
            tp._guide.update(saved[0])
            tp._own['ctx'] = saved[1]
            tp.SWITCH_HITS[:] = saved[2]
        self.addCleanup(restore)
        tp.SWITCH_HITS.clear()
        return tp

    @staticmethod
    def _st(player, phase='act', rnd=1):
        phases = {'act': {'ActionPhase': {'active_player': player}}, 'place': {'LostPlanetPlacementPending': {}},
                  'charge': {'ChargePowerPending': {}}}
        return {'phase': phases[phase], 'current_player': 0, 'round': rnd}

    def _ctx(self, tp, root_state, root=None):
        tp._own['ctx'] = {'actor': 0, 'in_turn': tp._action_phase(root_state) and tp._turn_seat(root_state) == 0,
                          'turn_round': root_state['round'], 'n': 0, 'root': root or {'steps': 9}, 'hit': False}
        return tp._own['ctx']

    def test_own_placement_does_not_end_turn(self):
        tp = self._own_env()
        st = self._st
        ctx = self._ctx(tp, st(0))
        for s, n in ((st(0, 'place'), 0), (st(0, 'place'), 0), (st(0), 0), (st(1), 1)):   # follow-up choices first
            tp._own_limit_reached(s)
            self.assertEqual(ctx['n'], n)

    def test_own_charge_phase_between(self):
        tp = self._own_env()
        st = self._st
        ctx = self._ctx(tp, st(0))
        for s in (st(0, 'charge'), st(1, 'charge')):
            tp._own_limit_reached(s)
        self.assertEqual(ctx['n'], 0)
        tp._own_limit_reached(st(1))
        self.assertEqual(ctx['n'], 1)

    def test_own_charge_phase_flag_ignores_pending_state(self):
        tp = self._own_env()
        st = self._st
        tp._guide['charge_phase'] = True
        ctx = self._ctx(tp, st(1))                  # seat 1 acts at the root, the actor is 0
        for s in (st(1, 'charge'), st(1)):          # pending state has no turn seat: must not enter in_turn via current_player 0
            tp._own_limit_reached(s)
        self.assertEqual(ctx['n'], 0)
        self.assertIs(ctx['in_turn'], False)
        tp._own_limit_reached(st(0))
        self.assertEqual((ctx['n'], ctx['in_turn']), (0, True))
        for s in (st(0, 'charge'), st(2)):
            tp._own_limit_reached(s)
        self.assertEqual(ctx['n'], 1)

    def test_own_round_change(self):
        tp = self._own_env()
        st = self._st
        ctx = self._ctx(tp, st(0))
        tp._own_limit_reached(st(0, 'place'))
        tp._own_limit_reached({'phase': {'Income': {}}, 'current_player': 0, 'round': 2})
        self.assertEqual(ctx['n'], 0)
        tp._own_limit_reached(st(0, 'act', 2))        # actor first in the next round: the old turn counts, a new one starts
        self.assertEqual((ctx['n'], ctx['in_turn'], ctx['turn_round']), (1, True, 2))
        tp._own_limit_reached(st(1, 'act', 2))
        self.assertEqual(ctx['n'], 2)

    def test_own_limit_reached(self):
        tp = self._own_env()
        st = self._st
        tp._guide['own3'] = True
        self.assertFalse(tp._own_limit_reached(st(0)))                     # no ctx: never
        root = {'steps': 9}
        self._ctx(tp, st(0), root)
        seq = [st(0, 'place'), st(1), st(0), st(0, 'charge'), st(2), st(0), st(1), st(0), st(1)]
        results = [tp._own_limit_reached(s) for s in seq]
        # handovers (action phase of another seat) at index 1, 4 (after the charge phase) and 6: the third stops it
        self.assertEqual(results, [False, False, False, False, False, False, True, True, True])
        self.assertEqual(tp.root_switch_hits(root), ['own3'])
        self.assertEqual(len([h for h in tp.SWITCH_HITS if h[0] == 'own3']), 1)   # once per rollout

    def test_own_wiring(self):
        from unittest import mock
        tp = self._own_env()
        import four_factions.preparation as p
        saved = (p.rollout, p.leaf_value, p.reached_horizon)
        self.addCleanup(lambda: (setattr(p, 'rollout', saved[0]), setattr(p, 'leaf_value', saved[1]),
                                 setattr(p, 'reached_horizon', saved[2])))
        seen = []

        def fake(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            seen.append((dict(tp._own['ctx']) if tp._own['ctx'] else None, p.reached_horizon))
            return {'value': 1}
        p.rollout = fake
        tp.install_charge_r3()
        wrapper = p.rollout
        self.assertTrue(wrapper._charge_r3)
        snapshot = {'player': 0, 'state': self._st(0)}
        tp._guide['own3'] = False
        wrapper(None, snapshot, 1, None, None, 0)
        self.assertIsNone(seen[-1][0])                                     # switch off: no ctx
        tp._guide['own3'] = True
        wrapper(None, snapshot, 1, None, None, 0)
        ctx, to_round4 = seen[-1]
        self.assertEqual({k: ctx[k] for k in ('actor', 'in_turn', 'turn_round', 'n', 'hit')},
                         {'actor': 0, 'in_turn': True, 'turn_round': 1, 'n': 0, 'hit': False})
        self.assertIs(ctx['root'], snapshot)
        self.assertIsNone(tp._own['ctx'])                                  # cleared after the rollout
        wrapper(None, {'player': 1, 'state': self._st(0)}, 1, None, None, 0)
        self.assertFalse(seen[-1][0]['in_turn'])                           # root seat is not the one to move
        with mock.patch.object(tp, '_own_limit_reached', return_value=True):
            self.assertTrue(to_round4(self._st(0), 4))
        with mock.patch.object(tp, '_own_limit_reached', return_value=False):
            self.assertFalse(to_round4(self._st(0), 4))

    def test_turn_seat_matches_real_engine_player(self):
        tp = self._own_env()
        from gaia_rl import Environment
        env = Environment('quartet-a-77579', 2000)
        checked, seats = 0, set()
        for _ in range(400):
            snap = json.loads(env.snapshot_json())
            if snap['state']['round'] > 1:
                break
            phase = snap['state']['phase']
            if isinstance(phase, dict) and 'ActionPhase' in phase:
                self.assertEqual(tp._turn_seat(snap['state']), snap['player'])
                checked += 1
                seats.add(snap['player'])
            env.step(snap['decision_id'], 0)
        self.assertGreaterEqual(checked, 4)
        self.assertGreaterEqual(len(seats), 2)

    def test_own3_registered(self):
        tp = self._own_env()
        self.assertEqual(tp.OWN_MOVE_LIMIT, 3)
        self.assertEqual(tp.SWITCHES['own3']['flag'], 'own3')
        self.assertFalse(tp._guide.get('own3'))

    def _late_env(self):
        """Fake preparation pieces under install_charge_r3 + install_own3_late; restores everything afterwards."""
        tp = self._own_env()
        import four_factions.preparation as p
        saved = (p.rollout, p.leaf_value, p.reached_horizon, p.select_goal)
        self.addCleanup(lambda: [setattr(p, n, v) for n, v in zip(('rollout', 'leaf_value', 'reached_horizon', 'select_goal'), saved)])
        seen = []

        def fake_goal(env, snapshot, scores, goal, policies, deadline):
            return 0
        fake_goal.__wrapped__ = fake_goal

        def fake(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            seen.append((dict(tp._own['ctx']) if tp._own['ctx'] else None, p.reached_horizon, tp._charge['active']))
            if kwargs.get('boom'):
                raise RuntimeError('boom')
            return {'value': 1}
        p.rollout, p.select_goal = fake, fake_goal
        p.reached_horizon = lambda state, target: state.get('round', 0) >= 9
        tp.install_charge_r3()
        tp.install_own3_late()
        tp.install_own3_late()                                             # idempotent
        self.assertIs(p.rollout.__wrapped__, fake)
        self.assertIs(p.select_goal.__wrapped__, fake_goal)
        tp._guide['own3'] = True
        return tp, p, seen

    @staticmethod
    def _cs(*types, player=0, rnd=4):
        return {'player': player, 'state': SwitchTest._st(player, rnd=rnd), 'candidates': [{'action': {'type': t}} for t in types]}

    def test_own3_late_stops_after_three_main_actions(self):
        tp, p, seen = self._late_env()
        snap = self._cs('Build', 'FreeAction', 'Pass', rnd=4)
        p.rollout(None, snap, 0, None, None, 0)                            # first = Build: a main action
        ctx, horizon, charge = seen[-1]
        self.assertFalse(charge)
        self.assertTrue(ctx['pending'])
        self.assertIsNone(tp._own['ctx'])                                  # cleared after
        self.assertIsNot(p.reached_horizon, horizon)                       # restored
        # root consecutive turns, every other seat passed: root-only states
        tp._own['ctx'] = ctx
        ctx['hit'] = False
        self.assertFalse(horizon(self._st(0, rnd=4), 6))                   # next action state: turn 1 counted
        self.assertEqual(ctx['n'], 1)
        tp._own_limit_reached(self._st(0, 'place', 4))
        p.select_goal(None, self._cs('FreeAction', 'Research'), None, None, None, 0)   # free action: not a turn end
        self.assertFalse(ctx['pending'])
        p.select_goal(None, self._cs('Research', 'FreeAction'), None, None, None, 0)
        self.assertTrue(ctx['pending'])
        self.assertFalse(horizon(self._st(0, rnd=4), 6))
        self.assertEqual(ctx['n'], 2)
        p.select_goal(None, self._cs('Pass'), None, None, None, 0)
        self.assertTrue(horizon(self._st(0, rnd=4), 6))                    # third turn: stop
        self.assertEqual(len([h for h in tp.SWITCH_HITS if h[0] == 'own3']), 1)
        self.assertTrue(horizon(self._st(0, rnd=9), 6))                    # configured horizon is kept (round 9 fake)
        tp._own['ctx'] = None

    def test_own3_late_other_seat_and_charge_not_counted(self):
        tp, p, seen = self._late_env()
        p.rollout(None, self._cs('FreeAction', 'Build'), 0, None, None, 0)  # first = free action
        ctx, horizon, _ = seen[-1]
        self.assertFalse(ctx['pending'])
        tp._own['ctx'] = ctx
        p.select_goal(None, self._cs('Build', player=1), None, None, None, 0)   # another seat's choice (select_goal only for root in practice)
        self.assertFalse(ctx['pending'])
        p.select_goal(None, self._cs('ChargePower'), None, None, None, 0)
        self.assertFalse(ctx['pending'])
        tp._own['ctx'] = None

    def test_own3_late_rounds_1_3_unchanged_and_off(self):
        tp, p, seen = self._late_env()
        p.rollout(None, self._cs('Build', rnd=2), 0, None, None, 0)
        ctx, horizon, charge = seen[-1]
        self.assertTrue(charge)                                            # charge leaf path of rounds 1-3
        self.assertTrue(ctx['pending'])                                    # first action counted there too
        tp._guide['own3'] = False
        p.rollout(None, self._cs('Build', rnd=5), 0, None, None, 0)
        self.assertIsNone(seen[-1][0])                                     # off: no ctx

    def test_own3_late_ctx_cleared_after_exception(self):
        tp, p, seen = self._late_env()
        before = p.reached_horizon
        with self.assertRaises(RuntimeError):
            p.rollout(None, self._cs('Build', rnd=5), 0, None, None, 0, boom=True)
        self.assertIsNotNone(seen[-1][0])
        self.assertIsNone(tp._own['ctx'])
        self.assertIs(p.reached_horizon, before)

    def test_main_action_turn_counting_rounds_1_3(self):
        tp = self._own_env()
        ctx = self._ctx(tp, self._st(0, rnd=2))
        ctx['pending'] = True                                              # root took a main action
        tp._own_limit_reached(self._st(0, 'place', 2))
        self.assertEqual(ctx['n'], 0)                                      # follow-up first
        tp._own_limit_reached(self._st(1, 'act', 2))
        self.assertEqual((ctx['n'], ctx['pending']), (1, False))           # seat change: counted once, not twice

    def test_fast_rollout_bundle(self):
        self.assertEqual(self._own_env().SWITCHES['fast_rollout']['entry'], 'E742')
        code = ('import json, sys\nsys.path[:0] = [%r, %r, %r]\nimport teacher_patches as tp\n'
                'tp.teacher_current(1, bgg_openings=True, shared_factions=True, switches=["fast_rollout"])\n'
                'import four_factions.preparation as p\n'
                'print(json.dumps({"flags": [tp._guide.get(k) for k in ("own3", "solo_rollout", "reuse_dup")], '
                '"solo_outer": getattr(p.Policies.rank, "_solo_rollout", False), "late": any(getattr(p.rollout, a, False) for a in ("_own3_late", "_solo_rollout"))}))\n'
                ) % (str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(TOOLS))
        done = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True,
                              env=dict(os.environ, GAIA_ENGINE_FIXES_2='1'), cwd=ROOT, timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        result = json.loads(done.stdout.strip().splitlines()[-1])
        self.assertEqual(result['flags'], [True, True, True])
        self.assertTrue(result['solo_outer'])
        self.assertTrue(result['late'])

    def _solo_env(self):
        tp = self._own_env()
        import four_factions.preparation as p
        saved = (p.rollout, p.Policies.rank, tp._solo['root'])
        self.addCleanup(lambda: (setattr(p, 'rollout', saved[0]), setattr(p.Policies, 'rank', saved[1]),
                                 tp._solo.update(root=saved[2])))
        calls = []

        def inner_rank(self, env, snapshot):
            calls.append(snapshot['player'])
            return [(0.5, 'inner')] * len(snapshot['candidates'])
        seen = []

        def inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            seen.append(tp._solo['root'])
            if kwargs.get('boom'):
                raise RuntimeError('boom')
            return {'value': 1}
        p.rollout, p.Policies.rank = inner_rollout, inner_rank
        tp.install_solo_rollout()
        tp.install_solo_rollout()                                          # idempotent
        self.assertIs(p.rollout.__wrapped__, inner_rollout)
        self.assertIs(p.Policies.rank.__wrapped__, inner_rank)
        return tp, p, calls, seen

    @staticmethod
    def _cands(*actions):
        return {'player': 1, 'candidates': [{'action': a} for a in actions]}

    def test_solo_off_and_root_seat(self):
        tp, p, calls, seen = self._solo_env()
        snap = self._cands({'type': 'Build'}, {'type': 'Pass'})
        tp._solo['root'] = 0
        self.assertEqual(p.Policies.rank(None, None, snap)[1], (0.5, 'inner'))   # off: inner rank
        tp._guide['solo_rollout'] = True
        tp._solo['root'] = None
        self.assertEqual(p.Policies.rank(None, None, snap)[1], (0.5, 'inner'))   # no rollout: inner rank
        tp._solo['root'] = 1
        self.assertEqual(p.Policies.rank(None, None, snap)[1], (0.5, 'inner'))   # root seat: inner rank
        self.assertEqual(len(calls), 3)
        wrapper = p.rollout
        tp._guide['solo_rollout'] = False
        tp._solo['root'] = None
        wrapper(None, {'player': 0}, 1, None, None, 0)
        self.assertIsNone(seen[-1])                                        # off: no root recorded

    def test_solo_other_seat_passes_or_declines(self):
        from four_factions.preparation import best_index
        tp, p, calls, seen = self._solo_env()
        tp._guide['solo_rollout'] = True
        tp._solo['root'] = 0
        snap = self._cands({'type': 'Build'}, {'type': 'Pass', 'booster': 3}, {'type': 'Pass', 'booster': 4})
        scores = p.Policies.rank(None, None, snap)
        self.assertEqual(best_index(scores, range(3)), 1)                  # first Pass
        charge = self._cands({'type': 'ChargePower', 'accept': True}, {'type': 'ChargePower', 'accept': False})
        self.assertEqual(best_index(p.Policies.rank(None, None, charge), range(2)), 1)
        other = self._cands({'type': 'Build'}, {'type': 'Research'})
        p.Policies.rank(None, None, other)                                 # no Pass, no decline: normal ranking
        self.assertEqual(calls, [1])
        self.assertEqual(len([h for h in tp.SWITCH_HITS if h[0] == 'solo_rollout']), 2)

    def test_solo_outermost(self):
        from four_factions.preparation import best_index
        tp, p, calls, seen = self._solo_env()
        from current_actions.conservation import BLOCKED, PREFIX
        # an earlier wrapper that blocks everything, including Pass
        p.Policies.rank = lambda self, env, snapshot: [(BLOCKED, PREFIX+'x')] * len(snapshot['candidates'])
        tp.install_solo_rollout()                                          # installed last
        self.assertTrue(p.Policies.rank._solo_rollout)
        self.assertFalse(hasattr(p.Policies.rank, '_parallel'))
        tp._guide['solo_rollout'] = True
        tp._solo['root'] = 0
        scores = p.Policies.rank(None, None, self._cands({'type': 'Build'}, {'type': 'Pass'}))
        self.assertEqual(best_index(scores, range(2)), 1)

    def test_solo_context_cleared(self):
        tp, p, calls, seen = self._solo_env()
        wrapper = p.rollout
        tp._guide['solo_rollout'] = True
        self.assertEqual(wrapper(None, {'player': 2}, 1, None, None, 0), {'value': 1})
        self.assertEqual(seen[-1], 2)
        self.assertIsNone(tp._solo['root'])
        with self.assertRaises(RuntimeError):
            wrapper(None, {'player': 3}, 1, None, None, 0, boom=True)
        self.assertEqual(seen[-1], 3)
        self.assertIsNone(tp._solo['root'])

    def test_solo_registered(self):
        tp = self._own_env()
        self.assertEqual(tp.SWITCHES['solo_rollout']['flag'], 'solo_rollout')
        self.assertEqual(tp.SWITCHES['solo_rollout']['entry'], 'E741')
        self.assertFalse(tp._guide.get('solo_rollout'))

    def test_specs_load(self):
        for name in ('teacher-current-cap60-p2.json', 'teacher-current-pinow-fillshort-cap60-p2.json'):
            spec = json.loads((TOOLS/name).read_text())
            self.assertEqual(spec['factory'], 'teacher_patches:teacher_current')
            sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(TOOLS)]
            import teacher_patches as tp
            self.assertTrue(set(spec['kwargs']['switches']) <= set(tp.SWITCHES))


if __name__ == '__main__':
    unittest.main()
