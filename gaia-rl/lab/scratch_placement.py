"""E573: one seat, every new building after its first federation: cost, inside or outside a federation, and the legal sites outside at that decision with their cost;
for a building that joined a federation also every later own turn, with that building taken back and its cost refunded (the building delayed).
Then the replacement: those buildings moved (kind as later upgraded) to the outside site, the rest of the log unchanged, and the engine asked at every own turn
after the seat's last federation whether one more federation is legal (no turn left out).  Last, two moved buildings paid together, at any turn and any cost of either.
Sites taken by somebody at the end are left out.
A calculation on the recorded game, not a line played on: charges, opponents and own later moves stay as they were.
Run with scratch_162_run.py (161, 162) or scratch_163_run.py (163).   scratch_placement.py <run dir> <faction>"""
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

GOODS = ('ore', 'credits', 'qic')
run, who = Path(sys.argv[1]), sys.argv[2]
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
seat = result['factions'].index(who)
log = [json.loads(line) for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt')]


def kinds(state):
    return {s['hex']: s for s in state['players'][seat]['structures']}


def inside(state):
    return set(state['players'][seat].get('federated_hexes') or ())


def paid(before, after):
    a, b = before['players'][seat]['resources'], after['players'][seat]['resources']
    return {k: a[k]-b[k] for k in GOODS if a[k] != b[k]}


def worth(cost):
    return cost.get('ore', 0)*3+cost.get('credits', 0)+cost.get('qic', 0)*4      # only to order sites (power costs of the free actions)


def below(a, b):
    return all(a.get(k, 0) <= b.get(k, 0) for k in GOODS)


def sites(env, snap, skip=()):
    """{site: [(cost, (structure, hex record), move type), ...]} of the legal moves that add a building outside every federation;
    per site every cost that no other one beats, the cheapest first."""
    state, found = snap['state'], {}
    old = kinds(state)
    for i, c in enumerate(snap['candidates']):
        a = c['action']
        target = (a.get('tech_tile_choice') or {}).get('bonus_build_coord') or a.get('coord')
        if not target or target in old or target in skip or a['type'] == 'PlaceLostPlanet':
            continue
        after = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']
        for h in set(kinds(after))-set(old)-set(skip):
            if h not in inside(after):
                cost, ways = paid(state, after), found.setdefault(h, [])
                if not any(below(w[0], cost) for w in ways):
                    ways[:] = [w for w in ways if not below(cost, w[0])]+[(cost, (kinds(after)[h], after['board']['hexes'][h]), a['type'])]
    for ways in found.values():
        ways.sort(key=lambda w: worth(w[0]))
    return found


def sites_of(state, skip=()):
    env = Environment.from_state_json(json.dumps(state), 2000)
    return sites(env, json.loads(env.snapshot_json()), skip)


def show(found):
    best = sorted(found.items(), key=lambda kv: worth(kv[1][0][0]))[:4]
    return f"{len(found)} sites outside"+(': '+', '.join(f'{h} {v[0][0]} {v[0][2]}' for h, v in best) if best else '')


def without(state, h):
    """Take the seat's building at h off the board, out of both records of it (the player's list and the hex)."""
    p, cell = state['players'][seat], state['board']['hexes'][h]
    p['structures'] = [s for s in p['structures'] if s['hex'] != h]
    p['federated_hexes'] = [x for x in p['federated_hexes'] if x != h]
    cell['structures'] = [s for s in cell['structures'] if s['owner'] != p['player_id'] or fed_plan.kind_name(s['kind']) == 'Satellite']
    if cell.get('planet'):
        cell['planet']['owner'] = None


def cleared(state, entries):
    """The position without those buildings, their cost given back."""
    out = copy.deepcopy(state)
    for e in entries:
        without(out, e['hex'])
        for k, v in e['cost'].items():
            out['players'][seat]['resources'][k] += v
    return out


def edited(state, moves):
    """The position with the buildings moved; what they cost is not looked at here (see together)."""
    out = cleared(state, [m[0] for m in moves])
    p = out['players'][seat]
    for entry, h, made, _ in moves:
        kind = kinds(state)[entry['hex']]['kind']       # as upgraded by then
        p['structures'].append({**made[0], 'kind': kind})
        cell = out['board']['hexes'][h] = copy.deepcopy(made[1])
        for x in cell['structures']:
            if x['owner'] == p['player_id'] and fed_plan.kind_name(x['kind']) != 'Satellite':
                x['kind'] = kind
    return out


def outside_power(state):
    p = state['players'][seat]
    return sum(fed_plan.hex_power(state, p, h, False) for h in state['board']['hexes'] if h not in inside(state))


def tokens(state):
    w = state['players'][seat]['resources']['power']
    return w['bowl1']+w['bowl2']+w['bowl3']


def formed(state):
    """Fewest satellites of a federation the engine offers; None without one."""
    snap = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())
    return min((len(c['action']['satellite_hexes']) for c in snap['candidates'] if c['action']['type'] == 'FormFederation'), default=None)


def ask(moves):
    """([(row, round, fewest satellites, tokens held)] with one more federation legal, turns asked): every own turn after the first turn of the sites and the last federation."""
    first = max(m[3] for m in moves)
    turns = [(i, state) for i, state, f in states if i > first and f == feds]
    got = [(i, state['round'], formed(edited(state, moves)), tokens(state)) for i, state in turns]
    return [g for g in got if g[2] is not None], len(turns)


