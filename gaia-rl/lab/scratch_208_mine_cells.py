"""208 (E840 follow-up, owner 12-20): net gain of every mine-build candidate of game 204, split by
terraforming steps (0, 1, 2+) x QIC range use (no, yes); natural Gaia and formed Gaia planets as extra rows.

Gain = guide_potential(after) - guide_potential(before), charges (x1.5); after = settle leech + best follow-up
sub-decisions by the base value (as scratch_206). Two conditions: base, inc1 (income term = next round only).
TF steps from ore spent (mine 1 ore; ore per step 3/3/2/1 by terraforming level 0/1/2/3+), QIC range =
QIC spent minus 1 for a natural Gaia planet. One-step ranking values, not the teacher's search.
"""
import collections
import gzip
import importlib
import json
import os
import sys
import time
from pathlib import Path

RUN = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-204-gimt-e823-one-game'
HERE = Path(__file__).resolve().parents[1]
os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1', GAIA_FEDERATION_SATELLITE_CAP='4,5',
                  GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = [str(RUN.parent/(RUN.name + '-engine')), str(HERE/'baseline-teacher-20260917'), str(HERE/'tools')]
from gaia_rl import Environment
import explain_decision as ed
import fast_teacher
import teacher_patches as tp

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 900
game = next(RUN.glob('pair-*/game-*'))
fast_teacher.install()
import budget_teacher
import guide_value as gv
v = tp._value
CH = 1.5

REC = collections.Counter()
DEPTH = [0]


def wrap(mod, name, label=None):
    f = getattr(mod, name)

    def g(*a, **k):
        DEPTH[0] += 1
        try:
            r = f(*a, **k)
        finally:
            DEPTH[0] -= 1
        if DEPTH[0] == 1 and isinstance(r, (int, float)):
            REC[label or name] += r
        return r
    setattr(mod, name, g)


for n in ('research_value', 'balanced_materials', 'materials', 'power_value', 'ships_value', 'green_tokens_value'):
    wrap(gv, n, {'balanced_materials': 'stock', 'materials': 'stock'}.get(n))
for n in ('standings', 'gaia_value', 'expansion_value', 'research_options'):
    wrap(v, n)
for n in ('endgame_stock_vp', 'lf_power_value', 'former_qic_value', 'income_term', '_booster_value',
          'booster_pass_vp', 'colony_options', 'lf_research_options', 'federation_progress',
          'lf_leech_value', 'leech_value', '_guide_tiles'):
    if hasattr(tp, n):
        wrap(tp, n)
_gp = tp.guide_potential
_income = tp.income_term
_incomes = gv.incomes_value


KS = (0, 1, 2)
FACTOR = [1.0]


def incomes_next(state, income):
    return FACTOR[0]*gv.income_value(state, income) if state['round'] < 6 else 0.0


def income_next(state, player):
    gv.incomes_value = incomes_next
    try:
        return _income(state, player)
    finally:
        gv.incomes_value = _incomes


def gp(state, seat, home, k):
    if k:
        FACTOR[0] = (1.0, 1.0, 0.7)[k]
        tp.income_term = income_next
    try:
        return _gp(state, seat, home=home)
    finally:
        tp.income_term = _income


def terms(state, seat, home, k):
    REC.clear()
    DEPTH[0] = 1
    try:
        if k:
            FACTOR[0] = (1.0, 1.0, 0.7)[k]
            tp.income_term = income_next
        tot = _gp(state, seat, home=home)
    finally:
        tp.income_term = _income
        DEPTH[0] = 0
    out = dict(REC)
    out['vp'] = state['players'][seat]['vp']
    out['misc'] = tot-sum(out.values())
    return out


def is_action(st):
    phase = st['phase']
    return phase == 'ActionPhase' or (isinstance(phase, dict) and 'ActionPhase' in phase)


def atype(c):
    a = c['action']
    return a.get('type') if isinstance(a, dict) else str(a)


def settle(e):
    for _ in range(10):
        s = json.loads(e.snapshot_json())
        texts = [json.dumps(x['action']) for x in s['candidates']]
        if not any(w in t.lower() for t in texts for w in ('leech', 'decline', 'chargepower', 'charge')):
            return e, s
        k = next((j for j, t in enumerate(texts) if 'decline' in t.lower() or '"accept": false' in t), 0)
        e = e.fork(s['decision_id'], k)
    return e, json.loads(e.snapshot_json())


def followup(e, s, seat, home):
    for _ in range(3):
        types = [atype(x) for x in s['candidates']]
        if s['player'] != seat or not types or 'Pass' in types:
            break
        best = None
        for j in range(len(types)):
            e2, s2 = settle(e.fork(s['decision_id'], j))
            p = _gp(s2['state'], seat, home=home)
            if best is None or p > best[0]:
                best = (p, e2, s2)
        e, s = best[1], best[2]
    return e, s


