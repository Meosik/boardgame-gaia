"""E573: one seat, every new building after its first federation: cost, inside or outside a federation, and the legal sites outside at that decision with their cost;
for a building that joined a federation also every later own turn, with that building taken back and its cost refunded (the building delayed): each site at the first turn it is legal.
Then the replacement: those buildings moved (kind as later upgraded) to the outside site, the rest of the log unchanged, and the engine asked at every own turn
after the seat's last federation whether one more federation is legal.  Sites taken by somebody later are left out; the moved building's cost difference is taken off.
A calculation on the recorded game, not a line played on: charges, opponents and own later moves stay as they were.
Run with scratch_162_run.py (161, 162) or scratch_163_run.py (163).   scratch_placement.py <run dir> <faction>"""
import copy
import gzip
import itertools
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import fed_plan  # noqa: E402
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402

run, who = Path(sys.argv[1]), sys.argv[2]
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
seat = result['factions'].index(who)
env = Environment(result['seed'], 2000)
snap = json.loads(env.snapshot_json())


def kinds(state):
    return {s['hex']: s for s in state['players'][seat]['structures']}


def inside(state):
    return set(state['players'][seat].get('federated_hexes') or ())


def paid(before, after):
    a, b = before['players'][seat]['resources'], after['players'][seat]['resources']
    return {k: a[k]-b[k] for k in ('ore', 'credits', 'qic') if a[k] != b[k]}


def worth(cost):
    return cost.get('ore', 0)*3+cost.get('credits', 0)+cost.get('qic', 0)*4      # only to order sites (power costs of the free actions)


def sites(env, snap, skip=()):
    """{site: (cost, state after)} of the legal moves that add a building outside every federation; the cheapest way per site."""
    state, found = snap['state'], {}
    old = kinds(state)
    for i, c in enumerate(snap['candidates']):
        a = c['action']
        if not (a.get('coord') or (a.get('tech_tile_choice') or {}).get('bonus_build_coord')) or a['type'] == 'PlaceLostPlanet':
            continue
        if (a.get('coord') or a['tech_tile_choice']['bonus_build_coord']) in skip:
            continue
        after = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']
        for h in set(kinds(after))-set(old)-set(skip):
            if h not in inside(after):
                cost = paid(state, after)
                if h not in found or worth(cost) < worth(found[h][0]):
                    found[h] = (cost, after, a['type'])
    return found


def show(found):
    best = sorted(found.items(), key=lambda kv: worth(kv[1][0]))[:4]
    return f"{len(found)} sites outside"+(': '+', '.join(f'{h} {v[0]} {v[2]}' for h, v in best) if best else '')


def without(state, h):
    """Take the seat's building at h off the board, out of both records of it (the player's list and the hex)."""
    p, cell = state['players'][seat], state['board']['hexes'][h]
    p['structures'] = [s for s in p['structures'] if s['hex'] != h]
    p['federated_hexes'] = [x for x in p['federated_hexes'] if x != h]
    cell['structures'] = [s for s in cell['structures'] if s['owner'] != p['player_id'] or fed_plan.kind_name(s['kind']) == 'Satellite']
    if cell.get('planet'):
        cell['planet']['owner'] = None


feds, joined, states = 0, [], []
for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
    row, state = json.loads(line), snap['state']
    a = snap['candidates'][row['index']]['action']
    own = snap['player'] == seat and any(c['action']['type'] == 'Pass' for c in snap['candidates'])
    if own:
        states.append((i, state, feds))
        for e in joined:
            back = copy.deepcopy(state)
            without(back, e['hex'])
            for k, v in e['cost'].items():
                back['players'][seat]['resources'][k] += v
            other = Environment.from_state_json(json.dumps(back), 2000)
            got = sites(other, json.loads(other.snapshot_json()), {e['hex'], *e['any']})
            if got:
                print(f"     the building of row {e['row']} delayed to row {i} R{state['round']}: new {show(got)}")
            e['any'].update({h: (i, *v) for h, v in got.items()})
    after = json.loads(env.fork(row['decision_id'], row['index']).snapshot_json())['state']
    new = set(kinds(after))-set(kinds(state))
    if snap['player'] == seat and feds and new:
        here = sites(env, snap)
        for h in new:
            into = h in inside(after)
            p = state['players'][seat]['resources']
            print(f"  {i} R{state['round']} after federation {feds}: {a['type']} {h} {'INSIDE' if into else 'outside'} {paid(state, after)} stock o{p['ore']} c{p['credits']} q{p['qic']} | {show({k: v for k, v in here.items() if k != h})}")
            if into:
                now = {x: (i, *v) for x, v in here.items()}
                joined.append({'row': i, 'hex': h, 'cost': paid(state, after), 'now': now, 'any': dict(now)})
    if snap['player'] == seat and a['type'] == 'FormFederation':
        feds += 1
        print(f"  {i} R{state['round']} federation {feds}, {len(a['satellite_hexes'])} satellites")
    env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
