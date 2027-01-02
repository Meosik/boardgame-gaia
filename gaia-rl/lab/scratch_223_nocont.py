"""E914 (ㄱ): reproduce 223 pair-006/game-1-A13 'No eligible continuation' (BalTaks, arm A) from its dump.

Loads the dumped rollout state into the engine, rebuilds the arm's teacher (same as scratch_221_replay.py), takes the dumped
scores and asks each opening select_action layer which candidates it leaves open.

  usage: scratch_223_nocont.py DUMP.json.gz RUN_DIR ARM
"""
import ast
import gzip
import json
import os
import sys
from importlib import import_module
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1',
                  GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-211-gate-ordinal-chances-engine'
os.environ['GAIA_ENGINE_COPY'] = str(ENGINE)
sys.path[:0] = [str(ENGINE), str(ROOT/'python'), str(ROOT/'tools')]
dump_path, run_dir, arm = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
dump = json.load(gzip.open(dump_path))
manifest = json.loads((run_dir/'manifest.json').read_text())
spec = manifest['teachers'][arm]
sys.path.insert(0, spec['source'])
clock_spec = dict(manifest['clock'])
if clock_spec.pop('fast_copy', False):
    import fast_teacher
    fast_teacher.install()
from gaia_rl import Environment  # noqa: E402
from faction_teachers.clock import AdaptiveClock  # noqa: E402
comparisons = clock_spec.pop('comparisons', None)
clock_spec.pop('preset', None)
if spec.get('comparisons') is not None:
    comparisons = spec['comparisons']
import budget_teacher  # noqa: E402
budget_teacher.install(comparisons, max_seconds=spec.get('max_seconds'))
if spec.get('horizon_incomes') is not None:
    budget_teacher.set_horizon(spec['horizon_incomes'])
clock = AdaptiveClock(**clock_spec)
module, _, attribute = spec['factory'].partition(':')
teacher = getattr(import_module(module), attribute)(
    'x', target_seconds=clock.target_seconds, maximum_seconds=clock.long_seconds, adaptive_clock=clock, **spec['kwargs'])

import bgg_openings.planning as planning  # noqa: E402
from bgg_openings.catalog import parse_buildings  # noqa: E402
from current_actions.conservation import blocked  # noqa: E402
import teacher_patches as tp  # noqa: E402

cur = dump['current']
env = Environment.from_state_json(json.dumps(cur['state']), 2000)
snap = json.loads(env.snapshot_json())
same = [c['action'] for c in snap['candidates']] == [c['action'] for c in cur['candidates']]
print('candidates match dump:', same, len(snap['candidates']), 'decision', snap['decision_id'], 'player', snap['player'])
scores = [ast.literal_eval(c['score']) for c in dump['candidates']]
open_ = [i for i, s in enumerate(scores) if not blocked(s)]
print('open in rollout scores:', open_, [snap['candidates'][i]['action'] for i in open_])
seat = snap['player']                          # the dumped rollout seat, not a fixed number
goal = ast.literal_eval(dump['goal']) if isinstance(dump['goal'], str) else dump['goal']
print('seat', seat, snap['state']['players'][seat]['faction'], 'goal', goal.get('name'), goal.get('target'))
target = parse_buildings(goal['target'])       # the dump's own opening target
deadline = 10**12
import bgg_openings.fixed as fixed  # noqa: E402
real_gq = fixed._gaiaformer_qic
print('held', snap['state']['players'][seat]['resources'], 'gaiaformer qic', real_gq(snap['state']['players'][seat]))
# same state twice: conversion counted (current code) vs not counted (pre-08edbc0 behaviour)
for label, gq in (('without gaiaformer QIC (pre-fix)', lambda p: 0), ('with gaiaformer QIC (08edbc0)', real_gq)):
    fixed._gaiaformer_qic = gq
    masked = tp.opening_budget_scores(env, snap, scores, target, deadline)
    left = [i for i in open_ if not blocked(masked[i])]
    print(label, '| open after budget:', left, '| select_action ->', planning.select_action(env, snap, scores, target, None, deadline))
fixed._gaiaformer_qic = real_gq
# raw budget verdict per open move, BEFORE a37cda5's "never empty" restore (codex memo E916): same test as
# opening_budget_scores' loop body (chain upgrade and still_owed (0,0) pass, else _budget_pays after the move)
from dataclasses import asdict  # noqa: E402
from bgg_openings.inventory import building_counts  # noqa: E402
me = snap['state']['players'][seat]
cur_counts = building_counts(me)
dist = planning.distance_to(cur_counts, target, me['faction'])
owed = tp.chain_costs(cur_counts, target, me['faction'], tp._trading_station_credits(snap, me))
print('owed', owed, 'budget pays now (gq 0 / real):', tp._budget_pays(me['resources'], *owed),
      tp._budget_pays(me['resources'], *owed, extra_qic=real_gq(me)))
for i in open_:
    after = json.loads(env.fork(snap['decision_id'], i).snapshot_json())
    p = after['state']['players'][seat]
    counts = building_counts(p)
    rem = planning.distance_to(counts, target, me['faction'])
    chain = rem is not None and rem < dist and sum(asdict(counts).values()) == sum(asdict(cur_counts).values())
    still = (tp.chain_costs(counts, target, me['faction'], tp._trading_station_credits(snap, me)) if rem is not None else None) or owed
    verdict = {g: ('pass' if chain or still == (0, 0) or tp._budget_pays(p['resources'], *still, extra_qic=q) else 'BLOCK')
               for g, q in (('gq0', 0), ('real', real_gq(p)))}
    print(' raw budget', i, snap['candidates'][i]['action'], 'after', p['resources']['ore'], p['resources']['credits'],
          p['resources']['qic'], p['resources']['power'], 'still owed', still, verdict)
# walk the select_action wrapper chain by closure
fn, depth = planning.select_action, 0
while fn is not None and depth < 12:
    flags = sorted(k for k in vars(fn) if k.startswith('_') and k != '__wrapped__')
    print(' layer', depth, fn.__module__, fn.__qualname__, flags)
    cells = [c.cell_contents for c in (fn.__closure__ or []) if callable(getattr(c, 'cell_contents', None))]
    inner = [c for c in cells if getattr(c, '__name__', '') in ('select_action', 'institute_first_select')]
    fn = inner[0] if inner else None
    depth += 1
