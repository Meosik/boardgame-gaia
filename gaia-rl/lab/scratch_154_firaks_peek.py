"""Peek for scratch_154_firaks_mines: row7 start candidates, hex/structure format, row35/100/112 compared first actions."""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import teacher_patches as tp
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env = Environment(result['seed'], 2000)
seat = result['factions'].index('Firaks')
print('factions', result['factions'])
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    st = snap['state']
    if i in (0, 7, 86, 100, 112):
        own = [s['hex'] for s in st['players'][seat]['structures']]
        print(f'== row{i} selected {row["selected"]} chosen {row["index"]}')
        if i in (0, 7):
            for j, c in enumerate(snap['candidates']):
                h = c['action'].get('coord')
                print('  ', j, h, 'to own', [tp._hex_distance(h, x) for x in own])
        if i == 0:
            for s in (x for x in st['players'] if x['structures']):
                print('   already placed', s.get('faction'), [x['hex'] for x in s['structures']])
        for c in row['compared']:
            print('   ', c.get('goal'), c.get('value'), json.dumps(snap['candidates'][c['first']]['action'])[:120])
    if i == 7:
        for s, p in enumerate(st['players']):
            print('   placed', result['factions'][s], [x['hex'] for x in p['structures']])
    if i == 112:
        p = st['players'][seat]
        print('struct', json.dumps(p['structures'][-1]), '| hex', json.dumps(st['board']['hexes']['-2,-4']), '| empty', json.dumps(st['board']['hexes']['0,5']))
        print('player keys', sorted(p))
        taken = {x['hex']: result['factions'][s] for s, q in enumerate(st['players']) for x in q['structures']}
        for h, v in st['board']['hexes'].items():
            t = v.get('planet_type')
            near = min(tp._hex_distance(h, x) for x in ('-1,4', '-3,-1'))
            if t and near <= 4:
                print('   planet', h, t, 'to -1,4', tp._hex_distance(h, '-1,4'), 'to -3,-1', tp._hex_distance(h, '-3,-1'), taken.get(h, ''))
        break
    env.step(row['decision_id'], row['index'])
