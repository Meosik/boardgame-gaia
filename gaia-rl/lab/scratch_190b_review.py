import gzip, json, collections, sys
name = sys.argv[1] if len(sys.argv) > 1 else 'lab-190b-burnfloor-hhpi-seed2-e728-one-game'
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/' + name + '/pair-000/game-0-A02/'
d = [json.loads(l) for l in gzip.open(R + 'decisions.jsonl.gz')]
print('decisions', len(d))
hits = collections.Counter(); burns = collections.Counter(); feds = collections.Counter(); ups = []
for r in d:
    sh = json.dumps(r.get('switch_hits'))
    for k in ('burn_floor', 'hh_pi_r4', 'fed_up_cap'):
        if k in sh:
            hits[(k, r['seat'], r['round'])] += 1
    n = json.dumps(r['chosen']).count('Burn')
    if n:
        burns[(r['seat'], r['round'])] += n
    a = r['chosen'].get('action') or {}
    t = a.get('type', '?')
    if t == 'FormFederation':
        feds[(r['seat'], r['round'], r['step'])] += 1
    if t in ('Upgrade', 'Build'):
        ups.append((r['seat'], r['round'], r['step'], json.dumps(a)[:100]))
print('switch_hits', sorted(hits.items()))
print('burns(seat,round)', sorted(burns.items()), 'total', sum(burns.values()))
print('feds(seat,round,step)', sorted(feds))
for u in ups:
    if u[0] == 3 or 'Upgrade' in u[3]:
        print('b', u)
for r in d:
    if 'hh_pi_r4' in json.dumps(r.get('switch_hits')):
        print('hhpi hit R', r['round'], 'seat', r['seat'], 'step', r['step'], json.dumps(r['chosen'])[:120])
tk = [k for k in d[0].keys() if 'time' in k or 'fallback' in k or 'sec' in k]
for k in tk:
    v = [r.get(k) for r in d if isinstance(r.get(k), (int, float))]
    if v:
        print(k, 'max', max(v), 'mean', round(sum(v) / len(v), 2))
fb = collections.Counter((r['seat'], r['round']) for r in d if any(r.get(k) for k in tk if 'fallback' in k))
print('fallback(seat,round)', sorted(fb.items()))
