"""192e vs 192f: blocked-reason counts R1-R3 per faction (fed_by_r3 / target_mine / fed plan footprint) and chosen labels."""
import collections
import gzip
import json
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
for name in ('lab-192e-formedmine-all-seed2-one-game', 'lab-192f-creditfix-seed2-one-game'):
    g = sorted((RUNS / name).glob('pair-*/game-*'))[0]
    fac = json.loads((g / 'result.json').read_text())['factions']
    c = collections.defaultdict(collections.Counter)
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        r = json.loads(line)
        if r['round'] > 3:
            continue
        br = r.get('blocked_reasons') or {}
        items = br.items() if isinstance(br, dict) else [(v, 1) for v in br]
        for v, n in items:
            k = str(v)[:38]
            if 'prune' not in k:
                c[fac[r['seat']]][k] += n if isinstance(n, int) else 1
    print(name)
    for f in fac:
        print(' ', f, dict(c[f].most_common(6)))
