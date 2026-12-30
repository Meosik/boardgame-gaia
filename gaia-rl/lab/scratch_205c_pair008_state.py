"""205c pair-008: replay both games to given steps; print HadschHallas resources and whether a credit terraform /
the -6,6 and -6,2 builds are legal there. Usage (via tools/lab_env_run.py): <pair dir> <seat> <step> [<step> ...]"""
import gzip, json, os, sys
from pathlib import Path

pair, seat, steps = Path(sys.argv[1]), int(sys.argv[2]), [int(s) for s in sys.argv[3:]]
from gaia_rl import Environment

KEYS = ('credits', 'ore', 'knowledge', 'qic', 'power')
for g in sorted(p for p in pair.iterdir() if p.name.startswith('game-')):
    result = json.loads((g/'result.json').read_text())
    env = Environment(result['seed'], 2000)
    rows = [json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')]
    for step, row in enumerate(rows):
        if step > max(steps):
            break
        snap = json.loads(env.snapshot_json())
        if step in steps:
            st, who = snap['state'], snap['player']
            p = st['players'][seat]
            res = {k: p.get(k) for k in KEYS if k in p} or {k: p.get('resources', {}).get(k) for k in KEYS}
            acts = [c['action'] for c in snap['candidates']] if who == seat else []
            credit_tf = sorted({a.get('coord') for a in acts if a.get('type') == 'SpaceshipCreditTerraform'})
            builds = sorted({a.get('coord') for a in acts if a.get('type') in ('Build', 'TwilightRangeBuild')})
            chosen = snap['candidates'][row['index']]['action']
            print(g.name, 'step', step, 'R', st['round'], 'to move', who, 'HH', res,
                  'credit_tf', credit_tf, 'builds', builds[:12], 'n_cand', len(acts), 'chosen', chosen.get('type'), chosen.get('coord', chosen.get('ship')))
        env.step(row['decision_id'], row['index'])
