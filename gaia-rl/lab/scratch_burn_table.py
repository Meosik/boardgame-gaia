"""E570: table of scratch_burn_lines.py (/tmp/burn_lines_*.jsonl): each scene, then burn - none, refill - none, refill - burn by need and burns, and by tokens left."""
import glob
import json
from collections import defaultdict
from statistics import mean, median

rows = defaultdict(dict)
for file in glob.glob('/tmp/burn_lines_*.jsonl'):
    for line in open(file):
        r = json.loads(line)
        rows[r['scene']][r['line']] = r
FIELDS = {'charges': lambda r: r['charges'], 'ore+': lambda r: r['R4']['ore'], 'credits+': lambda r: r['R4']['credits'], 'tokens': lambda r: r['R4']['tokens'],
          'bowl3': lambda r: r['R4']['bowls'][2], 'buildings': lambda r: r['R4']['buildings'], 'tracks': lambda r: r['R4']['tracks'], 'feds': lambda r: r['feds']}
good = {}
for i, d in sorted(rows.items()):
    n = d['none']
    print(f"{i} {n['game']} R{n['round']} {n['who']} {n['need']} burns {n['burns']} held {n['held']}", end=' ')
    if any('error' in r for r in d.values()) or len(d) < 3:
        print({k: r.get('error') for k, r in d.items()})
        continue
    if not any(r.get('forced burns') for r in d.values()):
        good[i] = d
    print('| charges', *(d[k]['charges'] for k in ('none', 'burn', 'refill')), '| R4 buildings', *(d[k]['R4']['buildings'] for k in d), '| tokens', *(d[k]['R4']['tokens'] for k in d),
          '| bowls at the pass', *(d[k]['pass'] and d[k]['pass']['bowls'] for k in d), '| feds', *(d[k]['feds'] for k in d), '| not refilled', d['refill']['not refilled'], '| forced burns', *(d[k].get('forced burns', 0) for k in d),
          '| same action later in none', any(f"R{n['round']} PowerAction {3 if n['need'] == 'ore' else 4}" == m for m in n['moves']))
groups = {'all': lambda n: True, 'burns 1': lambda n: n['burns'] == 1, 'burns 2': lambda n: n['burns'] == 2, 'ore 1': lambda n: (n['need'], n['burns']) == ('ore', 1),
          'ore 2': lambda n: (n['need'], n['burns']) == ('ore', 2), 'credits 1': lambda n: (n['need'], n['burns']) == ('credits', 1), 'credits 2': lambda n: (n['need'], n['burns']) == ('credits', 2),
          'left 4': lambda n: n['held']-n['burns'] == 4, 'left 5': lambda n: n['held']-n['burns'] == 5, 'left 6+': lambda n: n['held']-n['burns'] >= 6}
for a, b in (('burn', 'none'), ('refill', 'none'), ('refill', 'burn')):
    print('\n##', a, '-', b)
    for name, f in groups.items():
        g = [d for d in good.values() if f(d['none'])]
        if g:
            diff = [d[a]['charges']-d[b]['charges'] for d in g]
            print(f"{name:10} n {len(g):2} | charges mean {mean(diff):+.1f} median {median(diff):+.1f} better {sum(x > 0 for x in diff)} equal {sum(x == 0 for x in diff)} | "
                  +' '.join(f"{k} {mean(h(d[a])-h(d[b]) for d in g):+.2f}" for k, h in FIELDS.items() if k != 'charges'))
