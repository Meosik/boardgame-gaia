"""192f: tech tiles taken, power actions, pa_first blocks, Ambas R1 moves."""
import collections
import gzip
import json
import sys
from pathlib import Path

name = sys.argv[1] if len(sys.argv) > 1 else 'lab-192f-creditfix-seed2-one-game'
g = sorted(Path(f'/home/sohegi/projects/gaia-lab/gaia-rl/runs/{name}').glob('pair-*/game-*'))[0]
fac = json.loads((g / 'result.json').read_text())['factions']
rs = [json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
pa_block = collections.Counter()
for r in rs:
    f = fac[r['seat']]
    a = (r.get('chosen') or {}).get('action') or {}
    s = json.dumps(a)
    if 'tile' in s.lower() and a.get('type') not in ('Build', 'PassRound'):
        print('TILE', r['round'], r['step'], f, s[:140])
    if a.get('type') == 'PowerAction':
        print('PA', r['round'], r['step'], f, a.get('id'))
    if f == 'Ambas' and r['round'] == 1:
        print('AMB1', r['step'], s[:120])
    br = r.get('blocked_reasons') or {}
    items = br.values() if isinstance(br, dict) else br
    for v in items:
        if 'owner 2026-12-16' in str(v):
            pa_block[(f, r['round'])] += 1
print('pa_first blocks', dict(pa_block))
