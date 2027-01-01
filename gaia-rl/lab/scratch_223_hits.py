import gzip, json, glob, collections, sys, os
run = sys.argv[1]
hits = collections.Counter(); hitmine = collections.Counter(); hitkind = collections.Counter()
mines = collections.Counter(); maxsec = collections.defaultdict(float); ndec = collections.Counter()
skip = set(sys.argv[2:])     # pair dirs to leave out (e.g. pair-006, the pair with an error game)
for g in sorted(glob.glob(run + '/pair-*/game-*')):
    if g.split('/')[-2] in skip: continue
    if not os.path.exists(g + '/result.json'):
        print('no result', g); continue
    r = json.load(open(g + '/result.json')); fac = r['factions']
    if not os.path.exists(g + '/decisions.jsonl.gz'):
        print('no decisions', g); continue
    for line in gzip.open(g + '/decisions.jsonl.gz'):
        d = json.loads(line); arm = d['arm']; f = fac[int(d['seat'])]; rd = int(d['round'])
        maxsec[arm] = max(maxsec[arm], float(d['seconds'])); ndec[arm] += 1
        a = (d.get('chosen') or {}).get('action') or {}
        t = a.get('type', '?')
        mk = t == 'Build' or 'Mine' in t
        ismine = 1 <= rd <= 3 and mk
        if ismine: mines[(f, arm)] += 1
        if 'rs_queue_free' in (d.get('switch_hits') or []):
            hits[(f, arm)] += 1; hitkind[t] += 1
            if mk: hitmine[f] += 1
print('hits', sorted(hits.items()))
print('hit->mine', sorted(hitmine.items()))
print('hit kinds', hitkind.most_common())
facs = sorted({f for f, _ in mines} | {f for f, _ in hits})
print('mines R1-3 A/B', [(f, mines[(f, 'A')], mines[(f, 'B')]) for f in facs])
print('maxsec', dict(maxsec), 'decisions', dict(ndec))
