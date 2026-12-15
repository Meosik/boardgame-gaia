"""192e/192d: planet type of every Build coord (ProtoPlanet check) and of 0,4."""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
from gaia_rl import Environment

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
for name in ('lab-192d-cap15-p4-seed2-one-game', 'lab-192e-formedmine-all-seed2-one-game'):
    g = sorted((RUNS / name).glob('pair-*/game-*'))[0]
    res = json.loads((g / 'result.json').read_text())
    state = json.loads(Environment(res['seed'], 2000).snapshot_json())['state']
    if name.startswith('lab-192d'):
        print('state keys', list(state.keys())[:30])
    mp = state.get('board') or {}
    if name.startswith('lab-192d'):
        print('board keys', list(mp.keys())[:10] if isinstance(mp, dict) else type(mp), str(mp)[:300])
    hexes = mp.get('hexes') if isinstance(mp, dict) else mp
    types = {}
    types = {k: json.dumps(v) for k, v in hexes.items()}
    if name.startswith('lab-192d'):
        print('hex 0,4', types.get('0,4'))
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        r = json.loads(line)
        a = (r.get('chosen') or {}).get('action') or {}
        if a.get('coord') and 'Proto' in str(types.get(a['coord'])):
            print(name[4:8], 'proto', r['step'], r['round'], res['factions'][r['seat']], a)
