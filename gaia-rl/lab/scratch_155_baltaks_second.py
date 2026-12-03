"""155 BalTaks: could the second federation be made in round 6 when the idle ore pays credits and tokens?  Beam search over our own
constructions (mine, trading station, institute outside the federation), each paid with as few ore -> credit as needed; then ore -> token
until a federation is legal.  Engine moves only; the opponents do not move between our turns.
  A = the real state at the first round-6 decision (row232)
  B = the same, had -10,6 become a trading station in round 5 (row200): its real cost, +3 credits and -1 ore income (estimate)
  scratch_155_baltaks_second.py <game dir>
"""
import copy
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment
import fed_reach
import teacher_patches as tp

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
seat = result['factions'].index('BalTaks')
WIDTH, DEPTH = 30, 6


def view(st):
    e = Environment.from_state_json(json.dumps(st), 2000)
    return e, json.loads(e.snapshot_json())


def play(st, e, snap, j):
    after = json.loads(e.preview_state_json(snap['decision_id'], j))
    new = copy.deepcopy(st)
    new['players'][seat] = after['players'][seat]
    coord = snap['candidates'][j]['action'].get('coord')
    if coord:
        new['board']['hexes'][coord] = after['board']['hexes'][coord]
    return new


def stock(st):
    r, w = st['players'][seat]['resources'], st['players'][seat]['resources']['power']
    return f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} tokens {w['bowl1']+w['bowl2']+w['bowl3']}"


def free(snap, kind):
    return next((j for j, c in enumerate(snap['candidates']) if tp._free_kind(c['action'], kind, 1)), None)


def need(st):
    """(power outside, fewest satellites of a federation of 7 whatever the tokens, None when there is none)."""
    p = st['players'][seat]
    fed = {str(h) for h in p['federated_hexes']}
    own = {str(s['hex']): tp._fed_power(p, s) for s in p['structures'] if tp._structure_power(s) and str(s['hex']) not in fed}
    closed = fed | {n for h in fed for n in fed_reach.neighbors(h)} | {str(c) for c in (st['board'].get('spaceship_tiles') or {}).values()}
    space = [h for h, c in st['board']['hexes'].items() if not c.get('planet') and not c.get('structures') and h not in closed]
    plan = fed_reach.plan(space, own, 40, 7, 1)
    return sum(own.values()), plan[0][1] if plan and plan[0][0] >= 7 else None


def steps(st):
    """{(type, coord, to): state}: every construction outside the federation with the fewest ore -> credit."""
    out, fed = {}, {str(h) for h in st['players'][seat]['federated_hexes']}
    near = fed | {n for h in fed for n in fed_reach.neighbors(h)}
    for paid in range(9):
        e, snap = view(st)
        for j, c in enumerate(snap['candidates']):
            a = c['action']
            if a.get('type') not in ('Build', 'Upgrade') or str(a.get('coord')) in near:
                continue
            if a['type'] == 'Upgrade' and a['to'] not in ('TradingStation', 'PlanetaryInstitute'):
                continue
            key = a['type'], a['coord'], str(a.get('to') or '')
            if key not in out:
                out[key] = play(st, e, snap, j), paid
        j = free(snap, 'OreToCredit')
        if j is None:
            break
        st = play(st, e, snap, j)
    return out


def search(name, st):
    print(f'== {name}:', stock(st), 'power outside, satellites', need(st))
    beam, best, seen, found = [(st, [])], None, set(), []
    for depth in range(1, DEPTH+1):
        new = []
        for state, path in beam:
            for key, (after, paid) in steps(state).items():
                sig = tuple(sorted((str(s['hex']), str(s['kind'])) for s in after['players'][seat]['structures'])), stock(after)
                if sig in seen:
                    continue
                seen.add(sig)
                power, sats = need(after)
                ore = after['players'][seat]['resources']['ore']
                w = after['players'][seat]['resources']['power']
                spare = None if sats is None else w['bowl1']+w['bowl2']+w['bowl3']+ore-sats
                new.append((power, -99 if spare is None else spare, ore, after, path+[f"{' '.join(key)} (ore->credit {paid})"]))
                if spare is not None and (best is None or spare > best[0]):
                    best = spare, sats, power, after, path+[f"{' '.join(key)} (ore->credit {paid})"]
        new.sort(key=lambda x: (min(x[0], 7), x[1], x[2]), reverse=True)
        beam = [(s, p) for *_, s, p in new[:WIDTH]]
        print('   depth', depth, 'states', len(new), 'most power', max((n[0] for n in new), default=None))
        if not beam:
            break
    if best is None:
        print('   no federation of 7 whatever the tokens')
        return
    spare, sats, power, after, path = best
    print('   best: satellites', sats, 'power', power, 'tokens + ore - satellites', spare, '|', path, '|', stock(after))
    e, snap = view(after)
    count = 0
    while not any(c['action'].get('type') == 'FormFederation' for c in snap['candidates']):
        j = free(snap, 'OreToPower')
        if j is None:
            print('   no federation legal, no ore -> token left', stock(after))
            return
        after, count = play(after, e, snap, j), count+1
        e, snap = view(after)
    print('   LEGAL after ore -> token', count, stock(after), 'satellites',
          min(len(c['action']['satellite_hexes']) for c in snap['candidates'] if c['action'].get('type') == 'FormFederation'))


env, cost = Environment(result['seed'], 2000), None
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    st = snap['state']
    if i == 200:
        j = next(j for j, c in enumerate(snap['candidates']) if c['action'].get('type') == 'Upgrade' and c['action']['coord'] == '-10,6'
                 and c['action']['to'] == 'TradingStation')
        r, q = st['players'][seat]['resources'], play(st, env, snap, j)['players'][seat]['resources']
        cost = r['ore']-q['ore'], r['credits']-q['credits']
        print('row200 trading station -10,6 costs ore, credits', cost)
    if i == 232:
        search('A real round 6', st)
        other = copy.deepcopy(st)
        p = other['players'][seat]
        p['resources']['ore'] -= cost[0]+1
        p['resources']['credits'] += 3-cost[1]
        for s in p['structures']+other['board']['hexes']['-10,6']['structures']:
            if isinstance(s, dict) and s.get('hex', '-10,6') == '-10,6' and 'kind' in s:
                s['kind'] = 'TradingStation'
        search('B trading station in round 5', other)
        break
    env.step(row['decision_id'], row['index'])
