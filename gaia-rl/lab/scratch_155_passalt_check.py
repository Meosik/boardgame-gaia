"""Experiment 155 (its ONE game) with the ranking and task order of ..._fednext, pass_alt off / on (E501); no rollouts, empty memory, read only:
every decision whose current choice is a pass, and the move pass_alt brings into the first four tasks.
  scratch_155_passalt_check.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    getattr(tp, next(n for n in dir(tp) if n.endswith('_fednext_passalt')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache, best_index
    import parallel_search as ps
    env, facs, count = Environment(result['seed'], 2000), result['factions'], Counter()
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        act = [c['action'] for c in snap['candidates']]
        if snap.get('player') is not None and 'ActionPhase' in str(snap['state']['phase']) and any(a['type'] == 'Pass' for a in act):
            count['action decisions'] += 1
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            top = best_index(scores, range(len(scores)))
            lists = []
            for on in (False, True):
                tp._guide['pass_alt'] = on
                pol = Policies({}, cache=PolicyCache(), shared_factions=True)
                tasks, _ = ps._planned_tasks(env, snap, pol.memory, scores, pol, {'shared_factions': True, 'bgg_openings': True})
                lists.append([(t.name, t.first) for t in tasks[:4]])
            count['current choice is a pass'] += act[top]['type'] == 'Pass'
            if lists[0] != lists[1]:
                new = [f for _, f in lists[1] if (f not in [g for _, g in lists[0]])]
                played = act[row['index']]
                old = {act[c['first']]['type'] for c in row.get('compared') or []}
                count['changed'] += 1
                count['changed, 155 passed'] += played['type'] == 'Pass'
                count['changed, 155 compared passes only'] += old == {'Pass'}
                r = snap['state']['players'][snap['player']]['resources']
                print(f"row{i} {facs[snap['player']]} R{snap['state']['round']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} played {short(played)}"
                      f" | new {[(short(act[f]), round(scores[f][0], 1)) for f in new if f is not None]} | before {[n for n, _ in lists[0]]} | 155 compared {sorted(old)}")
            elif (row.get('compared') and {act[c['first']]['type'] for c in row['compared']} == {'Pass'}):
                print(f"row{i} {facs[snap['player']]} R{snap['state']['round']} passes only in 155, unchanged; now {[(n, short(act[f]) if f is not None else None) for n, f in lists[1]]}")
        env.step(row['decision_id'], row['index'])
    print(dict(count))


main()
