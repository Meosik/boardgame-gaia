"""195 review vs 194: switch_hits, first federation <=R3 per seat and faction, R2-R3 mines per faction, decisions, max secs."""
import collections
import gzip
import json
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
WATCH = ('Ambas', 'Itars', 'Taklons', 'Nevlas', 'Geodens')


def load(name):
    hits = collections.Counter()
    seats, mines, ndec, maxs = {}, collections.Counter(), 0, 0.0
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        fac = res['factions']
        fed = {}
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            r = json.loads(line)
            ndec += 1
            for k in ('seconds', 'elapsed', 'decision_seconds'):
                if isinstance(r.get(k), (int, float)):
                    maxs = max(maxs, r[k])
            rd, s = int(r['round']), int(r['seat'])
            for h in r.get('switch_hits') or []:
                hits[h if isinstance(h, str) else json.dumps(h)[:60]] += 1
            a = (r.get('chosen') or {}).get('action') or {}
            t = a.get('type')
            if t == 'FormFederation' and s not in fed:
                fed[s] = rd
            if t in ('BuildMine', 'Build', 'PlaceMine') and rd in (2, 3):
                mines[(fac[s], rd)] += 1
        for i, f in enumerate(fac):
            seats[(res['seed'], f)] = fed.get(i)
    return hits, seats, mines, ndec, maxs


for name in ('lab-194-approach-fedadj-183seeds-r3', 'lab-195-todayfixes-183seeds-r3'):
    hits, seats, mines, ndec, maxs = load(name)
    ok = sum(1 for v in seats.values() if v is not None and v <= 3)
    print('==', name, 'decisions', ndec, 'max s', maxs)
    print(' first fed <=R3', ok, '/', len(seats))
    byf = collections.defaultdict(lambda: [0, 0])
    for (sd, f), v in seats.items():
        byf[f][1] += 1
        byf[f][0] += v is not None and v <= 3
    print(' watch', {f: tuple(byf[f]) for f in WATCH})
    print(' zero', {f: v[1] - v[0] for f, v in sorted(byf.items()) if v[1] - v[0]})
    print(' R2/R3 mines', {f: (mines[(f, 2)], mines[(f, 3)]) for f in WATCH})
    print(' switch_hits', dict(hits.most_common(20)))
