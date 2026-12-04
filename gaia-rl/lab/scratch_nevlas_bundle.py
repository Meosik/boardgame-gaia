"""E555: does the teacher pay a lab with the joint conversion?  Nevlas with the institute from the round-1 position of tools/fixtures/big_first_nevlas.json.gz,
one trading station added in place of a mine, 2 ore, 4 credits and 2 tokens in bowl III (1 ore and 1 credit short of a lab).
  scratch_nevlas_bundle.py <engine copy>"""
import gzip
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [sys.argv[1], str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import teacher_patches as tp  # noqa: E402
from current_actions.conservation import blocked  # noqa: E402
from gaia_rl import Environment  # noqa: E402
import four_factions.preparation as p  # noqa: E402

getattr(tp, next(n for n in dir(tp) if n.endswith('_bigfirst_order_idlecredit')))('test', bgg_openings=True, shared_factions=True)
state = json.loads(gzip.decompress((ROOT/'tools/fixtures/big_first_nevlas.json.gz').read_bytes()))['built']
me = next(i for i, q in enumerate(state['players']) if q['faction'] == 'Nevlas')
player = state['players'][me]
mine = next(s for s in player['structures'] if s['kind'] == 'Mine')
mine['kind'] = 'TradingStation'
for s in state['board']['hexes'][mine['hex']]['structures']:
    if s.get('owner') == me:
        s['kind'] = 'TradingStation'
player['resources'].update(ore=2, credits=4, qic=0)
player['resources']['power'].update(bowl1=2, bowl2=0, bowl3=2)
state['used_power_actions'] = [1, 2, 3, 4, 5, 6, 7]
env = Environment.from_state_json(json.dumps(state), 2000)
snap = json.loads(env.snapshot_json())
policies = p.Policies({}, cache=p.PolicyCache(), shared_factions=True)
scores = policies.rank(env, snap)
for i, c in enumerate(snap['candidates']):
    if c['action'].get('kind', '').startswith('Power'):
        print(c['action'], 'blocked' if blocked(scores[i]) else 'open', str(scores[i][1])[:90])
goal = p.Goal('lab', 'upgrade', mine['hex'], 'ResearchLab')
index = p.select_goal(env, snap, scores, goal, policies, math.inf)
print('the goal starts with', snap['candidates'][index]['action'])
env.step(snap['decision_id'], index)
snap = json.loads(env.snapshot_json())
q = snap['state']['players'][me]['resources']
print('then ore', q['ore'], 'credits', q['credits'], 'bowl III', q['power']['bowl3'])
index = p.select_goal(env, snap, policies.rank(env, snap), goal, policies, math.inf)
print('next', snap['candidates'][index]['action'])
