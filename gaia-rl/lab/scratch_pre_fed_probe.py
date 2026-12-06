"""E603 probe: the round of a seat's first federation in a lab game, its own moves before the declaration, resources before each,
and whether a candidate at that moment touches the given hex.   scratch_pre_fed_probe.py <run dir> <faction> <hex>"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment  # noqa: E402

run, who, target = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
seat = result['factions'].index(who)
print('factions', result['factions'], 'seat', seat)
env = Environment(result['seed'], 2000)
snap = json.loads(env.snapshot_json())
rows = []
for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt'):
    row = json.loads(line)
    played = snap['candidates'][row['index']]['action']
    st = snap['state']
    rows.append((row, snap['player'], st['round'], played, st['players'][seat]['resources'], snap['candidates']))
    if snap['player'] == seat and played['type'] == 'FormFederation':
        break
    env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
rnd = rows[-1][2]
for i, (row, p, r, a, res, cands) in enumerate(rows):
    if r >= rnd - 1 and p == seat:
        w = res['power']
        touch = [c['action'] for c in cands if target in json.dumps(c['action']).replace(' ', '')]
        print(i, 'R', r, json.dumps(a)[:160])
        print('   ore', res['ore'], 'cr', res['credits'], 'qic', res['qic'], 'k', res['knowledge'], 'bowls', w['bowl1'], w['bowl2'], w['bowl3'], '| touching', len(touch), [json.dumps(t)[:120] for t in touch[:3]])
print('board key sample', list(snap['state']['board']['hexes'])[:3])
