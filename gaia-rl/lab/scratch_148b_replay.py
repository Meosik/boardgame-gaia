"""148b: replay to the crashing decision (row 26, BalTaks) and log every fixed-opening enforce call for BalTaks.

Usage (repo root):
GAIA_ENGINE_FIXES_2=1 PYTHONPATH=gaia-rl/python:gaia-rl/baseline-teacher-20260917:gaia-rl/tools \
  gaia-rl/.venv/bin/python gaia-rl/lab/scratch_148b_replay.py <game_dir>
"""
import gzip
import importlib
import json
import sys
from pathlib import Path


def main(game_dir):
    game_dir = Path(game_dir)
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    from gaia_rl import Environment
    import bgg_openings.fixed as fixed

    result = json.loads((game_dir/'result.json').read_text())
    rows = [json.loads(l) for l in gzip.open(game_dir/'decisions.jsonl.gz', 'rt')]
    seed = result['seed']
    probe = Environment(seed, 2000)
    for row in rows:
        probe.step(row['decision_id'], row['index'])
    actor = json.loads(probe.snapshot_json())['player']
    arm = 'A' if actor in result['a_seats'] else 'B'
    manifest = json.loads((game_dir.parents[1]/'manifest.json').read_text())
    spec = manifest['teachers'][arm]
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))

    inner = fixed.enforce
    log = []

    def enforce(env, snapshot, scores, memory):
        out, audit = inner(env, snapshot, scores, memory)
        p = snapshot['state']['players'][snapshot['player']]
        if p['faction'] == 'BalTaks' and snapshot['state']['round'] == 1:
            elig = audit.get('eligible_indices') or []
            log.append({'d': snapshot['decision_id'], 'mode': audit.get('mode'), 'target': audit.get('target'),
                        'completed': audit.get('completed'),
                        'st': [(s['hex'], s['kind']) for s in p['structures']],
                        'res': {k: p['resources'][k] for k in ('ore', 'credits', 'knowledge', 'qic')},
                        'tiles': p['tech_tiles'],
                        'eligible': [snapshot['candidates'][i]['action'] for i in elig][:6],
                        'live_after': sum(1 for s in out if s[0] > -1e11)})
        return out, audit
    fixed.enforce = enforce

    module, _, name = spec['factory'].partition(':')
    teacher = getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    env = Environment(seed, 2000)
    snapshot = json.loads(env.snapshot_json())
    teacher.bind(env)
    for row in rows:
        before = snapshot
        env.step(row['decision_id'], row['index'])
        snapshot = json.loads(env.snapshot_json())
        teacher.observe(before, row['index'], snapshot)
    print('actor', actor, snapshot['state']['players'][actor]['faction'], 'decision', snapshot['decision_id'])
    try:
        teacher.choose(snapshot)
        print('choose OK (no crash)')
    except Exception as exc:
        print('EXC', type(exc).__name__, str(exc)[:200])
    print('enforce calls', len(log))
    seen = set()
    for e in log:
        key = json.dumps([e['st'], e['mode'], e['res'], e['eligible']], sort_keys=True, default=str)
        if key in seen:
            continue
        seen.add(key)
        if len(seen) > 40:
            print('... more')
            break
        print(json.dumps(e, ensure_ascii=False, default=str))


if __name__ == '__main__':
    main(sys.argv[1])