final = snap['state']
need = tp._fed_threshold(final['players'][seat])
taken = lambda state, h: any(h == s['hex'] for p in state['players'] for s in p['structures']) or (state['board']['hexes'][h].get('planet') or {}).get('owner') is not None


def edited(state, moves):
    out = copy.deepcopy(state)
    p = out['players'][seat]
    for entry, h, cost, built in moves:
        kind = kinds(state)[entry['hex']]['kind']       # as upgraded by then
        without(out, entry['hex'])
        p['structures'].append({**kinds(built)[h], 'kind': kind})
        cell = out['board']['hexes'][h] = copy.deepcopy(built['board']['hexes'][h])
        for x in cell['structures']:
            if x['owner'] == p['player_id'] and fed_plan.kind_name(x['kind']) != 'Satellite':
                x['kind'] = kind
        for k in ('ore', 'credits', 'qic'):
            p['resources'][k] = max(0, p['resources'][k]-(cost.get(k, 0)-entry['cost'].get(k, 0)))
    return out


def outside_power(state):
    p = state['players'][seat]
    return sum(fed_plan.hex_power(state, p, h, False) for h in state['board']['hexes'] if h not in inside(state))


def tokens(state):
    w = state['players'][seat]['resources']['power']
    return w['bowl1']+w['bowl2']+w['bowl3']


def formed(state, more):
    """Fewest satellites of a federation the engine offers in the position with that many more tokens; None without one."""
    state['players'][seat]['resources']['power']['bowl1'] += more
    snap = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())
    return min((len(c['action']['satellite_hexes']) for c in snap['candidates'] if c['action']['type'] == 'FormFederation'), default=None)


print(f'{who} {run.name[4:7]}: federations {feds}, outside power at the end {outside_power(final)} of {need}, buildings that joined {[(e["row"], e["hex"]) for e in joined]}')
for label in ('now', 'any'):
    options = [[(e, h, v[1], v[2], v[0]) for h, v in e[label].items() if not taken(final, h)]+[None] for e in joined]
    print(f'  {label}: sites per building {[len(o)-1 for o in options]}')
    best, legal, control = -1, {}, {}
    for combo in itertools.product(*options):
        moves = [m for m in combo if m]
        if not moves or len({m[1] for m in moves}) < len(moves):
            continue
        strip = [m[:4] for m in moves]
        power = outside_power(edited(final, strip))
        best = max(best, power)
        if power < need:
            continue
        first = max(m[4] for m in moves)
        turns = [(i, state) for i, state, f in states if i > first and f == feds]
        if not turns:
            control['no own turn left'] = control.get('no own turn left', 0)+1
            continue
        # Control at the last own turn (the most buildings) with 15 more tokens: the fewest satellites this choice can need.
        fewest, held = formed(edited(turns[-1][1], strip), 15), max(tokens(state) for i, state in turns)
        control[fewest, held] = control.get((fewest, held), 0)+1
        if fewest is None or fewest > held:
            continue
        for i, state in turns:
            n = formed(edited(state, strip), 0)
            if n is not None:
                legal.setdefault(tuple(m[1] for m in moves), []).append((i, state['round'], n))
        # The sites were priced one building at a time.  Together: the first moved at its turn, the second asked of the engine at every later own turn
        # with the first one's cost paid; then the least of each resource the rest of the recorded game would be left with, up to the turn of the federation.
        for a, b in ((x, y) for x in moves for y in moves if x is not y):
            for i, state, f in states:
                last = max((t[0] for t in legal.get(tuple(m[1] for m in moves), ())), default=-1)
                if not a[4] <= i < last:
                    continue
                back = edited(state, [a[:4]])
                without(back, b[0]['hex'])
                for k, v in b[0]['cost'].items():
                    back['players'][seat]['resources'][k] += v
                other = Environment.from_state_json(json.dumps(back), 2000)
                got = sites(other, json.loads(other.snapshot_json()), set(state['board']['hexes'])-{b[1]})
                if b[1] in got:
                    extra = {k: a[2].get(k, 0)-a[0]['cost'].get(k, 0)+got[b[1]][0].get(k, 0)-b[0]['cost'].get(k, 0) for k in ('ore', 'credits', 'qic')}
                    left = {k: min(s['players'][seat]['resources'][k] for t, s, _ in states if i < t <= last)-v for k, v in extra.items()}
                    now = {k: state['players'][seat]['resources'][k]-v for k, v in extra.items()}
                    print(f'     together: {a[1]} at row {a[4]} {a[2]}, then {b[1]} at row {i} R{state["round"]} {got[b[1]][0]}: left at once {now}, least later {left}')
    print(f'  replaced, sites {label}: most outside power {best if best >= 0 else "no site"} of {need}; legal choices {len(legal)}, pairs {sorted({tuple(sorted(k)) for k in legal})}, fewest satellites {min((t[2] for v in legal.values() for t in v), default=None)} | choices with the power, by (fewest satellites with 15 more tokens at the last turn, most tokens held): {control or "none"}')
