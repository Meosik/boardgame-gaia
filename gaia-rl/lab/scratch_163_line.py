"""E576: game 163 BalTaks, round 2: the first federation with a trading station on -4,0 instead of the mine on -7,0 (E575), played with the engine from the
seat's own turn at row 75 (opponents do not move; a main move of ours per recorded own turn 75, 79, 83, 87, 93).
Then for the recorded and the other position after the first federation: the cheapest second federation = at most 4 planets (own outside ones and free usable ones),
mines / trading stations / one institute, 7 power, and the satellites that join them; the prices are static (range from the buildings standing then).
Run with scratch_163_run.py.   scratch_163_line.py"""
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
import fed_queue  # noqa: E402
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402

run = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-163-nevlas-qicore-one-game'
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
seat = result['factions'].index('BalTaks')
env = Environment(result['seed'], 2000)
snap = json.loads(env.snapshot_json())
taken, feds = [], []
for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    a = snap['candidates'][row['index']]['action']
    if i == 75:
        start = snap
    if 'PowerAction' == a['type'] and snap['state']['round'] == 2:
        taken.append((i, snap['player'] == seat, a['id']))
    if a['type'] == 'FormFederation' and snap['player'] == seat:
        feds.append((i, snap['state']['round']))
    if snap['player'] != seat and a.get('coord') and tp._hex_distance(a['coord'], '-4,0') <= 2 and snap['state']['round'] <= 2:
        print(f"  another seat within 2 of -4,0: row {i} R{snap['state']['round']} {a['type']} {a['coord']}")
    env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
    if i == 93:
        recorded = snap['state']
print('power actions of round 2 (row, ours, id):', taken, '| federations of the seat (row, round):', feds)


