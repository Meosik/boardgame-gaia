"""199: federations formed by R3 - how many of the seat's starting structures they contain; no-fed seats - R1-3 new
buildings near (<=3) a start structure vs elsewhere, and upgrades on start structures."""
import collections
import gzip
import json
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-199-tfreserve-183seeds-r3')


def h(c):
    return tuple(int(x) for x in c.split(','))


def dist(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2


inc = collections.Counter()
near = collections.Counter()
for g in sorted(RUNS.glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    fac = res['factions']
    start = collections.defaultdict(list)
    new = collections.defaultdict(list)
    fed = set()
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        r = json.loads(line)
        if r['round'] > 3:
            break
        a = r['chosen']['action']
        t = a.get('type') or ''
        s = r['seat']
        if t == 'PlaceStartingStructure':
            start[s].append(h(a['coord']))
        elif t == 'FormFederation' and s not in fed:
            fed.add(s)
            hx = {h(x) for x in a['hexes']}
            k = sum(p in hx for p in start[s])
            inc[(k, len(start[s]))] += 1
            print('fed  %-12s %-20s R%d start in fed %d/%d, fed buildings %d' % (fac[s], res['seed'], r['round'], k, len(start[s]), len(hx)))
        elif a.get('coord') and r['round'] >= 1 and not any(x in t for x in ('Upgrade', 'Gaia', 'Downgrade', 'TradingStation', 'ResearchLab')):
            new[s].append(h(a['coord']))
    for s in range(4):
        if s in fed:
            continue
        pts = start[s] + new[s]
        # largest group where each building is within 3 of another in the group
        best = 0
        for p in pts:
            grp, todo = {p}, [p]
            while todo:
                q = todo.pop()
                for o in pts:
                    if o not in grp and dist(q, o) <= 3:
                        grp.add(o)
                        todo.append(o)
            best = max(best, len(grp))
        print('nofed %-12s %-20s start %d new %d largest group(<=3) %d of %d' % (fac[s], res['seed'], len(start[s]), len(new[s]), best, len(pts)))
print('start structures inside first federation (included/of start):', dict(inc))
