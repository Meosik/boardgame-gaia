"""E527: the ships of a game: where they are, their boards, and the ship candidates of the Firaks at each own round-1 decision (read only).
  scratch_157_ships.py <game dir>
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
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    me, env = result['factions'].index('Firaks'), Environment(result['seed'], 2000)
    first = True
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row, s = json.loads(line), json.loads(env.snapshot_json())
        st = s['state']
        if st['round'] > 1:
            break
        if st['round'] == 1 and first:
            first = False
            print('boards', json.dumps(st['spaceship_boards'])[:2500])
            b = st['board']
            print('board keys', list(b) if isinstance(b, dict) else type(b))
            for k, v in (b.items() if isinstance(b, dict) else []):
                for x in (v if isinstance(v, list) else v.values() if isinstance(v, dict) else []):
                    t = json.dumps(x)
                    if any(n in t for n in ('Twilight', 'Rebellion', 'TFMars', 'Eclipse')):
                        print(k, t[:300])
        if st['round'] == 1 and s['player'] == me:
            print(i, sorted({json.dumps(c['action']) for c in s['candidates'] if c['action']['type'] == 'ExploreSpaceship'}))
        env.step(row['decision_id'], row['index'])


main()
