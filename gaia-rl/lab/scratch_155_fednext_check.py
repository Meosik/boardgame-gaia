"""155 replay with the ranking of ..._creditpaths_fednext (E492), rank and task order only, no rollouts, read only: every action decision
after the first federation - the federations the buildings outside can make now (power, satellites), the move fed_seed puts into the
comparison, its place, and whether 155 compared it.  Also the seconds of the ranking with the switch off / on.
  scratch_155_fednext_check.py <game dir> [all]
"""
import gzip
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id') if a.get(k) not in (None, ''))


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    getattr(tp, next(n for n in dir(tp) if n.endswith('_creditpaths_fednext')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache, best_index
    import parallel_search as ps
    env, facs = Environment(result['seed'], 2000), result['factions']
    count, seconds = Counter(), [0.0, 0.0]
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        act = [c['action'] for c in snap['candidates']]
        if seat is not None and 'ActionPhase' in str(st['phase']) and st['players'][seat]['federated_hexes'] \
                and act[row['index']].get('type') not in ('ChargePower',):
            p = st['players'][seat]
            pair = []
            for on in (False, True):
                tp._guide['fed_next'] = on
                t0 = time.perf_counter()
                scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                seconds[on] += time.perf_counter()-t0
                pair.append(best_index(scores, range(len(scores))))
            pol = Policies({}, cache=PolicyCache(), shared_factions=True)
            seed = tp.fed_seed_index(snap, scores)
            tasks, _ = ps._planned_tasks(env, snap, pol.memory, scores, pol, {'shared_factions': True, 'bgg_openings': True})
            place = next((k+1 for k, t in enumerate(tasks) if t.first == seed), None) if seed is not None else None
            compared = any(c.get('first') == seed or str(c.get('goal')) == f'root-{seed}' for c in row.get('compared') or []) or row['index'] == seed
            inside = {str(h) for h in p['federated_hexes']}
            own = {str(s['hex']): tp._fed_power(p, s) for s in p['structures'] if tp._structure_power(s) and str(s['hex']) not in inside}
            held = tp._fed_next(st, p, own)
            count['decisions'] += 1
            count['seed'] += seed is not None
            count['seed in first 4'] += place is not None and place <= 4
            count['seed not compared in 155'] += seed is not None and not compared
            count['top changed'] += pair[0] != pair[1]
            if len(sys.argv) > 2 or pair[0] != pair[1] or (seed is not None and not compared):
                print(f"row{i} {facs[seat]} R{st['round']} o{p['resources']['ore']} c{p['resources']['credits']} out {sum(own.values())} "
                      f"plan power/sats/limit {held} | played {short(act[row['index']])} | seed {short(act[seed]) if seed is not None else None} "
                      f"place {place} compared155 {compared} | top {short(act[pair[0]])}{' -> '+short(act[pair[1]]) if pair[0] != pair[1] else ''}")
        env.step(row['decision_id'], row['index'])
    print(dict(count), 'rank seconds off/on', [round(s, 1) for s in seconds])


main()
