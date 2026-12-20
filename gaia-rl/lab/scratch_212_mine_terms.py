"""212 (E854 codex debate 1/1): Mine build candidates in game 204 (one game), net gain split by guide_potential
term, under the current income (next round x 0.7) and all remaining rounds x 0.5. Machinery as scratch_209/211.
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

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 200
game = next(RUN.glob('pair-*/game-*'))
fast_teacher.install()
import budget_teacher
import guide_value as gv
v = tp._value
CH = 1.5
ARMS = (('next0.7', 0.7, 1.0), ('all0.5', None, 0.5))
MODE = [ARMS[0]]
_it = tp.income_term


def income_term(state, player):
    _, nxt, k = MODE[0]
    tp._guide['income_next'] = nxt
    return k*_it(state, player)


tp.income_term = income_term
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


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
recs = []
stopped = False
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    saved = tp._guide.get('income_next')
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
            idx = [i for i, c in enumerate(snap['candidates']) if atype(c) == 'Build']
            if idx:
                if time.time()-t0 > LIMIT:
                    stopped = True
                    break
                home = homes[seat]
                for i in idx:
                    td = {}
                    for m in ARMS:
                        MODE[0] = m
                        t_b = terms(st, seat, home)
                        _, s2 = followup(*settle(env.fork(row['decision_id'], i)), seat, home)
                        t_a = terms(s2['state'], seat, home)
                        td[m[0]] = {k: (t_a.get(k, 0)-t_b.get(k, 0))*CH for k in set(t_a) | set(t_b)}
                    MODE[0] = ARMS[0]
                    recs.append(dict(round=st['round'], real=(row['index'] == i), td=td))
        tp._guide['income_next'] = saved
        env.step(row['decision_id'], row['index'])
    if stopped:
        break

print(f'mine candidates {len(recs)} real {sum(r["real"] for r in recs)} seconds {time.time()-t0:.0f}'
      + (' STOPPED (limit)' if stopped else ''))
FIRST = ('income_term', 'stock', 'federation_progress', 'lf_leech_value', 'vp', 'misc')
for m in ARMS:
    print(f'== {m[0]} mean term gain (charges) ==')
    for r in range(1, 7):
        rs = [x['td'][m[0]] for x in recs if x['round'] == r]
        if not rs:
            continue
        mean = {k: sum(x.get(k, 0) for x in rs)/len(rs) for k in set().union(*rs)}
        extra = sorted((k for k in mean if k not in FIRST and abs(mean[k]) >= 0.5), key=lambda k: -abs(mean[k]))
        print(f'R{r} n{len(rs)} total {sum(mean.values()):+.1f} | '
              + ' '.join(f'{k}={mean.get(k, 0):+.1f}' for k in FIRST + tuple(extra)))
