"""161: every power -> credit conversion: the seat's own moves after it up to the pass, and its stock at each own move of the next round.
  scratch_161_power_credit.py <game dir>"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment  # noqa: E402

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env, log = Environment(result['seed'], 2000), []
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row, s = json.loads(line), json.loads(env.snapshot_json())
    a, r = s['candidates'][row['index']]['action'], s['state']['players'][row['seat']]['resources']
    if s['state']['round'] and 'Charge' not in a['type'] and a['type'] != 'ChooseIncomeOrder':
        w = r['power']
        log.append((i, row['seat'], s['state']['round'], a.get('kind') or a['type'], a.get('count') or '', r['credits'], f"o{r['ore']} c{r['credits']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"))
    env.step(row['decision_id'], row['index'])
seen = set()
for x in log:
    if x[3] == 'PowerToCredit' and (x[1], x[2]) not in seen:
        seen.add((x[1], x[2]))
        rest = [y for y in log if y[1] == x[1] and y[0] >= x[0]]
        print('\n##', result['factions'][x[1]], 'R', x[2], ' > '.join(f'{y[0]}:{y[3]}{y[4]} [{y[6]}]' for y in rest if y[2] == x[2]))
        later = [y for y in rest if y[2] > x[2]]
        if later:
            print('   next round starts', later[0][6], '| lowest credits at any later own move', min(y[5] for y in later))
end = json.loads(env.snapshot_json())['state']['players']
print('final credits', {p['faction']: p['resources']['credits'] for p in end})
