"""Save the states of lab 163 rows 23 and 36 (Nevlas, the 2-ore action open / gone) as tools/fixtures/pi_now_163.json.gz.
Run with scratch_163_run.py (engine copy):  scratch_163_fixture.py <game dir>"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

ROWS = (23, 36)
game = Path(sys.argv[1])
env, out = Environment(json.loads((game/'result.json').read_text())['seed'], 2000), {}
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    if i in ROWS:
        out[str(i)] = json.loads(env.snapshot_json())['state']
    if i >= max(ROWS):
        break
    env.step(row['decision_id'], row['index'])
target = ROOT/'tools'/'fixtures'/'pi_now_163.json.gz'
target.write_bytes(gzip.compress(json.dumps(out, separators=(',', ':')).encode(), mtime=0))
print('wrote', target, sorted(out))
