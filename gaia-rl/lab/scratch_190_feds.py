import gzip, json, collections
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-190-burnfloor-hhpi-seed2-one-game/pair-000/game-0-A02/'
d = [json.loads(l) for l in gzip.open(R + 'decisions.jsonl.gz')]
for seat, name in ((2, 'Ambas'), (1, 'Terrans')):
    tot = collections.Counter()
    for r in d:
        if r['seat'] != seat or not 2 <= r['round'] <= 5:
            continue
        br = r.get('blocked_reasons') or {}
        for k, v in br.items():
            tot[k[:110]] += v
        fl = r.get('federation_limit_hits')
        sh = r.get('switch_hits')
        if fl or 'fed' in json.dumps(sh):
            print(name, 'R', r['round'], 'step', r['step'], 'fedlimit', fl, 'sw', sh)
    print(name, 'blocked R2-5:')
    for k, v in tot.most_common(12):
        print('  ', v, k)
