"""196-199: new buildings (not upgrades) per round R1-3, per seat; per faction in 199 with federation by R3 and R3-end VP."""
import collections
import gzip
import json
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
SKIP = ('Upgrade', 'Gaia', 'Downgrade', 'TradingStation', 'ResearchLab', 'PlaceStarting')
NAMES = ['lab-196-resbalance-183seeds-r3', 'lab-197-planbalance-oreterra-183seeds-r3',
         'lab-198-oreterra2-supply-183seeds-r3', 'lab-199-tfreserve-183seeds-r3']
for name in NAMES:
    per = collections.Counter()
    fac = collections.defaultdict(lambda: collections.Counter())
    seats = collections.Counter()
    fed = collections.Counter()
    vp = collections.Counter()
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        f = res['factions']
        for s in range(4):
            seats[f[s]] += 1
            vp[f[s]] += res['scores'][str(s)]
        done = set()
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            r = json.loads(line)
            if r['round'] > 3:
                break
            a = r['chosen']['action']
            t = a.get('type') or ''
            if t == 'FormFederation' and r['seat'] not in done:
                done.add(r['seat'])
                fed[f[r['seat']]] += 1
            if a.get('coord') and r['round'] >= 1 and not any(x in t for x in SKIP):
                per[r['round']] += 1
                fac[f[r['seat']]][r['round']] += 1
    n = sum(seats.values())
    print('==', name, 'per seat R1 %.2f R2 %.2f R3 %.2f' % tuple(per[k] / n for k in (1, 2, 3)))
    if name == NAMES[-1]:
        rows = sorted(seats, key=lambda x: sum(fac[x].values()) / seats[x])
        for x in rows:
            c = fac[x]
            print('  %-12s seats %d  R1 %.1f R2 %.1f R3 %.1f total %.1f  fed %d/%d  VP@R4 %.0f' % (
                x, seats[x], c[1] / seats[x], c[2] / seats[x], c[3] / seats[x], sum(c.values()) / seats[x],
                fed[x], seats[x], vp[x] / seats[x]))
