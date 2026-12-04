"""162: decision times, and per faction: power tokens (bowls + Gaia area) at each round start, power charges taken / declined, and for Nevlas every change
of the number of tokens with the move that made it, knowledge from power, power actions.
Run with scratch_162_run.py (engine copy).   scratch_162_health.py <game dir>"""
import gzip
import json
import os
import statistics
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
facs, env = result['factions'], Environment(result['seed'], 2000)
me = facs.index('Nevlas') if 'Nevlas' in facs else None


def tokens(p):
    w = p['resources']['power']
    return sum(v for k, v in w.items() if isinstance(v, int) and not isinstance(v, bool))


seconds, charge, kinds, rnd, changes = [], Counter(), Counter(), None, []
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row, s = json.loads(line), json.loads(env.snapshot_json())
    st, a = s['state'], s['candidates'][row['index']]['action']
    if st['round'] != rnd:
        rnd = st['round']
        print('R', rnd, 'power', {facs[j]: {k: v for k, v in p['resources']['power'].items() if v} for j, p in enumerate(st['players'])})
    seconds.append(row['seconds'])
    if 'Charge' in a['type']:
        charge[facs[row['seat']], rnd, 'taken' if a.get('accept', True) else 'declined'] += 1
    if row['seat'] == me and a['type'] in ('PowerAction', 'FreeAction'):
        kinds[rnd, a.get('kind') or f"PowerAction {a['id']}"] += a.get('count') or 1
    before = None if me is None else tokens(st['players'][me])
    env.step(row['decision_id'], row['index'])
    if me is not None:
        after = tokens(json.loads(env.snapshot_json())['state']['players'][me])
        if after != before:
            changes.append(f"{i} R{rnd} {facs[row['seat']]} {a.get('kind') or a['type']} {a.get('ship') or ''} {before}->{after}")
print('decisions', len(seconds), 'mean', round(statistics.mean(seconds), 1), 'median', round(statistics.median(seconds), 1), 'max', round(max(seconds), 1), 'over 60 s', sum(x > 60 for x in seconds))
for k, v in sorted(charge.items()):
    print('charge', k, v)
print('Nevlas conversions and power actions', dict(kinds))
print('Nevlas token changes', *changes, sep='\n  ')
