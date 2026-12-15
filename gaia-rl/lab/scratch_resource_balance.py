"""Per round start (first action decision) and at pass: resources, structures, economy/research, booster per seat.
Also totals of each resource spent by action type per round. Args: run name (default 192e)."""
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
only = sys.argv[2] if len(sys.argv) > 2 else None
g = sorted((Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs') / name).glob('pair-*/game-*'))[0]
res = json.loads((g / 'result.json').read_text())
fac = res['factions']
env = Environment(res['seed'], 2000)
rows = [json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
seen = set()
spent = collections.defaultdict(lambda: collections.Counter())


def short(p):
    r = p['resources']
    pw = r['power']
    st = collections.Counter(str(s.get('kind') or s.get('structure') or s)[:16] if isinstance(s, dict) else str(s)
                             for s in (p['structures'].values() if isinstance(p['structures'], dict) else p['structures']))
    return (f"c{r['credits']:>2} o{r['ore']:>2} k{r['knowledge']:>2} q{r['qic']} pw{pw['bowl1']}/{pw['bowl2']}/{pw['bowl3']}"
            f" eco{p['research_tracks']['economy']} sci{p['research_tracks']['science']} bst{p['booster']} st{dict(st)}")


first = True
for r in rows:
    s = json.loads(env.snapshot_json())['state']
    if first:
        print('structures sample', str(s['players'][0]['structures'])[:200])
        first = False
    a = (r.get('chosen') or {}).get('action') or {}
    p = s['players'][r['seat']]
    if only and fac[r['seat']] != only:
        env.step(r['decision_id'], r['index'])
        continue
    key = (r['round'], r['seat'])
    if r['round'] >= 1 and key not in seen and a.get('type') not in ('ChargePower',):
        seen.add(key)
        print(f"R{r['round']} start {fac[r['seat']]:12} {short(p)}")
    before = dict(p['resources'])
    env.step(r['decision_id'], r['index'])
    after = json.loads(env.snapshot_json())['state']['players'][r['seat']]['resources']
    for k in ('credits', 'ore', 'knowledge', 'qic'):
        d = after[k] - before[k]
        if d < 0:
            spent[(fac[r['seat']], r['round'])][f"{k}:{a.get('type')}{'/' + str(a.get('kind'))[:20] if a.get('kind') else ''}{'>' + str(a.get('to')) if a.get('to') else ''}"] -= d
    if a.get('type') == 'Pass':
        print(f"R{r['round']} pass  {fac[r['seat']]:12} {short(json.loads(env.snapshot_json())['state']['players'][r['seat']])}")
print()
for (f, rd), c in sorted(spent.items()):
    print(f, rd, dict(c.most_common(6)))
