import gzip, json, glob, os, sys, collections, hashlib
run = sys.argv[1]
hits = collections.Counter(); topany = collections.Counter(); feds = collections.Counter(); sw = collections.Counter()
toks = collections.defaultdict(list)
for g in sorted(glob.glob(run + '/pair-*/game-*')):
    res = json.load(open(g + '/result.json'))
    fac = res.get('factions') or [p.get('faction') for p in res.get('players', [])]
    pair = g.split('/')[-2]
    for line in gzip.open(g + '/decisions.jsonl.gz'):
        r = json.loads(line)
        if r.get('round', 0) > 3:
            continue
        f = fac[r['seat']] if fac else r['seat']
        arm = r['arm']
        a = (r.get('chosen') or {}).get('action') or {}
        br = json.dumps(r.get('blocked_reasons') or {})
        if 'fed_token_e871' in json.dumps(r.get('switch_hits') or []):
            sw[(arm, f)] += 1
        if a.get('type') == 'FormFederation':
            feds[(arm, f)] += 1
            toks[(pair, f, arm)].append((r['round'], a.get('token')))
            if 'fed_token_e871 top' in br:
                topany[(arm, f)] += 1
                key = hashlib.sha1(json.dumps([a.get('hexes'), a.get('satellite_hexes')]).encode()).hexdigest()[:8]
                if 'fed_token_e871 top ' + key in br:
                    hits[(arm, f)] += 1
print('feds', dict(feds)); print('switch_hits', dict(sw)); print('top_any_on_fed', dict(topany)); print('changed_choice_own_route', dict(hits))
diff = 0
keys = sorted({(p, f) for p, f, _ in toks})
for p, f in keys:
    A = toks.get((p, f, 'A'), []); B = toks.get((p, f, 'B'), [])
    if A != B:
        diff += 1; print('DIFF', p, f, 'A', A, 'B', B)
print('pairs_diff', diff, 'of', len(keys))
tid = lambda t: (t or {}).get('kind', (t or {}).get('ship', (t or {}).get('source')))
tdiff = 0; bytile = collections.Counter()
for p, f in keys:
    A = [tid(t) for _, t in toks.get((p, f, 'A'), [])]; B = [tid(t) for _, t in toks.get((p, f, 'B'), [])]
    for arm, L in (('A', A), ('B', B)):
        for x in L:
            bytile[(arm, f, x)] += 1
    if A != B:
        tdiff += 1; print('TILEDIFF', p, f, 'A', A, 'B', B)
print('tile_list_diff', tdiff, 'of', len(keys))
for k in sorted(bytile, key=str):
    print('TILE', k, bytile[k])
