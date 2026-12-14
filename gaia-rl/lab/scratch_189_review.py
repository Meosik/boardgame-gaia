import gzip, json, collections
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'
def load(name):
    return [json.loads(l) for l in gzip.open(R + name + '/pair-000/game-0-A02/decisions.jsonl.gz')]
a = load('lab-188-fedplan3-one-game')
b = load('lab-189-burnfloor-hhpi-one-game')
print('keys', sorted(b[0].keys()))
sa = [json.dumps(r['chosen'], sort_keys=True) for r in a]
sb = [json.dumps(r['chosen'], sort_keys=True) for r in b]
for i, (x, y) in enumerate(zip(sa, sb)):
    if x != y:
        print('first diff', i, 'round', b[i]['round'], 'seat', b[i]['seat'], 'step', b[i]['step'])
        print(' 188', x[:200]); print(' 189', y[:200]); break
print('decisions 188', len(a), '189', len(b))
for name, d in (('188', a), ('189', b)):
    hits = collections.Counter(); burns = collections.Counter(); feds = collections.Counter(); up = []
    for r in d:
        sh = json.dumps(r.get('switch_hits'))
        for k in ('burn_floor', 'hh_pi_r4'):
            if k in sh:
                hits[(k, r['seat'], r['round'])] += 1
        c = json.dumps(r['chosen'])
        n = c.count('Burn')
        if n:
            burns[(r['seat'], r['round'])] += n
        t = (r['chosen'].get('action') or {}).get('type', '?')
        if t == 'FormFederation':
            feds[r['seat']] += 1
        if t == 'Upgrade':
            up.append((r['seat'], r['round'], r['step'], json.dumps(r['chosen']['action'])[:80]))
    print(name, 'switch_hits', sorted(hits.items()))
    print(name, 'burns(seat,round)', sorted(burns.items()))
    print(name, 'feds', sorted(feds.items()))
    for u in up:
        if u[0] == 1:
            print(name, 'HH upgrade', u)
for r in b:
    if r['seat'] == 1 and 'hh_pi_r4' in json.dumps(r.get('switch_hits')):
        print('HH hit R', r['round'], 'step', r['step'], json.dumps(r['chosen'])[:120])
