"""Gaia forming -> mine delay (rounds) per faction over lab runs, from decision logs only (GaiaFormation coord, later
Build on the same coord by the same seat). Forming finishes at the next round start, so delay 1 = mine right away."""
import collections
import gzip
import json
import sys
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
names = sys.argv[1:] or ['lab-183-allrules-fed3-observe', 'lab-192b-fedcap-oneroute-seed2-one-game',
                         'lab-192c-fedcap-oneroute-fastrollout-seed2-one-game', 'lab-192d-cap15-p4-seed2-one-game']
delay = collections.defaultdict(collections.Counter)
for name in names:
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        factions = res.get('factions') or []
        formed = {}
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            r = json.loads(line)
            a = (r.get('chosen') or {}).get('action') or {}
            key = (r['seat'], a.get('coord'))
            if a.get('type') == 'GaiaFormation':
                formed[key] = r['round']
            elif a.get('type') == 'Build' and key in formed:
                fac = factions[r['seat']] if r['seat'] < len(factions) else r['seat']
                delay[fac][r['round'] - formed.pop(key)] += 1
        for (seat, _), _r in formed.items():
            fac = factions[seat] if seat < len(factions) else seat
            delay[fac]['never'] += 1
for fac, c in sorted(delay.items(), key=lambda kv: str(kv[0])):
    total = sum(c.values())
    print(f"{fac:14} n={total:3} " + ' '.join(f"{k}:{v}" for k, v in sorted(c.items(), key=lambda kv: str(kv[0]))))
