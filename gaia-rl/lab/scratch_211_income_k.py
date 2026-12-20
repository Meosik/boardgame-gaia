"""211 (owner 2026-12-21): income term = k x all remaining incomes (k 0.3 / 0.5) vs current next-round x 0.7.
Re-score game 204 (one game) building candidates: Mine build, Upgrade to TS / ResearchLab / PI / Academy.
Machinery as scratch_209: g = (guide_potential after settle + 3 best follow-ups - before) x 1.5, in charges,
follow-ups chosen under the same arm. Other settings as recorded (station_gain dict stays on).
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

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 240
game = next(RUN.glob('pair-*/game-*'))
fast_teacher.install()
import budget_teacher
v = tp._value
CH = 1.5
ARMS = (('next0.7', 0.7, 1.0), ('all0.5', None, 0.5), ('all0.3', None, 0.3))
MODE = [ARMS[0]]
_it = tp.income_term


def income_term(state, player):
    _, nxt, k = MODE[0]
    tp._guide['income_next'] = nxt
    return k*_it(state, player)


tp.income_term = income_term
_gp = tp.guide_potential
TYPES = collections.Counter()


def is_action(st):
    phase = st['phase']
    return phase == 'ActionPhase' or (isinstance(phase, dict) and 'ActionPhase' in phase)


def atype(c):
    a = c['action']
    return a.get('type') if isinstance(a, dict) else str(a)


def target(c):
    a = c['action']
    if not isinstance(a, dict):
        return None
    t = a.get('type')
    if t == 'Upgrade':
        return a.get('to')
    if t in ('Build', 'BuildMine', 'Mine'):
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
            for c in snap['candidates']:
                TYPES[atype(c)] += 1
            idx = [i for i, c in enumerate(snap['candidates']) if target(c)]
            if idx:
                if time.time()-t0 > LIMIT:
                    stopped = True
                    break
                home = homes[seat]
                for i in idx:
                    g = {}
                    for m in ARMS:
                        MODE[0] = m
                        b = _gp(st, seat, home=home)
                        _, s2 = followup(*settle(env.fork(row['decision_id'], i)), seat, home)
                        g[m[0]] = (_gp(s2['state'], seat, home=home)-b)*CH
                    MODE[0] = ARMS[0]
                    recs.append(dict(round=st['round'], tgt=target(snap['candidates'][i]),
                                     real=(row['index'] == i), g=g))
        tp._guide['income_next'] = saved
        env.step(row['decision_id'], row['index'])
    if stopped:
        break

print(f'candidates {len(recs)} real {sum(r["real"] for r in recs)} seconds {time.time()-t0:.0f}'
      + (' STOPPED (limit)' if stopped else ''))
print('types seen', dict(TYPES.most_common(12)))
print('mean g (charges) by building x round: ' + ' / '.join(m[0] for m in ARMS))
for tgt in ('Mine', 'TradingStation', 'ResearchLab', 'PlanetaryInstitute', 'Academy'):
    for r in range(1, 7):
        rs = [x for x in recs if x['tgt'] == tgt and x['round'] == r]
        if rs:
            print(f'{tgt[:6]} R{r} n{len(rs)} real{sum(x["real"] for x in rs)} '
                  + ' / '.join(f'{statistics.mean(x["g"][m[0]] for x in rs):+.1f}' for m in ARMS))
