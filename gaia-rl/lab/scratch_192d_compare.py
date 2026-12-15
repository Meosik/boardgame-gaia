"""192b vs 192d: decision timing (cap 15), PI, burns, first divergence."""
import gzip
import json

base = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-{}/pair-000/game-0-A02/decisions.jsonl.gz'
runs = {}
for name in ('192b-fedcap-oneroute-seed2-one-game', '192d-cap15-p4-seed2-one-game'):
    rows = [json.loads(line) for line in gzip.open(base.format(name))]
    runs[name] = rows
    s = sorted(r['seconds'] for r in rows)
    p95 = s[int(0.95 * (len(s) - 1))]
    print(name[:4], 'n', len(rows), 'sum', round(sum(s)), 'p95', round(p95, 1), 'max', round(s[-1], 1),
          '>10', sum(x > 10 for x in s), '>=14.5', sum(x >= 14.5 for x in s),
          'fallback', sum(bool(r.get('fallback_timeout')) for r in rows))
    act = lambda r: str(r.get('chosen') or r.get('action') or r.get('chosen_action') or '')
    print('  burns', sum('Burn' in act(r) for r in rows), 'R1-3', sum('Burn' in act(r) and r['round'] <= 3 for r in rows))
    print('  PI', [(r['seat'], r['round'], r.get('step')) for r in rows if 'PlanetaryInstitute' in act(r)])
    print('  slow', [(r['round'], r['seat'], r.get('step'), round(r['seconds'], 1), act(r)[:40]) for r in rows if r['seconds'] > 10])
a, b = runs.values()
for i, (x, y) in enumerate(zip(a, b)):
    ax, by = (x.get('chosen') or x.get('action')), (y.get('chosen') or y.get('action'))
    if ax != by:
        print('first diverge idx', i, 'step', x.get('step'), 'R', x['round'], 'seat', x['seat'])
        print(' 192b', str(ax)[:120])
        print(' 192d', str(by)[:120])
        break
