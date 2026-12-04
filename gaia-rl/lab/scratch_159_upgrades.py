"""159: why a seat left legal mine -> trading station upgrades unplayed: per decision the upgrades in the log's candidates,
which of them the rules blocked (reason), which first moves were compared and their values.  Log + engine replay, read only.
  scratch_159_upgrades.py <game dir> <faction> [first round]
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]


def main():
    from gaia_rl import Environment
    game, who, first = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4
    result = json.loads((game/'result.json').read_text())
    env, total = Environment(result['seed'], 2000), Counter()
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    print('compared keys', sorted((rows[100].get('compared') or [{}])[0]))
    for i, row in enumerate(rows):
        s = json.loads(env.snapshot_json())
        st, seat, act = s['state'], s.get('player'), [c['action'] for c in s['candidates']]
        a = act[row['index']]
        if seat is not None and result['factions'][seat] == who and st['round'] >= first and a['type'] not in ('ChargePower', 'ChooseIncomeOrder'):
            ups = [j for j, x in enumerate(act) if x['type'] == 'Upgrade']
            done = [c for c in row.get('compared') or [] if c.get('complete')]
            firsts = [act[c['first']] for c in done]
            up = sum(x['type'] == 'Upgrade' for x in firsts)
            total['decisions with a legal upgrade'] += bool(ups)
            total['of them an upgrade compared'] += bool(ups) and up > 0
            total['of them an upgrade played'] += a['type'] == 'Upgrade'
            shown = [(x['type'][:12], x.get('coord') or x.get('track') or x.get('kind') or '', {k: round(v, 1) for k, v in c.items() if isinstance(v, float)}) for x, c in zip(firsts, done)]
            print(f"row{i} R{st['round']} upgrades {len(ups)} played {a['type']} {a.get('coord') or ''} | blocked {row.get('blocked_reasons')} | prune {str(row.get('prune_blocked'))[:120]}")
            print('    compared', shown)
        env.step(row['decision_id'], row['index'])
    print(dict(total))


main()
