"""Burns in recorded games, rounds 1-6: did the seat spend power from bowl III later in the same round (an own move that lowers it), or pass with
the burned power unused?  Replays that no longer work are named.   scratch_idle_burns.py <run dir> [...]"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment  # noqa: E402

count, idle, games = Counter(), [], 0
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        game, result = file.parent, json.loads(file.read_text())
        env, moves = Environment(result['seed'], 2000), []
        try:
            for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
                row, s = json.loads(line), json.loads(env.snapshot_json())
                a, seat = s['candidates'][row['index']]['action'], s['player']
                before = s['state']['players'][seat]['resources']['power']
                env.step(row['decision_id'], row['index'])
                after = json.loads(env.snapshot_json())['state']['players'][seat]['resources']['power']
                if s['state']['round'] and 'Charge' not in a['type'] and a['type'] != 'ChooseIncomeOrder':
                    spent = a['type'] not in ('Pass',) and a.get('kind') != 'BurnPower' and after['bowl3'] < before['bowl3']
                    moves.append((i, seat, s['state']['round'], a.get('kind') or a['type'], a.get('count'), spent, f"{before['bowl1']}/{before['bowl2']}/{before['bowl3']}"))
        except Exception as error:
            print('replay stops', run.name, i, str(error)[:60])
        games += 1
        for m in moves:
            if m[3] == 'BurnPower':
                rest = [x for x in moves if x[1] == m[1] and x[2] == m[2] and x[0] > m[0]]
                spends = {x[3] for x in rest if x[5]}
                used, who = bool(spends-{'PowerToCredit'}), 'Itars' if result['factions'][m[1]] == 'Itars' else 'others'
                count[who, 'used later in the round' if used else 'credits only' if spends else 'never used'] += 1
                if not used:
                    idle.append((run.name[4:8], m[0], result['factions'][m[1]], f'R{m[2]}', f'burn {m[4]}', m[6], ' > '.join(x[3] for x in rest)))
print('games', games, dict(count))
for x in idle:
    print(*x)
