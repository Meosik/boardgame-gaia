import gzip, json, sys, collections
from gaia_rl import Environment
g = sys.argv[1]
target = int(sys.argv[2])
res = json.loads(open(g + '/result.json').read())
rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
env = Environment(res['seed'], 2000)
for i, r in enumerate(rows):
    if i == target:
        s = json.loads(env.snapshot_json())
        kinds = collections.Counter()
        feds = collections.Counter()
        for c in s['candidates']:
            a = c.get('action', c)
            kinds[a.get('type')] += 1
            if a.get('type') == 'FormFederation':
                feds[len(a.get('satellite_hexes') or [])] += 1
        print('player', s['player'], 'kinds', dict(kinds))
        print('federation satellites -> count', dict(sorted(feds.items())))
        st = s.get('state') or s
        p = st['players'][s['player']]
        print({k: p[k] for k in p if k in ('faction', 'power', 'ore', 'credits', 'knowledge', 'qic', 'federations')})
        break
    env.step(r['decision_id'], r['index'])
