"""192e Ambas R1-R3: every decision with bowl3 before/after; tile choices legal at step 46; PA4 legal when."""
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
fac = res['factions']
env = Environment(res['seed'], 2000)
for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    snap = json.loads(env.snapshot_json())
    p = snap['state']['players'][r['seat']]
    a = (r.get('chosen') or {}).get('action') or {}
    if fac[r['seat']] == 'Ambas' and 1 <= r['round'] <= 5 and a.get('type') != 'ChargePower':
        cands = [c.get('action', {}) for c in snap['candidates']]
        pa = sorted({c.get('id') for c in cands if c.get('type') == 'PowerAction'})
        tiles = sorted({str((c.get('tech_tile_choice') or {}).get('tile')) for c in cands if c.get('tech_tile_choice')})
        pw = p['resources']['power']
        print(f"R{r['round']} s{r['step']} c{p['resources']['credits']} o{p['resources']['ore']} pw{pw['bowl1']}/{pw['bowl2']}/{pw['bowl3']}"
              f" PA{pa} tiles{tiles if tiles else ''} -> {json.dumps(a)[:110]}")
        if r['step'] == 46:
            print('   blocked', {k[:60]: v for k, v in (r.get('blocked_reasons') or {}).items()})
    env.step(r['decision_id'], r['index'])
