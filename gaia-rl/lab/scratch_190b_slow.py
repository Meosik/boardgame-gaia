import gzip, json, collections, sys
name = sys.argv[1] if len(sys.argv) > 1 else 'lab-190b-burnfloor-hhpi-seed2-e728-one-game'
R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/' + name + '/pair-000/game-0-A02/'
d = [json.loads(l) for l in gzip.open(R + 'decisions.jsonl.gz')]
print('keys', sorted(d[0].keys()))
def n(v):
    return len(v) if isinstance(v, (list, dict)) else v
rows = [r for r in d if r.get('fallback_timeout') or (r.get('seconds') or 0) > 60]
for r in rows:
    a = (r['chosen'].get('action') or {}).get('type', '?')
    extra = {k: n(r.get(k)) for k in ('candidates', 'menu_pool', 'prune_blocked', 'comparisons', 'unsearched', 'unsearched_comparisons') if k in r}
    print(r['round'], r['seat'], r['step'], 'sec', round(r.get('seconds') or 0, 1), 'fb', r.get('fallback_timeout'), a, extra, 'hits', json.dumps(r.get('switch_hits'))[:80])
by = collections.defaultdict(list)
for r in d:
    by[(r['seat'], r['round'])].append(r.get('seconds') or 0)
print('mean sec by seat,round', {k: round(sum(v) / len(v), 1) for k, v in sorted(by.items())})
