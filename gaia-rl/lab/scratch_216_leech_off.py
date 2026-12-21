"""216 (E867): leech term on/off, default-ranking top-1 only (no search). Game 204 (one game, recorded moves).
Both sides: the teacher as installed (charges per VP 1.0-2.0, station_gain as is); only tp._guide['leech_a'] differs:
None (old lf_leech_value) vs 0.0. Per action decision of a teacher seat: top-1 of Policies.rank (blocked excluded),
whether owner_bans' approach ban fires, and for changed decisions the nearest-opponent distance of each top-1 coord.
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
import guide_value as gv
import owner_bans as ob

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 400
game = next(RUN.glob('pair-*/game-*'))
fast_teacher.install()
import budget_teacher
import four_factions.preparation as p
from four_factions.teacher import blocked


def is_action(st):
    phase = st['phase']
    return phase == 'ActionPhase' or (isinstance(phase, dict) and 'ActionPhase' in phase)


def top1(env, snap):
    scores = p.Policies(shared_factions=True).rank(env, snap)   # fresh memory each call (holds see no plan history)
    ok = [i for i, s in enumerate(scores) if not blocked(s)]
    return max(ok, key=lambda i: (scores[i][0], -i)) if ok else None


def label(c):
    a = c['action']
    if not isinstance(a, dict):
        return str(a)
    return f"{a.get('type')}{'->'+str(a.get('to')) if a.get('to') else ''}@{a.get('coord')}"


def opp_dist(st, seat, coord):
    opp = [str(s['hex']) for q, pl in enumerate(st['players']) if q != seat for s in pl.get('structures') or ()]
    return min((tp._hex_distance(str(coord), o) for o in opp), default=None) if coord is not None else None


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
n = 0
changed = []
approach_n = collections.Counter()
stopped = False
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    G = tp._guide
    print(f"arm {arm} leech_a={G.get('leech_a')} cpv={dict(gv.CHARGES_PER_VP)} station_gain={G.get('station_gain')} "
          f"approach={G.get('approach')} income_all={G.get('income_all')}")
    env = Environment(seed, 2000)
    for step, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap['player']
        if seat in seats and is_action(st) and st['round'] >= 1 and len(snap['candidates']) > 1:
            if time.time()-t0 > LIMIT:
                stopped = True
                break
            G['leech_a'] = None
            old = top1(env, snap)
            G['leech_a'] = 0.0
            new = top1(env, snap)
            appr = bool(ob._approach_banned(tp, st, seat, snap)) if G.get('approach') else False
            n += 1
            approach_n[appr] += 1
            if old != new:
                cs = snap['candidates']
                changed.append(dict(r=st['round'], seat=seat, fac=st['players'][seat]['faction'], appr=appr,
                                    old=label(cs[old]), new=label(cs[new]),
                                    d_old=opp_dist(st, seat, cs[old]['action'].get('coord') if isinstance(cs[old]['action'], dict) else None),
                                    d_new=opp_dist(st, seat, cs[new]['action'].get('coord') if isinstance(cs[new]['action'], dict) else None)))
        env.step(row['decision_id'], row['index'])
    if stopped:
        break

print(f"decisions {n} changed {len(changed)} approach_fired {approach_n[True]} seconds {time.time()-t0:.0f}"
      + (' STOPPED (limit)' if stopped else ''))
for c in changed:
    print(f"R{c['r']} s{c['seat']} {c['fac']} appr={int(c['appr'])} old {c['old']} d{c['d_old']} -> new {c['new']} d{c['d_new']}")
