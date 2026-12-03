"""154: the two ship actions that build without credits (Rebellion 3 power + 1 ore -> trading station, Twilight 3 power + 2 ore
-> research lab).  Per seat and round: ships entered, own action decisions where each was legal, where it was played, and why
not when the seat was in the ship (space used / power / ore / no building).  Engine replay only, read only.
  scratch_154_ship_builds.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
facs, env = result['factions'], Environment(result['seed'], 2000)
SHIPS = {'RebellionFreeTradingStation': (1, 1, 'Mine'), 'TwilightFreeResearchLab': (0, 2, 'TradingStation')}    # ship id, ore, source
book, used = defaultdict(Counter), {}
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    st, seat = snap['state'], snap.get('player')
    a = snap['candidates'][row['index']]['action']
    if seat is not None and 'ActionPhase' in str(st['phase']):
        p = st['players'][seat]
        r, types = p['resources'], {c['action']['type'] for c in snap['candidates']}
        for name, (ship, ore, source) in SHIPS.items():
            key = facs[seat], st['round'], name
            if a['type'] == name:
                used[st['round'], name] = facs[seat]
                book[key][f'PLAYED row{i}'] += 1
            elif ship not in p['explored_ships']:
                book[key]['not in ship'] += 1
            elif name in types:
                book[key][f"legal row{i} (played {a['type']}{a.get('id') or ''})"] += 1
            elif (st['round'], name) in used:
                book[key][f"used by {used[st['round'], name]}"] += 1
            else:
                why = []
                if r['power']['bowl3'] < 3:
                    why.append('power' + (f' (burning would do, row{i})' if r['power']['bowl3'] + r['power']['bowl2']//2 >= 3 else ''))
                if r['ore'] < ore:
                    why.append('ore')
                if not any(s['kind'] == source for s in p['structures']):
                    why.append('no ' + source)
                book[key]['short of ' + (' + '.join(why) or '?')] += 1
    env.step(row['decision_id'], row['index'])
for f in facs:
    for name in SHIPS:
        print('##', f, name)
        for rnd in range(1, 7):
            print(f'  R{rnd}', dict(book[f, rnd, name]))
