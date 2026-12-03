"""157 (E519): Xenos rounds 2-5, rollouts that start with trading station -> research lab against the move really played, both computed here with the same
memory, horizon and continuation (a plain root goal).  No new game, no teacher change, read only.

Fixed before any value was seen:
- memory = the seat's own rankings of the recorded game in order (what the search keeps between decisions; '_plans' only orders the comparisons);
- check: the recorded root-N / current-choice comparisons are recomputed too; a value that differs from the log by more than 0.01 is marked;
- labs: every lab move the ranking does not block, one per (hex, tile) - the best ranked track of it; the played move as a root goal as well.

  scratch_157_lab_rollout.py <game dir> <faction> <processes> <row> [<row> ...]   (processes 0: only count the rollouts)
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

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
SPEC = 'teacher-a-search4-h1-all-tier-openingneeds-creditpaths-fednext-passalt-tsonward-cap60-p2.json'


def short(a):
    t = a.get('tech_tile_choice') or {}
    tile = f" tile {t.get('tile', t.get('covered_tile'))} {t.get('kind')} {t.get('advance_track') or ''}" if t else ''
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))+tile


def is_lab(a):
    return a['type'] == 'TwilightFreeResearchLab' or (a['type'] == 'Upgrade' and a.get('to') == 'ResearchLab')


def main():
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import parallel_search
    import teacher_patches as tp
    from current_actions.conservation import blocked
    from faction_teachers.clock import AdaptiveClock
    from gaia_rl import Environment
    game, faction, processes, want = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), {int(x) for x in sys.argv[4:]}
    spec = json.loads((ROOT/'tools'/SPEC).read_text())
    result = json.loads((game/'result.json').read_text())
    budget_teacher.install(spec['comparisons'], max_seconds=spec['max_seconds'])
    budget_teacher.set_horizon(spec['horizon_incomes'])
    clock = AdaptiveClock()
    getattr(tp, spec['factory'].split(':')[1])(result['seed'], target_seconds=clock.target_seconds, maximum_seconds=clock.long_seconds,
                                               adaptive_clock=clock, **spec['kwargs'])
    from four_factions.preparation import Goal, Policies, PolicyCache
    settings = {'shared_factions': True, 'delta_factions': (), 'fixed_openings': False}
    seat, env, memory, plan = result['factions'].index(faction), Environment(result['seed'], 2000), {}, []
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        if i > max(want):
            break
        row, s = json.loads(line), json.loads(env.snapshot_json())
        if s.get('player') == seat:
            pol = Policies(memory, cache=PolicyCache(), **settings)
            scores = pol.rank(env, s)
            memory = pol.memory
            if i in want:
                act, best = [c['action'] for c in s['candidates']], {}
                for j, a in enumerate(act):
                    if is_lab(a) and not blocked(scores[j]):
                        t = a.get('tech_tile_choice') or {}
                        key = (a.get('coord'), t.get('kind'), t.get('tile'), t.get('covered_tile'))
                        if key not in best or scores[j][0] > scores[best[key]][0]:
                            best[key] = j
                logged = {(c['goal'], c['first']): c['value'] for c in row['compared'] if c['goal'].startswith('root-') or c['goal'] == 'current-choice'}
                goals = [('played', Goal('played', 'root', first=row['index']))]
                top = max(best.values(), key=lambda j: scores[j][0], default=None)       # the variant one guaranteed place would take
                goals += [('lab 1st' if j == top else 'lab', Goal(f'lab-{j}', 'root', first=j)) for j in best.values()]
                goals += [('logged', Goal(name, 'current' if name == 'current-choice' else 'root', first=first)) for name, first in logged]
                for kind, goal in goals:
                    job = (json.dumps(s['state']), memory, scores, asdict(goal), settings, False, spec['horizon_incomes'], math.inf)
                    plan.append((i, s['state']['round'], kind, goal, short(act[goal.first])+f" (rank {scores[goal.first][0]:.1f})", logged.get((goal.name, goal.first)), row, job))
        env.step(row['decision_id'], row['index'])
    print('rollouts', len(plan), {i: sum(p[0] == i for p in plan) for i in sorted(want)}, flush=True)
    if not processes:
        return
    began = time.time()
    with multiprocessing.get_context('fork').Pool(processes) as pool:
        futures = [pool.apply_async(parallel_search._compute, (p[-1],)) for p in plan]
        last = None
        for (i, rnd, kind, goal, name, log, row, _), future in zip(plan, futures):
            if i != last:
                top = max(c['value'] for c in row['compared'] if c['complete'])
                print(f'\n## row{i} R{rnd} recorded winner value {top} ({row["selected"]})')
                last = i
            got = future.get()[1]
            value = got['value']
            mark = '' if log is None else f' | log {log}'+('' if value is not None and abs(value-log) <= .011 else '  DIFFERENT')
            p = got.get('end_player') or {}
            r = p.get('resources') or {}
            print(f"  {kind:7} {value if value is None else round(value, 2)} {name}{mark} | end R{got.get('end_round')} vp {p.get('vp')} o{r.get('ore')} c{r.get('credits')}"
                  f" tiles {p.get('tech_tiles')} feds {len(p.get('federation_tokens') or [])}", flush=True)
    print(f'{time.time()-began:.0f}s')


main()