def together(moves, turns):
    """The least shortage when both moved buildings are paid, over both orders, every turn and every cost of either:
    with the recorded moves kept up to the federation, and with the whole log kept."""
    best = {}
    for a, b in (moves, moves[::-1]):
        both, firsts = (a[0], b[0]), []
        for i, state, f in states:
            if i <= a[0]['row']:
                continue
            base = [e for e in both if e['row'] < i]
            every = set(state['board']['hexes'])
            if firsts and i > b[0]['row'] and any(t[0] > i for t in turns):
                there = cleared(state, base)
                there['players'][seat]['structures'].append(copy.deepcopy(a[2][0]))
                there['board']['hexes'][a[1]] = copy.deepcopy(a[2][1])
                for second in sites_of(there, every-{b[1]}).get(b[1], []):
                    for ra, one in firsts:
                        if not any(main[t] for t in main if ra <= t < i):       # the same turn
                            continue
                        for label, until in (('to the federation', min(t[0] for t in turns if t[0] > i)), ('whole log', max(low)+1)):
                            short = {k: max(0, -min(low[t][k]+sum(e['cost'].get(k, 0) for e in both if e['row'] < t)-one[0].get(k, 0)-(second[0].get(k, 0) if t >= i else 0)
                                                    for t in low if ra <= t < until and t not in (a[0]['row'], b[0]['row']))) for k in GOODS}
                            value = (short['qic'], worth(short), short, f'{a[1]} row {ra} {one[0]} {one[2]}, {b[1]} row {i} {second[0]} {second[2]}')
                            if label not in best or value[:2] < best[label][:2]:
                                best[label] = value
            firsts += [(i, w) for w in sites_of(cleared(state, base), every-{a[1]}).get(a[1], [])]
    return best


env = Environment(result['seed'], 2000)
for row in log:
    env.step(row['decision_id'], row['index'])
final = json.loads(env.snapshot_json())['state']
gone = {h for h, cell in final['board']['hexes'].items() if (cell.get('planet') or {}).get('owner') is not None} | {s['hex'] for p in final['players'] for s in p['structures']}

env = Environment(result['seed'], 2000)
snap = json.loads(env.snapshot_json())
feds, joined, states = 0, [], []
main = {}       # own row: whether the recorded move ends the turn (a free action does not)
low = {}        # row of the seat: the least of each resource before and after its move
for i, row in enumerate(log):
    state = snap['state']
    a = snap['candidates'][row['index']]['action']
    if snap['player'] == seat and any(c['action']['type'] == 'Pass' for c in snap['candidates']):
        states.append((i, state, feds))
        main[i] = a['type'] != 'FreeAction'
        if a['type'] == 'Upgrade' and any(a.get('coord') == e['hex'] for e in joined):
            print(f"  {i} R{state['round']} a building that joined is upgraded: {a['coord']}")
        for e in joined:
            for h, ways in sites_of(cleared(state, [e]), gone).items():
                e['any'].setdefault(h, (i, ways[0][1]))
    after = json.loads(env.fork(row['decision_id'], row['index']).snapshot_json())['state']
    if snap['player'] == seat:
        low[i] = {k: min(x['players'][seat]['resources'][k] for x in (state, after)) for k in GOODS}
    new = set(kinds(after))-set(kinds(state))
    if snap['player'] == seat and feds and new:
        here = sites(env, snap)
        for h in new:
            into = h in inside(after)
            p = state['players'][seat]['resources']
            print(f"  {i} R{state['round']} after federation {feds}: {a['type']} {h} {'INSIDE' if into else 'outside'} {paid(state, after)} stock o{p['ore']} c{p['credits']} q{p['qic']} | {show({k: v for k, v in here.items() if k != h})}")
            if into:
                now = {x: (i, ways[0][1]) for x, ways in here.items() if x not in gone}
                joined.append({'row': i, 'hex': h, 'cost': paid(state, after), 'now': now, 'any': dict(now)})
    if snap['player'] == seat and a['type'] == 'FormFederation':
        feds += 1
        print(f"  {i} R{state['round']} federation {feds}, {len(a['satellite_hexes'])} satellites")
    env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
need = tp._fed_threshold(final['players'][seat])

print(f'{who} {run.name[4:7]}: federations {feds}, outside power at the end {outside_power(final)} of {need}, buildings that joined {[(e["row"], e["hex"]) for e in joined]}')
for label in ('now', 'any'):
    options = [[(e, h, made, i) for h, (i, made) in e[label].items()]+[None] for e in joined]
    best, choices = -1, []
    for combo in itertools.product(*options):
        moves = [m for m in combo if m]
        if not moves or len({m[1] for m in moves}) < len(moves):
            continue
        power = outside_power(edited(final, moves))
        best = max(best, power)
        if power >= need:
            choices.append(moves)
    with multiprocessing.get_context('fork').Pool(min(8, os.cpu_count())) as pool:
        answers = pool.map(ask, choices, chunksize=2)
        legal = [(m, t) for m, (t, n) in zip(choices, answers) if t]
        pairs = [x for x in legal if len(x[0]) == 2]
        payments = pool.starmap(together, pairs, chunksize=1)
    print(f'  sites {label}: per building {[len(o)-1 for o in options]}, most outside power {best if best >= 0 else "no site"} of {need}; choices with the power {len(choices)}, '
          f'of them without an own turn left {sum(not n for t, n in answers)}, turns asked {sum(n for t, n in answers)}, choices with one more federation legal {len(legal)}')
    for m, t in legal:
        if len(m) != 2:
            print('    not a pair, payment not looked at:', [x[1] for x in m], t)
    for (m, t), got in zip(pairs, payments):
        print(f'    {[x[1] for x in m]}: {len(t)} turns from row {t[0][0]}, fewest satellites {min(x[2] for x in t)}, most tokens left {max(x[3]-x[2] for x in t)}')
        for name, v in got.items():
            print(f'      {name}: short of {({k: n for k, n in v[2].items() if n}) or "nothing"} ({v[3]})')
