"""150b: tech tiles, research levels and structures per seat at the start of R4 in the played game. Read only.

  scratch_150b_tiles.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python')]


def main():
    from gaia_rl import Environment
    game = Path(sys.argv[1]).expanduser()
    env = Environment(json.loads((game/'result.json').read_text())['seed'], 2000)
    for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
        row = json.loads(line)
        state = json.loads(env.snapshot_json())['state']
        if (state.get('round') or 0) >= 4:
            break
        env.step(row['decision_id'], row['index'])
    print(f"R{state['round']} {state['phase']}")
    for p in state['players']:
        kinds = [str(s['kind']) for s in p['structures']]
        print(p['faction'], 'tech', p['tech_tiles'], 'adv', p['advanced_tech_tiles'],
              'tracks', sum(p['research_tracks'].values()), {k: kinds.count(k) for k in sorted(set(kinds))})


if __name__ == '__main__':
    main()
