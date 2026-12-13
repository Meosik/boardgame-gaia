"""Replay check: every recorded decision's candidates[index] must equal the recorded chosen; print first mismatch."""
import gzip, json, sys
from gaia_rl import Environment
for g in sys.argv[1:]:
    res = json.loads(open(g + '/result.json').read())
    rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
    env = Environment(res['seed'], 2000)
    bad = None
    for i, r in enumerate(rows):
        s = json.loads(env.snapshot_json())
        c = s['candidates'][r['index']] if r['index'] < len(s['candidates']) else None
        if c != r['chosen'] or s['player'] != r['seat']:
            bad = (i, r['step'], json.dumps(r['chosen'])[:80], json.dumps(c)[:80])
            break
        env.step(r['decision_id'], r['index'])
    print(g.split('runs/')[-1], len(rows), 'OK' if bad is None else f'MISMATCH at {bad}')
