"""199: every new building R1-3 (not upgrades) - faction, navigation level at that moment, action kind, distance to
nearest own building. Split by seats whose navigation stayed 0 through R3."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
os.environ['GAIA_FEDERATION_SATELLITE_CAP'] = '4,5'
os.environ['GAIA_FEDERATION_ONE_ROUTE'] = '1'
ROOT = Path('/home/sohegi/projects/gaia-work/gaia-rl')
sys.path[:0] = [str(ROOT / 'python'), str(ROOT / 'baseline-teacher-20260917'), str(ROOT / 'tools')]
from gaia_rl import Environment  # noqa: E402

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-199-tfreserve-183seeds-r3')


def h(c):
    return tuple(int(x) for x in c.split(','))


def dist(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2


def nav(p):
    return (p.get('research_tracks') or {}).get('navigation', 0)


shown = False
builds = collections.defaultdict(list)
navend = {}
for g in sorted(RUNS.glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    env = Environment(res['seed'], 2000)
    own = collections.defaultdict(list)
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        r = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap['player']
        if st['round'] > 3:
            break
        p = st['players'][seat]
        if not shown:
            print('research field', p.get('research'))
            shown = True
        a = snap['candidates'][r['index']]['action']
        t = a.get('type') or ''
        key = (res['seed'], p['faction'])
        navend[key] = nav(p)
        c = a.get('coord')
        if c and t == 'PlaceStartingStructure':
            own[seat].append(h(c))
        elif c and st['round'] >= 1 and not any(x in t for x in ('Upgrade', 'Gaia', 'Downgrade', 'TradingStation', 'ResearchLab')):
            d = min((dist(h(c), o) for o in own[seat]), default=-1)
            builds[key].append((st['round'], t, nav(p), d))
            own[seat].append(h(c))
        env.step(r['decision_id'], r['index'])
    for s in range(4):
        navend[(res['seed'], st['players'][s]['faction'])] = nav(st['players'][s])

for label, test in (('nav 0 through R3', lambda k: not navend.get(k)), ('nav >=1 by R3', lambda k: navend.get(k))):
    keys = [k for k in navend if test(k)]
    kinds = collections.Counter()
    dists = collections.Counter()
    n = 0
    for k in keys:
        for rnd, t, nv, d in builds[k]:
            kinds[t] += 1
            dists[d] += 1
            n += 1
    print('==', label, 'seats', len(keys), 'new buildings', n, 'per seat', round(n / max(len(keys), 1), 2))
    print(' factions', dict(collections.Counter(k[1] for k in keys).most_common()))
    print(' by action', dict(kinds.most_common()))
    print(' distance to nearest own', dict(sorted(dists.items())))
