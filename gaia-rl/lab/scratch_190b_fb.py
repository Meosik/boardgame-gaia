import gzip, json, collections, sys
name = sys.argv[1] if len(sys.argv) > 1 else 'lab-190b-burnfloor-hhpi-seed2-e728-one-game'
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/' + name + '/pair-000/game-0-A02/'
d = [json.loads(l) for l in gzip.open(R + 'decisions.jsonl.gz')]
for r in d:
    if not r.get('fallback_timeout') and (r.get('candidates') or 0) < 1500:
        continue
    print(r['round'], r['seat'], r['step'], 'fb', r.get('fallback_timeout'), 'sec', round(r['seconds'], 1), 'n', r.get('candidates'), 'menu', json.dumps(r.get('menu'))[:120])
    print('   timing', json.dumps(r.get('timing'))[:300])
    print('   prune', type(r.get('prune_blocked')).__name__, json.dumps(r.get('prune_blocked'))[:200])
    print('   blocked', json.dumps(r.get('blocked_reasons'))[:200])