def stock(state):
    r = state['players'][seat]['resources']
    w = r['power']
    return f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} p{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"


def play(snap, wanted):
    """Play the first candidate that has all of `wanted`; stop when the engine does not offer it."""
    env = Environment.from_state_json(json.dumps(snap['state']), 2000)
    snap = json.loads(env.snapshot_json())
    for i, c in enumerate(snap['candidates']):
        a = c['action']
        if all((sorted(a.get(k) or ()) == sorted(v) if k == 'hexes' else a.get(k) == v) for k, v in wanted.items()):
            if a['type'] == 'FormFederation' and len(a['satellite_hexes']) > min(len(x['action']['satellite_hexes']) for x in snap['candidates'] if x['action']['type'] == 'FormFederation' and sorted(x['action']['hexes']) == sorted(a['hexes'])):
                continue
            if a['type'] == 'FormFederation' and (a['token'].get('source') != 'Supply' or any(tp._hex_distance(h, '-7,0') <= 1 for h in a['satellite_hexes'])):
                continue        # the satellites must not touch the mine that stays for the next federation
            after = fed_queue.after(env, snap, i)[1]
            print(f"    {a['type']} {({k: v for k, v in a.items() if k != 'type' and v not in (None, [], {})})}: {stock(snap['state'])} -> {stock(after['state'])}")
            return after
    print('    NOT LEGAL:', wanted, stock(snap['state']), 'offered of that type:', sorted({json.dumps(c['action'])[:150] for c in snap['candidates'] if c['action']['type'] == wanted['type']})[:6])
    return None


lines = {
    'ore action, academy credits, no Gaia formation': [
        {'type': 'PowerAction', 'id': 3}, {'type': 'FreeAction', 'kind': 'GaiaformerToQic'}, {'type': 'RoundBoosterTerraformBuild', 'coord': '-4,0'},
        {'type': 'AcademyQicAction'}, {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': 2},
        {'type': 'Upgrade', 'coord': '-4,0', 'to': 'TradingStation'}, {'type': 'FormFederation', 'hexes': ['-9,2', '-6,1', '-4,0']}],
}
other = None
for name, moves in lines.items():
    print(' ', name)
    at = start
    for m in moves:
        at = play(at, m)
        if at is None:
            break
    else:
        other = at['state']


def second(state):
    """Best second federations: (moves, ore, credits, qic, satellites, planets)."""
    p, board = state['players'][seat], state['board']['hexes']
    fed = {str(h) for h in p['federated_hexes']}
    touch = fed | {str(n) for h in fed for n in tp._hex_neighbors(h)}
    kinds = {str(s['hex']): fed_plan.kind_name(s['kind']) for s in p['structures'] if str(s['hex']) not in touch}
    free = [h for h, c in board.items() if c.get('planet') and c['planet'].get('owner') is None and not c['structures'] and h not in touch and tp._fed_plan_usable(state, p, c['planet'])]
    ships = {str(c) for c in (board and state['board'].get('spaceship_tiles') or {}).values()}
    spaces = {h for h, c in board.items() if not c.get('planet') and not c['structures'] and h not in touch and h not in ships}
    near = {h: any(tp._hex_distance(h, s['hex']) <= 2 for q in state['players'] if q is not p for s in q['structures']) for h in [*free, *kinds]}
    mine = {h: tp._mine_cost(state, p, h) for h in free}
    return p, kinds, free, spaces, near, mine


def price(args):
    chosen, (p, kinds, free, spaces, near, mine) = args
    power = {'Mine': 1, 'TradingStation': 2, 'PlanetaryInstitute': 3}
    best = None
    sats = fed_plan.solve({h: 1 for h in chosen}, spaces, len(chosen), 12)
    if not sats['ready']:
        return None
    for shape in itertools.product(('Mine', 'TradingStation', 'PlanetaryInstitute'), repeat=len(chosen)):
        if sum(power[k] for k in shape) != 7 or shape.count('PlanetaryInstitute') > 1 or any(power[k] < power.get(kinds.get(h), 0) for h, k in zip(chosen, shape)):
            continue
        ore = credits = qic = moves = 0
        for h, k in zip(chosen, shape):
            level = power.get(kinds.get(h), 0)
            if not level:
                moves, ore, credits, qic, level = moves+1, ore+mine[h].get('ore', 0), credits+mine[h].get('credits', 0), qic+mine[h].get('qic', 0), 1
            if level == 1 and power[k] > 1:
                moves, ore, credits, level = moves+1, ore+2, credits+(3 if near[h] else 6), 2
            if level == 2 and power[k] > 2:
                moves, ore, credits = moves+1, ore+4, credits+6
        value = (moves, ore*3+credits+qic*4+sats['sats']*2, ore, credits, qic, sats['sats'], list(zip(chosen, shape)))
        best = value if best is None or value[:2] < best[:2] else best
    return best


for name, state in (('recorded', recorded), ('other', other)):
    if state is None:
        continue
    facts = second(state)
    kinds, free = facts[1], facts[2]
    groups = []
    for n in (3, 4):
        for chosen in itertools.combinations(sorted([*kinds, *free]), n):
            linked, todo = {chosen[0]}, [chosen[0]]
            while todo:
                h = todo.pop()
                new = {x for x in chosen if x not in linked and tp._hex_distance(h, x) <= 4}
                linked |= new
                todo += new
            if len(linked) == n:
                groups.append(chosen)
    with multiprocessing.get_context('fork').Pool(min(8, os.cpu_count())) as pool:
        found = [x for x in pool.map(price, [(g, facts) for g in groups], chunksize=50) if x]
    print(f'  {name}: stock {stock(state)}, buildings outside {kinds}, free usable planets {len(free)}, groups priced {len(groups)}')
    for value in sorted(found, key=lambda v: v[1])[:2]+sorted(found, key=lambda v: v[:2])[:2]:
        print(f'    {value[0]} moves, ore {value[2]} credits {value[3]} qic {value[4]}, satellites {value[5]}: {value[6]}')
