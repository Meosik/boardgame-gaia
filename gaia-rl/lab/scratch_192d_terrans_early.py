"""192d Terrans: research levels, mine costs of planets near the west group at R1 start / R2 start / R3 step 136,
and when the Gaia planet 0,3 got its mine."""
import gzip
import json
import os
import sys
from pathlib import Path

RUN = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192d-cap15-p4-seed2-one-game')
os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(Path(str(RUN) + '-engine')), str(ROOT / 'baseline-teacher-20260917'), str(ROOT / 'tools')]
from gaia_rl import Environment  # noqa: E402
import teacher_patches as tp  # noqa: E402

g = RUN / 'pair-000/game-0-A02'
res = json.loads((g / 'result.json').read_text())
env = Environment(res['seed'], 2000)
rows = sorted((json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
WATCH = {14, 82, 136}
CENTRES = ['-3,0', '0,2']
for row in rows:
    snap = json.loads(env.snapshot_json())
    st = snap['state']
    act = snap['candidates'][row['index']]['action']
    if snap.get('player') == 1 and act.get('coord') == '0,3':
        print('0,3 move', row['step'], 'R', st['round'], act.get('type'))
    if row['step'] in WATCH:
        p = st['players'][1]
        print(f"== R{st['round']} step {row['step']} research", p.get('research') or p.get('tracks'))
        for coord, cell in st['board']['hexes'].items():
            pl = cell.get('planet')
            if not pl or cell.get('structures'):
                continue
            d = min(tp._hex_distance(coord, c) for c in CENTRES)
            if d <= 3:
                print('  ', coord, 'd', d, json.dumps(pl)[:60], 'cost', tp._mine_cost(st, p, coord))
    env.step(row['decision_id'], row['index'])
