"""E575: a first federation that cut its line of planets (E574): the other first federations the same line could have given at that moment.
From the position just before the declaration: at most 3 more moves (mines on free usable planets of the line, mine -> trading station), with 15 more tokens so that the
engine lists every route; for every federation it offers: extra moves and cost, satellites, and the planets of the line that stay, in pieces (planets only, at most 2 apart;
what the federation uses or touches is gone), as in scratch_range_line.py.
A calculation on the record: the extra moves take turns, opponents do not move, range is priced from the buildings standing now.
Run with scratch_162_run.py (161, 162) or scratch_163_run.py (163).   scratch_line_end.py <run dir> <faction>"""
import copy
import gzip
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

MOVES = 3
run, who = Path(sys.argv[1]), sys.argv[2]
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
seat = result['factions'].index(who)
env = Environment(result['seed'], 2000)
snap = json.loads(env.snapshot_json())
for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt'):
    row = json.loads(line)
    played = snap['candidates'][row['index']]['action']
    if snap['player'] == seat and played['type'] == 'FormFederation':
        break
    env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
state = snap['state']
player, board = state['players'][seat], state['board']['hexes']
kinds = {str(s['hex']): fed_plan.kind_name(s['kind']) for s in player['structures']}
free = {h for h, c in board.items() if c.get('planet') and c['planet'].get('owner') is None and not c['structures'] and tp._fed_plan_usable(state, player, c['planet'])}


def pieces(hexes):
    left, out = set(hexes), []
    while left:
        todo, part = [left.pop()], []
        while todo:
            h = todo.pop()
            part.append(h)
            near = {x for x in left if tp._hex_distance(h, x) <= 2}
            left -= near
            todo += near
        out.append(sorted(part))
    return sorted(out, key=lambda x: (-len(x), x))


def rest(hexes, satellites):
    fed = {str(h) for h in (*hexes, *satellites)}
    gone = fed | {str(n) for h in fed for n in tp._hex_neighbors(h)}
    return pieces([h for h in line if h not in gone])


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
    cost = {'ore': 0, 'credits': 0, 'qic': 0}
    for c in [tp._mine_cost(state, player, h) for h in mines]+[station_cost(h) for h in ups]:
        for k in cost:
            cost[k] += c.get(k, 0)
    out = []
    for c in json.loads(Environment.from_state_json(json.dumps(s), 2000).snapshot_json())['candidates']:
        a = c['action']
        # an extra move that the federation does not use is no price of it
        if a['type'] == 'FormFederation' and set(mines) | set(ups) <= {str(h) for h in a['hexes']}:
            left = rest(a['hexes'], a['satellite_hexes'])
            out.append({'moves': len(mines)+len(ups), 'cost': cost, 'sats': len(a['satellite_hexes']), 'left': [len(x) for x in left],
                        'own': [sum(h in kinds for h in x) for x in left], 'hexes': sorted(map(str, a['hexes'])), 'mines': mines, 'ups': ups})
    return out


# The line that was cut: the one left in more than one piece.
for line in pieces({h for h in {*kinds, *free} if board[h].get('planet')}):
    if len(rest(played['hexes'], played['satellite_hexes'])) > 1:
        break
else:
    sys.exit('no line is cut')
w, r = player['resources']['power'], player['resources']
held = w['bowl1']+w['bowl2']+w['bowl3']
real = rest(played['hexes'], played['satellite_hexes'])
print(f"{who} {run.name[4:7]} row {row.get('decision_id')} R{state['round']}: line of {len(line)} {[(h, kinds.get(h, 'free')) for h in line]}, stock ore {r['ore']} credits {r['credits']} qic {r['qic']}, tokens {held}")
print(f"  played: {[(h, kinds.get(str(h))) for h in played['hexes']]} satellites {len(played['satellite_hexes'])}, left {[len(x) for x in real]}")
choices = []
for n in range(MOVES+1):
    for mines in itertools.combinations(sorted(free & set(line)), n):
        able = sorted([h for h, k in kinds.items() if k == 'Mine']+list(mines))
        for m in range(MOVES-n+1):
            choices += [(mines, ups) for ups in itertools.combinations(able, m)]
with multiprocessing.get_context('fork').Pool(min(8, os.cpu_count())) as pool:
    found = [x for got in pool.map(ask, choices, chunksize=8) for x in got]
print(f'  asked {len(choices)} positions, federations offered {len(found)}')
for n in range(MOVES+1):
    here = [x for x in found if x['moves'] == n]
    print(f"  {n} more moves: {len(here)} federations, {sum((x['left'] or [0])[0] > len(real[0]) for x in here)} leave a larger piece than played")
    here.sort(key=lambda x: (-(x['left'] or [0])[0], x['sats'], x['cost']['qic'], x['cost']['ore']*3+x['cost']['credits']))
    shown = []
    for x in here:     # for every size of the largest piece the fewest satellites, and the cheapest one
        size = (x['left'] or [0])[0]
        if size >= len(real[0]) and size not in shown and len(shown) < 3:
            shown.append(size)
            cheap = min((y for y in here if (y['left'] or [0])[0] == size), key=lambda y: (y['cost']['qic'], y['cost']['ore']*3+y['cost']['credits'], y['sats']))
            for name, y in (('fewest satellites', x), ('cheapest', cheap)):
                print(f"    largest piece {size}, {name}: left {y['left']} (own {y['own']}), satellites {y['sats']}, cost {y['cost']}, mines {list(y['mines'])}, stations {list(y['ups'])}, federation {y['hexes']}")
