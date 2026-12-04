"""161 (E548): at recorded decisions, the rank, ban reason and rollout value of other first moves against the move played, same memory, horizon and
continuation for all of them (plain root goals; E520's method).  No game, no teacher change, read only.

Memory = the seat's own rankings of the recorded game in order.  Values are the teacher's own estimate, the opponents as in its rollouts.
  scratch_161_what_if.py <game dir> <faction> <processes> <types, comma separated> <row> [<row> ...]
processes 0: ranks only.  Types match the start of "<type> <kind>", e.g. PowerAction,FreeAction QicToOre,Upgrade,Pass.  Banned moves are computed too
(marked), since the question is what they would give; at most 14 a row, the best ranked of each (type, kind, coord, to, id)."""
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
SPEC = ('teacher-a-search4-h1-all-tier-openingneeds-creditpaths-fednext-passalt-tsonward-labtwo-tsspare-pilab-fedpower-fedqueue-roundqueue-'
        'bigfirst-order-cap60-p2.json')


def short(a):
    t = a.get('tech_tile_choice') or {}
    tile = f" tile{t.get('tile', t.get('covered_tile'))} {t.get('advance_track') or ''}" if t else ''
    if a['type'] == 'FormFederation':
        return f"FormFederation {len(a['hexes'])}b {len(a['satellite_hexes'])}s"
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'tile', 'ship', 'id') if a.get(k) not in (None, ''))+tile


def main():
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import parallel_search
    import teacher_patches as tp
    from current_actions.conservation import blocked
    from faction_teachers.clock import AdaptiveClock
    from gaia_rl import Environment
    game, faction, processes, types, want = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), tuple(sys.argv[4].split(',')), {int(x) for x in sys.argv[5:]}
    name = SPEC.replace('-order-', '-order-idlecredit-') if os.environ.get('IDLE') or processes < 0 else SPEC       # negative: with idle_credit (E551)
    processes = abs(processes)
    spec, result = json.loads((ROOT/'tools'/name).read_text()), json.loads((game/'result.json').read_text())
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
                    if f"{a['type']} {a.get('kind', '')}".startswith(types) and j != row['index']:
                        key = json.dumps([a.get(k) for k in ('type', 'kind', 'coord', 'to', 'id')]+[len(a.get('satellite_hexes') or ())])
                        if key not in best or (not blocked(scores[j]), scores[j][0]) > (not blocked(scores[best[key]]), scores[best[key]][0]):
                            best[key] = j
                live = sorted((j for j in range(len(act)) if not blocked(scores[j])), key=lambda j: -scores[j][0])
                r = s['state']['players'][seat]['resources']
                w = r['power']
                print(f"\n## row{i} R{s['state']['round']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']} "
                      f"played {short(act[row['index']])} | ranked first: {[(short(act[j]), round(scores[j][0], 1)) for j in live[:4]]}", flush=True)
                for j in [row['index'], *sorted(best.values(), key=lambda j: (blocked(scores[j]), -scores[j][0]))[:14]]:
                    why = f"BANNED {str(scores[j][1])[:110]}" if blocked(scores[j]) else f'place {live.index(j)+1} of {len(live)}'
                    job = (json.dumps(s['state']), memory, scores, asdict(Goal(f'r{j}', 'root', first=j)), settings, False, spec['horizon_incomes'], math.inf)
                    plan.append((i, f"{'PLAYED ' if j == row['index'] else ''}{short(act[j])} | rank {scores[j][0]:.1f} {why}", job))
                    if not processes:
                        print('  ', plan[-1][1])
        env.step(row['decision_id'], row['index'])
    if not processes:
        return
    began, last = time.time(), None
    with multiprocessing.get_context('fork').Pool(processes) as pool:
        for (i, name, _), future in [(p, pool.apply_async(parallel_search._compute, (p[-1],))) for p in plan]:
            if i != last:
                print(f'\n-- row{i}')
                last = i
            got = future.get()[1]
            p = got.get('end_player') or {}
            r, value = p.get('resources') or {}, got['value']
            rnd = got['actions'][0]['round'] if got.get('actions') else None
            todo = [short(e['action']) for e in got.get('actions') or () if e['round'] == rnd and 'Charge' not in e['action']['type']]
            print(f"  {value if value is None else round(value, 1)} {name} | end R{got.get('end_round')} vp{p.get('vp')} o{r.get('ore')} c{r.get('credits')} "
                  f"buildings {len(p.get('structures') or ())} tiles {p.get('tech_tiles')}\n        {' > '.join(todo)[:420]}", flush=True)
    print(f'{time.time()-began:.0f}s')


main()
