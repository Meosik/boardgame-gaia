"""E604: from a dumped state just after a seat's first federation (scratch_pre_fed.py ... <dump>), the cheapest second federations:
new mines on free usable planets near the seat's unfederated buildings (at most MINES), then upgrades to trading stations (at most UPS), 15 more tokens so that
the engine lists every route; for every federation the engine offers that uses all the added buildings: cost, satellites, buildings.
A calculation on one state: the moves take turns and rounds, opponents do not move, range and costs are priced from the state.
  scratch_second_fed.py <state.json> <faction>"""
import copy
import itertools
import json
import multiprocessing
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import fed_plan  # noqa: E402
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402

MINES, UPS, NEAR = 3, 4, 3
state = json.loads(Path(sys.argv[1]).read_text())
seat = next(i for i, p in enumerate(state['players']) if p['faction'] == sys.argv[2])
player, board = state['players'][seat], state['board']['hexes']
fed = set(player['federated_hexes'])
own = {str(s['hex']): fed_plan.kind_name(s['kind']) for s in player['structures']}
outside = {h: k for h, k in own.items() if h not in fed}
touch = fed | {str(n) for h in fed for n in tp._hex_neighbors(h)}
free = sorted(h for h, c in board.items() if c.get('planet') and c['planet'].get('owner') is None and not c['structures'] and h not in touch
              and tp._fed_plan_usable(state, player, c['planet']) and any(tp._hex_distance(h, o) <= NEAR for o in outside))
r = player['resources']
print(f"{sys.argv[2]} round {state['round']}: ore {r['ore']} credits {r['credits']} qic {r['qic']}, outside the federation {outside}, free planets near {len(free)} {free}")


def station_cost(h):
    near = any(tp._hex_distance(h, s['hex']) <= 2 for p in state['players'] if p is not player for s in p['structures'])
    return {'ore': 2, 'credits': 3 if near else 6}


def ask(choice):
    mines, ups = choice
    s = copy.deepcopy(state)
    p = s['players'][seat]
    sample = next(x for x in p['structures'] if fed_plan.kind_name(x['kind']) == 'Mine')
    where = str(sample['hex'])
    cell_sample = next(x for x in s['board']['hexes'][where]['structures'] if x['owner'] == p['player_id'] and fed_plan.kind_name(x['kind']) == 'Mine')
    for h in mines:
        p['structures'].append({**copy.deepcopy(sample), 'hex': h})
        s['board']['hexes'][h]['structures'].append({**copy.deepcopy(cell_sample), **({'hex': h} if 'hex' in cell_sample else {})})
        s['board']['hexes'][h]['planet']['owner'] = s['board']['hexes'][where]['planet']['owner']
    for x in [x for x in p['structures'] if str(x['hex']) in ups]+[x for h in ups for x in s['board']['hexes'][h]['structures'] if x['owner'] == p['player_id']]:
        x['kind'] = 'TradingStation'
    p['resources']['power']['bowl1'] += 15
    p['passed'] = False
    cost = {'ore': 0, 'credits': 0, 'qic': 0}
    for c in [tp._mine_cost(state, player, h) for h in mines]+[station_cost(h) for h in ups]:
        for k in cost:
            cost[k] += c.get(k, 0)
    out = []
    try:
        snap = json.loads(Environment.from_state_json(json.dumps(s), 2000).snapshot_json())
    except Exception as e:      # noqa: BLE001
        return [{'error': str(e)[:80]}]
    if snap['player'] != seat:
        return [{'error': f"not the seat's turn ({snap['player']})"}]
    for c in snap['candidates']:
        a = c['action']
        if a['type'] == 'FormFederation' and set(mines) | set(ups) <= {str(h) for h in a['hexes']}:
            out.append({'moves': len(mines)+len(ups), 'cost': cost, 'sats': len(a['satellite_hexes']), 'hexes': sorted(map(str, a['hexes'])), 'mines': mines, 'ups': ups})
    return out


choices = []
for n in range(MINES+1):
    for mines in itertools.combinations(free, n):
        able = sorted([h for h, k in outside.items() if k == 'Mine']+list(mines))
        for m in range(UPS+1):
            choices += [(mines, ups) for ups in itertools.combinations(able, m)]
with multiprocessing.get_context('fork').Pool(min(8, os.cpu_count())) as pool:
    found = [x for got in pool.map(ask, choices, chunksize=8) for x in got]
errors = [x for x in found if 'error' in x]
found = [x for x in found if 'error' not in x]
print(f'  asked {len(choices)} positions, federations {len(found)}, errors {len(errors)} {errors[:1]}')
for n in range(MINES+UPS+1):
    here = [x for x in found if x['moves'] == n]
    if here:
        best = min(here, key=lambda y: (y['cost']['qic'], y['cost']['ore']*3+y['cost']['credits'], y['sats']))
        print(f"  {n} moves: {len(here)} federations; cheapest {best['cost']} satellites {best['sats']}, mines {list(best['mines'])}, stations {list(best['ups'])}, federation {best['hexes']}")
