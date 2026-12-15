"""192e vs 192f: each mine build R0-R3 - hex distance to the nearest own building and nearest opponent building before it."""
import gzip
import json
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')


def dist(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2


for name in ('lab-192e-formedmine-all-seed2-one-game', 'lab-192f-creditfix-seed2-one-game'):
    g = sorted((RUNS / name).glob('pair-*/game-*'))[0]
    fac = json.loads((g / 'result.json').read_text())['factions']
    own = {i: [] for i in range(4)}
    print(name)
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        r = json.loads(line)
        if r['round'] > 3:
            break
        a = (r.get('chosen') or {}).get('action') or {}
        c = a.get('coord')
        if not c or a.get('type') == 'Upgrade' or a.get('type') == 'GaiaFormation':
            continue
        h = tuple(int(x) for x in c.split(','))
        s = r['seat']
        mo = min((dist(h, o) for o in own[s]), default=None)
        mx = min((dist(h, o) for t in own if t != s for o in own[t]), default=None)
        print(f"  R{r['round']} {r['step']:>3} {fac[s]:12} {a['type'][:22]:22} {c:>6} own {mo} opp {mx}")
        own[s].append(h)
