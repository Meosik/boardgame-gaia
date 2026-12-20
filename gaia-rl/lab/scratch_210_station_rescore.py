"""210 (E851 debate 1/1 follow-up): re-score game 204 TradingStation candidates with the station correction
off (station_gain=None, station_gain_r6=None) and on (current dict). Machinery as scratch_209.

Per TS candidate: total net gain g (charges, after leech settle + 3 best follow-up sub-decisions) in both arms,
and the rank of the TS candidate among all candidates (settle only, no follow-up) in both arms.
Group (after-state, the upgraded building's next step):
  ready   = a Research Lab or PI is still in supply and the player can pay it now (lab 5c+3o, PI 6c+4o)
  short   = one is in supply but not affordable now
  none    = neither in supply
Path compared = the recorded decision row has a complete comparison whose goal is Science/Qic/PI at this coord
or big-first-Science/PlanetaryInstitute ('unsearched' count also shown).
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

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 400
game = next(RUN.glob('pair-*/game-*'))
fast_teacher.install()
import budget_teacher
CH = 1.5
_gp = tp.guide_potential
SUPPLY = {'lab': 3, 'pi': 1}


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


def count(player, kind):
    """Built count of a structure kind; structures is a list of dicts or a dict, names vary."""
    keys = {'lab': ('researchlab', 'research_lab', 'science'), 'pi': ('planetaryinstitute', 'planetary_institute')}[kind]
    st = player.get('structures')
    n = 0
    items = st.values() if isinstance(st, dict) else (st or [])
    for x in items:
        text = json.dumps(x).lower().replace(' ', '')
        n += any(k in text for k in keys)
    return n


def group(state, seat):
    p = state['players'][seat]
    r = p['resources']
    c, o = r.get('credits', r.get('coins', 0)), r.get('ore', 0)
    opts = []
    if count(p, 'lab') < SUPPLY['lab']:
        opts.append(c >= 5 and o >= 3)
    if count(p, 'pi') < SUPPLY['pi']:
        opts.append(c >= 6 and o >= 4)
    if not opts:
        return 'none'
    return 'ready' if any(opts) else 'short'


def path_compared(row, coord):
    for x in row.get('compared') or []:
        name = x['goal']
        if not x.get('complete'):
            continue
        if name.startswith('big-first-Science') or name.startswith('big-first-PlanetaryInstitute'):
            return 'yes'
        head, _, at = name.partition('@')
        if at == coord and head in ('Science', 'Qic', 'PlanetaryInstitute', 'Government'):
            return 'yes'
    return 'no'


def set_arm(arm, saved):
    if arm == 'off':
        tp._guide['station_gain'] = None
        tp._guide['station_gain_r6'] = None
    else:
        tp._guide['station_gain'] = saved[0]
        tp._guide['station_gain_r6'] = saved[1]


def ranks(env, snap, seat, home):
    out = []
    for j, c in enumerate(snap['candidates']):
        _, s2 = settle(env.fork(snap['decision_id'], j))
        out.append(_gp(s2['state'], seat, home=home))
    return out


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
recs = []
stopped = False
printed = False
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    saved = (tp._guide.get('station_gain'), tp._guide.get('station_gain_r6'))
    homes = {}
    facs = {}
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
                if fac not in tp._value.HOME:
                    from faction_teachers.profiles import profiles
                    homes[s_] = profiles()[fac].home
        if seat in seats and is_action(st) and st['round'] >= 1 and snap['candidates']:
            idx = [i for i, c in enumerate(snap['candidates']) if is_ts(c)]
            if idx:
                if time.time()-t0 > LIMIT:
                    stopped = True
                    break
                if not printed:
                    print('structures sample', json.dumps(st['players'][seat].get('structures'))[:300])
                    printed = True
                home = homes[seat]
                per = {}
                for a in ('off', 'on'):
                    set_arm(a, saved)
                    b = _gp(st, seat, home=home)
                    allp = ranks(env, snap, seat, home)
                    order = sorted(range(len(allp)), key=lambda j: -allp[j])
                    best_non = max((allp[j] for j in range(len(allp)) if j not in idx), default=b)
                    gs = {}
                    for i in idx:
                        e2, s2 = followup(*settle(env.fork(snap['decision_id'], i)), seat, home)
                        gs[i] = ((_gp(s2['state'], seat, home=home)-b)*CH, order.index(i)+1,
                                 (allp[i]-best_non)*CH)
                    per[a] = gs
                set_arm('on', saved)
                for i in idx:
                    coord = snap['candidates'][i]['action'].get('coord')
                    _, s1 = settle(env.fork(snap['decision_id'], i))
                    recs.append(dict(round=st['round'], fac=facs[seat], coord=coord, real=(row['index'] == i),
                                     chosen_ts=any(row['index'] == j for j in idx), group=group(s1['state'], seat),
                                     path=path_compared(row, coord), unsearched=row.get('unsearched_comparisons'),
                                     g_off=per['off'][i][0], g_on=per['on'][i][0],
                                     rank_off=per['off'][i][1], rank_on=per['on'][i][1],
                                     gap_off=per['off'][i][2], gap_on=per['on'][i][2], n=len(snap['candidates'])))
        env.step(row['decision_id'], row['index'])
    if stopped:
        break

print(f'TS candidates {len(recs)} real {sum(r["real"] for r in recs)} seconds {time.time()-t0:.0f}'
      + (' STOPPED (limit)' if stopped else ''))
print('round fac coord real group path | g_off g_on | rank_off rank_on /n | gap_vs_best_nonTS off on')
for r in recs:
    print(f'R{r["round"]} {r["fac"][:9]:9} {r["coord"]:>6} {"*" if r["real"] else " "} {r["group"]:5} {r["path"]:3}'
          f' | {r["g_off"]:+6.1f} {r["g_on"]:+6.1f} | {r["rank_off"]:3} {r["rank_on"]:3} /{r["n"]}'
          f' | {r["gap_off"]:+6.1f} {r["gap_on"]:+6.1f}')
print('== group x path: n, mean g_off, mean g_on, top-1 off/on ==')
cells = collections.defaultdict(list)
for r in recs:
    cells[(r['group'], r['path'])].append(r)
for key in sorted(cells):
    rs = cells[key]
    n = len(rs)
    print(f'{key[0]:5} path={key[1]:3} n{n} g_off {sum(x["g_off"] for x in rs)/n:+.1f} g_on {sum(x["g_on"] for x in rs)/n:+.1f}'
          f' top1 off {sum(x["rank_off"] == 1 for x in rs)} on {sum(x["rank_on"] == 1 for x in rs)}'
          f' real {sum(x["real"] for x in rs)}')
