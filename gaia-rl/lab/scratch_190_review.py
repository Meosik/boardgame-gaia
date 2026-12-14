import gzip, json, collections
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-190-burnfloor-hhpi-seed2-one-game/pair-000/game-0-A02/'
d = [json.loads(l) for l in gzip.open(R + 'decisions.jsonl.gz')]
print('decisions', len(d), 'keys', sorted(d[0].keys()))
hits = collections.Counter(); burns = collections.Counter(); feds = collections.Counter(); ups = []
for r in d:
    sh = json.dumps(r.get('switch_hits'))
    for k in ('burn_floor', 'hh_pi_r4'):
        if k in sh:
            hits[(k, r['seat'], r['round'])] += 1
    n = json.dumps(r['chosen']).count('Burn')
    if n:
        burns[(r['seat'], r['round'])] += n
    a = r['chosen'].get('action') or {}
    t = a.get('type', '?')
    if t == 'FormFederation':
        feds[(r['seat'], r['round'])] += 1
    if t == 'Upgrade':
        ups.append((r['seat'], r['round'], r['step'], json.dumps(a)[:90]))
print('switch_hits', sorted(hits.items()))
print('burns(seat,round)', sorted(burns.items()))
print('feds(seat,round)', sorted(feds.items()))
for u in ups:
    print('up', u)
for r in d:
    if 'hh_pi_r4' in json.dumps(r.get('switch_hits')):
        print('hhpi hit R', r['round'], 'seat', r['seat'], 'step', r['step'], json.dumps(r['chosen'])[:120])
tk = [k for k in d[0].keys() if 'time' in k or 'fallback' in k or 'sec' in k]
print('time keys', tk)
for k in tk:
    v = [r.get(k) for r in d if isinstance(r.get(k), (int, float))]
    if v:
        print(k, 'max', max(v), 'mean', round(sum(v) / len(v), 2))
fb = collections.Counter((r['seat'], r['round']) for r in d if any(r.get(k) for k in tk if 'fallback' in k))
print('fallback(seat,round)', sorted(fb.items()))
