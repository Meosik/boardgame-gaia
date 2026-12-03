"""155, read only: every charge decision of 2 or more VP (and the declined ones): the ranking's accept / decline scores now, and the parts of
the potential (lf_power_value, VP, the rest) for accept minus decline.
  scratch_155_charge_declined.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import teacher_patches as tp
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
getattr(tp, next(n for n in dir(tp) if n.endswith('_creditpaths_fednext')))(result['seed'], bgg_openings=True, shared_factions=True)
from four_factions.preparation import Policies, PolicyCache

env, facs = Environment(result['seed'], 2000), result['factions']
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    a = row['chosen']['action']
    if a['type'] == 'ChargePower':
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], row['seat']
        name, body = next(iter(st['phase'].items()))
        offer = next(q['max_power'] for q in body['queue'] if q['player'] == seat)
        w = st['players'][seat]['resources']['power']
        gain = min(offer, 2*w['bowl1']+w['bowl2'])
        if gain >= 3 or not a['accept']:
            rank = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            side = {}
            for j, c in enumerate(snap['candidates']):
                state = json.loads(env.fork(snap['decision_id'], j).snapshot_json())['state']
                p = state['players'][seat]
                b = p['resources']['power']
                side[c['action'].get('accept')] = (rank[j][0], tp.guide_potential(state, seat), tp.lf_power_value(state, p), p['vp'],
                                                   f"{b['bowl1']}/{b['bowl2']}/{b['bowl3']}", str(rank[j][1])[:60])
            y, n = side[True], side[False]
            print(f"row{i} R{st['round']} {facs[seat]} {name} offer {offer} {'accepted' if a['accept'] else 'DECLINED'} bowls {n[4]} -> {y[4]} "
                  f"rank {y[0]:.2f} / {n[0]:.2f} | accept-decline: potential {y[1]-n[1]:+.2f} = power {y[2]-n[2]:+.2f} vp {y[3]-n[3]:+d} rest {y[1]-n[1]-(y[2]-n[2])-(y[3]-n[3]):+.2f} | {y[5]}")
    env.step(row['decision_id'], row['index'])
