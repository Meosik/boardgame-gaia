"""193 review: per seed+faction, starting structures in 183 vs 193, start distance, first federation round (<=R3).
Decision logs only. Also prints counters keys mentioning fed_room and decision-second maxima."""
import collections
import gzip
import json
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')


def dist(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2


def load(name):
    out, hits, maxsec = {}, collections.Counter(), 0.0
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        fac = res['factions']
        c = res.get('counters') or {}
        for k, v in (c.items() if isinstance(c, dict) else []):
            if 'fed_room' in k or 'place' in k:
                hits[k] += v if isinstance(v, (int, float)) else 0
        starts = collections.defaultdict(list)
        fed = {}
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            r = json.loads(line)
            for key in ('seconds', 'elapsed', 'decision_seconds'):
                if isinstance(r.get(key), (int, float)):
                    maxsec = max(maxsec, r[key])
            a = (r.get('chosen') or {}).get('action') or {}
            t, s = a.get('type'), r['seat']
            if t == 'FormFederation':
                fed.setdefault(s, r['round'])
            if t == 'PlaceStartingStructure' and a.get('coord'):
                starts[s].append(tuple(int(x) for x in a['coord'].split(',')))
        for i, f in enumerate(fac):
            out[(res['seed'], f)] = (sorted(starts[i]), fed.get(i))
    return out, hits, maxsec


old, _, _ = load('lab-183-allrules-fed3-observe')
new, hits, maxsec = load('lab-193-fedroom-183seeds-r3')
print('fed_room/place counters', dict(hits), 'max decision seconds', maxsec)


def bucket(st):
    sd = max((dist(a, b) for a in st for b in st), default=0)
    return sd, ('one' if sd == 0 else '1-5' if sd <= 5 else '6' if sd == 6 else '7+')


tab = collections.defaultdict(lambda: [0, 0, 0])  # n, old<=3, new<=3
changed = [0, 0, 0]
same = [0, 0, 0]
for k in sorted(new):
    st_n, fed_n = new[k]
    st_o, fed_o = old.get(k, ([], None))
    sd_o, b_o = bucket(st_o)
    sd_n, b_n = bucket(st_n)
    ok_o, ok_n = int(fed_o is not None and fed_o <= 3), int(fed_n is not None and fed_n <= 3)
    grp = changed if st_n != st_o else same
    grp[0] += 1; grp[1] += ok_o; grp[2] += ok_n
    tab[b_n][0] += 1; tab[b_n][2] += ok_n
    tab['old ' + b_o][0] += 1; tab['old ' + b_o][1] += ok_o
    print('%-22s %-13s %s d%2d fed%s -> d%2d fed%s' % (k[0], k[1], 'CHG' if st_n != st_o else '   ', sd_o, fed_o, sd_n, fed_n))
print('changed seats n, 183<=R3, 193<=R3:', changed)
print('same seats    n, 183<=R3, 193<=R3:', same)
for b in sorted(tab):
    print(b, tab[b])
