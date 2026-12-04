"""E543: why the order of the plan of a row is left as it is.   scratch_e543_why.py <game dir> <row>"""
import gzip
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import fast_teacher
fast_teacher.install()
import budget_teacher
import queue_order
import round_queue
import teacher_patches as tp
import four_factions.preparation as p
from current_actions.conservation import blocked
from gaia_rl import Environment
budget_teacher.install(4, max_seconds=60)
budget_teacher.set_horizon(1)
game, row = Path(sys.argv[1]), int(sys.argv[2])
getattr(tp, next(n for n in dir(tp) if n.endswith('_bigfirst_order')))('test', bgg_openings=True, shared_factions=True)
env = Environment(json.loads((game/'result.json').read_text())['seed'], 2000)
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    if i == row:
        break
    r = json.loads(line)
    env.step(r['decision_id'], r['index'])
env = Environment.from_state_json(json.dumps(json.loads(env.snapshot_json())['state']), 2000)
snap = json.loads(env.snapshot_json())
new = lambda: p.Policies({}, cache=p.PolicyCache(), shared_factions=True)
scores = new().rank(env, snap)
live = {i for i, s in enumerate(scores) if not blocked(s)}
print('live', sorted({c['action']['type'] for i, c in enumerate(snap['candidates']) if i in live}))
for i, c in enumerate(snap['candidates']):
    if c['action']['type'] == 'PowerAction':
        print(c['action'], 'live' if i in live else '', str(scores[i])[:260])
first = p.best_index(scores, range(len(scores)))
plan = p.rollout.__wrapped__(env, snap, first, p.Goal('current-choice', first=first), new(), math.inf)
todo = round_queue.moves(plan, snap['state']['round'])
parts = queue_order.groups(todo)
print('moves', [queue_order.main(g)['type'] for g in parts], 'urgent', queue_order.urgent(env, snap, todo))
power = next((n for n, g in enumerate(parts) if queue_order.main(g)['type'] == 'PowerAction'), None)
if power is not None:
    moved = [*parts[power], *(a for n, g in enumerate(parts) if n != power for a in g)]
    print('power first playable', round_queue.playable(env, snap, moved))
print('power_start', queue_order.power_start(snap, scores, sorted(live)))
