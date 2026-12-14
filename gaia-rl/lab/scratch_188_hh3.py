"""E723 (ㄱ): at HadschHallas R4-R6 decisions of 188, is a PlanetaryInstitute upgrade legal (engine candidates) and in the logged menu?"""
import gzip, json, os, sys
from pathlib import Path
RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
ROOT = Path(__file__).resolve().parents[1]
os.environ['GAIA_ENGINE_FIXES_2'] = '1'
name = sys.argv[1] if len(sys.argv) > 1 else 'lab-188-fedplan3-one-game'
sys.path[:0] = [str(RUNS / (name + '-engine')), str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment
g = RUNS / name / 'pair-000/game-0-A02'
res = json.loads((g/'result.json').read_text())
env = Environment(res['seed'], 2000)
rows = sorted((json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
for row in rows:
    snap = json.loads(env.snapshot_json())
    st = snap['state']
    if snap.get('player') == 1 and st['round'] >= 4 and 'ActionPhase' in str(st['phase']):
        pi = [c['action'] for c in snap['candidates'] if 'PlanetaryInstitute' in json.dumps(c['action'])]
        p = st['players'][1]; r = p['resources']
        print(st['round'], row['step'], 'legal PI', len(pi), 'menu', len(row.get('menu') or []), 'ore', r['ore'], 'cr', r['credits'],
              'TS', sum('TradingStation' in json.dumps(s) for s in p['structures']), 'chosen', json.dumps(row['chosen']['action'])[:50])
    env.step(row['decision_id'], row['index'])
