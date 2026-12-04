"""E560: Nevlas at the end of round 2 of scratch_162_rest.py (institute, ore 3, credits 0, knowledge 3, bowls 2/2/0): can burn 1 + ability + research Economy be
played in the engine, and what is left?  The position is the one of 162 row 43 with the stock and track levels of that moment set by hand; round 1 in the
engine (round and buildings do not matter for these three moves).  Run with scratch_162_run.py (engine copy)."""
import gzip
import json
import os
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

state = json.loads(gzip.decompress((Path(__file__).resolve().parents[1]/'tools/fixtures/big_first_162.json.gz').read_bytes()))['43']
turn = {k: state.get(k) for k in ('phase', 'current_player')}
me = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())['player']
r = state['players'][me]['resources']
r.update(ore=3, credits=0, knowledge=3, qic=0)
r['power'].update(bowl1=2, bowl2=2, bowl3=0)
for want in ({'kind': 'BurnPower', 'count': 1}, {'kind': 'PowerToGaiaKnowledge', 'count': 1}, {'type': 'ResearchAdvance', 'track': 'Economy'}):
    env = Environment.from_state_json(json.dumps(state), 2000)
    s = json.loads(env.snapshot_json())
    j = next((j for j, c in enumerate(s['candidates']) if all(c['action'].get(k) == v for k, v in want.items())), None)
    print(want, 'NOT possible' if j is None else 'possible')
    if j is None:
        break
    state = {**json.loads(env.preview_state_json(s['decision_id'], j)), **turn}
p = state['players'][me]
print(p['research_tracks'], {k: p['resources'][k] for k in ('ore', 'credits', 'knowledge', 'power')})
