"""192e/192f: final scoring tiles + end state per seat, and structures at the start of R4 (federation timing)."""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
from gaia_rl import Environment

for name in sys.argv[1:] or ['lab-192e-formedmine-all-seed2-one-game', 'lab-192f-creditfix-seed2-one-game']:
    g = sorted((Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs') / name).glob('pair-*/game-*'))[0]
    res = json.loads((g / 'result.json').read_text())
    fac = res['factions']
    env = Environment(res['seed'], 2000)
    shown = False
    print(name)
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        r = json.loads(line)
        if r['round'] == 4 and not shown:
            s = json.loads(env.snapshot_json())['state']
            for i, p in enumerate(s['players']):
                print('  R4start', fac[i], json.dumps(p['structures'])[:400])
            shown = True
        env.step(r['decision_id'], r['index'])
    s = json.loads(env.snapshot_json())['state']
    keys = [k for k in s if any(w in k.lower() for w in ('final', 'goal', 'scoring'))]
    for k in keys:
        print('  key', k, json.dumps(s[k])[:300])
    for i, p in enumerate(s['players']):
        print('  end', fac[i], 'vp', p['vp'], 'tracks', p['research_tracks'], 'feds', len(p.get('federation_tokens') or []))
