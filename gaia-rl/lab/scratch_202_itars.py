"""202: Itars power bowls and Gaia-area tokens around each burn, Gaia formation, and the first decision of each round."""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = ['gaia-rl/python']
from gaia_rl import Environment

g = sorted(Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-202-gimt-sourcetracks-one-game').glob('pair-*/game-*'))[0]
res = json.loads((g / 'result.json').read_text())
seat = res['factions'].index('Itars')
env = Environment(res['seed'], 2000)
seen = set()


def pw(p):
    w = p['resources']['power']
    return f"{w['bowl1']}/{w['bowl2']}/{w['bowl3']} gaia{w.get('gaia_forming')} tiles{len(p.get('tech_tiles') or [])}"


for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    s = json.loads(env.snapshot_json())['state']
    p = s['players'][seat]
    a = r['chosen']['action']
    if r['round'] not in seen:
        seen.add(r['round'])
        print(f"R{r['round']} start {pw(p)}")
    mine = r['seat'] == seat
    if mine and (a.get('kind') == 'BurnPower' or a.get('type') in ('GaiaFormation', 'Pass') or 'Itars' in a.get('type', '')
                 or a.get('type') == 'PowerAction'):
        env.step(r['decision_id'], r['index'])
        q = json.loads(env.snapshot_json())['state']['players'][seat]
        nxt = '-'
        print(f"  R{r['round']} s{r['step']} {str(a)[:60]:60} {pw(p)} -> {pw(q)}")
        continue
    env.step(r['decision_id'], r['index'])
