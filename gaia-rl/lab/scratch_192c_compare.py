"""192b vs 192c: decision timing, switch hits, burns, PI, first divergence."""
import collections
import gzip
import json
import statistics

base = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-{}/pair-000/game-0-A02/decisions.jsonl.gz'
runs = {}
for name in ('192b-fedcap-oneroute-seed2-one-game', '192c-fedcap-oneroute-fastrollout-seed2-one-game'):
    rows = [json.loads(line) for line in gzip.open(base.format(name))]
    runs[name] = rows
    s = [r['seconds'] for r in rows]
    print(name[:4], 'decisions', len(rows), 'sum', round(sum(s)), 'mean', round(statistics.mean(s), 2),
          'median', round(statistics.median(s), 2), 'max', round(max(s), 1), '>20', sum(x > 20 for x in s),
          '>60', sum(x > 59 for x in s), 'fallback', sum(bool(r.get('fallback_timeout')) for r in rows),
          'cand max', max(r.get('candidates') or 0 for r in rows))
    hits = collections.Counter()
    for r in rows:
        sh = r.get('switch_hits') or (r.get('timing') or {}).get('switch_hits') or {}
        if isinstance(sh, dict):
            for k, v in sh.items():
                hits[k] += v if isinstance(v, (int, float)) else 1
        elif isinstance(sh, list):
            for k in sh:
                hits[k] += 1
    print('  switch_hits', dict(hits))
    act = lambda r: str(r.get('chosen') or r.get('action') or r.get('chosen_action') or '')
    burns = [(r['round']) for r in rows if 'Burn' in act(r)]
    print('  burns', len(burns), 'R1-3', sum(x <= 3 for x in burns))
    pis = [(r['seat'], r['round'], r.get('step')) for r in rows if 'PlanetaryInstitute' in act(r)]
    print('  PI', pis)
print('keys', sorted(runs['192c-fedcap-oneroute-fastrollout-seed2-one-game'][0].keys()))
a, b = runs.values()
for i, (x, y) in enumerate(zip(a, b)):
    ax, by = (x.get('chosen') or x.get('action')), (y.get('chosen') or y.get('action'))
    if ax != by:
        print('first diverge idx', i, 'step', x.get('step'), 'R', x['round'], 'seat', x['seat'], '\n 192b', str(ax)[:150], '\n 192c', str(by)[:150])
        break
