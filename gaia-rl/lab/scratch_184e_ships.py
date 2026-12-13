import gzip, json, sys, collections
from gaia_rl import Environment
SHIPS = ('Rebellion', 'Eclipse', 'Twilight', 'TFMars', 'Spaceship')
g = sys.argv[1]
res = json.loads(open(g + '/result.json').read())
rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
env = Environment(res['seed'], 2000)
legal = collections.defaultdict(set)   # (seat, round) -> action types legal at some decision
used = collections.defaultdict(list)
for r in rows:
    s = json.loads(env.snapshot_json())
    seat, rnd = s['player'], s['state'].get('round')
    for c in s['candidates']:
        t = c.get('action', c).get('type', '')
        if t.startswith(SHIPS):
            legal[(seat, rnd)].add(t)
    a = s['candidates'][r['index']]
    t = a.get('action', a).get('type', '')
    if t.startswith(SHIPS):
        used[(seat, rnd)].append(t)
    env.step(r['decision_id'], r['index'])
names = ['Ambas', 'HadschHallas', 'Xenos', 'Terrans']
for seat in range(4):
    print(names[seat])
    for rnd in range(1, 7):
        L = sorted(legal[(seat, rnd)])
        U = used[(seat, rnd)]
        print(f'  R{rnd} used {U} | legal-not-used {[x for x in L if x not in U]}')
