import gzip, json, glob, collections, sys
run = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-221-rs-queue-free-activation-r3'
hits = collections.Counter(); kinds = collections.Counter(); allsw = collections.Counter()
mines = collections.Counter(); maxsec = collections.defaultdict(float)
for g in sorted(glob.glob(run + '/pair-*/game-*')):
    r = json.load(open(g + '/result.json')); fac = r['factions']
    for line in gzip.open(g + '/decisions.jsonl.gz'):
        d = json.loads(line); arm = d['arm']; f = fac[int(d['seat'])]; rd = int(d['round'])
        maxsec[arm] = max(maxsec[arm], float(d['seconds']))
        for s in d.get('switch_hits') or []:
            allsw[(arm, s)] += 1
        a = (d.get('chosen') or {}).get('action') or {}
        t = a.get('type', '?')
        if 1 <= rd <= 3 and t in ('Build', 'BuildMine', 'PlaceMine') or (1 <= rd <= 3 and 'Mine' in t):
            mines[(f, arm)] += 1
        if 'rs_queue_free' in (d.get('switch_hits') or []):
            hits[(f, rd)] += 1; kinds[(f, rd, t, json.dumps(a)[:90])] += 1
print('switches', sorted(allsw.items()))
print('hits', sorted(hits.items()))
for k, v in sorted(kinds.items()): print(v, k)
print('mines R1-3', sorted(mines.items()))
print('maxsec', dict(maxsec))
