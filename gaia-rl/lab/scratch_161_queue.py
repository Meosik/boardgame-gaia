"""161: own-turn moves per seat and round by how they were chosen: from the round queue (blocked_reasons names round_queue), by a finished comparison,
or neither; comparisons after the first own comparison of the round (thinking again); and the power actions on offer at the given rows.
  scratch_161_queue.py <game dir> [row ...]
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python')]
from gaia_rl import Environment  # noqa: E402

game, at = Path(sys.argv[1]), set(map(int, sys.argv[2:]))
result = json.loads((game/'result.json').read_text())
env = Environment(result['seed'], 2000)
table, seen, again = defaultdict(Counter), set(), []
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row, s = json.loads(line), json.loads(env.snapshot_json())
    acts, st = [c['action'] for c in s['candidates']], s['state']
    a, who, rnd = acts[row['index']], result['factions'][row['seat']], st['round']
    if i in at:
        p = st['players'][row['seat']]
        w = p['resources']['power']
        print(f"row{i} {who} R{rnd} o{p['resources']['ore']} c{p['resources']['credits']} q{p['resources']['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']} {row['selected']} "
              f"reasons {list(row['blocked_reasons'] or {})[:1]}\n   PLAYED {json.dumps(a)}\n   power actions {[json.dumps({k: v for k, v in x.items() if k != 'type'}) for x in acts if x['type'] == 'PowerAction'][:8]}")
    if rnd and any(x['type'] == 'Pass' for x in acts):
        queued = any('round_queue' in k for k in row['blocked_reasons'] or {})
        how = 'queue' if queued else 'compared' if row['completed_comparisons'] else 'neither'
        table[who][how] += 1
        table[f'all R{rnd}'][how] += 1
        table['all'][how] += 1
        if how == 'compared':
            if (who, rnd) in seen:
                again.append((i, who, rnd))
            seen.add((who, rnd))
    env.step(row['decision_id'], row['index'])
for k, v in table.items():
    print(k, dict(v))
print('compared again in the same round', len(again), Counter(w for _, w, _ in again), Counter(r for *_, r in again))
print('rounds x seats with a comparison', len(seen))
