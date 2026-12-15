"""192e: replay to step 261 and print Xenos research levels (proto_tf check)."""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
from gaia_rl import Environment

g = sorted(Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192e-formedmine-all-seed2-one-game').glob('pair-*/game-*'))[0]
res = json.loads((g / 'result.json').read_text())
env = Environment(res['seed'], 2000)
for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    if r['step'] == 261:
        p = json.loads(env.snapshot_json())['state']['players'][r['seat']]
        print({k: v for k, v in p.items() if 'research' in k.lower() or 'terraform' in k.lower()})
        break
    env.step(r['decision_id'], r['index'])
