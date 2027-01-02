"""E911 (ㄱ), 221 debate 1/1: replay one seat of one 221 game and, on every rs_queue_free activation, compare the move the
round_queue would have forced (round_queue.next_index, captured) with the move the teacher chose; give the range QIC of a chosen
mine. Also the QIC each seat spent in R1-R3 (net QIC drop over the seat's own moves, from the replayed states).

Same replay as scratch_220_block_trace.py (seat teacher rebuilt from the manifest, choose at each own decision, observe after
every move, 211's engine build).

  usage: scratch_221_replay.py RUN_DIR GAME_SUBDIR SEAT [--switch NAME ...] [--tail] [prefix DUMP_DIR]      e.g. lab-221-rs-queue-free-activation-r3 pair-000/game-0-A02 1
  --tail: if the recorded rows run out (no round>3 break) at the seat's own decision, run one more teacher.choose there and print a TAIL line
          (chosen action, root hits, former rule, burn_needless spy: called / live_burns / newly_blocked); exit 1 if the next actor is not the seat or choose raises.
  prefix: emulate the code before 08edbc0 (the opening budget ignores the BalTaks gaiaformer QIC) and dump a failing rollout to DUMP_DIR (GAIA_ROLLOUT_DUMP_DIR).
"""
import gzip
import json
import os
import sys
from collections import Counter
from importlib import import_module
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1',
                  GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-211-gate-ordinal-chances-engine'
os.environ['GAIA_ENGINE_COPY'] = str(ENGINE)
sys.path[:0] = [str(ENGINE), str(ROOT/'python'), str(ROOT/'tools')]
run_dir, game_sub, seat = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
switches = []
while '--switch' in sys.argv[4:]:
    at = sys.argv.index('--switch', 4)
    switches.append(sys.argv[at + 1])
    del sys.argv[at:at + 2]
tail = '--tail' in sys.argv[4:]
if tail:
    sys.argv.remove('--tail')
prefix = len(sys.argv) > 4 and sys.argv[4] == 'prefix'
if prefix:
    os.environ['GAIA_ROLLOUT_DUMP_DIR'] = str(Path(sys.argv[5]).resolve())
if not run_dir.is_absolute():
    run_dir = Path.home()/'projects/gaia-lab/gaia-rl/runs'/run_dir
manifest = json.loads((run_dir/'manifest.json').read_text())
game = run_dir/game_sub
result = json.loads((game/'result.json').read_text())
arm = 'A' if seat in result['a_seats'] else 'B'
spec = manifest['teachers'][arm]
sys.path.insert(0, spec['source'])
if switches:      # before the teacher is built: search workers fork there
    import teacher_patches as _tps
    for _name in switches:
        _tps._guide[_name] = True
    print('switches on:', switches)
if prefix:      # before the teacher is built: search workers fork at that point
    import teacher_patches as _tp
    _orig_budget_pays = _tp._budget_pays

    def _prefix_budget_pays(resources, owed_ore, owed_credits, extra_qic=0):
        return _orig_budget_pays(resources, owed_ore, owed_credits)   # pre-08edbc0: no gaiaformer QIC
    _tp._budget_pays = _prefix_budget_pays
    print('prefix mode: _budget_pays ignores extra_qic; dumps to', os.environ['GAIA_ROLLOUT_DUMP_DIR'])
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
import round_queue  # noqa: E402
import teacher_patches as tp  # noqa: E402
for _name in switches:      # again, in case the factory reset it
    tp._guide[_name] = True
from economy.teacher import range_qic  # noqa: E402

# capture: the queue's forced index (last next_index result) and whether rs_queue_free acted in this choose
cap = {'forced': None, 'hit': False}
_next_index, _rsq = round_queue.next_index, tp._rs_queue_free


def next_index_spy(*a, **k):
    cap['forced'] = _next_index(*a, **k)
    return cap['forced']


def rsq_spy(*a, **k):
    acted = _rsq(*a, **k)
    snap = a[0] if a else k.get('snapshot')
    if acted and snap.get('decision_id') == cap['root'] and snap.get('player') == seat:     # root decision, not a search fork
        cap['hit'], cap['hit_forced'] = True, cap['forced']
    return acted


round_queue.next_index, tp._rs_queue_free = next_index_spy, rsq_spy
_former = tp.academy_former_index


def former_spy(*a, **k):
    res = _former(*a, **k)
    snap = a[0] if a else k.get('snapshot')
    if res is not None and snap.get('decision_id') == cap['root'] and snap.get('player') == seat:
        cap['former'] = True
    return res


tp.academy_former_index = former_spy
_bn = tp.burn_needless_scores


def burn_needless_spy(env_, snap, scores):
    from current_actions.conservation import blocked
    root = snap.get('decision_id') == cap['root'] and snap.get('player') == seat
    live = []
    if root:
        live = [i for i, c in enumerate(snap['candidates']) if c['action'].get('type') == 'FreeAction'
                and c['action'].get('kind') == 'BurnPower' and not blocked(scores[i])]
    res = _bn(env_, snap, scores)
    if root:
        cap['bn'] = {'called': True, 'live_burns': len(live), 'newly_blocked': sum(1 for i in live if blocked(res[i]))}
    return res


