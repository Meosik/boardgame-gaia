"""E740 follow-up (owner 12-15 「다음.」): time 190c decisions with the engine federation flags off vs on.

The game was recorded without the flags, so the replay runs flags-off and the flags are switched on just
before the last recorded step: the engine computes (and caches) the candidates of STEP when the previous
step is applied, and every rollout fork after that regenerates with the flags on.
Usage (from gaia-rl/): python lab/scratch_192_flags_timing.py <game_dir> <step> on|off
One process per (step, mode); prints one JSON line."""
import gzip
import importlib
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
FLAGS = {'GAIA_FEDERATION_SATELLITE_CAP': '4,5', 'GAIA_FEDERATION_ONE_ROUTE': '1'}


def set_flags(on):
    for k, v in FLAGS.items():
        if on:
            os.environ[k] = v
        else:
            os.environ.pop(k, None)


def run(game_dir, step, on):
    import explain_decision as ed
    import fast_teacher
    import budget_teacher
    from gaia_rl import Environment
    fast_teacher.install()
    set_flags(False)
    actor, seed, a_seats = ed.actor_at(game_dir, step)
    arm = 'A' if actor in a_seats else 'B'
    spec = ed.load_spec(game_dir, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    teacher = getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    with gzip.open(game_dir/'decisions.jsonl.gz', 'rt') as f:
        rows = [json.loads(line) for line in f]
    t0 = time.time()
    env = Environment(seed, 2000)
    snapshot = json.loads(env.snapshot_json())
    teacher.bind(env)
    for i, row in enumerate(rows[:step]):
        if i == step - 1:
            set_flags(on)
        before = snapshot
        env.step(row['decision_id'], row['index'])
        snapshot = json.loads(env.snapshot_json())
        teacher.observe(before, row['index'], snapshot)
    replay = time.time() - t0
    if snapshot['decision_id'] != rows[step]['decision_id']:
        raise SystemExit('replay diverged from the recorded game')
    candidates = snapshot['candidates']
    kinds = {}
    for c in candidates:
        kinds[c['action'].get('type')] = kinds.get(c['action'].get('type'), 0) + 1
    drops_s, drops = None, {}
    try:
        import prefilter
        t1 = time.time()
        d = prefilter.drops(snapshot)
        drops_s = round(time.time() - t1, 2)
        for reason in d.values():
            drops[reason[:40]] = drops.get(reason[:40], 0) + 1
    except Exception as exc:  # measurement only
        drops = {'error': repr(exc)[:120]}
    t2 = time.time()
    _, chosen = teacher.choose(snapshot)
    choose_s = time.time() - t2
    audit = teacher.last_audit or {}
    timing = audit.get('timing') or {}
    plans = [(p.get('goal'), p.get('complete')) for p in audit.get('plans') or []]
    print(json.dumps({'step': step, 'flags': on, 'seat': actor, 'round': snapshot['state']['round'],
                      'faction': snapshot['state']['players'][actor]['faction'],
                      'candidates': len(candidates), 'kinds': kinds, 'replay_s': round(replay, 1),
                      'drops_s': drops_s, 'drops': drops, 'choose_s': round(choose_s, 1),
                      'stages': {k: round(v, 1) for k, v in (timing.get('stages') or {}).items() if v},
                      'chosen': candidates[chosen]['action'], 'recorded_seconds': rows[step]['seconds'],
                      'plans': plans}, ensure_ascii=False, default=str), flush=True)


def main():
    run(Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3] == 'on')


if __name__ == '__main__':
    main()
