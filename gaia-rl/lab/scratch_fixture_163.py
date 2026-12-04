"""Write tools/fixtures/fed_queue_163_baltaks.json.gz: the state of lab 163 at row 75 (BalTaks, round 2).  Run with scratch_163_run.py."""
import gzip
import json
from pathlib import Path

from gaia_rl import Environment

file = next(iter(sorted((Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-163-nevlas-qicore-one-game').glob('**/result.json'))))
env = Environment(json.loads(file.read_text())['seed'], 2000)
for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
    if i == 75:
        break
    row = json.loads(line)
    env.step(row['decision_id'], row['index'])
state = json.loads(env.snapshot_json())['state']
state['event_log'] = []
out = Path(__file__).resolve().parents[1]/'tools/fixtures/fed_queue_163_baltaks.json.gz'
out.write_bytes(gzip.compress(json.dumps(state).encode(), mtime=0))
print(out, out.stat().st_size)
