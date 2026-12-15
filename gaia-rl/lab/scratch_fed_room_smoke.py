"""fed_room smoke (E763): the four hand-built fed_room unit checks without the test class setup, then place_rules_key on
every starting-structure decision of a lab game (replay), with time and the pick. Arg: run name."""
import copy
import gzip
import json
import os
import sys
import time
from pathlib import Path
from unittest import mock

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
import teacher_patches as tp
from gaia_rl import Environment


def chain_state(coords, faction='Darkanians'):
    planet = {'planet': {'planet_type': 'Ice', 'owner': None}, 'structures': []}
    hexes = {'0,0': {'planet': None, 'structures': []}}
    for c in coords:
        hexes[c] = copy.deepcopy(planet)
    return {'board': {'hexes': hexes}, 'players': [{'faction': faction, 'structures': [], 'resources': {}}]}


with mock.patch.object(tp, '_reach', return_value=2):
    assert tp.fed_room(chain_state(['0,2', '0,4', '0,6']), 0, '0,0') == 3
    assert tp.fed_room(chain_state(['0,2', '0,4', '0,6', '0,8', '0,10']), 0, '0,0') == 4
with mock.patch.object(tp, '_reach', return_value=1):
    s = chain_state(['0,4'])
    assert tp.fed_room(s, 0, '0,0') == 0
    s['boosters'] = [tp.RANGE_BOOSTER]
    assert tp.fed_room(s, 0, '0,0') == 1
    s = chain_state(['0,3', '0,6'])
    s['players'][0]['resources'] = {'qic': 1}
    assert tp.fed_room(s, 0, '0,0') == 1
    s['boosters'] = [tp.RANGE_BOOSTER]
    assert tp.fed_room(s, 0, '0,0') == 2
assert tp.fed_room(chain_state(['0,1'], faction='Nobody'), 0, '0,0') == 0
print('unit checks ok')

name = sys.argv[1] if len(sys.argv) > 1 else 'lab-192f-creditfix-seed2-one-game'
g = sorted((Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs') / name).glob('pair-*/game-*'))[0]
res = json.loads((g / 'result.json').read_text())
env = Environment(res['seed'], 2000)
for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    a = (r.get('chosen') or {}).get('action') or {}
    if a.get('type') == 'PlaceStartingStructure':
        snap = json.loads(env.snapshot_json())
        state, actor = snap['state'], r['seat']
        places = [c['action']['coord'] for c in snap.get('candidates') or [] if c['action'].get('type') == 'PlaceStartingStructure']
        t0 = time.monotonic()
        keys = {c: tp.place_rules_key(state, actor, c) for c in places}
        dt = time.monotonic() - t0
        best = max(keys, key=lambda c: keys[c][:6])
        print(r['step'], res['factions'][actor], 'played', a['coord'], 'new pick', best, keys[best][:2],
              'fed_room', tp.fed_room(state, actor, a['coord']), 'cands', len(places), '%.1fs' % dt)
    env.step(r['decision_id'], r['index'])
    if r['round'] >= 1:
        break
