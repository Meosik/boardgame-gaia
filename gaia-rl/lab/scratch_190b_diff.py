import gzip, json
B = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'
def load(n):
    return [json.loads(l) for l in gzip.open(B + n + '/pair-000/game-0-A02/decisions.jsonl.gz')]
a = load('lab-190-burnfloor-hhpi-seed2-one-game')
b = load('lab-190b-burnfloor-hhpi-seed2-e728-one-game')
for x, y in zip(a, b):
    if json.dumps(x['chosen'], sort_keys=True) != json.dumps(y['chosen'], sort_keys=True):
        print('first diff step', y['step'], 'R', y['round'], 'seat', y['seat'])
        print(' 190 ', json.dumps(x['chosen'])[:160], 'hits', json.dumps(x.get('switch_hits'))[:160])
        print(' 190b', json.dumps(y['chosen'])[:160], 'hits', json.dumps(y.get('switch_hits'))[:160])
        break
for r in b:
    if r['seat'] == 3 and r['step'] in (137, 144, 239, 292):
        print(r['step'], json.dumps(r['chosen'])[:300])
        print('   hits', json.dumps(r.get('switch_hits'))[:300])
