import gzip, json, collections
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'
def load(name):
    return [json.loads(l) for l in gzip.open(R + name + '/pair-000/game-0-A02/decisions.jsonl.gz')]
for name in ('lab-187-fedbyr3-one-game', 'lab-188-fedplan3-one-game'):
    d = load(name)
    c = collections.Counter()
    for r in d:
        if r['round'] <= 3:
            t = (r['chosen'].get('action') or {}).get('type', '?')
            c[(r['seat'], r['round'], t)] += 1
    print(name)
    for seat in range(4):
        print(' seat', seat, {k[1:]: v for k, v in sorted(c.items()) if k[0] == seat and k[2] in ('Build', 'Upgrade', 'FormFederation', 'PowerAction', 'Pass', 'EclipseAsteroidMine')})
b = load('lab-188-fedplan3-one-game')
for r in b:
    if r['seat'] == 1 and 2 <= r['round'] <= 3:
        print('HH R', r['round'], 'step', r['step'], json.dumps(r['chosen'].get('action'))[:90], json.dumps(r.get('switch_hits'))[:80])
