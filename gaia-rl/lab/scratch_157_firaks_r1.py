"""E526: the round-1 log of a game: every decision, and the stock of one faction (engine replay, read only).
  scratch_157_firaks_r1.py <faction> <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]


def main():
    from gaia_rl import Environment
    game = Path(sys.argv[2])
    result = json.loads((game/'result.json').read_text())
    seat, env = result['factions'].index(sys.argv[1]), Environment(result['seed'], 2000)
    first = True
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row, s = json.loads(line), json.loads(env.snapshot_json())
        st = s['state']
        if st['round'] > 1:
            break
        a = s['candidates'][row['index']]['action']
        p = st['players'][seat]
        if st['round'] == 1 and first:
            first = False
            print('player keys', list(p), 'state keys', list(st))
            print('start', json.dumps(p['resources']), json.dumps(p['structures'])[:600])
        r = p['resources']
        mine = s.get('player') == seat
        print(i, 'R', st['round'], result['factions'][s['player']], json.dumps(a)[:150],
              f"| o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} {json.dumps(p.get('power', r.get('power')))}" if mine else '')
        if mine and st['round'] == 1:
            print('    types', sorted({c['action']['type'] for c in s['candidates']}))
        env.step(row['decision_id'], row['index'])


main()
