"""Experiment 155 (its ONE game), from the record: action-phase decisions in which the teacher had nothing to weigh - how many moves were legal, how
many were left unblocked, whether a rollout comparison ran, and the recorded reasons.   scratch_155_forced.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env, count, kinds, one, shown = Environment(result['seed'], 2000), Counter(), Counter(), Counter(), 0
reasons = Counter()
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    acts, phase = [c['action'] for c in snap['candidates']], snap['state']['phase']
    name = next(iter(phase)) if isinstance(phase, dict) else phase
    compared = row.get('compared') or []
    played = acts[row['index']]['type']
    n = len({c['first'] for c in compared})
    if name == 'ActionPhase':
        count['action phase'] += 1
        count['one legal move'] += len(acts) == 1
        count['no comparison'] += not compared
        count['every comparison starts with the same move'] += n == 1
        if n == 1:
            kinds[played] += 1
        if not compared:
            one[played] += 1
        b = row.get('blocked_reasons')
        if shown < 2 and b:
            print('blocked_reasons sample', json.dumps(b, ensure_ascii=False)[:500])
            shown += 1
        if isinstance(b, dict):
            for k in b:
                reasons[k[:70]] += 1
    else:
        count['other phase: '+name] += 1
        count['other phase compared: '+name] += bool(compared)
    env.step(row['decision_id'], row['index'])
print(dict(count))
print('played with one first move compared', dict(kinds))
print('played with no comparison', dict(one))
print('decisions in which a rule blocked something', reasons.most_common(25))
