import gzip, json
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-190-burnfloor-hhpi-seed2-one-game/pair-000/game-0-A02/'
d = [json.loads(l) for l in gzip.open(R + 'decisions.jsonl.gz')]
for r in d:
    if r['seat'] != 3 or r['round'] < 4:
        continue
    s = json.dumps(r.get('candidates')) + json.dumps(r.get('menu_pool')) + json.dumps(r.get('prune_blocked'))
    pb = json.dumps(r.get('prune_blocked'))
    n = s.count('PlanetaryInstitute')
    print('R', r['round'], 'step', r['step'], 'PI mentions', n, 'in prune_blocked', pb.count('PlanetaryInstitute'),
          'chosen', json.dumps(r['chosen'].get('action'))[:70])
    if pb.count('PlanetaryInstitute'):
        i = pb.find('PlanetaryInstitute')
        print('   ', pb[max(0, i - 150):i + 150])
