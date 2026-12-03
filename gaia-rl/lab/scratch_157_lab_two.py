"""157 (E522): the same Xenos decisions asked again with lab_two on (a second lab ranked from 62, not 37): the four comparisons the search would
plan, each rolled out with that factory's own continuation, plus the recorded move and the best ranked lab.  Read only, no new game.
With the plain spec it must give the recorded comparisons again (checked: 'as log').

  scratch_157_lab_two.py <game dir> <faction> <processes> plain|labtwo <row> [<row> ...]
"""
import gzip
import hashlib
import json
import math
import multiprocessing
import os
import sys
import time
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
SPEC = 'teacher-a-search4-h1-all-tier-openingneeds-creditpaths-fednext-passalt-tsonward{}-cap60-p2.json'


def short(a):
    t = a.get('tech_tile_choice') or {}
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))+(f" tile {t.get('tile')}" if t else '')


def is_lab(a):
    return a['type'] == 'TwilightFreeResearchLab' or (a['type'] == 'Upgrade' and a.get('to') == 'ResearchLab')


def key(goal):
    return hashlib.sha1(json.dumps(asdict(goal), sort_keys=True, default=str).encode()).hexdigest()[:10]


def main():
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import parallel_search
    import teacher_patches as tp
    from current_actions.conservation import blocked
    from faction_teachers.clock import AdaptiveClock
    from gaia_rl import Environment
    game, faction, processes, which, want = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4], {int(x) for x in sys.argv[5:]}
    spec = json.loads((ROOT/'tools'/SPEC.format('-labtwo' if which == 'labtwo' else '')).read_text())
    result = json.loads((game/'result.json').read_text())
    budget_teacher.install(spec['comparisons'], max_seconds=spec['max_seconds'])
    budget_teacher.set_horizon(spec['horizon_incomes'])
    clock = AdaptiveClock()
    getattr(tp, spec['factory'].split(':')[1])(result['seed'], target_seconds=clock.target_seconds, maximum_seconds=clock.long_seconds,
                                               adaptive_clock=clock, **spec['kwargs'])
    import four_factions.preparation as p
    settings = {'shared_factions': True, 'delta_factions': (), 'fixed_openings': False}
    seat, env, memory, plan = result['factions'].index(faction), Environment(result['seed'], 2000), {}, []
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        if i > max(want):
            break
        row, s = json.loads(line), json.loads(env.snapshot_json())
        if s.get('player') == seat:
            memory, _ = tp.forget_unaffordable_plan(s, memory)
            pol = p.Policies(memory, cache=p.PolicyCache(), **settings)
            scores = pol.rank(env, s)
            memory = pol.memory
            if i in want:
                act = [c['action'] for c in s['candidates']]
                tasks, _ = parallel_search._planned_tasks(env, s, memory, scores, pol, {'shared_factions': True, 'bgg_openings': True})
                labs = [j for j, a in enumerate(act) if is_lab(a) and not blocked(scores[j])]
                goals = [('task', g) for g in tasks[:spec['comparisons']]]
                goals += [('played', p.Goal('played', 'root', first=row['index']))]
                goals += [('lab 1st', p.Goal('lab', 'root', first=max(labs, key=lambda j: scores[j][0])))] if labs else []
                for kind, goal in goals:
                    job = (json.dumps(s['state']), memory, scores, asdict(goal), settings, False, spec['horizon_incomes'], math.inf)
                    plan.append((i, s['state']['round'], kind, goal, act, row, job))
            # the plan the search really remembered: found again among today's proposals by the logged hash
            won = str(row.get('selected')).split(' ')[-1]
            logged = next((c['spec'] for c in row.get('compared') or [] if c['goal'] == won and c['family'] not in ('current', 'root', 'bgg-opening')), None)
            if logged:
                goal = next((g for g in p.goals_for(s, shared_factions=True, guide_tracks=False, observed=False) if key(g) == logged), None)
                if goal is not None:
                    memory = {**memory, '_plans': {str(seat): asdict(goal)}}
        env.step(row['decision_id'], row['index'])
    print(which, 'rollouts', len(plan), flush=True)
    began = time.time()
    with multiprocessing.get_context('fork').Pool(processes) as pool:
        futures = [pool.apply_async(parallel_search._compute, (x[-1],)) for x in plan]
        last, tasks = None, []
        for n, ((i, rnd, kind, goal, act, row, _), future) in enumerate(zip(plan, futures)):
            if i != last:
                print(f"\n## row{i} R{rnd} recorded {short(act[row['index']])} {max(c['value'] for c in row['compared'])}")
                last, tasks = i, []
            first, got = future.get()
            q = got.get('end_player') or {}
            labs = sum((x['kind'] if isinstance(x['kind'], str) else next(iter(x['kind']))) == 'ResearchLab' for x in q.get('structures') or [])
            note = ''
            if kind == 'task':
                tasks.append((got['value'], first))
                same = any(c['goal'] == goal.name and c['first'] == first and abs(c['value']-got['value']) < .011 for c in row['compared'])
                note = ' as log' if same else ''
            print(f"  {kind:7} {got['value']:.2f} {goal.name}: {short(act[first])}{note} | end R{got.get('end_round')} labs {labs} tiles {q.get('tech_tiles')} "
                  f"c{q['resources']['credits']} vp {q['vp']}", flush=True)
            if kind == 'task' and (n+1 == len(plan) or plan[n+1][2] != 'task'):
                best = max(tasks)[0]
                print(f"  => best of the four {best:.2f}: {sorted({short(act[f]) for v, f in tasks if v == best})}")
    print(f'{time.time()-began:.0f}s')


main()
