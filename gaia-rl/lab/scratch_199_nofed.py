"""199: seat-games with vs without a federation by R3 - start mine distance, R1 booster, R1-3 mines/upgrades, spread."""
import collections
import gzip
import json
import sys
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-199-tfreserve-183seeds-r3')


def dist(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2


types = collections.Counter()
rows = []
for g in sorted(RUNS.glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    fac = res['factions']
    seat = {i: dict(f=fac[i], start=[], blds=[], ups=0, fed=None, booster=None, pw=0) for i in range(4)}
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        r = json.loads(line)
        if r['round'] > 3:
            break
        a = (r.get('chosen') or {}).get('action') or {}
        t = a.get('type')
        types[(r['round'] == 0, t)] += 1
        s = seat[r['seat']]
        if 'Federation' in str(t) and s['fed'] is None:
            s['fed'] = r['round']
        if t == 'SelectStartingBooster':
            s['booster'] = a.get('booster_id')
        if 'Spaceship' in str(t):
            s['pw'] += 1
        if t == 'Upgrade':
            s['ups'] += 1
        c = a.get('coord')
        if c and t == 'PlaceStartingStructure':
            s['start'].append(tuple(int(x) for x in c.split(',')))
        elif c and r['round'] >= 1 and not any(k in t for k in ('Upgrade', 'Gaia', 'Downgrade', 'TradingStation', 'ResearchLab')):
            s['blds'].append(tuple(int(x) for x in c.split(',')))
    for i, s in seat.items():
        allb = s['start'] + s['blds']
        st = max(dist(x, y) for x in s['start'] for y in s['start']) if len(s['start']) >= 2 else None
        spread = max((dist(x, y) for x in allb for y in allb), default=0)
        # nearest-own distance of each new mine
        near = [min(dist(h, o) for o in s['start'] + s['blds'][:k]) for k, h in enumerate(s['blds'])] if s['start'] else []
        rows.append((s['fed'] is not None, res['seed'], s['f'], st, len(s['blds']), s['ups'], spread, near, s['booster'], s['fed'], s['pw']))
if '--types' in sys.argv:
    print(types.most_common())
for ok in (True, False):
    grp = [r for r in rows if r[0] == ok]
    n = len(grp)
    print('== fed by R3' if ok else '== NO fed by R3', n)
    avg = lambda k: round(sum((r[k] or 0) for r in grp) / max(n, 1), 2)
    print(' start dist', avg(3), 'mines R1-3', avg(4), 'upgrades', avg(5), 'spread', avg(6),
          'ship actions', avg(10), 'mines >=3 from own', sum(sum(x >= 3 for x in r[7]) for r in grp), '/', sum(len(r[7]) for r in grp))
    print(' boosters', collections.Counter(r[8] for r in grp).most_common())
    print(' start dist dist', sorted(collections.Counter(r[3] for r in grp).items(), key=lambda x: (x[0] is None, x[0] or 0)))
for r in sorted(rows, key=lambda r: (r[0], r[2])):
    if not r[0]:
        print('  ', r[2], r[1], 'start', r[3], 'mines', r[4], 'ups', r[5], 'spread', r[6], 'near', r[7], 'boost', r[8], 'ship', r[10])
