"""192e: blocked reasons at step 64 (Terrans 0,4) and Ambas decisions R4-R5."""
import collections
import gzip
import json
from pathlib import Path

g = sorted(Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192e-formedmine-all-seed2-one-game').glob('pair-*/game-*'))[0]
fac = json.loads((g / 'result.json').read_text())['factions']
rs = [json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
for r in rs:
    if r['step'] == 64:
        print('step64 blocked', str(r.get('blocked_reasons'))[:600])
        print('prune', str(r.get('prune_blocked'))[:300])
for r in rs:
    if fac[r['seat']] == 'Ambas' and r['round'] in (4, 5):
        a = (r.get('chosen') or {}).get('action') or {}
        br = r.get('blocked_reasons') or {}
        keys = collections.Counter()
        if isinstance(br, dict):
            for k, v in br.items():
                keys[str(v)[:40]] += 1
        elif isinstance(br, list):
            for v in br:
                keys[str(v)[:40]] += 1
        if r['step'] in (175, 226, 239):
            print(r['step'], {k[:70]: v for k, v in br.items()}, 'n_cand', r.get('candidates'))
