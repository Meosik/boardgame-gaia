"""E551 check: BalTaks row 194, bowl III after the next income per booster and bowls; and the charges BalTaks really got after its pass at row 198."""
import copy
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import idle_credit  # noqa: E402
from gaia_rl import Environment  # noqa: E402

scenes = json.loads(gzip.decompress((ROOT/'tools/fixtures/idle_credit_161.json.gz').read_bytes()))
for row, bowl_list in (('194', ((0, 4, 4), (1, 4, 3), (2, 4, 2), (3, 4, 1), (4, 4, 0), (1, 0, 7), (0, 0, 8), (2, 0, 6))), ('73', ((2, 0, 3), (3, 0, 2), (4, 0, 1), (5, 0, 0)))):
    _, snap = idle_credit._position(copy.deepcopy(scenes[row]))
    me, boosters = snap['player'], [c['action']['booster_id'] for c in snap['candidates'] if c['action']['type'] == 'Pass']
    print('row', row, 'own booster', snap['state']['players'][me].get('round_booster') or snap['state']['players'][me].get('booster'), 'boosters', boosters)
    for bowls in bowl_list:
        state = copy.deepcopy(scenes[row])
        state['players'][me]['resources']['power'].update(zip(('bowl1', 'bowl2', 'bowl3'), bowls))
        print('  ', bowls, {b: idle_credit.bowl3_after_income(state, me, b) for b in boosters})
game = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-161-queue-order-fixed-one-game/pair-000/game-0-A02'
env, old = Environment(json.loads((game/'result.json').read_text())['seed'], 2000), None
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    s, row = json.loads(env.snapshot_json()), json.loads(line)
    w = s['state']['players'][2]['resources']['power']
    if 194 <= i <= 205 and (w != old or s['player'] == 2):
        print(i, 'R', s['state']['round'], 'seat', s['player'], s['candidates'][row['index']]['action']['type'], 'BalTaks', w['bowl1'], w['bowl2'], w['bowl3'])
    old = w
    if i > 205:
        break
    env.step(row['decision_id'], row['index'])
