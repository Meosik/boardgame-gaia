"""E574: every seat of one recorded game, two counts.
A. Each new building that joined a federation after the first one while no site outside was legal: the sites outside with 1 QIC more, with one navigation
   level more, and with the navigation level that brings the next range; and the own moves earlier in that round (and at that decision) that brought a QIC or a navigation level.
B. Each first federation: the line it stands in = own buildings and free usable planets (tp._fed_plan_usable: Gaia, or at most the terraforming steps it allows)
   joined when at most 2 apart (satellites join nothing, before or after; a federation can stand in several lines); what the federation uses, the planets it closes (they touch it, a mine there joins it), and the pieces left on the sides.
A calculation on the record, no game and no line played on.  Run with scratch_162_run.py (161, 162) or scratch_163_run.py (163).   scratch_range_line.py <run dir>"""
import copy
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402

run = Path(sys.argv[1])
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
log = [json.loads(line) for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt')]


def own(state, seat):
    return {str(s['hex']) for s in state['players'][seat]['structures']}


def inside(state, seat):
    return {str(h) for h in state['players'][seat].get('federated_hexes') or ()}


def outside_sites(state, seat):
    env = Environment.from_state_json(json.dumps(state), 2000)
    snap = json.loads(env.snapshot_json())
    old, found = own(state, seat), {}
    for i, c in enumerate(snap['candidates']):
        a = c['action']
        target = (a.get('tech_tile_choice') or {}).get('bonus_build_coord') or a.get('coord')
        if not target or target in old or a['type'] == 'PlaceLostPlanet':
            continue
        after = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']
        for h in own(after, seat)-old-inside(after, seat):
            found.setdefault(h, a['type'])
    return found


def changed(state, seat, qic=0, nav=0):
    out = copy.deepcopy(state)
    p = out['players'][seat]
    p['resources']['qic'] += qic
    p['research_tracks']['navigation'] = min(5, p['research_tracks']['navigation']+nav)
    return out


def gains(env, snap, seat):
    """Candidate types that leave the seat with more QIC or a higher navigation level."""
    got, p = {'qic': set(), 'nav': set()}, snap['state']['players'][seat]
    for i, c in enumerate(snap['candidates']):
        q = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']['players'][seat]
        if q['resources']['qic'] > p['resources']['qic']:
            got['qic'].add(c['action']['type'])
        if q['research_tracks']['navigation'] > p['research_tracks']['navigation']:
            got['nav'].add(c['action']['type'])
    return {k: sorted(v) for k, v in got.items()}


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
    return sorted(out, key=len, reverse=True)


env = Environment(result['seed'], 2000)
snap = json.loads(env.snapshot_json())
feds, earlier = {}, {}
for i, row in enumerate(log):
    state, seat = snap['state'], snap['player']
    a = snap['candidates'][row['index']]['action']
    if seat is None:
        env.step(row['decision_id'], row['index'])
        snap = json.loads(env.snapshot_json())
        continue
    who, mine = result['factions'][seat], any(c['action']['type'] == 'Pass' for c in snap['candidates'])
    after = json.loads(env.fork(row['decision_id'], row['index']).snapshot_json())['state']
    if mine and feds.get(seat):
        earlier.setdefault((seat, state['round']), []).append((i, gains(env, snap, seat)))
    new = own(after, seat)-own(state, seat)
    if mine and feds.get(seat) and new & inside(after, seat) and not outside_sites(state, seat):
        p = state['players'][seat]
        nav = p['research_tracks']['navigation']
        step = {0: 2, 1: 1, 2: 2, 3: 1}.get(nav, 0)
        print(f"A {who} row {i} R{state['round']} {a['type']} {sorted(new)} qic {p['resources']['qic']} navigation {nav} knowledge {p['resources']['knowledge']}")
        for name, how in (('qic +1', {'qic': 1}), ('navigation +1', {'nav': 1}), (f'navigation +{step}, next range', {'nav': step})):
            found = outside_sites(changed(state, seat, **how), seat)
            print(f'    {name}: {len(found)} sites outside {dict(sorted(found.items()))}')
        for j, got in earlier[seat, state['round']]:
            if got['qic'] or got['nav']:
                print(f'    own row {j}: QIC from {got["qic"]}, navigation from {got["nav"]}')
    if a['type'] == 'FormFederation':
        feds[seat] = feds.get(seat, 0)+1
        if feds[seat] == 1:
            p, board = after['players'][seat], after['board']['hexes']
            fed = inside(after, seat)
            touch = {str(n) for h in fed for n in tp._hex_neighbors(h)}-fed
            free = {h for h, c in board.items() if c.get('planet') and c['planet'].get('owner') is None and not c['structures'] and tp._fed_plan_usable(after, p, c['planet'])}
            # The same graph before and after: planets only, no satellites.  A line is cut when what is left of it is in more than one piece.
            for line in pieces({h for h in own(after, seat) | free if board[h].get('planet')}):
                if not fed & set(line):
                    continue
                left = pieces([h for h in line if h not in fed and h not in touch])
                print(f"B {who} row {i} R{state['round']}: {'CUT' if len(left) > 1 else 'not cut'}, line of {len(line)} (own {len(own(after, seat) & set(line))}), used {len(fed & set(line))}, "
                      f"closed by touching {sorted(h for h in line if h in touch)}, pieces left {[(len(x), 'own '+str(len(own(after, seat) & set(x)))) for x in left]}")
    env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
