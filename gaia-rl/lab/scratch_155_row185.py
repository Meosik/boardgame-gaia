"""Experiment 155 row 185 (Firaks R4): first moves of the first four tasks as pass_alt reads them, and the open non-pass moves.  Read only."""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
game, want = Path(sys.argv[1]), int(sys.argv[2])
result = json.loads((game/'result.json').read_text())
import teacher_patches as tp
from gaia_rl import Environment
getattr(tp, next(n for n in dir(tp) if n.endswith('_fednext_passalt')))(result['seed'], bgg_openings=True, shared_factions=True)
import four_factions.preparation as p
import parallel_search as ps
env = Environment(result['seed'], 2000)
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    if i == want:
        snap = json.loads(env.snapshot_json())
        pol = p.Policies({}, cache=p.PolicyCache(), shared_factions=True)
        scores = pol.rank(env, snap)
        tasks, _ = ps._planned_tasks(env, snap, pol.memory, scores, pol, {'shared_factions': True, 'bgg_openings': True})
        act = [c['action'] for c in snap['candidates']]
        for t in tasks[:6]:
            f = t.first if t.first is not None else p.select_goal(env, snap, scores, t, pol, float('inf'))
            print(t.name, t.family, '->', act[f]['type'], act[f].get('coord'), act[f].get('to'))
        print('155:', [(c['goal'], act[c['first']]['type'], c['value']) for c in row['compared']])
        print([(act[j]['type'], act[j].get('coord'), act[j].get('to'), round(s[0], 1), str(s[1])[:80]) for j, s in enumerate(scores)
               if act[j]['type'] not in ('Pass', 'FreeAction') and not p.blocked(s)][:8])
        break
    env.step(row['decision_id'], row['index'])
