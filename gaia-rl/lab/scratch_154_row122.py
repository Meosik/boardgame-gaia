"""154 Firaks row122 (round 3, pass): the free action that leads with fed_reach, and what one federation could hold after it.
Also row100: what the fed_seed move -4,0 and the cheaper ones reach.   scratch_154_row122.py <game dir>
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
from current_actions.conservation import blocked

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
getattr(tp, next(n for n in dir(tp) if n.endswith('_fedseed_fedreach_formtokens')))(result['seed'], bgg_openings=True, shared_factions=True)
from four_factions.preparation import Policies, PolicyCache
env = Environment(result['seed'], 2000)


def reach(st, seat):
    p = st['players'][seat]
    return tp._fed_reach(st, p, {str(s['hex']): tp._fed_power(p, s) for s in p['structures'] if tp._structure_power(s)})


for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    if i in (100, 122):
        snap = json.loads(env.snapshot_json())
        seat = snap['player']
        print(f'row{i} now (power, satellites, limit)', reach(snap['state'], seat))
        for on in (False, True):
            tp._guide['fed_reach'] = on
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            live = sorted((j for j in range(len(scores)) if not blocked(scores[j])), key=lambda j: -scores[j][0])
            print('  fed_reach', on, [(json.dumps(snap['candidates'][j]['action'])[:90], round(scores[j][0], 2)) for j in live[:3]])
        for j, c in enumerate(snap['candidates']):
            a = c['action']
            if not blocked(scores[j]) and (a.get('type') in ('RoundBoosterTerraformBuild', 'Upgrade', 'FreeAction')):
                after = json.loads(env.preview_state_json(snap['decision_id'], j))
                print('   ', json.dumps(a)[:100], reach(after, seat), round(scores[j][0], 2))
    if i == 122:
        break
    env.step(row['decision_id'], row['index'])
