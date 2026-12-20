"""214 (E859): refit station_gain under the current teacher (income_all 0.5, fed_progress_fixed, resource balance).
Re-score game 204 (one game, recorded moves): every Upgrade Mine->TradingStation candidate,
g = (guide_potential after settle + 3 best follow-ups - before) x 1.5 in charges (machinery of scratch_209).
station_value adds s per upper building through to_vp (1.5 charges/VP every round), so g shifts 1:1 with s:
new s(r) = old s(r) + (1.5 - mean g of the 3-credit stations in round r). Prints the guide settings used.
"""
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

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 200
TARGET = 1.5
game = next(RUN.glob('pair-*/game-*'))
fast_teacher.install()
import budget_teacher
v = tp._value
CH = 1.5
_gp = tp.guide_potential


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
stopped = False
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    G = tp._guide
    if 'old07' in sys.argv:   # sanity arm: E851 conditions (next round x 0.7, fed_progress3)
        G.update(income_all=None, income_next=0.7, fed_progress_fixed=False)
    if 'refit' in sys.argv:   # verify arm: refit values from the first run
        G.update(station_gain={2: -9.3, 3: -4.5, 4: -3.2, 5: -0.3}, station_gain_r6=1.2)
    if 'off' in sys.argv:     # E862: no station value at all (no face cost, no s)
        G.update(station_gain=None, station_gain_r6=None)
    if 'balinc' in sys.argv and not getattr(tp.income_term, 'bal', False):
        # E862 owner: resource balance also on the income term. Ore income counts only up to what the credits
        # (stock + credit income) can pay for, credit income only up to ratio x (ore stock + ore income).
        import guide_value as gv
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
        bal_term.bal = True
        tp.income_term = bal_term
    print(f"arm {arm} income_all={G.get('income_all')} income_next={G.get('income_next')} "
          f"fed_progress_fixed={G.get('fed_progress_fixed')} resource_balance={G.get('resource_balance')} "
          f"station_gain={G.get('station_gain')} r6={G.get('station_gain_r6')}")
    old = dict(G.get('station_gain') or {})
    old6 = G.get('station_gain_r6')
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
                if time.time()-t0 > LIMIT:
                    stopped = True
                    break
                home = homes[seat]
                b = _gp(st, seat, home=home)
                cr0 = credits(st, seat)
                for i in idx:
                    e2, s2 = followup(*settle(env.fork(row['decision_id'], i)), seat, home)
                    recs.append(dict(round=st['round'], cost=cr0-credits(s2['state'], seat),
                                     g=(_gp(s2['state'], seat, home=home)-b)*CH))
        env.step(row['decision_id'], row['index'])
    if stopped:
        break

print(f'TS candidates {len(recs)} seconds {time.time()-t0:.0f}' + (' STOPPED (limit)' if stopped else ''))
for r in range(1, 7):
    for c in sorted({x['cost'] for x in recs if x['round'] == r}):
        gs = [x['g'] for x in recs if x['round'] == r and x['cost'] == c]
        line = f'R{r} cost {c} n{len(gs)} mean {statistics.mean(gs):+.2f} median {statistics.median(gs):+.2f}'
        if c == 3:
            s = old6 if r >= 6 else old.get(r)
            if s is not None:
                line += f' | old s {s:+.1f} -> new s {s+TARGET-statistics.mean(gs):+.1f}'
        print(line)
