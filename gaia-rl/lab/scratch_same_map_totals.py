"""Every finished 4-seat game on the map of 146-155 (same seed): final VP per seat, total, and how many searched decisions (4 or more
comparisons) compared fewer than 3 different first moves.  Read only.   scratch_same_map_totals.py <runs dir>
"""
import gzip
import json
import sys
from pathlib import Path

runs = Path(sys.argv[1])
seed = json.loads(next(runs.glob('lab-155-*/pair-000/game-*/result.json')).read_text())['seed']
for path in sorted(runs.glob('lab-1[3-5]*/pair-*/game-*/result.json')):
    r = json.loads(path.read_text())
    if r.get('seed') != seed or not r.get('scores'):
        continue
    few = searched = 0
    for line in gzip.open(path.parent/'decisions.jsonl.gz', 'rt'):
        compared = json.loads(line).get('compared') or []
        if len(compared) >= 4:
            searched += 1
            few += len({c['first'] for c in compared}) < 3
    vp = list(r['scores'].values()) if isinstance(r['scores'], dict) else r['scores']
    print(path.parts[len(runs.parts)], r['factions'], vp, 'total', sum(vp), f'searched {searched} with <3 first moves {few}')
