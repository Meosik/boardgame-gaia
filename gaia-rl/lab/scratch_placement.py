"""E573: one seat, every new building after its first federation: cost, inside or outside a federation, and the legal sites outside at that decision with their cost;
for a building that joined a federation also the first later own turn with such a site (the building delayed).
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


def sites(env, snap):
    """{site: (cost, state after)} of the legal moves that add a building outside every federation; the cheapest way per site."""
    state, found = snap['state'], {}
    old = kinds(state)
    for i, c in enumerate(snap['candidates']):
        a = c['action']
        if not (a.get('coord') or (a.get('tech_tile_choice') or {}).get('bonus_build_coord')) or a['type'] == 'PlaceLostPlanet':
            continue
        after = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']
        for h in set(kinds(after))-set(old):
            if h not in inside(after):
                cost = paid(state, after)
                if h not in found or worth(cost) < worth(found[h][0]):
                    found[h] = (cost, after, a['type'])
    return found


def show(found):
    best = sorted(found.items(), key=lambda kv: worth(kv[1][0]))[:4]
    return f"{len(found)} sites outside"+(': '+', '.join(f'{h} {v[0]} {v[2]}' for h, v in best) if best else '')


feds, joined, states, waiting = 0, [], [], []
for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
    row, state = json.loads(line), snap['state']
    a = snap['candidates'][row['index']]['action']
    own = snap['player'] == seat and any(c['action']['type'] == 'Pass' for c in snap['candidates'])
    if own:
        states.append((i, state, feds))
        here = None
        for w in list(waiting):
            here = here or sites(env, snap)
            if here:
                print(f"     the building of row {w['row']} delayed to row {i} R{state['round']}: {show(here)}")
                w['later'] = (i, here)
                waiting.remove(w)
    after = json.loads(env.fork(row['decision_id'], row['index']).snapshot_json())['state']
    new = set(kinds(after))-set(kinds(state))
    if snap['player'] == seat and feds and new:
        here = sites(env, snap)
        for h in new:
            into = h in inside(after)
            p = state['players'][seat]['resources']
            print(f"  {i} R{state['round']} after federation {feds}: {a['type']} {h} {'INSIDE' if into else 'outside'} {paid(state, after)} stock o{p['ore']} c{p['credits']} q{p['qic']} | {show({k: v for k, v in here.items() if k != h})}")
            if into:
                entry = {'row': i, 'hex': h, 'cost': paid(state, after), 'now': here, 'later': None}
                joined.append(entry)
                if not here:
                    waiting.append(entry)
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
        old = kinds(state)[entry['hex']]
        p['structures'] = [s for s in p['structures'] if s['hex'] != entry['hex']]+[{**kinds(built)[h], 'kind': old['kind']}]
        p['federated_hexes'] = [x for x in p['federated_hexes'] if x != entry['hex']]
        out['board']['hexes'][h] = copy.deepcopy(built['board']['hexes'][h])
        if out['board']['hexes'][entry['hex']].get('planet'):
            out['board']['hexes'][entry['hex']]['planet']['owner'] = None
        for k in ('ore', 'credits', 'qic'):
            p['resources'][k] = max(0, p['resources'][k]-(cost.get(k, 0)-entry['cost'].get(k, 0)))
    return out


def outside_power(state):
    p = state['players'][seat]
    return sum(fed_plan.hex_power(state, p, h, False) for h in state['board']['hexes'] if h not in inside(state))


print(f'{who} {run.name[4:7]}: federations {feds}, outside power at the end {outside_power(final)} of {need}, buildings that joined {[(e["row"], e["hex"]) for e in joined]}')
for label, pick in (('at the same decision', lambda e: (e['row'], e['now'])), ('also delayed', lambda e: (e['row'], e['now']) if e['now'] else e['later'])):
    options = []
    for e in joined:
        got = pick(e)
        free = [(e, h, v[0], v[1], got[0]) for h, v in (got[1].items() if got else ()) if not taken(final, h)]
        options.append(sorted(free, key=lambda x: worth(x[2]))[:8]+[None])
    best, legal, control = -1, {}, {}
    for combo in itertools.product(*options):
        moves = [m for m in combo if m]
        if not moves or len({m[1] for m in moves}) < len(moves):
            continue
        strip = [m[:4] for m in moves]
        best = max(best, outside_power(edited(final, strip)))
        if outside_power(edited(final, strip)) < need:
            continue
        first = max(m[4] for m in moves)
        for i, state, f in states:
            if i > first and f == feds:
                try:
                    s = json.loads(Environment.from_state_json(json.dumps(edited(state, strip)), 2000).snapshot_json())
                except Exception as error:
                    legal.setdefault('error '+str(error)[:80], []).append(i)
                    continue
                w = state['players'][seat]['resources']['power']
                held = w['bowl1']+w['bowl2']+w['bowl3']
                rich = edited(state, strip)      # control: the same position with 15 more tokens, so only the tokens can stand in the way
                rich['players'][seat]['resources']['power']['bowl1'] += 15
                m = [len(c['action']['satellite_hexes']) for c in json.loads(Environment.from_state_json(json.dumps(rich), 2000).snapshot_json())['candidates'] if c['action']['type'] == 'FormFederation']
                if m:
                    control[min(m), held] = control.get((min(m), held), 0)+1
                n = [len(c['action']['satellite_hexes']) for c in s['candidates'] if c['action']['type'] == 'FormFederation']
                if n:
                    legal.setdefault(tuple(m[1] for m in moves), []).append((i, state['round'], min(n)))
    print(f'  replaced {label}: most outside power {best if best >= 0 else "no site"} of {need}; one more federation legal: {legal or "never"} | with 15 more tokens (satellites, tokens held): times {dict(sorted(control.items())) or "never"}')
