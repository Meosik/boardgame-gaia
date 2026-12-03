"""154 Firaks: gaia track, gaiaformers, every Gaia-related move, what was compared there, and the fate of -1,-1.
  scratch_154_firaks_gaia.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env = Environment(result['seed'], 2000)
seat = result['factions'].index('Firaks')
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    a = row['chosen']['action']
    snap = json.loads(env.snapshot_json())
    p = snap['state']['players'][seat]
    if i == 0:
        print('start', p['research_tracks'], 'formers', p['gaiaformers_total'])
    if row['seat'] == seat and ('Gaia' in json.dumps(a) or a.get('coord') == '-1,-1' or a.get('type') == 'EclipseResearchBoost'):
        print(f"row{i} R{row['round']} {json.dumps(a)} | selected {row['selected']} | gaia {p['research_tracks']['gaia']} formers {p['gaiaformers_total']} power {p['resources']['power']}")
        for c in row.get('compared') or []:
            if c.get('first') is not None:
                print('     ', c.get('goal'), c.get('value'), json.dumps(snap['candidates'][c['first']]['action'])[:90])
    env.step(row['decision_id'], row['index'])
st = json.loads(env.snapshot_json())['state']
print('final gaia', st['players'][seat]['research_tracks'], 'hex -1,-1', st['board']['hexes']['-1,-1'])
