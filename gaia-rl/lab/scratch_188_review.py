import gzip, json, collections
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'
def load(name):
    return [json.loads(l) for l in gzip.open(R + name + '/pair-000/game-0-A02/decisions.jsonl.gz')]
a = load('lab-187-fedbyr3-one-game')
b = load('lab-188-fedplan3-one-game')
sa = [json.dumps(r['chosen'].get('action', {}), sort_keys=True) for r in a]
sb = [json.dumps(r['chosen'].get('action', {}), sort_keys=True) for r in b]
for i, (x, y) in enumerate(zip(sa, sb)):
    if x != y:
        print('first diff', i, 'round', b[i]['round'], 'seat', b[i]['seat'], 'step', b[i]['step'])
        print(' 187', x[:150]); print(' 188', y[:150]); break
print('decisions 187', len(a), '188', len(b))
hits = collections.Counter()
for r in b:
    if 'fed_by_r3' in json.dumps(r.get('switch_hits')):
        hits[(r['seat'], r['round'])] += 1
print('fed_by_r3 switch_hits by (seat,round)', sorted(hits.items()))
for r in b:
    if r['seat'] == 0 and r['round'] <= 3 and 'fed_by_r3' in json.dumps(r):
        print(' A step', r['step'], 'R', r['round'], json.dumps(r['chosen'].get('action'))[:110])
        print('   hits', json.dumps(r.get('switch_hits'))[:220])
for r in b:
    if 1 <= r['round'] <= 3:
        s = json.dumps(r['chosen'].get('action', {}))
        if any(w in s for w in ('Federation', 'Upgrade', 'Artifact')):
            print(r['round'], 'seat', r['seat'], 'step', r['step'], s[:120])
art = [(r['round'], r['seat']) for r in b if 'Artifact' in json.dumps(r['chosen'].get('action', {}))]
print('artifact picks', art)
