"""216b (E867 codex debate): leech term size per candidate at the 4 changed decisions of scratch_216.
Same replay as scratch_216; for decisions whose top-1 changes, print score(leech_a None) - score(leech_a 0)
for the old and new top-1 (= the old lf_leech_value contribution, in VP) and both scores.
"""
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
import four_factions.preparation as p
from four_factions.teacher import blocked


def is_action(st):
    phase = st['phase']
    return phase == 'ActionPhase' or (isinstance(phase, dict) and 'ActionPhase' in phase)


def best(scores):
    ok = [i for i, s in enumerate(scores) if not blocked(s)]
    return max(ok, key=lambda i: (scores[i][0], -i)) if ok else None


def label(c):
    a = c['action']
    if not isinstance(a, dict):
        return str(a)
    return f"{a.get('type')}{'->'+str(a.get('to')) if a.get('to') else ''}@{a.get('coord')}"


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    G = tp._guide
    env = Environment(seed, 2000)
    for row in rows:
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap['player']
        if seat in seats and is_action(st) and st['round'] >= 1 and len(snap['candidates']) > 1:
            G['leech_a'] = None
            on = p.Policies(shared_factions=True).rank(env, snap)
            G['leech_a'] = 0.0
            off = p.Policies(shared_factions=True).rank(env, snap)
            old, new = best(on), best(off)
            if old != new:
                cs = snap['candidates']
                print(f"R{st['round']} s{seat} {st['players'][seat]['faction']}: old {label(cs[old])} -> new {label(cs[new])} | "
                      f"leech term old {on[old][0]-off[old][0]:.2f} new {on[new][0]-off[new][0]:.2f} VP | "
                      f"on {on[old][0]:.2f}/{on[new][0]:.2f} off {off[old][0]:.2f}/{off[new][0]:.2f}")
        env.step(row['decision_id'], row['index'])
print(f"seconds {time.time()-t0:.0f}")
