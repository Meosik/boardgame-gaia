"""217 (owner 2026-12-23 「리치 이득을 뺀 교역소와 광산의 현재 이득은?」): game 204 (one game, recorded moves),
every Mine (Build / *RangeBuild) and Mine->TradingStation candidate of a teacher seat, teacher AS INSTALLED now
(leech_a 0 (E866), charges per VP R1 1.0 .. R6 2.0 (E865), station_gain E860, income_all 0.5, fed_progress_fixed).
Machinery of scratch_215: settle + 3 best follow-ups, guide_potential diff x charges_per_vp(round) = charges.
Prints mean term split per round (and per TS cost). No value judgement.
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
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 400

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
          '_booster_value', 'station_value', 'endgame_stock_vp'):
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


def kind(c):
    a = c['action']
    if not isinstance(a, dict):
        return None
    t = a.get('type')
    if t == 'Upgrade' and a.get('to') == 'TradingStation':
        return 'TS'
    if t in ('Build', 'BuildMine', 'Mine') or str(t).endswith('RangeBuild'):
        return 'Mine'
    return None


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
    return r.get('credits', r.get('coins', 0))


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
recs = []
stopped = False
cfg = None
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    G = tp._guide
    cfg = (f"leech_a={G.get('leech_a')} cpv={[gv.CHARGES_PER_VP[r] for r in range(1, 7)]} "
           f"station_gain={G.get('station_gain')} r6={G.get('station_gain_r6')} income_all={G.get('income_all')}")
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
            idx = [(i, kind(c)) for i, c in enumerate(snap['candidates']) if kind(c)]
            if idx:
                if time.time()-t0 > LIMIT:
                    stopped = True
                    break
                home = homes[seat]
                ch = gv.charges_per_vp(st)
                b, tb = terms(st, seat, home)
                cr0 = credits(st, seat)
                chosen = row['index']
                for i, k in idx:
                    e2, s2 = followup(*settle(env.fork(row['decision_id'], i)), seat, home)
                    a, ta = terms(s2['state'], seat, home)
                    recs.append(dict(round=st['round'], kind=k, chosen=i == chosen,
                                     cost=cr0-credits(s2['state'], seat) if k == 'TS' else None,
                                     g=(a-b)*ch, td={x: (ta.get(x, 0)-tb.get(x, 0))*ch for x in set(ta) | set(tb)}))
        env.step(row['decision_id'], row['index'])
    if stopped:
        break

print(cfg)
print(f"candidates {collections.Counter(r['kind'] for r in recs)} seconds {time.time()-t0:.0f}"
      + (' STOPPED' if stopped else ''))
KEYS = ('income_term', 'stock', 'federation_progress', 'colony_options', 'expansion_value', 'standings',
        'power_value', 'research_value', 'lf_leech_value', 'leech_value', 'vp', 'misc')


def show(tag, rs):
    if not rs:
        return
    m = {k: statistics.mean(x['td'].get(k, 0) for x in rs) for k in set().union(*[x['td'] for x in rs])}
    extra = [k for k in m if k not in KEYS and abs(m[k]) >= 0.5]
    print(f"{tag} n{len(rs)} total {statistics.mean(x['g'] for x in rs):+.1f} med {statistics.median(x['g'] for x in rs):+.1f} | "
          + ' '.join(f'{k}={m.get(k, 0):+.1f}' for k in KEYS + tuple(extra) if abs(m.get(k, 0)) >= 0.05))


print('== Mine (charges, all candidates) ==')
for r in range(1, 7):
    show(f'R{r}', [x for x in recs if x['round'] == r and x['kind'] == 'Mine'])
print('== Mine, chosen moves only ==')
for r in range(1, 7):
    show(f'R{r}', [x for x in recs if x['round'] == r and x['kind'] == 'Mine' and x['chosen']])
print('== TradingStation by credit cost (3 / 6) ==')
for c in (3, 6):
    for r in range(1, 7):
        show(f'R{r} {c}cr', [x for x in recs if x['round'] == r and x['kind'] == 'TS' and x['cost'] == c])
