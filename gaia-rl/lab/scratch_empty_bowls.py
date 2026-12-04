"""E558: own moves in rounds 1-5 that leave no power token in bowls 1-3 (Brainstone counted), by kind and faction, and what it cost: power offers that came
while the bowls were empty up to the seat's next round start, and income charges with nothing to move (empty at the pass).  Also every ship entry:
tokens in the bowls and in all (with the Gaia area) after it, before / after the first federation.  Replay of the logs, read only.
Run with scratch_162_run.py (engine copy).   scratch_empty_bowls.py <run dir> [...]"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402


def bowls(p):
    w = p['resources']['power']
    return w['bowl1']+w['bowl2']+w['bowl3']+(w.get('brainstone') in ('Area1', 'Area2', 'Area3'))


def everything(p):
    w = p['resources']['power']
    return bowls(p)+(w.get('gaia_bowl') or 0)+(w.get('gaia_forming') or 0)


total, entries = Counter(), Counter()
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        result = json.loads(file.read_text())
        env, empty, feds = Environment(result['seed'], 2000), {}, set()
        print('##', run.name, result['factions'])
        for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
            row, s = json.loads(line), json.loads(env.snapshot_json())
            st, seat, a = s['state'], s['player'], s['candidates'][row['index']]['action']
            if 'chosen' in row and row['chosen'] != s['candidates'][row['index']]:
                print('   the replay leaves the log at', i)
                break
            who, before = result['factions'][seat], bowls(st['players'][seat])
            if 'Charge' in a['type'] and before == 0:
                total['offers with empty bowls'] += 1
                empty.setdefault(seat, Counter())['offers'] += 1
            if a['type'] == 'Pass' and before == 0 and st['round'] < 6:
                total['passes with empty bowls'] += 1
                print(f'   {i} R{st["round"]} {who} passes with empty bowls')
            env.step(row['decision_id'], row['index'])
            after = json.loads(env.snapshot_json())['state']['players'][seat]
            if a['type'] == 'FormFederation':
                feds.add(seat)
            if a['type'].endswith('ExploreSpaceship') and st['round'] < 6:
                entries['after the first federation' if seat in feds else 'before it', 'left in the bowls', min(bowls(after), 5)] += 1
                entries['after the first federation' if seat in feds else 'before it', 'left in all', min(everything(after), 5)] += 1
            if 1 <= st['round'] <= 5 and before and not bowls(after) and a['type'] != 'Pass':
                total[a.get('kind') or a['type']] += 1
                total['by faction', who] += 1
                print(f"   {i} R{st['round']} {who} {a.get('kind') or a['type']} {a.get('count') or a.get('ship') or ''} {before} -> 0 (all {everything(after)})")
print()
for k, v in sorted(total.items(), key=str):
    print(k, v)
for k, v in sorted(entries.items(), key=str):
    print('ship entry R1-5', k, v)
