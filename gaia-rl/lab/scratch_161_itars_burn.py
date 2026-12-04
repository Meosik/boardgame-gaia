"""161 Itars row 72 (round 1, before the pass): the bowls at the start of the next round with and without the burn of 2 it played, per booster, in the
engine (the others have passed, no charge from opponents), and the same for a seat whose burned tokens are lost (the state played by Bescods)."""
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


def bowls(state, actor, booster):
    state = copy.deepcopy(state)
    for i, p in enumerate(state['players']):
        p['passed'] = i != actor
    env, snap = idle_credit._position(state)
    for _ in range(12):
        now = snap['state']
        if now['round'] > state['round'] and 'ActionPhase' in now['phase']:
            w = now['players'][actor]['resources']['power']
            return f"{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"
        acts = [c['action'] for c in snap['candidates']]
        index = next((i for i, a in enumerate(acts) if a['type'] == 'Pass' and a.get('booster_id') == booster), None) if now['round'] == state['round'] and snap['player'] == actor \
            and 'ActionPhase' in now['phase'] else next((i for i, a in enumerate(acts) if a['type'] == 'ChooseIncomeOrder' and not a['charge_first']), 0)
        env.step(snap['decision_id'], index)
        snap = json.loads(env.snapshot_json())


game = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-161-queue-order-fixed-one-game/pair-000/game-0-A02'
env = Environment(json.loads((game/'result.json').read_text())['seed'], 2000)
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    if i == 72:
        break
    row = json.loads(line)
    env.step(row['decision_id'], row['index'])
base = json.loads(env.snapshot_json())['state']
for faction in ('Itars', 'Bescods'):
    state = copy.deepcopy(base)
    env, snap = idle_credit._position(state)
    me = snap['player']
    state['players'][me]['faction'] = faction
    env, snap = idle_credit._position(state)
    print(faction, 'round', state['round'], 'bowls now', {k: v for k, v in state['players'][me]['resources']['power'].items() if v})
    burns = {c['action']['count']: i for i, c in enumerate(snap['candidates']) if c['action'].get('kind') == 'BurnPower'}
    for b in [c['action']['booster_id'] for c in snap['candidates'] if c['action']['type'] == 'Pass']:
        print('  booster', b, 'no burn', bowls(state, me, b), {f'burn {n}': bowls(json.loads(env.preview_state_json(snap['decision_id'], i)), me, b) for n, i in burns.items()})
