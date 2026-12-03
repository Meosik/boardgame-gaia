"""155, read only: around the burns after the first federation - the charge decisions of the seat in the same round (offer, VP, bowls before and
after), the bowls around its 4-charge tile, and the bowls after each burn.
  scratch_155_burn_context.py <game dir>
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
env, facs = Environment(result['seed'], 2000), result['factions']


def look(state, seat):
    p = state['players'][seat]
    w = p['resources']['power']
    return f"{w['bowl1']}/{w['bowl2']}/{w['bowl3']} gaia {w.get('gaia_forming')}+{w.get('gaia_bowl')} vp {p['vp']}"


for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    st, seat, a = snap['state'], row['seat'], row['chosen']['action']
    env.step(row['decision_id'], row['index'])
    if i >= 100 and st['round'] < 6 and (a['type'] == 'ChargePower' or a.get('kind') == 'BurnPower' or (a['type'] == 'TechTileSpecialAction')) \
            and facs[seat] in ('Firaks', 'Itars'):
        after = json.loads(env.snapshot_json())['state']
        print(i, f"R{st['round']}", facs[seat], look(st, seat), '->', look(after, seat), json.dumps(a)[:90],
              json.dumps(st['phase'])[:230] if a['type'] == 'ChargePower' else '')
