"""192d Terrans R2-R3: replay; at Terrans action decisions print fed plan groups (power, hexes) and fed_plan_goals steps,
plus whether each legal build coord is in the plan and what the planner thinks of -8,6 (distance, usable, cost)."""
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

tp._guide['fed_by_r3'] = True
tp._guide.update({'fed_absorb': True, 'fed_prep': True, 'nav_good': True, 'good_by_cost': True, 'fed_group2': True})
tp._part = lambda player, name: True
g = RUN / 'pair-000/game-0-A02'
res = json.loads((g / 'result.json').read_text())
env = Environment(res['seed'], 2000)
rows = sorted((json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
WATCH = {int(s) for s in sys.argv[1:]} or {83, 111, 126, 130, 136}
for row in rows:
    snap = json.loads(env.snapshot_json())
    if row['step'] in WATCH and snap.get('player') == 1:
        st = snap['state']
        player = st['players'][1]
        fed = {str(h) for h in player.get('federated_hexes', [])}
        touching = fed | {n for h in fed for n in tp._hex_neighbors(h)}
        groups = tp._fed_plan_groups(st, player, touching)
        print(f"== R{st['round']} step {row['step']}")
        for grp in groups:
            print('  group power', sum(tp._structure_power(s) for s in grp), [str(s['hex']) for s in grp])
        try:
            plans = tp.fed_plan_goals(snap)
        except Exception as e:
            plans = []
            print('  fed_plan_goals error', repr(e)[:150])
        for p in plans:
            print('  plan', p.name, [s.name for s in p.steps])
        cell = st['board']['hexes'].get('-8,6', {})
        planet = cell.get('planet')
        print('  -8,6 planet', planet and planet.get('type'), 'usable',
              planet and tp._fed_plan_usable(st, player, planet, False), 'cost', tp._mine_cost(st, player, '-8,6'))
    env.step(row['decision_id'], row['index'])
    if row['step'] >= max(WATCH):
        break
