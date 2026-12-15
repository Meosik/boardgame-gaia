"""192f step 183 (Ambas R4 pass with legal federations): record keys, blocked reasons, chosen, compared candidates."""
import gzip
import json
from pathlib import Path

g = sorted(Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192f-creditfix-seed2-one-game').glob('pair-*/game-*'))[0]
for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    if r['step'] == 183:
        print('keys', sorted(r))
        for k in ('blocked_reasons', 'prune_blocked', 'chosen', 'compared', 'candidates', 'labels', 'plan'):
            if k in r:
                print(k, json.dumps(r[k])[:700])
