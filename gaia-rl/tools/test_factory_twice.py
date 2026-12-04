"""A teacher factory called again in one process (the live worker: once per room) leaves the same wrappers as the first call (E518)."""
import json
import os
import subprocess
import sys
import unittest

CHILD = r'''
import json, sys, types
import fast_teacher
fast_teacher.install()
import budget_teacher, parallel_search
import ai_worker
import teacher_patches as tp
import four_factions.preparation as p
import bgg_openings.planning as planning
import faction_teachers.paths as paths
from four_factions.timed import TimedPreparationTeacher
from strategy_teacher import StrategyTeacher

def layers(f, seen):
    """Names of every function reachable through the closures of `f`, the repeated ones repeated."""
    if not isinstance(f, types.FunctionType) or id(f) in seen:
        return []
    seen.add(id(f))
    cells = []
    for cell in f.__closure__ or ():
        try:
            cells.append(cell.cell_contents)
        except ValueError:
            pass
    return [f'{f.__module__}.{f.__qualname__}:{f.__code__.co_firstlineno}'] + [n for c in cells for n in layers(c, seen)]

factory = getattr(tp, next(n for n in dir(tp) if n.endswith(sys.argv[1])))
out = []
for room in range(3):
    level = ai_worker.LEVELS['hard' if room else 'normal']          # the worker sets the budget before every request
    ai_worker.install_budget(budget_teacher, level)
    factory(f'room-{room}', bgg_openings=True, shared_factions=True)
    parallel_search.install(2)
    out.append({name: sorted(layers(f, set())) for name, f in (
        ('rank', p.Policies.rank), ('goals_for', p.goals_for), ('leaf_value', p.leaf_value), ('rollout', p.rollout), ('search', p.search),
        ('scoring_pairs', p.scoring_pairs), ('interleave_families', p.interleave_families), ('planning.goals', planning.goals),
        ('select_action', planning.select_action), ('paths.goals', paths.goals), ('choose', TimedPreparationTeacher.choose),
        ('old score', StrategyTeacher.score))})
    out[-1]['horizon'] = p.reached_horizon.__module__
print(json.dumps(out))
'''


class FactoryTwiceTests(unittest.TestCase):
    def rooms(self, factory):
        here = os.path.dirname(os.path.abspath(__file__))
        env = {**os.environ, 'PYTHONPATH': os.pathsep.join(sys.path)}
        done = subprocess.run([sys.executable, '-c', CHILD, factory], cwd=here, env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        return json.loads(done.stdout.splitlines()[-1])

    def check(self, factory):
        first, *others = self.rooms(factory)
        self.assertEqual(sum('parallel_search.install' in n for n in first['rank']), 1)
        self.assertTrue(any('budget_teacher._choose' in n for n in first['choose']))
        for room in others:
            for name in first:
                self.assertEqual(room[name], first[name], name)

    def test_deployed_stack(self):
        self.check('_lf_ts_ships')

    def test_newest_stack(self):
        self.check('_fednext_passalt_tsonward_labtwo_tsspare_pilab_firstopen_twilight')
        self.check('_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower')
        self.check('_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue')
        self.check('_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue')
        self.check('_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst')
        self.check('_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order')


if __name__ == '__main__':
    unittest.main()
