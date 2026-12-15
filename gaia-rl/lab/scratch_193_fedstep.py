"""193: at one step, list the legal FormFederation candidates (buildings, satellites, power) and the chosen one; then the
seat's later building moves. Args: game dir, step."""
import gzip
import json
import os
import sys

RUN = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-193-fedroom-183seeds-r3'
os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path.insert(0, RUN + '-engine')
from gaia_rl import Environment  # noqa: E402

game, target = sys.argv[1], int(sys.argv[2])
result = json.loads(open(os.path.join(game, 'result.json')).read())
rows = [json.loads(l) for l in gzip.open(os.path.join(game, 'decisions.jsonl.gz'), 'rt')]
env = Environment(result['seed'], 2000)
seat = rows[target]['seat']
for step, row in enumerate(rows):
    if step == target:
        snap = json.loads(env.snapshot_json())
        p = snap['state']['players'][seat]
        print('structures', [(s['hex'], s.get('kind') or s.get('building') or {k: v for k, v in s.items() if k != 'hex'}) for s in p['structures']])
        for i, c in enumerate(snap['candidates']):
            a = c['action']
            if a.get('type') == 'FormFederation':
                print('*' if i == row['index'] else ' ', i, 'bld', a['hexes'], 'sat', a.get('satellite_hexes'),
                      {k: v for k, v in a.items() if k not in ('type', 'hexes', 'satellite_hexes')})
    if step > target and row['seat'] == seat:
        a = row['chosen']['action']
        if a.get('coord'):
            print('later', step, 'R%d' % row['round'], a)
    env.step(row['decision_id'], row['index'])
