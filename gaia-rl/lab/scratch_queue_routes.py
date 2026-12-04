"""E577: time of fed_queue.find and the number of routes valued per set of buildings, at every own main turn before the seat's first federation
(no bans of the teacher).  Run with scratch_162_run.py (161, 162) or scratch_163_run.py (163).   scratch_queue_routes.py <run dir>"""
import gzip
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import fed_queue  # noqa: E402
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402

run = Path(sys.argv[1])
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
env = Environment(result['seed'], 2000)
snap = json.loads(env.snapshot_json())
inner, spare = fed_queue._shapes, tp._fed_spare_power
most, calls, rows = [0], [0], []


def shapes(*args):
    out = inner(*args)
    most[0] = max([most[0], *(len(f[3]) for f in out)])
    return out


def counted(*args):
    calls[0] += 1
    return spare(*args)


fed_queue._shapes, tp._fed_spare_power = shapes, counted
for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
    row, seat = json.loads(line), snap['player']
    if seat is not None and fed_queue.action_phase(snap) and not snap['state']['players'][seat].get('federated_hexes') and any(c['action']['type'] == 'Pass' for c in snap['candidates']):
        most[0] = calls[0] = 0
        start = time.perf_counter()
        steps = fed_queue.find(snap, set(range(len(snap['candidates']))), lambda *a: None)
        took = time.perf_counter()-start
        if took > .05:
            rows.append((round(took, 2), i, snap['state']['round'], result['factions'][seat], 'routes', most[0], 'valued', calls[0], [s.name for s in steps or ()]))
    env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
print(run.name, 'searches over 0.05 s:', len(rows), 'total', round(sum(r[0] for r in rows), 1), 's')
for r in sorted(rows, reverse=True)[:6]:
    print('  ', *r)
