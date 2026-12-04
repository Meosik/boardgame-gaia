"""One seat's own moves of a recorded game up to a row: stock before the move, the action, what changed.
Run with scratch_162_run.py (161, 162) or scratch_163_run.py (163).   scratch_seat_moves.py <run dir> <faction> <last row>"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

run, who, last = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
seat = result['factions'].index(who)
env = Environment(result['seed'], 2000)
snap = json.loads(env.snapshot_json())


def stock(state):
    r = state['players'][seat]['resources']
    w = r['power']
    return f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} p{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"


for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
    if i > last:
        break
    row, state = json.loads(line), snap['state']
    a = snap['candidates'][row['index']]['action']
    before = stock(state)
    env.step(row['decision_id'], row['index'])
    after = json.loads(env.snapshot_json())
    if snap['player'] == seat or stock(after['state']) != before:
        text = json.dumps({k: v for k, v in a.items() if v not in (None, [], {}) and k != 'type'}) if snap['player'] == seat else ''
        print(f"{i} R{state['round']} {'OWN' if snap['player'] == seat else 'other'} {before} -> {stock(after['state'])} {a['type']} {text[:170]}")
    snap = after
