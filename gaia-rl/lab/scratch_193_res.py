"""Replay one 193 game and print the mover's resources before and after chosen steps (ship entries by default).
Args: game dir [steps...]. Run through scratch_193_tool-style flags (set here)."""
import gzip
import json
import os
import sys

RUN = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-193-fedroom-183seeds-r3'
os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path.insert(0, RUN + '-engine')
from gaia_rl import Environment  # noqa: E402

game = sys.argv[1]
want = {int(x) for x in sys.argv[2:]}
result = json.loads(open(os.path.join(game, 'result.json')).read())
rows = [json.loads(l) for l in gzip.open(os.path.join(game, 'decisions.jsonl.gz'), 'rt')]
env = Environment(result['seed'], 2000)
KEYS = ('ore', 'credits', 'knowledge', 'qic', 'power_bowls', 'power')


def res(snap, seat):
    p = snap['state']['players'][seat]
    out = {k: v for k, v in p.items() if isinstance(v, dict) and any(x in str(v) for x in ('qic', 'ore'))}
    out['research'] = p.get('research_tracks')
    return out or sorted(p)


for step, row in enumerate(rows):
    snap = json.loads(env.snapshot_json())
    a = row['chosen']['action']
    hit = step in want or (not want and 'Spaceship' in a.get('type', ''))
    if hit:
        seat = row['seat']
        before = res(snap, seat)
    env.step(row['decision_id'], row['index'])
    if hit:
        after = res(json.loads(env.snapshot_json()), seat)
        print(step, 'R%d' % row['round'], result['factions'][seat], a, '\n   before', before, '\n   after ', after)
