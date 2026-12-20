"""215 (E863/E864, owner 2026-12-21 「일단 그렇게 해봐 추천대로」): trading station under income-term resource balance.
Game 204 (one game, recorded moves), every Mine->TradingStation candidate, machinery of scratch_209/214
(settle + 3 best follow-ups, g = guide_potential diff x 1.5, charges), station_gain off.
argv: 'balinc' = resource balance on the income term (scratch_214 approximation).
(1) term split by round x cost, (2) credit-income utilisation u per candidate,
(3) post-hoc bonus variants (follow-ups NOT re-chosen with the bonus): per TS inside the RL/PI slot cap
    const K / inv K x (1-u) / surplus K x (1-u) only while ore held >= 3 (lab ore);
    split new-TS share vs change of the existing TS bonus, and the jump when ore drops below 3.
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
import guide_value as gv

game = next(RUN.glob('pair-*/game-*'))
fast_teacher.install()
import budget_teacher
v = tp._value
CH = 1.5
BAL = 'balinc' in sys.argv
ORE_NEED = 3
KS = (4, 8, 12)

if BAL:
    _it, _iv = tp.income_term, gv.incomes_value

    def bal_term(state, player):
        res = player['resources']
        O, C, ratio = res.get('ore', 0), res.get('credits', 0), gv.credit_ratio(player)

        def iv(st, income):
            inc = list(income)
            o, c = inc[0], inc[1]
            inc[0] = min(o, max(0.0, (C+max(0, c))/ratio - O)) if o > 0 else o
            inc[1] = min(c, max(0.0, ratio*(O+max(0, o)) - C)) if c > 0 else c
            return _iv(st, inc)
        gv.incomes_value = iv
        try:
            return _it(state, player)
        finally:
            gv.incomes_value = _iv
    tp.income_term = bal_term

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


for n in ('research_value', 'balanced_materials', 'materials', 'power_value'):
    wrap(gv, n, {'balanced_materials': 'stock', 'materials': 'stock'}.get(n))
for n in ('standings', 'expansion_value'):
    wrap(v, n)
for n in ('income_term', 'colony_options', 'federation_progress', 'lf_leech_value', 'leech_value', 'booster_pass_vp',
          '_booster_value', 'station_value'):
    if hasattr(tp, n):
        wrap(tp, n)
_gp = tp.guide_potential


def terms(state, seat, home):
    REC.clear()
    DEPTH[0] = 1
    try:
        tot = _gp(state, seat, home=home)
    finally:
        DEPTH[0] = 0
    out = dict(REC)
    out['vp'] = state['players'][seat]['vp']
    out['misc'] = tot-sum(out.values())
    return tot, out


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


def res(state, seat):
    r = state['players'][seat]['resources']
    return r.get('ore', 0), r.get('credits', r.get('coins', 0))


def util(state, seat):
    """Share of the credit income usable under the balance (1 = all usable, credits short)."""
    p = state['players'][seat]
    inc = v.production(state, p, include_booster=False)
    o, c = inc[0], inc[1]
    O, C = res(state, seat)
    if c <= 0:
        return 1.0
    return min(c, max(0.0, gv.credit_ratio(p)*(O+max(0, o)) - C))/c


def eligible(state, seat):
    cnt = collections.Counter(v.kind(s['kind']) for s in state['players'][seat]['structures'])
    slots = max(0, 3-cnt['ResearchLab']) + max(0, 1-cnt['PlanetaryInstitute'])
    return min(cnt['TradingStation'], slots)


def factors(state, seat):
    u = util(state, seat)
    ore_ok = res(state, seat)[0] >= ORE_NEED
    return {'const': 1.0, 'inv': 1-u, 'surplus': (1-u) if ore_ok else 0.0}


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
recs = []
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    tp._guide.update(station_gain=None, station_gain_r6=None)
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
            idx = [i for i, c in enumerate(snap['candidates']) if is_ts(c)]
            if idx:
                home = homes[seat]
                b, tb = terms(st, seat, home)
                cr0 = res(st, seat)[1]
                f0, e0 = factors(st, seat), eligible(st, seat)
                for i in idx:
                    e2, s2 = followup(*settle(env.fork(row['decision_id'], i)), seat, home)
                    a, ta = terms(s2['state'], seat, home)
                    f1, e1 = factors(s2['state'], seat), eligible(s2['state'], seat)
                    recs.append(dict(
                        round=st['round'], cost=cr0-res(s2['state'], seat)[1], g=(a-b)*CH,
                        td={k: (ta.get(k, 0)-tb.get(k, 0))*CH for k in set(ta) | set(tb)},
                        u0=util(st, seat), u1=util(s2['state'], seat),
                        new={m: f1[m]*(e1-e0) for m in f1}, old={m: (f1[m]-f0[m])*e0 for m in f1},
                        jump=res(st, seat)[0] >= ORE_NEED > res(s2['state'], seat)[0], e0=e0))
        env.step(row['decision_id'], row['index'])

print(f"balinc={BAL} TS candidates {len(recs)} seconds {time.time()-t0:.0f}")
KEYS = ('income_term', 'stock', 'federation_progress', 'colony_options', 'expansion_value', 'standings',
        'power_value', 'research_value', 'vp', 'misc')
print('== terms, 3-credit TS (charges) ==')
for r in range(1, 7):
    rs = [x for x in recs if x['round'] == r and x['cost'] == 3]
    if not rs:
        continue
    m = {k: statistics.mean(x['td'].get(k, 0) for x in rs) for k in set().union(*[x['td'] for x in rs])}
    extra = [k for k in m if k not in KEYS and abs(m[k]) >= 0.5]
    print(f"R{r} n{len(rs)} total {statistics.mean(x['g'] for x in rs):+.1f} | "
          + ' '.join(f'{k}={m.get(k, 0):+.1f}' for k in KEYS + tuple(extra) if abs(m.get(k, 0)) >= 0.05))
print('== utilisation u (before -> after), existing eligible TS ==')
for r in range(1, 7):
    rs = [x for x in recs if x['round'] == r and x['cost'] == 3]
    if rs:
        print(f"R{r} u0 {statistics.mean(x['u0'] for x in rs):.2f} u1 {statistics.mean(x['u1'] for x in rs):.2f} "
              f"u0=1 share {sum(x['u0'] >= 0.999 for x in rs)/len(rs):.2f} e0 {statistics.mean(x['e0'] for x in rs):.1f} "
              f"ore-threshold drops {sum(x['jump'] for x in rs)}")
print('== bonus per K=1 (mean, 3-credit TS): new share / existing change ; jump cases existing change ==')
for r in range(1, 7):
    rs = [x for x in recs if x['round'] == r and x['cost'] == 3]
    if not rs:
        continue
    parts = []
    for m in ('const', 'inv', 'surplus'):
        nw = statistics.mean(x['new'][m] for x in rs)
        od = statistics.mean(x['old'][m] for x in rs)
        js = [x['old'][m] for x in rs if x['jump']]
        parts.append(f"{m} {nw:+.2f}/{od:+.2f}" + (f" jump {statistics.mean(js):+.2f}" if js else ''))
    print(f'R{r} ' + ' | '.join(parts))
print('== net 3-credit TS with bonus K (post hoc) ==')
for m in ('const', 'inv', 'surplus'):
    for K in KS:
        out = []
        for r in range(1, 7):
            rs = [x for x in recs if x['round'] == r and x['cost'] == 3]
            if rs:
                out.append(f"R{r} {statistics.mean(x['g'] + K*(x['new'][m]+x['old'][m]) for x in rs):+.1f}")
        print(f'{m} K{K}: ' + ' '.join(out))