tp.burn_needless_scores = burn_needless_spy


def is_mine(action):
    t = action.get('type', '') if isinstance(action, dict) else ''
    return 'Build' in t or 'Mine' in t


env = Environment(result['seed'], 2000)
teacher.bind(env)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(line) for line in f]
tot, lines, qic_spent = Counter(), [], Counter()
snapshot = json.loads(env.snapshot_json())
broke = False
for row in rows:
    state = snapshot['state']
    if state['round'] > 3:
        broke = True
        break
    actor = snapshot.get('player')
    if actor == seat:
        cap.update(forced=None, hit=False, hit_forced=None, former=False, root=snapshot.get('decision_id'), bn={'called': False})
        tp.SWITCH_HITS.clear()
        _, index = teacher.choose(snapshot)
        names = tp.root_switch_hits(snapshot)
        for name in names:
            tot['root hit ' + name] += 1
        tot['root former rule'] += cap['former']
        chosen_now = snapshot['candidates'][index]['action']
        is_burn = chosen_now.get('type') == 'FreeAction' and 'BurnPower' in json.dumps(chosen_now)
        rec_action = snapshot['candidates'][row['index']]['action']
        rec_burn = rec_action.get('type') == 'FreeAction' and 'BurnPower' in json.dumps(rec_action)
        if state['round'] == 1:
            tot['R1 burn recorded'] += rec_burn
        if state['round'] == 1 and (names or cap['former'] or is_burn or rec_burn):
            tot['R1 burn chosen'] += is_burn
            lines.append(f"  R1 step {row['step']} chose {chosen_now} agree {index == row['index']} root_hits {names}"
                         f" former {cap['former']} recorded {row['index']} recorded_action {rec_action} burn_needless {cap['bn']}")
        tot['agree'] += index == row['index']
        tot['decisions'] += 1
        recorded_hit = 'rs_queue_free' in (row.get('switch_hits') or [])
        tot['recorded hits'] += recorded_hit
        if cap['hit']:
            tot['hits'] += 1
            cands = snapshot['candidates']
            forced, chosen = cap['hit_forced'], cands[index]['action']
            if index == forced:
                kind = 'unchanged'
            elif is_mine(chosen):
                kind = 'changed to mine'
            else:
                kind = 'changed to non-mine'
            tot[kind] += 1
            q = None
            if is_mine(chosen) and chosen.get('coord'):
                try:
                    q = range_qic(state, state['players'][seat], chosen['coord'],
                                  3 if chosen['type'] in ('RoundBoosterRangeBuild', 'TwilightRangeBuild') else 0)
                except Exception as e:     # noqa: BLE001
                    q = f'err {type(e).__name__}'
            fa = cands[forced]['action'] if isinstance(forced, int) and forced < len(cands) else None
            lines.append(f"  R{state['round']} step {row['step']} {kind}: forced {fa and fa.get('type')} -> chose {chosen.get('type')}"
                         f"@{chosen.get('coord')} range_qic {q} qic_now {state['players'][seat]['resources'].get('qic')}"
                         f" recorded_hit {recorded_hit}")
    before = snapshot
    env.step(row['decision_id'], row['index'])
    snapshot = json.loads(env.snapshot_json())
    if actor is not None:
        drop = before['state']['players'][actor]['resources'].get('qic', 0) - snapshot['state']['players'][actor]['resources'].get('qic', 0)
        if drop > 0 and before['state']['round'] >= 1:
            qic_spent[actor] += drop
    teacher.observe(before, row['index'], snapshot)

fac = result['factions']
arms = {s: ('A' if s in result['a_seats'] else 'B') for s in range(len(fac))}
out = [f"221 {game_sub} s{seat} {fac[seat]} arm {arm}{' prefix' if prefix else ''} {dict(tot)}", *lines,
       '  qic spent R1-R3: ' + ' · '.join(f"{fac[s]}({arms[s]}) {qic_spent[s]}" for s in range(len(fac)))]
tail_fail = False
if tail and not broke:
    state = snapshot['state']
    actor = snapshot.get('player')
    if actor != seat or state.get('finished') or state.get('phase') == 'Finished':
        out.append(f"  TAIL next actor {actor} is not seat {seat}")
        tail_fail = True
    else:
        cap.update(forced=None, hit=False, hit_forced=None, former=False, root=snapshot.get('decision_id'), bn={'called': False})
        tp.SWITCH_HITS.clear()
        try:
            _, index = teacher.choose(snapshot)
            chosen_now = snapshot['candidates'][index]['action']
            out.append(f"  TAIL R{state['round']} step {state.get('step', 'end')} chose {chosen_now} root_hits {tp.root_switch_hits(snapshot)}"
                       f" former {cap['former']} burn_needless {cap['bn']}")
        except Exception as e:     # noqa: BLE001
            import traceback
            out.append(f"  TAIL error {type(e).__name__}: {e}\n" + traceback.format_exc())
            tail_fail = True
print('\n'.join(out))
# the lab result page keeps only the output's tail: the full lines also go to a file beside this script
with open(Path(__file__).resolve().parent/'scratch_221_out.txt', 'a') as f:
    f.write('\n'.join(out) + '\n')
if tail_fail:
    sys.exit(1)
