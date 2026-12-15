"""Owner 12-16 「배치 광산을 꼭 교역소로 만들고 핵심 연방으로 만드려고 하고있지?」: per seat-game, is the first trading
station on a starting structure (and its round), and does the first federation contain a starting structure. Args: run names."""
import collections
import gzip
import json
import sys
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
tot = collections.Counter()
for name in sys.argv[1:]:
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        fac = json.loads((g / 'result.json').read_text())['factions']
        starts = collections.defaultdict(set)
        ts = {}
        fed = {}
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            r = json.loads(line)
            a = (r.get('chosen') or {}).get('action') or {}
            t, s = a.get('type'), r['seat']
            if t == 'PlaceStartingStructure':
                starts[s].add(a.get('coord'))
            elif t in ('Upgrade', 'RebellionFreeTradingStation') and s not in ts and (t != 'Upgrade' or a.get('to') == 'TradingStation'):
                ts[s] = (a.get('coord') in starts[s], r['round'])
            elif t == 'FormFederation' and s not in fed:
                fed[s] = bool(set(a.get('hexes') or []) & starts[s])
        for s in range(len(fac)):
            if s in ts:
                tot['first TS seats'] += 1
                tot['first TS on a start'] += ts[s][0]
                tot[f'first TS round {ts[s][1]}'] += 1
            if s in fed:
                tot['first fed seats'] += 1
                tot['first fed has a start'] += fed[s]
print(dict(sorted(tot.items())))
