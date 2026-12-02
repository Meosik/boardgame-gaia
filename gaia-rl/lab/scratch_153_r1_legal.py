"""153 BalTaks R1: legal PowerAction / Academy-upgrade options at given rows. Read only.
  scratch_153_r1_legal.py <game dir> <rows comma>
"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]


def main():
    game = Path(sys.argv[1])
    want = {int(x) for x in sys.argv[2].split(',')}
    result = json.loads((game/'result.json').read_text())
    from gaia_rl import Environment
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    for i, row in enumerate(rows):
        if i > max(want):
            break
        if i in want:
            snap = json.loads(env.snapshot_json())
            print(f"row{i} keys {list(snap.keys())}")
            legal = snap['candidates']
            for k, v in snap['state'].items():
                if 'action' in k.lower():
                    print('  ', k, json.dumps(v)[:300])
            for a in legal:
                t = json.dumps(a)
                if 'PowerAction' in t or 'FreeAction' in t:
                    print('  ', t[:200])
        env.step(row['decision_id'], row['index'])


main()
