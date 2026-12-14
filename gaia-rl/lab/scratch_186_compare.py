import gzip, json, hashlib
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'
runs = {}
for name in ['lab-185b-place-order-one-game', 'lab-186-bigbooster-fed-one-game']:
    rows = [json.loads(l) for l in gzip.open(R + name + '/pair-000/game-0-A02/decisions.jsonl.gz')]
    seq = [json.dumps(r['chosen'].get('action', {}), sort_keys=True) for r in rows]
    runs[name] = (rows, seq)
    print('==', name, 'decisions', len(rows), 'hash', hashlib.md5('\n'.join(seq).encode()).hexdigest()[:10])
    for r in rows:
        if r['round'] == 0:
            a = r['chosen'].get('action', {})
            print(' setup seat', r['seat'], json.dumps(a)[:110])
(a_rows, a_seq), (b_rows, b_seq) = runs.values()
for i, (x, y) in enumerate(zip(a_seq, b_seq)):
    if x != y:
        print('first diff at', i, 'round', b_rows[i]['round'], 'seat', b_rows[i]['seat'])
        print(' 185b', x[:150]); print(' 186 ', y[:150])
        break
else:
    print('no diff in common prefix', len(a_seq), len(b_seq))
# booster audit keys in 186 setup decisions
for r in b_rows:
    if r['round'] == 0 and 'Booster' in json.dumps(r['chosen'].get('action', {})):
        s = json.dumps(r)
        for k in ('bigbooster', 'needs_per_booster', 'booster_value'):
            j = s.find(k)
            print(' seat', r['seat'], k, s[j:j + 200] if j >= 0 else 'none')
