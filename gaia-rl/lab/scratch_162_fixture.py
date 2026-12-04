"""Save the states of lab 162 rows 15 and 43 (Nevlas) as tools/fixtures/big_first_162.json.gz ({"15": state, "43": state}).
Run with scratch_162_run.py (engine copy):  scratch_162_fixture.py <game dir>"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment  # noqa: E402

ROWS = (15, 43)
game = Path(sys.argv[1])
env = Environment(json.loads((game/'result.json').read_text())['seed'], 2000)
out = {}
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    if i in ROWS:
        out[str(i)] = json.loads(env.snapshot_json())['state']
    if i >= max(ROWS):
        break
    env.step(row['decision_id'], row['index'])
target = ROOT/'tools'/'fixtures'/'big_first_162.json.gz'
target.write_bytes(gzip.compress(json.dumps(out, separators=(',', ':')).encode(), mtime=0))
print('wrote', target, sorted(out))
