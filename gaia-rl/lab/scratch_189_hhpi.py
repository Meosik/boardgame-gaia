"""E726 (ㄱ): replay 189, HadschHallas (seat 1) resources and chosen action at every own decision R2-R5 until the institute."""
import gzip, json, os, sys
from pathlib import Path
RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
ROOT = Path(__file__).resolve().parents[1]
os.environ['GAIA_ENGINE_FIXES_2'] = '1'
name = sys.argv[1] if len(sys.argv) > 1 else 'lab-189-burnfloor-hhpi-one-game'
SEAT = 1
sys.path[:0] = [str(RUNS / (name + '-engine')), str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment
g = RUNS / name / 'pair-000/game-0-A02'
res = json.loads((g/'result.json').read_text())
env = Environment(res['seed'], 2000)
rows = sorted((json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
for row in rows:
    snap = json.loads(env.snapshot_json())
    st = snap['state']; rnd = st['round']; seat = snap.get('player')
    act = snap['candidates'][row['index']]['action']
    if seat == SEAT and 2 <= rnd <= 5:
        p = st['players'][SEAT]; r = p['resources']
        kinds = [str(s.get('kind', s.get('type', '')))[:3] for s in p['structures'] if isinstance(s, dict)]
        pi = sum(1 for c in snap['candidates'] if c['action'].get('to') == 'PlanetaryInstitute')
        print(f"R{rnd} s{row['step']} ore {r.get('ore')} cr {r.get('credits')} qic {r.get('qic')} kn {r.get('knowledge')} pw {[r['power'].get(k) for k in ('bowl1','bowl2','bowl3')]} TS {kinds.count('Tra')} PIcand {pi} -> {json.dumps(act)[:70]}")
        if act.get('to') == 'PlanetaryInstitute':
            break
    env.step(row['decision_id'], row['index'])
