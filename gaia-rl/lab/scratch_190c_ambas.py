import gzip, json, sys
from gaia_rl import Environment
g = sys.argv[1]
seat = int(sys.argv[2])
upto = int(sys.argv[3])
res = json.loads(open(g + '/result.json').read())
rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
env = Environment(res['seed'], 2000)
shown = False
for i, r in enumerate(rows):
    s = json.loads(env.snapshot_json())
    st = s.get('state') or s
    if st.get('round', 0) > upto:
        break
    if s['player'] == seat:
        p = st['players'][seat]
        if not shown:
            print('keys', sorted(p)[:60])
            shown = True
        a = s['candidates'][r['index']]
        a = a.get('action', a)
        res_ = {k: p.get(k) for k in ('credits', 'ore', 'knowledge', 'qic', 'power')}
        print('R', st.get('round'), 'step', i, json.dumps(a)[:110], '|', json.dumps(res_)[:160], '| n', len(s['candidates']))
    env.step(r['decision_id'], r['index'])
