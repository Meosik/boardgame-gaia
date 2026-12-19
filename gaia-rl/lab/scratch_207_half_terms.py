"""207 (E840): halve one big guide_potential term at a time (standings, ships, research value, income) and re-rank
every candidate of every real action scene of game 204 (no new game). Reports per condition: share of real-move
and top-1 net gains in 3-5 charges, top-1 changes vs base, and suspect scenes: R5-R6 passes and R2-R4 scenes
with a planetary-institute upgrade candidate while the seat has none (rank of that candidate).

Halving patches the module function, so nested calls of the same function are halved too. A candidate's
after-state = settle leech + best follow-up sub-decisions by the base value (one continuation for all
conditions). One-step guide_potential ranking, not the teacher's search. Gains in charges (x1.5).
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

game = next(RUN.glob('pair-*/game-*'))
fast_teacher.install()
import budget_teacher
import guide_value as gv
v = tp._value
CH = 1.5
_gp = tp.guide_potential

# (name, module, function)
HALF = [('standings', v, 'standings'), ('ships', gv, 'ships_value'), ('research', gv, 'research_value'),
        ('income', tp, 'income_term')]
NAMES = ['base'] + [h[0] for h in HALF]


def gps(state, seat, home):
    out = [_gp(state, seat, home=home)]
    for _, mod, fn in HALF:
        f = getattr(mod, fn)
        setattr(mod, fn, lambda *a, _f=f, **k: .5*_f(*a, **k))
        try:
            out.append(_gp(state, seat, home=home))
        finally:
            setattr(mod, fn, f)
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


def is_pi(c):
    return atype(c) == 'Upgrade' and 'PlanetaryInstitute' in json.dumps(c['action'])


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
scenes = []
facs = {}
K = len(NAMES)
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
            home = homes[seat]
            b = gps(st, seat, home)
            cand = []
            for i, c in enumerate(snap['candidates']):
                e2, s2 = followup(*settle(env.fork(row['decision_id'], i)), seat, home)
                a = gps(s2['state'], seat, home)
                cand.append((i, atype(c), [(x-y)*CH for x, y in zip(a, b)], is_pi(c)))
            p = st['players'][seat]
            has_pi = any(v.kind(s['kind']) == 'PlanetaryInstitute' for s in p['structures'])
            res = p['resources']
            ranks = []
            for k in range(K):
                order = sorted(cand, key=lambda x: -x[2][k])
                ranks.append(next((r+1 for r, x in enumerate(order) if x[3]), None))
            scenes.append(dict(seat=seat, step=step, round=st['round'], ri=row['index'], n=len(cand),
                               type=atype(snap['candidates'][row['index']]),
                               real=cand[row['index']][2],
                               top=[max(cand, key=lambda x: x[2][k])[:2] + (max(x[2][k] for x in cand),) for k in range(K)],
                               pass_gain=[next((x[2][k] for x in cand if x[1] == 'Pass'), None) for k in range(K)],
                               pi_rank=ranks if (not has_pi and any(x[3] for x in cand)) else None,
                               res=(res.get('credits'), res.get('ore'), res.get('knowledge'), res.get('qic'))))
        env.step(row['decision_id'], row['index'])

print(f'scenes {len(scenes)} candidates {sum(s["n"] for s in scenes)} seconds {time.time()-t0:.0f}')
moves = [s for s in scenes if s['type'] != 'Pass']


def band(xs):
    n = len(xs)
    return f'{sum(3 <= x <= 5 for x in xs)}/{n} >10 {sum(x > 10 for x in xs)} med {sorted(xs)[n//2]:+.1f}'


print('== per condition: real move gain | top-1 gain | top-1 changed vs base (by round) ==')
for k in range(K):
    ch = [s for s in scenes if s['top'][k][0] != s['top'][0][0]]
    per = collections.Counter(s['round'] for s in ch)
    print(f'{NAMES[k]:9s} real {band([s["real"][k] for s in moves])} | top1 {band([s["top"][k][2] for s in moves])} '
          f'| changed {len(ch)} ' + ' '.join(f'R{r}:{n}' for r, n in sorted(per.items())))
    for r in range(1, 7):
        xs = [s['top'][k][2] for s in moves if s['round'] == r]
        ys = [s['real'][k] for s in moves if s['round'] == r]
        print(f'   R{r} real {band(ys)} | top1 {band(xs)}')

print('== R5-R6 real passes: resources (c,o,k,q), top-1 type per condition, pass gain - top-1 gain ==')
for s in scenes:
    if s['type'] == 'Pass' and s['round'] >= 5:
        print(f"{s['seat']} {facs[s['seat']][:8]} R{s['round']} step {s['step']} res {s['res']} | "
              + ' '.join(f"{NAMES[k]}:{s['top'][k][1][:10]}({s['pass_gain'][k]-s['top'][k][2]:+.1f})" for k in range(K)))

print('== R2-R4 scenes with a PI upgrade candidate (no PI yet): rank of best PI candidate per condition ==')
for s in scenes:
    if s['pi_rank'] and 2 <= s['round'] <= 4:
        print(f"{s['seat']} {facs[s['seat']][:8]} R{s['round']} step {s['step']} n{s['n']} real {s['type'][:12]} | "
              + ' '.join(f"{NAMES[k]}:{s['pi_rank'][k]}" for k in range(K)))