def cell_of(st0, st1, seat, coord):
    r0, r1 = st0['players'][seat]['resources'], st1['players'][seat]['resources']
    ore, qic = r0['ore']-r1['ore'], r0['qic']-r1['qic']
    planet = (st0['board']['hexes'].get(coord) or {}).get('planet') or {}
    if planet.get('is_gaia_formed'):
        return 'formed', ore, qic
    lvl = st0['players'][seat]['research_tracks'].get('terraforming', 0)
    per = 3 if lvl <= 1 else 2 if lvl == 2 else 1
    if planet.get('planet_type') == 'Gaia':
        return f"gaia q{'Y' if qic > 1 else 'N'}", ore, qic
    steps = max(0, round((ore-1)/per))
    return f"tf{min(steps, 2)}{'+' if steps >= 2 else ''} q{'Y' if qic > 0 else 'N'}", ore, qic


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
mines = []
stopped = False
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    homes = {}
    env = Environment(seed, 2000)
    for step, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        st = snap['state']
        seat = snap['player']
        if step == 0:
            for s_ in seats:
                fac = st['players'][s_]['faction']
                homes[s_] = None
                if fac not in v.HOME:
                    from faction_teachers.profiles import profiles
                    homes[s_] = profiles()[fac].home
        if seat in seats and is_action(st) and st['round'] >= 1 and snap['candidates']:
            if time.time()-t0 > LIMIT:
                stopped = True
                break
            home = homes[seat]
            builds = [i for i, c in enumerate(snap['candidates']) if atype(c) in ('Build', 'Upgrade')]
            if builds:
                b = [gp(st, seat, home, k) for k in KS]
                tb = [terms(st, seat, home, k) for k in KS]
                for i in builds:
                    coord = snap['candidates'][i]['action'].get('coord')
                    e1, s1 = settle(env.fork(row['decision_id'], i))
                    cell, ore, qic = cell_of(st, s1['state'], seat, coord)
                    if atype(snap['candidates'][i]) == 'Upgrade':
                        cell_ = (s1['state']['board']['hexes'].get(coord) or {}).get('structures') or []
                        new = [tp._structure_kind(x) for x in cell_ if x['owner'] == seat]
                        cell = 'up ' + (new[0] if new else '?')
                    e2, s2 = followup(e1, s1, seat, home)
                    g = [(gp(s2['state'], seat, home, k)-b[k])*CH for k in KS]
                    ta = [terms(s2['state'], seat, home, k) for k in KS]
                    td = [{key: (ta[k].get(key, 0)-tb[k].get(key, 0))*CH for key in set(ta[k]) | set(tb[k])} for k in KS]
                    mines.append(dict(seat=seat, step=step, round=st['round'], cell=cell, ore=ore, qic=qic,
                                      real=i == row['index'], g=g, td=td,
                                      fac=st['players'][seat]['faction']))
        env.step(row['decision_id'], row['index'])
    if stopped:
        break

print('fed_progress3', tp._guide.get('fed_progress3'), 'fed_next', tp._guide.get('fed_next'), 'lf_tables', tp._guide.get('lf_tables'), 'lf_frozen', tp._guide.get('lf_frozen'))
print(f'mine candidates {len(mines)} scenes {len({(m["seat"], m["step"]) for m in mines})} seconds {time.time()-t0:.0f}'
      + (' STOPPED (limit)' if stopped else ''))
NAMES = ('base', 'inc1', 'inc07')


def med(xs):
    return sorted(xs)[len(xs)//2] if xs else float('nan')


CELLS = ['tf0 qN', 'tf1 qN', 'tf2+ qN', 'tf0 qY', 'tf1 qY', 'tf2+ qY', 'gaia qN', 'gaia qY', 'formed']
by = collections.defaultdict(list)
for m in mines:
    by[m['cell']].append(m)
print('== net gain by cell: n (real) | base med [in 3-5, >10] | inc1 med | ore/qic med ==')
for c in CELLS + sorted(set(by) - set(CELLS)):
    ms = by.get(c, [])
    if not ms:
        print(f'{c:8s} 0')
        continue
    line = f"{c:8s} {len(ms):4d} ({sum(m['real'] for m in ms):2d})"
    for k in KS:
        xs = [m['g'][k] for m in ms]
        line += f" | {NAMES[k]} {med(xs):+6.1f} [{sum(3 <= x <= 5 for x in xs)}, {sum(x > 10 for x in xs)}]"
    line += f" | ore {med([m['ore'] for m in ms])} qic {med([m['qic'] for m in ms])}"
    print(line)
    rr = collections.defaultdict(list)
    for m in ms:
        rr[m['round']].append(m)
    print('         by round base/inc1: ' + ' '.join(
        f"R{r}:{len(x)} {med([m['g'][0] for m in x]):+.1f}/{med([m['g'][1] for m in x]):+.1f}" for r, x in sorted(rr.items())))
    for k in KS:
        t = collections.Counter()
        for m in ms:
            t.update(m['td'][k])
        items = sorted(((key, x/len(ms)) for key, x in t.items()), key=lambda kv: -abs(kv[1]))[:7]
        print(f"         terms {NAMES[k]} mean: " + ' '.join(f'{key}={x:+.1f}' for key, x in items))

print('== same-scene gap to tf0 qN (median of per-scene medians, base / inc1) ==')
scn = collections.defaultdict(lambda: collections.defaultdict(list))
for m in mines:
    scn[(m['seat'], m['step'])][m['cell']].append(m['g'])
for c in CELLS[1:]:
    gaps = [[med([g[k] for g in cs[c]])-med([g[k] for g in cs['tf0 qN']]) for k in KS]
            for cs in scn.values() if c in cs and 'tf0 qN' in cs]
    if gaps:
        print(f"{c:8s} scenes {len(gaps):3d} gap base {med([x[0] for x in gaps]):+.1f} inc1 {med([x[1] for x in gaps]):+.1f}")

print('== constant shift of mine value to put a reference cell median at +3.5 (base / inc1): resulting cell medians ==')
for ref in ('tf1 qN', 'tf0 qY', 'tf1 qY'):
    for k in KS:
        if not by.get(ref):
            continue
        shift = 3.5-med([m['g'][k] for m in by[ref]])
        print(f"ref {ref} {NAMES[k]} shift {shift:+.1f}: " + ' '.join(
            f"{c} {med([m['g'][k] for m in by[c]])+shift:+.1f}" for c in CELLS if by.get(c)))
