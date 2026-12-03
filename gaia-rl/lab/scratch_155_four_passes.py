"""Experiment 155 (its ONE game), read from the record only: for each pass of the given rounds what the teacher compared and the values
(no re-ranking; the engine replay only names the moves), and the moves the same seat played just before it.   scratch_155_four_passes.py <game dir> [rounds]
"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]


def show(a):
    return json.dumps(a, sort_keys=True)[:150]


def main():
    from gaia_rl import Environment
    game, rounds = Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else '23'
    result = json.loads((game/'result.json').read_text())
    env, facs, last, first = Environment(result['seed'], 2000), result['factions'], {}, True
    print('vp', result.get('scores') or result.get('final_vp') or [k for k in result])
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        if first and row.get('compared'):
            print('row keys', list(row), 'compared keys', list(row['compared'][0]))
            first = False
        snap = json.loads(env.snapshot_json())
        act = [c['action'] for c in snap['candidates']]
        st, seat, a = snap['state'], snap.get('player'), act[row['index']]
        if seat is not None and 'ActionPhase' in str(st['phase']) and a['type'] != 'ChargePower':
            if a['type'] == 'Pass' and str(st['round']) in rounds:
                r = st['players'][seat]['resources']
                print(f"\nrow{i} R{st['round']} {facs[seat]} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} {r['power']} candidates {len(act)}")
                print('  before:', *last.get(seat, [])[-3:], sep='\n    ')
                for c in row.get('compared') or []:
                    print('  ', c.get('family'), c.get('value'), show(act[c['first']]))
            last.setdefault(seat, []).append(f"R{st['round']} {show(a)}")
        env.step(row['decision_id'], row['index'])


main()
