"""192b vs 192d: decisions where cap 15 finished fewer comparisons than cap 60."""
import gzip
import json

base = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-{}/pair-000/game-0-A02/decisions.jsonl.gz'
b, d = ([json.loads(line) for line in gzip.open(base.format(n))]
        for n in ('192b-fedcap-oneroute-seed2-one-game', '192d-cap15-p4-seed2-one-game'))
fewer = []
for x, y in zip(b, d):
    cb, cd = x.get('completed_comparisons') or 0, y.get('completed_comparisons') or 0
    if cd < cb:
        fewer.append((y['round'], y['seat'], y['step'], cb, cd, x.get('selected'), y.get('selected'), x['chosen'] == y['chosen']))
print('decisions', len(b), len(d), 'with fewer completed comparisons under cap15:', len(fewer), 'R1-3', sum(f[0] <= 3 for f in fewer))
for f in fewer:
    print(' ', f)
print('chosen differs', sum(x['chosen'] != y['chosen'] for x, y in zip(b, d)))
print('completed sum', sum(x.get('completed_comparisons') or 0 for x in b), sum(y.get('completed_comparisons') or 0 for y in d))
