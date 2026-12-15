"""Placement diagnosis (owner 12-16 「배치부터 잘못되었을 수도」, E759): per seat-game, distance between the starting
structures, the largest own building group at the start of R4 (power: mine 1, TS/lab 2, academy/PI 3; buildings linked
when hex distance <= LINK, i.e. at most LINK-1 satellites per gap), and the round of the first federation.
Reads decision logs only (no replay). Args: run names."""
import collections
import gzip
import json
import sys
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
POWER = {'Mine': 1, 'TradingStation': 2, 'ResearchLab': 2, 'PlanetaryInstitute': 3}
SKIP = {'Upgrade', 'GaiaFormation', 'TFMarsGaiaFormation', 'RebellionFreeTradingStation', 'FormFederation'}


def dist(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2


def power(kind):
    return 3 if isinstance(kind, dict) else POWER.get(kind, 1)


def best_group(bld, link):
    hexes = list(bld)
    seen, best = set(), 0
    for h in hexes:
        if h in seen:
            continue
        stack, total = [h], 0
        seen.add(h)
        while stack:
            x = stack.pop()
            total += power(bld[x])
            for y in hexes:
                if y not in seen and dist(x, y) <= link:
                    seen.add(y)
                    stack.append(y)
        best = max(best, total)
    return best


rows = []
for name in sys.argv[1:]:
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        fac = json.loads((g / 'result.json').read_text())['factions']
        bld = {i: {} for i in range(len(fac))}
        starts = {i: [] for i in range(len(fac))}
        first_fed = {}
        groups = None
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            r = json.loads(line)
            if r['round'] >= 4 and groups is None:
                groups = {i: (best_group(bld[i], 2), best_group(bld[i], 3)) for i in bld}
            a = (r.get('chosen') or {}).get('action') or {}
            t, s, c = a.get('type'), r['seat'], a.get('coord')
            if t == 'FormFederation':
                first_fed.setdefault(s, r['round'])
            if not c:
                continue
            h = tuple(int(x) for x in c.split(','))
            if t == 'Upgrade':
                bld[s][h] = a.get('to')
            elif t == 'RebellionFreeTradingStation':
                bld[s][h] = 'TradingStation'
            elif t not in SKIP and t != 'PowerAction' or (t == 'PowerAction' and h not in bld[s]):
                bld[s].setdefault(h, 'Mine')
                if t == 'PlaceStartingStructure':
                    starts[s].append(h)
        if groups is None:
            continue
        for i, f in enumerate(fac):
            st = starts[i]
            sd = max((dist(a, b) for a in st for b in st), default=0)
            rows.append((name[4:16], g.parent.name[-3:], f, sd, groups[i][0], groups[i][1], first_fed.get(i)))

for row in rows:
    print('%-12s %s %-13s start %2d  grp2 %2d grp3 %2d  fed %s' % row)
print()
# Buckets by starting distance, first run only (the other runs repeat one seed's placement). The R4 group is NOT bucketed:
# a federation formed in R3 already implies a >= 7 group, so that split is circular.
bucket = collections.defaultdict(lambda: [0, 0])
first = rows[0][0] if rows else None
for run, _, f, sd, g2, g3, fed in rows:
    if run != first:
        continue
    key = 'one start' if sd == 0 else '1-5' if sd <= 5 else '6' if sd == 6 else '7+'
    bucket[key][0] += 1
    bucket[key][1] += int(fed is not None and fed <= 3)
for k, (n, ok) in sorted(bucket.items()):
    print(first, 'start distance', k, f'seats {n}, first federation <=R3 {ok}')
