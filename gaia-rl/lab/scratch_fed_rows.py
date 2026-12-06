"""E604: every federation a seat formed in a lab game: decision, round, buildings, satellites, resources just before.   scratch_fed_rows.py <run dir> <faction>"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

run, who = Path(sys.argv[1]), sys.argv[2]
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
seat = result['factions'].index(who)
env = Environment(result['seed'], 5000)
snap = json.loads(env.snapshot_json())
for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    a = snap['candidates'][row['index']]['action']
    if snap['player'] == seat and a['type'] == 'FormFederation':
        st = snap['state']
        r = st['players'][seat]['resources']
        print(i, 'R', st['round'], 'buildings', sorted(a['hexes']), 'satellites', len(a['satellite_hexes']), 'token', a['token'], 'ore', r['ore'], 'credits', r['credits'])
    env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
p = snap['state']['players'][seat]
print('end: structures', sorted((str(s['hex']), s['kind']) for s in p['structures']))
