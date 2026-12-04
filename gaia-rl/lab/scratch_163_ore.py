"""163: at given rows the power and QIC actions on offer and who took the 2-ore action of that round; and from the log itself
(`prune_blocked`) whether the pruning tables took out Nevlas' 4 power -> 1 ore + 1 credit.
Run with scratch_163_run.py.   scratch_163_ore.py <game dir> <row> [...]"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

game, at = Path(sys.argv[1]), set(map(int, sys.argv[2:]))
result = json.loads((game/'result.json').read_text())
env, both, shown = Environment(result['seed'], 2000), Counter(), False
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row, s = json.loads(line), json.loads(env.snapshot_json())
    st, seat, acts = s['state'], s['player'], [c['action'] for c in s['candidates']]
    a = acts[row['index']]
    if a['type'] == 'PowerAction' and a['id'] in (3, 4, 7):
        print(f"{i} R{st['round']} {result['factions'][seat]} takes power action {a['id']}")
    for j, b in enumerate(acts):
        if b.get('kind') == 'PowerToOreAndCredit':
            if not shown:
                print('prune_blocked looks like', str(row['prune_blocked'])[:120])
                shown = True
            out = row['prune_blocked']
            both['offered'] += 1
            both['in prune_blocked' if isinstance(out, list) and j in out else 'prune_blocked is a count' if isinstance(out, int) else 'not in prune_blocked'] += 1
            both['credits held >= 5'] += st['players'][seat]['resources']['credits'] >= 5
    if i in at:
        p = st['players'][seat]
        print(f"## {i} R{st['round']} {result['factions'][seat]} {p['resources']}")
        print('   power', sorted({b['id'] for b in acts if b['type'] == 'PowerAction'}), 'QIC', [json.dumps(b)[:90] for b in acts if 'Qic' in b['type'] and 'Power' not in b['type']][:5],
              'conversions', sorted({b['kind'] for b in acts if b['type'] == 'FreeAction'}), 'builds', sum('Build' in b['type'] for b in acts))
    env.step(row['decision_id'], row['index'])
print(dict(both))
