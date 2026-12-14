import gzip, json, sys
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'
for name in ('lab-187-fedbyr3-one-game', 'lab-188-fedplan3-one-game'):
    d = [json.loads(l) for l in gzip.open(R + name + '/pair-000/game-0-A02/decisions.jsonl.gz')]
    print(name)
    for r in d:
        if r['seat'] == 1 and r['round'] >= 4:
            a = r['chosen'].get('action') or {}
            if a.get('type') in ('ChargePower',):
                continue
            print(' R', r['round'], 'st', r['step'], r['selected'], json.dumps(a)[:95], r.get('switch_hits'))
