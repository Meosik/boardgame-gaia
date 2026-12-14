import gzip, json
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'
b = [json.loads(l) for l in gzip.open(R + 'lab-187-fedbyr3-one-game/pair-000/game-0-A02/decisions.jsonl.gz')]
for r in b:
    s = json.dumps(r)
    if 'fed_by_r3' in s and (r['seat'] == 0 or r['round'] == 2):
        print('R', r['round'], 'seat', r['seat'], 'step', r['step'], 'chosen', json.dumps(r['chosen'].get('action'))[:100])
        print('  switch_hits', json.dumps(r.get('switch_hits'))[:300])
        print('  blocked', json.dumps(r.get('blocked_reasons'))[:300])
art = [(r['round'], r['seat']) for r in b if 'Artifact' in json.dumps(r['chosen'].get('action', {}))]
print('artifact picks', art)
for r in b:
    if r['seat'] == 0 and r['round'] == 3:
        print(' A R3 step', r['step'], json.dumps(r['chosen'].get('action'))[:110], 'nfedmenu', sum('FormFederation' in json.dumps(c) for c in (r.get('menu') or [])))
