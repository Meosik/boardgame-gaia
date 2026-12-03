"""157: every decision (round >= 2) where a trading station -> research lab was legal: played, or compared (best value next to the winner's) or not compared.
Engine replay of the log, read only.  scratch_157_lab_skipped.py <game dir> [faction to print]
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))


def main():
    from gaia_rl import Environment
    game, show = Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None
    result = json.loads((game/'result.json').read_text())
    facs, env, count = result['factions'], Environment(result['seed'], 2000), defaultdict(Counter)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row, s = json.loads(line), json.loads(env.snapshot_json())
        st, seat = s['state'], s.get('player')
        if seat is not None and st['round'] >= 2:
            act = [c['action'] for c in s['candidates']]
            labs = {j for j, a in enumerate(act) if a['type'] == 'TwilightFreeResearchLab' or (a['type'] == 'Upgrade' and a.get('to') == 'ResearchLab')}
            if labs:
                done = [c for c in row.get('compared') or [] if c.get('complete')]
                mine = [c['value'] for c in done if c['first'] in labs]
                won = [c['value'] for c in done if c['first'] == row['index']]
                kind = 'played' if row['index'] in labs else 'compared, not played' if mine else 'not compared'
                count[facs[seat]][f"{kind}"] += 1
                if facs[seat] == show:
                    r = st['players'][seat]['resources']
                    print(f"row{i} R{st['round']} o{r['ore']} c{r['credits']} {sorted({act[j].get('coord') for j in labs})} {kind}"
                          f"{f' lab {max(mine)}' if mine else ''} | {short(act[row['index']])} {max(won) if won else ''} | first moves {sorted({short(act[c['first']]) for c in done})}")
        env.step(row['decision_id'], row['index'])
    for k, v in count.items():
        print(k, dict(v))


main()
