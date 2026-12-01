"""Firaks across lab runs 100-159: games, PI built (round), downgrade uses, final score rank. Read only.
  scratch_firaks_ability.py
"""
import collections
import glob
import gzip
import json
from pathlib import Path

RUNS = Path.home()/'projects/gaia-lab/gaia-rl/runs'
agg = collections.defaultdict(lambda: collections.Counter())
for res in sorted(glob.glob(str(RUNS/'lab-1[0-5]*/*/*/result.json'))):
    r = json.load(open(res))
    if 'Firaks' not in r.get('factions', []) or not r.get('complete'):
        continue
    seat = r['factions'].index('Firaks')
    run = Path(res).parts[-4][:26]
    a = agg[run]
    a['games'] += 1
    pi_round = None
    uses = 0
    dec = Path(res).with_name('decisions.jsonl.gz')
    if not dec.exists():
        continue
    for line in gzip.open(dec, 'rt'):
        row = json.loads(line)
        if 'chosen' not in row or int(row.get('seat', -1)) != seat:
            continue
        ch = str(row['chosen'])
        if 'PlanetaryInstitute' in ch and "'Upgrade'" in ch and pi_round is None:
            pi_round = int(row.get('round', 0)) or -1
        if 'FiraksDowngrade' in ch:
            uses += 1
    if pi_round:
        a['pi'] += 1
        if pi_round > 0:
            a['pi_round_sum'] += pi_round
            a['pi_r'] += 1
    a['uses'] += uses
    scores = {int(k): v for k, v in r.get('scores', {}).items()}
    if scores:
        a['rank_sum'] += 1 + sum(v > scores[seat] for v in scores.values())
for run, a in sorted(agg.items()):
    pi = a['pi']
    print(run, 'games', a['games'], 'PI', pi, 'avgPIround', round(a['pi_round_sum']/a['pi_r'], 1) if a['pi_r'] else '-',
          'downgrades', a['uses'], 'avg rank', round(a['rank_sum']/a['games'], 2))
