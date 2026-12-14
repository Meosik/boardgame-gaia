"""Power tokens (bowl1+2+3) of one seat over a lab game: net change by action type (own and others').
  python lab/scratch_188_tokens.py <run name> [seat]"""
import gzip, json, os, sys
from collections import Counter
from pathlib import Path
RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
ROOT = Path(__file__).resolve().parents[1]
os.environ['GAIA_ENGINE_FIXES_2'] = '1'
name = sys.argv[1]; SEAT = int(sys.argv[2]) if len(sys.argv) > 2 else 1
sys.path[:0] = [str(RUNS / (name + '-engine')), str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment
g = RUNS / name / 'pair-000/game-0-A02'
res = json.loads((g/'result.json').read_text())
env = Environment(res['seed'], 2000)
rows = sorted((json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
def tok():
    pw = json.loads(env.snapshot_json())['state']['players'][SEAT]['resources']['power']
    return pw['bowl1'] + pw['bowl2'] + pw['bowl3'], pw.get('gaia', pw.get('gaia_area', 0))
lost, gained = Counter(), Counter()
start = tok()
for row in rows:
    snap = json.loads(env.snapshot_json())
    act = snap['candidates'][row['index']]['action']
    t = act.get('type')
    if t == 'FreeAction':
        t = 'Free:' + act.get('kind', '')
    if snap.get('player') != SEAT:
        t = 'other/' + t
    b = tok()[0]
    env.step(row['decision_id'], row['index'])
    d = tok()[0] - b
    key = f"R{snap['state']['round']} {t}"
    if d < 0:
        lost[key] += -d
    elif d > 0:
        gained[key] += d
print('start', start, 'end', tok())
print('lost total', sum(lost.values()), sorted(lost.items(), key=lambda x: -x[1]))
print('gained total', sum(gained.values()), sorted(gained.items(), key=lambda x: -x[1]))
