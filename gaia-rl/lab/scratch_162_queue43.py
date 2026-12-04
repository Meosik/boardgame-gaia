"""162 row 43: could the rest of the queue of row 15 (TF Mars, burn 1, power -> ore, institute; moves from scratch_162_scene.py) still be played?
Engine moves in a row, opponents do not move.  Run with scratch_162_run.py (engine copy)."""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment  # noqa: E402

start = json.loads(gzip.decompress((ROOT/'tools/fixtures/big_first_162.json.gz').read_bytes()))['43']
turn = {k: start.get(k) for k in ('phase', 'current_player')}
SHIP, BURN = {'type': 'ExploreSpaceship', 'ship': 'TFMars'}, {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}
ORE, PI = {'type': 'FreeAction', 'kind': 'PowerToOre', 'count': 1}, {'type': 'Upgrade', 'to': 'PlanetaryInstitute'}
for name, todo in (('queue', (SHIP, BURN, ORE, PI)), ('without the burn', (SHIP, ORE, PI)), ('institute at once', (ORE, PI))):
    state = start
    for want in todo:
        env = Environment.from_state_json(json.dumps(state), 2000)
        s = json.loads(env.snapshot_json())
        me = s['player']
        j = next((j for j, c in enumerate(s['candidates']) if all(c['action'].get(k) == v for k, v in want.items())), None)
        w = state['players'][me]['resources']['power']
        if j is None:
            print(name, '| NOT possible:', want, 'power', w['bowl1'], w['bowl2'], w['bowl3'])
            break
        state = {**json.loads(env.preview_state_json(s['decision_id'], j)), **turn}
    else:
        r = state['players'][me]['resources']
        print(name, '| possible, left: ore', r['ore'], 'credits', r['credits'], 'power', [r['power'][b] for b in ('bowl1', 'bowl2', 'bowl3')])
