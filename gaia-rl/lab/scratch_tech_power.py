"""Per seat: tech tiles taken (when), power actions used (id, round), max bowl3 per round,
and rounds where bowl3+bowl2//2 >= 4 (power action 4 reachable with burn). Args: run name, faction."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
from gaia_rl import Environment

name = sys.argv[1] if len(sys.argv) > 1 else 'lab-192e-formedmine-all-seed2-one-game'
g = sorted((Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs') / name).glob('pair-*/game-*'))[0]
res = json.loads((g / 'result.json').read_text())
fac = res['factions']
env = Environment(res['seed'], 2000)
rows = [json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
bowl = collections.defaultdict(int)
reach = collections.defaultdict(set)
for r in rows:
    s = json.loads(env.snapshot_json())['state']
    a = (r.get('chosen') or {}).get('action') or {}
    p = s['players'][r['seat']]
    pw = p['resources']['power']
    f = fac[r['seat']]
    if r['round'] >= 1 and a.get('type') != 'ChargePower':
        bowl[(f, r['round'])] = max(bowl[(f, r['round'])], pw['bowl3'])
        if pw['bowl3'] + pw['bowl2'] // 2 >= 4:
            reach[f].add(r['round'])
    if a.get('type') == 'PowerAction' or 'tech' in json.dumps(a).lower():
        print(f"R{r['round']} step{r['step']} {f:12} {json.dumps(a)[:150]}")
    env.step(r['decision_id'], r['index'])
s = json.loads(env.snapshot_json())['state']
for i, p in enumerate(s['players']):
    print(fac[i], 'tech', json.dumps(p['tech_tiles'])[:200], 'adv', json.dumps(p['advanced_tech_tiles'])[:80])
    print('   max bowl3 by round', [bowl[(fac[i], rd)] for rd in range(1, 7)], 'pa4 reachable rounds', sorted(reach[fac[i]]))
print('standard tiles on board', json.dumps(s.get('research_board'))[:600])
