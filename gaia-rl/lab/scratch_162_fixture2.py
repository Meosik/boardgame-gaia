"""Save states of lab 162 as tools/fixtures/keep_token_162.json.gz: 70 Nevlas' first move of R2 (for scratch_162_keep.py), 99 and 172 Nevlas with one token,
126 Nevlas before the Eclipse entry, 147 Bescods before the artifact.  Run with scratch_162_run.py (engine copy):  scratch_162_fixture2.py <game dir>"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

ROWS = (70, 99, 126, 147, 172)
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
target = ROOT/'tools'/'fixtures'/'keep_token_162.json.gz'
target.write_bytes(gzip.compress(json.dumps(out, separators=(',', ':')).encode(), mtime=0))
print('wrote', target, sorted(out))
