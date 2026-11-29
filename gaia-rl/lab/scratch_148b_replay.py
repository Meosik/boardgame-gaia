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
    counter = [0]

    def enforce(env, snapshot, scores, memory):
        out, audit = inner(env, snapshot, scores, memory)
        p = snapshot['state']['players'][snapshot['player']]
        if p['faction'] == 'BalTaks' and snapshot['state']['round'] == 1:
            counter[0] += 1
            elig = audit.get('eligible_indices') or []
            live = [i for i, s in enumerate(out) if s[0] > -1e11]
            top_i = max(live, key=lambda i: out[i][0]) if live else None
            res = {k: p['resources'][k] for k in ('ore', 'credits', 'knowledge', 'qic')}
            res['power'] = p['resources'].get('power')
            log.append({'branch': id(env), 'call': counter[0], 'd': snapshot['decision_id'],
                        'mode': audit.get('mode'), 'target': audit.get('target'),
                        'completed': audit.get('completed'),
                        'st': [(s['hex'], s['kind']) for s in p['structures']],
                        'res': res,
                        'tiles': p['tech_tiles'],
                        'tracks': p.get('research_tracks'),
                        'eligible': [snapshot['candidates'][i]['action'] for i in elig],
                        'top': snapshot['candidates'][top_i]['action'] if top_i is not None else None,
                        'live_after': len(live)})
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
    last = {}
    for e in log:
        prev = last.get(e['branch'])
        if prev is not None:
            prev['next_structures'] = e['st']
            prev['next_resources'] = e['res']
            prev['next_tiles'] = e['tiles']
        last[e['branch']] = e
    out_path = sys.argv[2] if len(sys.argv) > 2 else '/tmp/148b-baltaks-enforce.jsonl.gz'
    with gzip.open(out_path, 'wt') as fh:
        for e in log:
            fh.write(json.dumps(e, ensure_ascii=False, default=str) + '\n')
    print('enforce log', out_path, 'entries', len(log))

    def labs(structs):
        return sum(1 for _, kind in structs if kind == 'ResearchLab')

    show = set()
    for i, e in enumerate(log):
        if 'next_structures' in e and labs(e['next_structures']) > labs(e['st']):
            show.add(i)
            for j in range(i - 1, -1, -1):
                if log[j]['branch'] == e['branch']:
                    show.add(j)
                    break
    for i in sorted(show):
        print(json.dumps(log[i], ensure_ascii=False, default=str))


if __name__ == '__main__':
    main(sys.argv[1])
