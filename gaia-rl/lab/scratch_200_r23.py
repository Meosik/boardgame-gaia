"""200: R2-3 main decisions per seat: chosen type, whether a colony (mine) plan was in menu/menu_pool, top blocked reasons."""
import collections
import gzip
import json
from pathlib import Path

G = next(Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-200-gimt-one-game').glob('pair-*/game-*'))
f = json.loads((G / 'result.json').read_text())['factions']
blocked = collections.defaultdict(collections.Counter)
for line in gzip.open(G / 'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    if r['round'] not in (2, 3):
        continue
    t = r['chosen']['action'].get('type') or ''
    if t in ('ChargePower', 'FreeAction', 'DeclineCharge'):
        continue
    pool = (r['menu'] or []) + (r['menu_pool'] or [])
    col = sum(1 for p in pool if str(p).startswith('colony'))
    print('R%d s%d %-8s %-28s cand %3d colony-plans %d sel %s' % (
        r['round'], r['seat'], f[r['seat']][:8], t[:28], r['candidates'], col, str(r['selected'])[:24]))
    for k, v in (r['blocked_reasons'] or {}).items():
        blocked[r['seat']][k[:60]] += v
for s in range(4):
    print(s, f[s], blocked[s].most_common(4))
