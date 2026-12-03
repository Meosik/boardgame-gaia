"""154: every first federation - tokens by bowl before / after, satellites, reward; where the state keeps the federation supply.
  scratch_154_fedtoken_peek.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env = Environment(result['seed'], 2000)
seen = set()
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    a = row['chosen']['action']
    if a.get('type') == 'FormFederation' and row['seat'] not in seen:
        seen.add(row['seat'])
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap['player']
        if len(seen) == 1:
            print('state keys', sorted(st))
            for k, v in st.items():
                if 'feder' in k.lower():
                    print('  ', k, json.dumps(v)[:500])
            for k, v in st['research_board'].items():
                if 'feder' in k.lower():
                    print('   research_board', k, json.dumps(v)[:500])
            print('resources', json.dumps(st['players'][seat]['resources']))
        gains = {}
        for j, c in enumerate(snap['candidates']):
            b = c['action']
            if b.get('type') == 'FormFederation' and b['satellite_hexes'] == a['satellite_hexes']:
                after = json.loads(env.preview_state_json(snap['decision_id'], j))['players'][seat]['resources']['power']
                gains[json.dumps(b['token'])] = after
        print(f"row{i} {result['factions'][seat]} R{row['round']} satellites {len(a['satellite_hexes'])} token {json.dumps(a['token'])} before {json.dumps(st['players'][seat]['resources']['power'])}")
        for t, g in gains.items():
            print('    ', t, json.dumps(g))
    env.step(row['decision_id'], row['index'])
