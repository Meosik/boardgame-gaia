import gzip, json, sys
from gaia_rl import Environment
g = sys.argv[1]
res = json.loads(open(g + '/result.json').read())
rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
env = Environment(res['seed'], 2000)
for i, r in enumerate(rows):
    s = json.loads(env.snapshot_json())
    cand = s['candidates'][r['index']]
    a = cand.get('action', cand)
    t = a.get('type', '')
    txt = json.dumps(a)
    if ('Upgrade' in t and 'Planetary' in txt) or 'rtifact' in txt:
        st = s.get('state') or s
        print('step', i, 'round', st.get('round'), 'seat', s['player'], txt[:160])
    env.step(r['decision_id'], r['index'])
