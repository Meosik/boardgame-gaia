"""157 (E528): Firaks round-1 decisions asked again with pi_after_lab on: the comparisons the search would plan, each rolled out with that factory's own
continuation, plus the recorded move, the best ranked lab, Twilight and second trading station.  Read only, no new game.  'as log' = the recorded value again.

  scratch_157_pilab.py <game dir> <faction> <processes> plain|tsspare|pilab|pilab-nofirst <row> [<row> ...]
plain = the stack of 157; tsspare = the stack of pilab without pi_after_lab (the pair that isolates the rule)
e529:pi_after_lab+first_open+firaks_twilight = the E529 stack with only the named flags on ('e529:' = none), the arms that differ by one flag
"""
import gzip
import json
import math
import multiprocessing
import os
import sys
import time
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
SPEC = 'teacher-a-search4-h1-all-tier-openingneeds-creditpaths-fednext-passalt-tsonward{}-cap60-p2.json'


def short(a):
    t = a.get('tech_tile_choice') or {}
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id', 'ship', 'booster_id') if a.get(k) not in (None, ''))+(f" tile {t.get('tile')}" if t else '')


WANTED = {'lab': lambda a: a['type'] == 'TwilightFreeResearchLab' or (a['type'] == 'Upgrade' and a.get('to') == 'ResearchLab'),
          'twilight': lambda a: a['type'] == 'ExploreSpaceship' and a.get('ship') == 'Twilight',
          'station': lambda a: a['type'] == 'Upgrade' and a.get('to') == 'TradingStation',
          'institute': lambda a: a['type'] == 'Upgrade' and a.get('to') == 'PlanetaryInstitute'}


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
    spec = json.loads((ROOT/'tools'/SPEC.format({'plain': '', 'tsspare': '-labtwo-tsspare', 'pilab': '-labtwo-tsspare-pilab', 'pilab-nofirst': '-labtwo-tsspare-pilab'}.get(
        which, '-labtwo-tsspare-pilab-firstopen-twilight'))).read_text())
    result = json.loads((game/'result.json').read_text())
    budget_teacher.install(spec['comparisons'], max_seconds=spec['max_seconds'])
    budget_teacher.set_horizon(spec['horizon_incomes'])
    clock = AdaptiveClock()
    getattr(tp, spec['factory'].split(':')[1])(result['seed'], target_seconds=clock.target_seconds, maximum_seconds=clock.long_seconds,
                                               adaptive_clock=clock, **spec['kwargs'])
    if which == 'pilab-nofirst':        # what-if: without track_first, which with the pruning closes every lab
        tp.TRACK_FIRST_LAST_ROUND = 0
    if which.startswith('e529'):        # e529:<flags on, joined by +>, the others of the three off; the same stack for every arm
        on = set(which.partition(':')[2].split('+'))
        tp._guide.update({k: k in on for k in ('pi_after_lab', 'first_open', 'firaks_twilight')})
        print('flags', {k: tp._guide[k] for k in ('pi_after_lab', 'first_open', 'firaks_twilight')})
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
                goals = [('task', g) for g in tasks[:spec['comparisons']]]
                goals += [('played', p.Goal('played', 'root', first=row['index']))]
                for name, test in WANTED.items():
                    found = [j for j, a in enumerate(act) if test(a)]
                    free = [j for j in found if not blocked(scores[j])]
                    print(f'row{i} {name}: {len(found)} candidates, {len(free)} open', [(short(act[j]), round(scores[j][0], 1), str(scores[j][1])[:60]) for j in sorted(found, key=lambda j: -scores[j][0])[:2]])
                    if free and name != 'institute':
                        goals.append((name, p.Goal(name, 'root', first=max(free, key=lambda j: scores[j][0]))))
                for kind, goal in goals:
                    plan.append((i, kind, goal, act, row, (json.dumps(s['state']), memory, scores, asdict(goal), settings, False, spec['horizon_incomes'], math.inf)))
        env.step(row['decision_id'], row['index'])
    began = time.time()
    with multiprocessing.get_context('fork').Pool(processes) as pool:
        futures = [pool.apply_async(parallel_search._compute, (x[-1],)) for x in plan]
        last = None
        for (i, kind, goal, act, row, _), future in zip(plan, futures):
            if i != last:
                print(f"\n## {which} row{i} recorded {short(act[row['index']])} {max((c['value'] for c in row.get('compared') or []), default=None)}")
                last = i
            first, got = future.get()
            q = got.get('end_player') or {}
            same = any(c['goal'] == goal.name and c['first'] == first and abs(c['value']-got['value']) < .011 for c in row.get('compared') or [])
            built = sorted(x['kind'] if isinstance(x['kind'], str) else next(iter(x['kind'])) for x in q.get('structures') or [])
            r = q.get('resources') or {}
            print(f"  {kind:8} {got['value']:.2f} {goal.name}: {short(act[first])}{' as log' if same else ''} | end R{got.get('end_round')} {built} tiles {q.get('tech_tiles')} "
                  f"ships {q.get('explored_ships')} tracks {list((q.get('research_tracks') or {}).values())} o{r.get('ore')} c{r.get('credits')} k{r.get('knowledge')} vp {q.get('vp')}", flush=True)
    print(f'{time.time()-began:.0f}s')


main()
