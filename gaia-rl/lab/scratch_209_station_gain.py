"""209 (E850): current total net gain (charges) of upgrading a Mine to a TradingStation in game 204, split by
guide_potential term. Machinery as scratch_206 (base condition only).

TS candidates = candidate actions {'type': 'Upgrade', 'to': 'TradingStation'} (only a Mine can become a station).
After-state = settle leech + best follow-up sub-decisions by the base value. Gains in charges (x1.5).
Only TS candidates are forked; scenes without one are skipped.
"""
import collections
import gzip
import importlib
import json
import os
import statistics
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

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 150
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


def terms(state, seat, home):
    """Term breakdown (VP) of guide_potential; misc = total - recorded - vp."""
    REC.clear()
    DEPTH[0] = 1
    try:
        tot = _gp(state, seat, home=home)
    finally:
        DEPTH[0] = 0
    out = dict(REC)
    out['vp'] = state['players'][seat]['vp']
    out['misc'] = tot-sum(out.values())
    return out


def tdiff(t0, t1):
    return {key: (t1.get(key, 0)-t0.get(key, 0))*CH for key in set(t0) | set(t1)}


def is_action(st):
    phase = st['phase']
    return phase == 'ActionPhase' or (isinstance(phase, dict) and 'ActionPhase' in phase)


def atype(c):
    a = c['action']
    return a.get('type') if isinstance(a, dict) else str(a)


def is_ts(c):
    a = c['action']
    return isinstance(a, dict) and a.get('type') == 'Upgrade' and a.get('to') == 'TradingStation'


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


def credits(state, seat):
    r = state['players'][seat]['resources']
    return r.get('credits', r.get('coins', 0)) if isinstance(r, dict) else 0


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
recs = []
scenes = 0
facs = {}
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
                facs[s_] = fac
                homes[s_] = None
                if fac not in v.HOME:
                    from faction_teachers.profiles import profiles
                    homes[s_] = profiles()[fac].home
        if seat in seats and is_action(st) and st['round'] >= 1 and snap['candidates']:
            idx = [i for i, c in enumerate(snap['candidates']) if is_ts(c)]
            if idx:
                if time.time()-t0 > LIMIT:
                    stopped = True
                    break
                scenes += 1
                home = homes[seat]
                b = _gp(st, seat, home=home)
                tb = terms(st, seat, home)
                cr0 = credits(st, seat)
                for i in idx:
                    e2, s2 = followup(*settle(env.fork(row['decision_id'], i)), seat, home)
                    g = (_gp(s2['state'], seat, home=home)-b)*CH
                    td = tdiff(tb, terms(s2['state'], seat, home))
                    recs.append(dict(round=st['round'], fac=facs[seat], cost=cr0-credits(s2['state'], seat),
                                     real=(row['index'] == i), g=g, td=td))
        env.step(row['decision_id'], row['index'])
    if stopped:
        break

el = time.time()-t0
real = [r for r in recs if r['real']]
print(f'scenes with TS candidate {scenes} TS candidates {len(recs)} real TS moves {len(real)} seconds {el:.0f}'
      + (' STOPPED (limit)' if stopped else ''))
FIRST = ('income_term', 'federation_progress', 'lf_leech_value', 'stock', 'vp', 'misc')


def line(label, rs):
    if not rs:
        return f'{label} n0'
    mean = {}
    for key in set().union(*[r['td'].keys() for r in rs]):
        mean[key] = sum(r['td'].get(key, 0) for r in rs)/len(rs)
    extra = sorted((k for k in mean if k not in FIRST and abs(mean[k]) >= 0.5), key=lambda k: -abs(mean[k]))
    return (f'{label} n{len(rs)} total {sum(r["g"] for r in rs)/len(rs):+.1f} | '
            + ' '.join(f'{k}={mean.get(k, 0):+.1f}' for k in FIRST + tuple(extra)))


print('== by round ==')
for r in range(1, 7):
    print(line(f'R{r}', [x for x in recs if x['round'] == r]))
print('== by cost (credits paid) ==')
for c in sorted({x['cost'] for x in recs}):
    print(line(f'cost {c}', [x for x in recs if x['cost'] == c]))
print('== by round x cost (codex debate 1/1: s from the 3-credit TS only) ==')
for r in range(1, 7):
    for c in sorted({x['cost'] for x in recs}):
        rs = [x for x in recs if x['round'] == r and x['cost'] == c]
        if rs:
            print(line(f'R{r} cost {c}', rs) + f' median {statistics.median(x["g"] for x in rs):+.1f}')
print('== by faction ==')
for fac in sorted({x['fac'] for x in recs}):
    rs = [x for x in recs if x['fac'] == fac]
    print(f'{fac[:10]} n{len(rs)} total {sum(x["g"] for x in rs)/len(rs):+.1f} real {sum(x["real"] for x in rs)}')
print('== real TS moves ==')
if real:
    gs = [x['g'] for x in real]
    print(f'n{len(real)} mean total {sum(gs)/len(gs):+.1f} median {statistics.median(gs):+.1f}')
else:
    print('n0')
