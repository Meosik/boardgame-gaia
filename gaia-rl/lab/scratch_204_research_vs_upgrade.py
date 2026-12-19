"""204: research (+1 track level) vs best building upgrade, net guide_potential per scene; range of step gain x.

Research = candidate {"type": "ResearchAdvance", "track": ..}; upgrade = {"type": "Upgrade", "coord", "to", ..}.
After a fork every pending leech/charge decision is declined; if the same seat still has to choose
(non-action-menu decision: no Pass candidate), the follow-up maximizing guide_potential is taken (max 3 deep).
"""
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
CH = 1.5  # charges per VP
GAIN = os.environ.get('STATION_GAIN')
GAIN_R6 = os.environ.get('STATION_GAIN_R6')
print('STATION_GAIN', GAIN, 'STATION_GAIN_R6', GAIN_R6)


def is_action(st):
    phase = st['phase']
    return phase == 'ActionPhase' or (isinstance(phase, dict) and 'ActionPhase' in phase)


def atype(c):
    a = c['action']
    return a.get('type') if isinstance(a, dict) else str(a)


def is_research(c):
    return atype(c) == 'ResearchAdvance'


def is_upgrade(c):
    return atype(c) == 'Upgrade'


def settle(e):
    """Decline every pending leech/charge decision; return (env, snapshot)."""
    for _ in range(10):
        s = json.loads(e.snapshot_json())
        texts = [json.dumps(x['action']) for x in s['candidates']]
        if not any(w in t.lower() for t in texts for w in ('leech', 'decline', 'chargepower', 'charge')):
            return e, s
        k = next((j for j, t in enumerate(texts) if 'decline' in t.lower() or '"accept": false' in t), 0)
        e = e.fork(s['decision_id'], k)
    return e, json.loads(e.snapshot_json())


def followup(e, s, seat, home):
    """Same seat still to choose and not at the normal action menu: take the best follow-up (max 3 deep)."""
    did = False
    for _ in range(3):
        types = [atype(x) for x in s['candidates']]
        if s['player'] != seat or not types or 'Pass' in types:
            break
        best = None
        for j in range(len(types)):
            e2, s2 = settle(e.fork(s['decision_id'], j))
            p = tp.guide_potential(s2['state'], seat, home=home)
            if best is None or p > best[0]:
                best = (p, e2, s2)
        e, s, did = best[1], best[2], True
    return e, s, did


def stock_of(state, seat):
    player = state['players'][seat]
    g = tp._guide
    raw = v.production(state, player, include_booster=False)
    if g.get('resource_balance'):
        return gv.balanced_materials(state, player['resources'], raw[0], gv.credit_ratio(player),
                                     credit_income=raw[1] if g.get('ore_credit') else None)
    return gv.materials(state, player['resources'])


# Pass 1: first action-phase decision per (seat, round) with a research and an upgrade candidate.
_, seed, a_seats = ed.actor_at(game, 0)
env = Environment(seed, 2000)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]
scene = {}
for step, row in enumerate(rows):
    snap = json.loads(env.snapshot_json())
    st = snap['state']
    seat = snap['player']
    if (is_action(st) and 1 <= st['round'] <= 6 and not st['players'][seat]['passed']
            and (seat, st['round']) not in scene
            and any(is_research(c) for c in snap['candidates']) and any(is_upgrade(c) for c in snap['candidates'])):
        scene[(seat, st['round'])] = step
    env.step(row['decision_id'], row['index'])

