"""205 (E835): per-action net guide_potential gain (charges) in game 204 vs the owner's 3-5 charge scale,
plus a term decomposition of R1 trading-station candidates and of the largest real moves.

Terms are recorded by wrapping the functions guide_potential calls (top level only); 'vp' is player vp,
'misc' = total - recorded (planet_value x structures, ship_value x ships, brainstone, gaia_forming, Taklons).
"""
import collections
import functools
import gzip
import importlib
import json
import os
import sys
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
gv = __import__('guide_value')
v = tp._value
CH = 1.5

REC = collections.Counter()
DEPTH = [0]


def wrap(mod, name, label=None):
    f = getattr(mod, name)

    @functools.wraps(f)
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


for n in ('research_value', 'balanced_materials', 'materials', 'power_value', 'ships_value',
          'green_tokens_value'):
    wrap(gv, n, {'balanced_materials': 'stock', 'materials': 'stock'}.get(n))
for n in ('standings', 'gaia_value', 'expansion_value', 'research_options'):
    wrap(v, n)
for n in ('endgame_stock_vp', 'lf_power_value', 'former_qic_value', 'income_term', '_booster_value',
          'booster_pass_vp', 'station_value', 'colony_options', 'lf_research_options', 'federation_progress',
          'lf_leech_value', 'leech_value', '_guide_tiles'):
    if hasattr(tp, n):
        wrap(tp, n)
_gp = tp.guide_potential


def gp(state, seat, home):
    """Total and terms (VP)."""
    REC.clear()
    DEPTH[0] = 1
    try:
        tot = _gp(state, seat, home=home)
    finally:
        DEPTH[0] = 0
    terms = dict(REC)
    terms.pop('station_value', None)   # inside the station term (x structures, to_vp), counted in misc
    p = state['players'][seat]
    ph = state['phase']
    if not (isinstance(ph, dict) and 'Ended' in ph):
        terms['vp'] = p['vp']
    terms['misc'] = tot-sum(terms.values())
    return tot, terms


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


def diff(t0, t1):
    keys = set(t0) | set(t1)
    return {k: (t1.get(k, 0)-t0.get(k, 0))*CH for k in keys}


def fmt(d, n=6):
    items = sorted(d.items(), key=lambda kv: -abs(kv[1]))[:n]
    return ' '.join(f'{k}={x:+.1f}' for k, x in items)


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

moves = collections.defaultdict(list)   # seat -> (round, type, gain charges, terms diff)
ts_r1 = []
first_last = {}
facs = {}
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
                first_last[s_] = [gp(st, s_, homes[s_])[0], None]
        if seat in seats and is_action(st) and st['round'] >= 1 and snap['candidates']:
            home = homes[seat]
            b, bt = gp(st, seat, home)
            c = snap['candidates'][row['index']]
            e2, s2 = followup(*settle(env.fork(row['decision_id'], row['index'])), seat, home)
            a, at = gp(s2['state'], seat, home)
            moves[seat].append((st['round'], atype(c), (a-b)*CH, diff(bt, at), step))
            if st['round'] == 1 and not any(x[0] == seat for x in ts_r1):
                for i, c2 in enumerate(snap['candidates']):
                    if atype(c2) == 'Upgrade' and 'TradingStation' in json.dumps(c2['action']['to']):
                        e3, s3 = followup(*settle(env.fork(row['decision_id'], i)), seat, home)
                        a3, at3 = gp(s3['state'], seat, home)
                        ts_r1.append((seat, step, c2['action']['coord'], (a3-b)*CH, diff(bt, at3)))
        env.step(row['decision_id'], row['index'])
    final = json.loads(env.snapshot_json())['state']
    for s_ in seats:
        first_last[s_][1] = gp(final, s_, homes[s_])[0]

print('== R1 trading-station candidates (charges) ==')
for seat, step, coord, g, d in ts_r1:
    print(f'{seat} {facs[seat][:8]} step {step} {coord} gain={g:+.1f} | {fmt(d, 8)}')

print('== real moves per seat: net gain distribution (charges) ==')
for seat in range(4):
    ms = [m for m in moves[seat] if m[1] != 'Pass']
    gains = [m[2] for m in ms]
    n = len(gains)
    band = sum(3 <= g <= 5 for g in gains)
    lo = sum(g < 3 for g in gains)
    hi = sum(g > 5 for g in gains)
    big = sum(g > 10 for g in gains)
    p0, p1 = first_last[seat]
    print(f'{seat} {facs[seat][:8]} moves {n} | <3 {lo} 3-5 {band} >5 {hi} (>10 {big}) | sum {sum(gains):.0f} '
          f'| start pot {p0*CH:.0f} final {p1*CH:.0f} (final-start {(p1-p0)*CH:.0f}) ch')
    per_round = collections.defaultdict(list)
    for m in ms:
        per_round[m[0]].append(m[2])
    print('   per round median: ' + ' '.join(f'R{r} {sorted(x)[len(x)//2]:.1f}(n{len(x)})' for r, x in sorted(per_round.items())))
    for m in sorted(ms, key=lambda m: -abs(m[2]))[:3]:
        print(f'   top R{m[0]} {m[1]} step {m[4]} gain={m[2]:+.1f} | {fmt(m[3])}')

print('== real moves by type (charges): n, median, share in 3-5, share >10, top terms summed ==')
bytype = collections.defaultdict(list)
for seat in range(4):
    for m in moves[seat]:
        key = m[1]
        if key == 'Upgrade':
            key = 'Upgrade-R1' if m[0] == 1 else 'Upgrade-R2+'
        bytype[key].append(m)
for key, ms in sorted(bytype.items(), key=lambda kv: -len(kv[1])):
    g = sorted(m[2] for m in ms)
    t = collections.Counter()
    for m in ms:
        t.update(m[3])
    n = len(g)
    print(f'{key[:24]:24s} n {n:3d} med {g[n//2]:+6.1f} 3-5 {sum(3 <= x <= 5 for x in g)} >10 {sum(x > 10 for x in g)}'
          f' | {fmt({k: x/n for k, x in t.items()}, 4)}')

print('== terms summed over all real moves (charges), all seats ==')
tot = collections.Counter()
for seat in range(4):
    for m in moves[seat]:
        tot.update(m[3])
print(fmt(dict(tot), 20))
