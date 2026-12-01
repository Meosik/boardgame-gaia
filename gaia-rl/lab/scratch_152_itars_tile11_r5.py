"""152 Itars R5 row211: TF Mars tiles left, mines, and per legal Build the resource delta (QIC = range/gaia, ore = terraform).
Read only.  scratch_152_itars_tile11_r5.py <game dir> [row] [seat]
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
    stop = int(sys.argv[2]) if len(sys.argv) > 2 else 211
    seat = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    from gaia_rl import Environment
    result = json.loads((game/'result.json').read_text())
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    for row in rows[:stop]:
        env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
    st = snap['state']
    p = st['players'][seat]
    print('player', snap.get('player'), p['faction'], 'round', st['round'])
    print('TFMars', [b['tech_tiles'] for b in st['spaceship_boards'] if b['id'] == 'TFMars'], 'explored', p.get('explored_ships'))
    kinds = [s['kind'] if isinstance(s['kind'], str) else next(iter(s['kind'])) for s in p['structures']]
    print('mines', kinds.count('Mine'), 'res', {k: p['resources'].get(k) for k in ('credits', 'ore', 'qic')},
          'tracks', p.get('research_tracks'))
    for k, c in enumerate(snap['candidates']):
        a = c['action']
        if a.get('type') != 'Build':
            continue
        f = env.fork(int(rows[stop]['decision_id']), k)
        after = json.loads(f.snapshot_json())['state']['players'][seat]['resources']
        print('  build', a['coord'], {r: after.get(r, 0) - p['resources'].get(r, 0) for r in ('credits', 'ore', 'qic') if after.get(r, 0) != p['resources'].get(r, 0)})


main()