# Pass 2 per arm (the arm's teacher sets the guide flags): evaluate its seats' scenes.
rec, facs = {}, {}
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    tp._guide['station_gain'] = float(GAIN) if GAIN else None
    tp._guide['station_gain_r6'] = float(GAIN_R6) if GAIN_R6 else None
    steps = {scene[k]: k for k in scene if k[0] in seats}
    env = Environment(seed, 2000)
    for step, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        for s_ in seats:
            facs.setdefault(s_, snap['state']['players'][s_]['faction'])
        if step in steps:
            seat, rnd = steps[step]
            st = snap['state']
            p0 = st['players'][seat]
            fac = p0['faction']
            home = None
            if fac not in v.HOME:
                from faction_teachers.profiles import profiles
                home = profiles()[fac].home
            base = tp.guide_potential(st, seat, home=home)
            rv0, sk0 = gv.research_value(st, p0), stock_of(st, seat)
            res, upg, tslines = [], [], []
            for i, c in enumerate(snap['candidates']):
                if not (is_research(c) or is_upgrade(c)):
                    continue
                e2, s2 = settle(env.fork(snap['decision_id'], i))
                e2, s2, did = followup(e2, s2, seat, home)
                net = tp.guide_potential(s2['state'], seat, home=home)-base
                if is_research(c):
                    g = gv.research_value(s2['state'], s2['state']['players'][seat])-rv0
                    res.append((net, c['action']['track'], did, g, stock_of(s2['state'], seat)-sk0))
                else:
                    upg.append((net, f"{json.dumps(c['action']['to'])[:14]} {c['action']['coord']}", did))
                    if 'TradingStation' in json.dumps(c['action']['to']):
                        p2 = s2['state']['players'][seat]
                        sc = p0['resources']['credits']-p2['resources']['credits']
                        so = p0['resources']['ore']-p2['resources']['ore']
                        face = (sc+so)/3*CH if rnd == 6 else sc*1.2+so*4
                        b_ = tp.station_value(st)-face
                        i_ = (tp.income_term(s2['state'], p2)-tp.income_term(st, p0))*CH
                        t_ = net*CH
                        tslines.append(f"    ts {c['action']['coord']} paid c={sc} o={so} | base={b_:.2f} income={i_:.2f} other={t_-b_-i_:.2f} total={t_:.2f}")
            rec[(seat, rnd)] = (step, res, upg, tslines)
        env.step(row['decision_id'], row['index'])

out = []
allres = []
for seat in range(4):
    fac = facs.get(seat, '?')[:8]
    for rnd in range(1, 7):
        if (seat, rnd) not in rec:
            print(f'{seat} {fac} R{rnd} -')
            continue
        step, res, upg, tslines = rec[(seat, rnd)]
        R, tr, rdid, g, K = max(res, key=lambda x: x[0])
        U, ud, udid = max(upg, key=lambda x: x[0])
        low, high = g-R, g-R+U
        ok = 0 < R < U
        out.append((rnd, R, U, low, high, ok))
        print(f'{"[R6] " if rnd == 6 else ""}{seat} {fac} R{rnd} {step} | research {tr[:5]}{"+fu" if rdid else ""} R={R:.2f} (g={g:.2f} K={K:.2f})'
              f' | upgrade {ud}{"+fu" if udid else ""} U={U:.2f}'
              f' | x [{low:.2f}, {high:.2f}] VP = [{low*CH:.2f}, {high*CH:.2f}] ch{" | ok_now" if ok else ""}')
        for net, trk, did, g_, K_ in sorted(res, key=lambda x: -x[0]):
            allres.append((rnd, net, g_, K_))
            print(f"    res {trk[:8]}{'+fu' if did else ''} net={net:.2f} g={g_:.2f} K={K_:.2f} rest={net-g_-K_:.2f}")
        for line in tslines:
            print(line)


def summary(label, sel):
    sub = [r for r in out if sel(r[0])]
    if not sub:
        print(label, 'no scenes')
        return
    lo, hi = max(r[3] for r in sub), min(r[4] for r in sub)
    print(f'{label}: scenes {len(sub)} R>0 {sum(r[1] > 0 for r in sub)} R<U {sum(r[1] < r[2] for r in sub)} '
          f'both {sum(r[5] for r in sub)} | intersection x [{lo*CH:.2f}, {hi*CH:.2f}] ch '
          f'({"empty" if lo > hi else "nonempty"})')
    ar = [x for x in allres if sel(x[0])]
    if ar:
        rests = [x[1]-x[2]-x[3] for x in ar]
        print(f'  all research candidates: n {len(ar)} net<=0 {sum(x[1] <= 0 for x in ar)} '
              f'net [{min(x[1] for x in ar):.2f}, {max(x[1] for x in ar):.2f}] '
              f'rest [{min(rests):.2f}, {max(rests):.2f}] '
              f'g [{min(x[2] for x in ar):.2f}, {max(x[2] for x in ar):.2f}] '
              f'K [{min(x[3] for x in ar):.2f}, {max(x[3] for x in ar):.2f}]')


summary('R1-R5', lambda r: r <= 5)
summary('R1-R3', lambda r: r <= 3)
summary('R6', lambda r: r == 6)
