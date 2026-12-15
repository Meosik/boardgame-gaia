"""194 review vs 193: switch_hits / blocked_reasons counts, first federation <=R3 per seat, federation building counts,
seats with no opponent building within 2 at R1 end / R3 end, R1-R3 new mines' nearest-opponent distance. Decision logs only."""
import collections
import gzip
import json
import statistics
import sys
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')


def dist(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2


def coord(a):
    c = a.get('coord') or a.get('target') or a.get('hex')
    if isinstance(c, str) and ',' in c:
        return tuple(int(x) for x in c.split(',')[:2])
    if isinstance(c, (list, tuple)) and len(c) >= 2:
        return (int(c[0]), int(c[1]))
    if isinstance(c, dict) and 'q' in c:
        return (int(c['q']), int(c['r']))
    return None


def load(name, verbose=False):
    hits, blocked, types = collections.Counter(), collections.Counter(), collections.Counter()
    seats = {}
    mine_d = []
    lonely = {1: 0, 3: 0}
    fedsizes = collections.Counter()
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        fac = res['factions']
        builds = collections.defaultdict(set)
        fed = {}
        lonely_r = {}
        last_round = 0

        def snap(rd):
            for s in range(len(fac)):
                own = builds[s]
                opp = [c for t in range(len(fac)) if t != s for c in builds[t]]
                near = any(dist(a, b) <= 2 for a in own for b in opp)
                lonely_r[(rd, s)] = not near

        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            r = json.loads(line)
            rd = int(r['round'])
            if rd != last_round:
                if last_round in (1, 3):
                    snap(last_round)
                last_round = rd
            for h in r.get('switch_hits') or []:
                hits[h if isinstance(h, str) else json.dumps(h)[:60]] += 1
            br = r.get('blocked_reasons') or {}
            if isinstance(br, dict):
                for k, v in br.items():
                    blocked[k] += v if isinstance(v, int) else (len(v) if isinstance(v, list) else 1)
            a = (r.get('chosen') or {}).get('action') or {}
            t, s = a.get('type'), int(r['seat'])
            types[t] += 1
            if t == 'FormFederation':
                if s not in fed:
                    fed[s] = rd
                    n = None
                    for key in ('buildings', 'structures', 'coords', 'hexes'):
                        if isinstance(a.get(key), list):
                            n = len(a[key])
                    fedsizes[n] += 1
                    if verbose:
                        print('FED', res['seed'], fac[s], rd, {k: v for k, v in a.items() if k != 'type'})
            c = coord(a)
            if c is not None and t in ('PlaceStartingStructure', 'BuildMine', 'Build', 'PlaceMine'):
                if t != 'PlaceStartingStructure' and 1 <= rd <= 3:
                    opp = [x for u in range(len(fac)) if u != s for x in builds[u]]
                    if opp:
                        mine_d.append(min(dist(c, x) for x in opp))
                builds[s].add(c)
        snap(3) if last_round == 3 else None
        for (rd, s), v in lonely_r.items():
            lonely[rd] += v
        for i, f in enumerate(fac):
            seats[(res['seed'], f)] = fed.get(i)
    return dict(hits=hits, blocked=blocked, types=types, seats=seats, mine_d=mine_d, lonely=lonely, fedsizes=fedsizes)


for name in ('lab-193-fedroom-183seeds-r3', 'lab-194-approach-fedadj-183seeds-r3'):
    d = load(name, verbose='-v' in sys.argv and '194' in name)
    s = d['seats']
    ok = sum(1 for v in s.values() if v is not None and v <= 3)
    md = d['mine_d']
    print('==', name)
    print(' seats', len(s), 'first fed <=R3', ok, 'by round', collections.Counter(s.values()))
    print(' lonely seats R1 end, R3 end', d['lonely'])
    print(' R1-3 mines', len(md), 'median opp dist', statistics.median(md) if md else None,
          '<=2', sum(1 for x in md if x <= 2))
    print(' fed sizes', dict(d['fedsizes']))
    print(' switch_hits', dict(d['hits'].most_common(25)))
    print(' blocked', dict(d['blocked'].most_common(25)))
    if '-t' in sys.argv:
        print(' types', dict(d['types']))
    if '194' in name:
        zero = collections.Counter(f for (sd, f), v in s.items() if v is None or v > 3)
        print(' no fed <=R3 by faction', dict(zero))
