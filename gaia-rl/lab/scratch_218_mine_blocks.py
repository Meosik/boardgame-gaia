"""E905: why few mines in R1-R3 - per-candidate block reasons for one seat of a gate game (206-210).

One seat per process (the patches keep module-global state per seat process, like teacher_ab's worker).
Rebuilds that seat's teacher from the run manifest the way teacher_ab's worker does, replays the
recorded game with the teacher observing every move, and at each of the seat's action-phase decisions
in R1-R3 calls teacher.choose (as the real game did, so its memory matches). From the teacher's final
root scores it counts, over the mine-like candidates (type containing Build or Mine): open (not
blocked) vs blocked by reason ('conservation blocked: ...'), whether a mine was chosen, and the pass
decisions separately (the resource-holding early passes of E904). Re-choice agreement with the
recorded index is printed as the replay health check. Stops after R3.

  usage: scratch_218_mine_blocks.py RUN_DIR SEAT
"""
import gzip
import json
import math
import os
import sys
from collections import Counter
from importlib import import_module
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1',
                  GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-211-gate-ordinal-chances-engine'   # 211's build
os.environ['GAIA_ENGINE_COPY'] = str(ENGINE)
sys.path[:0] = [str(ENGINE), str(ROOT/'python'), str(ROOT/'tools')]
run_dir, seat = Path(sys.argv[1]), int(sys.argv[2])
if not run_dir.is_absolute():
    run_dir = Path.home()/'projects/gaia-lab/gaia-rl/runs'/run_dir
manifest = json.loads((run_dir/'manifest.json').read_text())
game = next(run_dir.glob('pair-*/game-*'))
result = json.loads((game/'result.json').read_text())
arm = 'A' if seat in result['a_seats'] else 'B'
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
if comparisons is not None:
    import budget_teacher
    budget_teacher.install(comparisons, max_seconds=spec.get('max_seconds'))
    if spec.get('horizon_incomes') is not None:
        budget_teacher.set_horizon(spec['horizon_incomes'])
clock = AdaptiveClock(**clock_spec)
module, _, attribute = spec['factory'].partition(':')
teacher = getattr(import_module(module), attribute)(
    result['seed'], target_seconds=clock.target_seconds, maximum_seconds=clock.long_seconds,
    adaptive_clock=clock, **spec['kwargs'])

env = Environment(result['seed'], 2000)
teacher.bind(env)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(line) for line in f]
PREFIX = 'conservation blocked: '


def is_mine(action):
    t = action.get('type', '') if isinstance(action, dict) else ''
    return 'Build' in t or 'Mine' in t


tot = Counter()
reasons_all, reasons_pass = Counter(), Counter()
dec_reasons, dec_mine_count = Counter(), Counter()
lines = []
snapshot = json.loads(env.snapshot_json())
for row in rows:
    state = snapshot['state']
    if state['round'] > 3:
        break
    if snapshot.get('player') == seat:
        _, index = teacher.choose(snapshot)
        if 'ActionPhase' in str(state['phase']):
            audit = teacher.last_audit or {}
            scores = audit.get('scores') or []
            cands = snapshot['candidates']
            recorded = cands[row['index']]['action']
            mines = [i for i, c in enumerate(cands) if is_mine(c['action'])]
            blocked = {}
            missing = []
            tot['len_mismatch'] += len(scores) != len(cands)
            for i in mines:
                if i < len(scores):
                    reason = str(scores[i][1]) if len(scores[i]) > 1 else ''
                    if reason.startswith(PREFIX) or (isinstance(scores[i][0], float) and math.isinf(scores[i][0])):
                        blocked[i] = reason[len(PREFIX):][:70] if reason.startswith(PREFIX) else reason[:70]
                else:
                    missing.append(i)
            missing_set = set(missing)
            opened = [i for i in mines if i not in blocked and i not in missing_set]
            tot['mine_missing'] += len(missing)
            if not mines:
                tot['dec_no_mine'] += 1
            elif opened:
                tot['dec_open'] += 1
            elif missing:
                tot['dec_missing_only'] += 1
            else:
                tot['dec_all_blocked'] += 1
                for r in set(blocked.values()):
                    dec_reasons[r] += 1
                n_mines = len(mines)
                dec_mine_count['1' if n_mines == 1 else '2-5' if n_mines <= 5 else '6+'] += 1
            tot['decisions'] += 1
            tot['agree'] += index == row['index']
            tot['mine_cands'] += len(mines)
            tot['mine_open'] += len(opened)
            tot['mine_chosen'] += is_mine(recorded)
            tot['decisions_with_open_mine'] += bool(opened)
            tot['decisions_with_any_mine'] += bool(mines)
            is_pass = recorded.get('type') == 'Pass'
            for r in blocked.values():
                reasons_all[r] += 1
                if is_pass:
                    reasons_pass[r] += 1
            if is_pass:
                res = state['players'][seat]['resources']
                lines.append(f"  pass R{state['round']} step {row['step']} ore {res.get('ore')} credits {res.get('credits')}: "
                             f"mine cands {len(mines)} open {len(opened)} missing {len(missing)} "
                             f"blocked {dict(Counter(blocked.values()).most_common(4))}")
    before = snapshot
    env.step(row['decision_id'], row['index'])
    snapshot = json.loads(env.snapshot_json())
    teacher.observe(before, row['index'], snapshot)

print(f"{run_dir.name[4:7]} s{seat} {result['factions'][seat]} {dict(tot)}")
print('  blocked mine reasons R1-R3 (all decisions):')
for r, n in reasons_all.most_common(8):
    print(f'    {n:4d}  {r}')
print('  all-blocked decisions by reason (each reason once per decision):')
for r, n in dec_reasons.most_common(8):
    print(f'    {n:4d}  {r}')
print(f'  all-blocked decisions by mine-candidate count: {dict(dec_mine_count)}')
print('\n'.join(lines))
