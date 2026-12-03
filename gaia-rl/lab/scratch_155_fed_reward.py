"""Federations of a game: satellites, power tokens before / after (bowls 1-3), the reward taken and the supply then (kind 3 = 2 power tokens).
  scratch_155_fed_reward.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env = Environment(result['seed'], 2000)


def bowls(state, seat):
    w = state['players'][seat]['resources']['power']
    return [w['bowl1'], w['bowl2'], w['bowl3']]


for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    a = row['chosen']['action']
    fed = a['type'] == 'FormFederation'
    st = json.loads(env.snapshot_json())['state'] if fed else None
    env.step(row['decision_id'], row['index'])
    if fed:
        after = json.loads(env.snapshot_json())['state']
        b, c = bowls(st, row['seat']), bowls(after, row['seat'])
        board = {k: v for k, v in st['research_board'].items() if 'fed' in k}
        print(i, f"R{st['round']}", result['factions'][row['seat']], 'satellites', len(a['satellite_hexes']), 'tokens', b, sum(b), '->', c, sum(c), a['token'], board)
