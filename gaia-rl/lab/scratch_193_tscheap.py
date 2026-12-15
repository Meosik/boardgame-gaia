"""ts_cheap effect (owner 12-16 「6원 교역소 금지가 그런가?」): per run, per seat R1-R3 trading stations built (upgrade or
Rebellion free), decisions where ts_cheap fired, seats where it fired and no trading station followed. Decision logs only.
Args: run names."""
import collections
import gzip
import json
import sys
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
for name in sys.argv[1:]:
    seats = 0
    ts_total = collections.Counter()
    fired_seats = fired_no_ts = 0
    fired_decisions = 0
    zero_ts = 0
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        fac = json.loads((g / 'result.json').read_text())['factions']
        ts = collections.Counter()
        fired = collections.Counter()
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            r = json.loads(line)
            if r['round'] > 3:
                break
            if 'ts_cheap' in (r.get('switch_hits') or []):
                fired[r['seat']] += 1
            a = (r.get('chosen') or {}).get('action') or {}
            if (a.get('type') == 'Upgrade' and a.get('to') == 'TradingStation') or a.get('type') == 'RebellionFreeTradingStation':
                ts[r['seat']] += 1
        for i in range(len(fac)):
            seats += 1
            ts_total[ts[i]] += 1
            zero_ts += ts[i] == 0
            fired_decisions += fired[i]
            if fired[i]:
                fired_seats += 1
                fired_no_ts += ts[i] == 0
    print(name, 'seats', seats, 'TS R1-3 histogram', dict(sorted(ts_total.items())), 'zero-TS seats', zero_ts,
          '| ts_cheap fired: decisions', fired_decisions, 'seats', fired_seats, 'of which no TS by R3', fired_no_ts)
