"""206 (E837 follow-up): re-rank every candidate of every real action scene of game 204 under three trial
conditions of guide_potential and compare with the current terms.

  base : current guide_potential
  inc1 : income_term counts only the next round's income (not every remaining round)
  nofp : federation_progress = 0
  nofp+: same ranking as nofp; separately sums the real moves' net gain (nofp) from building the
         federation's buildings to forming it, per formed federation

A candidate's after-state = settle leech + best follow-up sub-decisions by the base value (one continuation for
all conditions). Gains in charges (x1.5). Ranking = one-step guide_potential only, not the teacher's search.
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

# E839: term recording (as scratch_205) for the top-1 candidate of each condition.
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
_fp = tp.federation_progress
_incomes = gv.incomes_value


def incomes_next(state, income):
    return gv.income_value(state, income) if state['round'] < 6 else 0.0


def income_next(state, player):
    gv.incomes_value = incomes_next
    try:
        return _income(state, player)
    finally:
        gv.incomes_value = _incomes


def gps(state, seat, home):
    """(base, inc1, nofp) guide_potential."""
    out = [_gp(state, seat, home=home)]
    tp.income_term = income_next
    try:
        out.append(_gp(state, seat, home=home))
    finally:
        tp.income_term = _income
    tp.federation_progress = lambda s, p: 0.0
    try:
        out.append(_gp(state, seat, home=home))
    finally:
        tp.federation_progress = _fp
    return out


def terms(state, seat, home, k):
    """Term breakdown (VP) of guide_potential under condition k; misc = total - recorded - vp."""
    REC.clear()
    DEPTH[0] = 1
    try:
        if k == 1:
            tp.income_term = income_next
        if k == 2:
            tp.federation_progress = lambda s, p: 0.0
        tot = _gp(state, seat, home=home)
    finally:
        tp.income_term, tp.federation_progress = _income, _fp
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


def kind(m):
    t = m['type']
    if t == 'Upgrade':
        return 'Upgrade-R1' if m['round'] == 1 else 'Upgrade-R2+'
    return t


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
scenes = []   # dicts per real scene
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
            if time.time()-t0 > LIMIT:
                stopped = True
                break
            home = homes[seat]
            b = gps(st, seat, home)
            fed0 = set(map(str, st['players'][seat].get('federated_hexes') or []))
            cand = []
            real = None
            best_st = [None]*3
            for i, c in enumerate(snap['candidates']):
                e2, s2 = followup(*settle(env.fork(row['decision_id'], i)), seat, home)
                a = gps(s2['state'], seat, home)
                g = [(x-y)*CH for x, y in zip(a, b)]
                cand.append((i, atype(c), g))
                for k in range(3):
                    if best_st[k] is None or g[k] > best_st[k][0]:
                        best_st[k] = (g[k], s2['state'])
                if i == row['index']:
                    fed1 = set(map(str, s2['state']['players'][seat].get('federated_hexes') or []))
                    coord = c['action'].get('coord') if isinstance(c['action'], dict) else None
                    real = dict(g=g, new_fed=sorted(fed1-fed0), coord=str(coord) if coord is not None else None)
            top = [max(cand, key=lambda x: x[2][k]) for k in range(3)]
            scenes.append(dict(seat=seat, step=step, ri=row['index'], round=st['round'], type=atype(snap['candidates'][row['index']]),
                               n=len(cand), real=real, top=[(t[0], t[1], t[2][k]) for k, t in enumerate(top)],
                               tdiff=[tdiff(terms(st, seat, home, k), terms(best_st[k][1], seat, home, k))
                                      for k in range(3)]))
        env.step(row['decision_id'], row['index'])
    if stopped:
        break

el = time.time()-t0
print(f'scenes {len(scenes)} candidates {sum(s["n"] for s in scenes)} seconds {el:.0f}' + (' STOPPED (limit)' if stopped else ''))
NAMES = ('base', 'inc1', 'nofp')


def band(xs):
    n = len(xs)
    return f'{sum(3 <= x <= 5 for x in xs)}/{n} (<3 {sum(x < 3 for x in xs)}, >10 {sum(x > 10 for x in xs)}, med {sorted(xs)[n//2]:+.1f})' if n else '-'


print('== top-1 changed vs base (scenes) ==')
for k in (1, 2):
    ch = [s for s in scenes if s['top'][k][0] != s['top'][0][0]]
    per = collections.Counter(s['round'] for s in ch)
    flips = collections.Counter(f"{s['top'][0][1]}->{s['top'][k][1]}" for s in ch)
    print(f'{NAMES[k]}: {len(ch)}/{len(scenes)} | by round ' + ' '.join(f'R{r} {n}' for r, n in sorted(per.items()))
          + ' | ' + ', '.join(f'{f} {n}' for f, n in flips.most_common(5)))
print('top-1 = real move: ' + ' '.join(f'{NAMES[k]} {sum(s["top"][k][0] == s["ri"] for s in scenes)}' for k in range(3)))

real_moves = [s for s in scenes if s['type'] != 'Pass']
for label, pick in (('real move', lambda s, k: s['real']['g'][k]), ('top-1 of condition', lambda s, k: s['top'][k][2])):
    print(f'== {label}: net gain in 3-5 charges ==')
    for k in range(3):
        print(f'  {NAMES[k]} all ' + band([pick(s, k) for s in real_moves]))
        for r in range(1, 7):
            xs = [pick(s, k) for s in real_moves if s['round'] == r]
            print(f'    R{r} ' + band(xs))
    by = collections.defaultdict(list)
    for s in real_moves:
        by[kind(s)].append(s)
    for key, ss in sorted(by.items(), key=lambda kv: -len(kv[1])):
        print(f'  {key[:22]:22s} ' + ' | '.join(f'{NAMES[k]} ' + band([pick(s, k) for s in ss]) for k in range(3)))

print('== nofp+: build-to-form net gain per formed federation (nofp gains, charges) ==')
for s in scenes:
    if not s['real']['new_fed']:
        continue
    hexes = set(s['real']['new_fed'])
    builds = [x for x in scenes if x['seat'] == s['seat'] and x['step'] < s['step'] and x['real']['coord'] in hexes]
    tot_nofp = sum(x['real']['g'][2] for x in builds) + s['real']['g'][2]
    tot_base = sum(x['real']['g'][0] for x in builds) + s['real']['g'][0]
    print(f"{s['seat']} {facs[s['seat']][:8]} R{s['round']} step {s['step']} hexes {len(hexes)} build moves {len(builds)} "
          f"| nofp sum {tot_nofp:+.1f} (form {s['real']['g'][2]:+.1f}) per move {tot_nofp/(len(builds)+1):+.1f} "
          f"| base sum {tot_base:+.1f} (form {s['real']['g'][0]:+.1f})")

print('== E839 top-1 candidate gain by term, mean per scene (charges), condition x round ==')
for k in range(3):
    for r in (None, 1, 2, 3, 4, 5, 6):
        ss = [s for s in scenes if r is None or s['round'] == r]
        if not ss:
            continue
        t = collections.Counter()
        for s in ss:
            t.update(s['tdiff'][k])
        mean = {key: x/len(ss) for key, x in t.items()}
        tot = sum(mean.values())
        items = sorted(mean.items(), key=lambda kv: -abs(kv[1]))[:8]
        print(f"{NAMES[k]} {'all' if r is None else 'R%d' % r} n{len(ss)} total {tot:+.1f} | "
              + ' '.join(f'{key}={x:+.1f}' for key, x in items))
