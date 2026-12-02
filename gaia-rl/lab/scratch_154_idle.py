"""154: BalTaks R5-6 decisions - legal candidate types, upgrades offered, blocked reasons, compared values. Read only.

  scratch_154_idle.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]


def main():
    game = Path(sys.argv[1])
    from gaia_rl import Environment
    result = json.loads((game/'result.json').read_text())
    facs = result['factions']
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        state, seat = snap['state'], snap.get('player')
        acts = [c['action'] for c in snap['candidates']]
        if acts[row['index']] != row['chosen']['action']:
            sys.exit(f'row {i}: replay differs')
        if seat is not None and facs[seat] == 'BalTaks' and state['round'] >= 5 and acts[row['index']].get('type') != 'ChargePower':
            p = state['players'][seat]
            ups = Counter((a['coord'], str(a['to']), a['coord'] in p['federated_hexes']) for a in acts if a.get('type') == 'Upgrade')
            print(f"row{i} R{state['round']} chose {acts[row['index']].get('type')} | types {dict(Counter(a.get('type') for a in acts))}")
            print('   upgrades (hex, to, in federation):', dict(ups))
            print('   blocked', row['blocked_reasons'])
            print('   compared', [(c['goal'], c['first'], c.get('value')) for c in row.get('compared') or []], 'index', row['index'])
        env.step(row['decision_id'], row['index'])
    p = json.loads(env.snapshot_json())['state']['players'][facs.index('BalTaks')]
    print('final', p['resources'], 'federated', len(p['federated_hexes']), p['structures'])


if __name__ == '__main__':
    main()
