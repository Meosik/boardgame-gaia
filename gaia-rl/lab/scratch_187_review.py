import gzip, json, collections
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'
def load(name):
    return [json.loads(l) for l in gzip.open(R + name + '/pair-000/game-0-A02/decisions.jsonl.gz')]
a = load('lab-186-bigbooster-fed-one-game')
b = load('lab-187-fedbyr3-one-game')
print('keys', sorted(b[0].keys()))
sa = [json.dumps(r['chosen'].get('action', {}), sort_keys=True) for r in a]
sb = [json.dumps(r['chosen'].get('action', {}), sort_keys=True) for r in b]
for i, (x, y) in enumerate(zip(sa, sb)):
    if x != y:
        print('first diff', i, 'round', b[i]['round'], 'seat', b[i]['seat'])
        print(' 186', x[:160]); print(' 187', y[:160]); break
print('decisions 186', len(a), '187', len(b))
txt = '\n'.join(json.dumps(r) for r in b)
for k in ('fed_by_r3', 'artifact_refill', 'place_rules_split', 'place_rules'):
    print(k, txt.count(k))
hits = collections.Counter()
for r in b:
    s = json.dumps(r)
    if 'fed_by_r3' in s:
        hits[(r['seat'], r['round'])] += 1
print('fed_by_r3 rows by (seat,round)', sorted(hits.items()))
for r in b:
    if 1 <= r['round'] <= 4:
        act = r['chosen'].get('action', {})
        k = act.get('type') or list(act.keys())[:1]
        s = json.dumps(act)
        if any(w in s for w in ('Federation', 'Upgrade', 'Artifact', 'Pass')):
            print(r['round'], 'seat', r['seat'], s[:130])
