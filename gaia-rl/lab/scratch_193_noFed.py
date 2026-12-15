"""193: seats without a federation by R3 — buildings at end of R3, largest group power (link 2 / 3), start distance,
buildings by round. Decision logs only (same building rules as scratch_place_diag.py)."""
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from scratch_place_diag import best_group, dist, power, SKIP  # noqa: E402  (module prints nothing without argv)

RUN = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-193-fedroom-183seeds-r3')
for g in sorted(RUN.glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    fac = res['factions']
    bld = {i: {} for i in range(len(fac))}
    starts = {i: [] for i in range(len(fac))}
    fed = {}
    byround = {i: {} for i in range(len(fac))}
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        r = json.loads(line)
        a = (r.get('chosen') or {}).get('action') or {}
        t, s, c = a.get('type'), r['seat'], a.get('coord')
        if t == 'FormFederation':
            fed.setdefault(s, r['round'])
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
        byround[s][r['round']] = len(bld[s])
    for i, f in enumerate(fac):
        st = starts[i]
        sd = max((dist(a, b) for a in st for b in st), default=0)
        tot = sum(power(k) for k in bld[i].values())
        kinds = {}
        for k in bld[i].values():
            k = 'PI/AC' if isinstance(k, dict) else k
            kinds[k] = kinds.get(k, 0) + 1
        mark = 'NOFED' if fed.get(i) is None else 'fed%d' % fed[i]
        print('%-20s %-13s %-5s start d%2d  blds %2d pw %2d grp2 %2d grp3 %2d  %s' % (
            res['seed'], f, mark, sd, len(bld[i]), tot, best_group(bld[i], 2), best_group(bld[i], 3),
            ' '.join('%s%d' % (k[:2], v) for k, v in sorted(kinds.items()))))
