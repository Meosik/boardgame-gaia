"""154 Firaks, state of row118 (after the last round 3 mine): move mines to other sites and ask the engine for the fewest
satellites of a legal federation, tokens unlimited (30 in bowl 1).  Costs and opponents are not replayed.  Read only.
  scratch_154_firaks_whatif.py <game dir>
"""
import copy
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment

SWAPS = [
    ('as played', {}),
    ('row112 -5,2 -> 0,5', {'-5,2': '0,5'}),
    ('row112 -5,2 -> 1,3', {'-5,2': '1,3'}),
    ('row112 -5,2 -> -1,-1', {'-5,2': '-1,-1'}),
    ('row112 -5,2 -> 0,1', {'-5,2': '0,1'}),
    ('row112 -5,2 -> -5,-4', {'-5,2': '-5,-4'}),
    ('row100 -2,-4 -> -3,7', {'-2,-4': '-3,7'}),
    ('row100 -> -3,7 and row112 -> 0,5', {'-2,-4': '-3,7', '-5,2': '0,5'}),
    ('row100 -> -3,7 and row112 -> 1,3', {'-2,-4': '-3,7', '-5,2': '1,3'}),
    ('south only: -3,-3 -> 1,3, -2,-4 -> -3,7, -5,2 -> 0,5', {'-3,-3': '1,3', '-2,-4': '-3,7', '-5,2': '0,5'}),
    ('south without -3,7: no -3,-3, mines 0,5 and 1,3, trading station on -3,5', {'-3,-3': None, '-2,-4': '1,3', '-5,2': '0,5', 'TS': '-3,5'}),
    ('south without -3,7, -3,-3 kept: mines 0,5 and 1,3, trading station on -3,5', {'-2,-4': '1,3', '-5,2': '0,5', 'TS': '-3,5'}),
    ('south, one mine fewer (no -3,-3) and a trading station on -2,6',{'-3,-3': None, '-2,-4': '-3,7', '-5,2': '0,5', 'TS': '-2,6'}),
    ('south, one mine fewer (no -3,-3) and a trading station on -3,5', {'-3,-3': None, '-2,-4': '-3,7', '-5,2': '0,5', 'TS': '-3,5'}),
]


def move(st, seat, swaps):
    st, swaps = copy.deepcopy(st), dict(swaps)
    hexes = st['board']['hexes']
    up = swaps.pop('TS', None)
    for gone in [o for o, n in swaps.items() if n is None]:
        del swaps[gone]
        hexes[gone]['structures'], hexes[gone]['planet']['owner'] = [], None
        mine = st['players'][seat]
        mine['structures'] = [s for s in mine['structures'] if s['hex'] != gone]
    if up:
        for s in hexes[up]['structures']+[s for s in st['players'][seat]['structures'] if s['hex'] == up]:
            s['kind'] = 'TradingStation'
    moved = []
    for old in swaps:
        h = hexes[old]
        moved.append([s for s in h['structures'] if s['owner'] == seat])
        h['structures'] = [s for s in h['structures'] if s['owner'] != seat]
        h['planet']['owner'] = None
    for new, structs in zip(swaps.values(), moved):
        h = hexes[new]
        assert h['planet'] and not h['structures'], (new, h)
        h['structures'] = structs
        h['planet']['owner'] = seat
    for s in st['players'][seat]['structures']:
        s['hex'] = swaps.get(s['hex'], s['hex'])
    st['players'][seat]['resources']['power']['bowl1'] = 30
    return st


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    env = Environment(result['seed'], 2000)
    seat = result['factions'].index('Firaks')
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        if i == 118:
            break
        row = json.loads(line)
        if i in (86, 100, 112):
            snap = json.loads(env.snapshot_json())
            r = snap['state']['players'][seat]['resources']
            for j, c in enumerate(snap['candidates']):
                a = c['action']
                if a.get('type') in ('Build', 'RoundBoosterTerraformBuild', 'Upgrade'):
                    q = json.loads(env.fork(snap['decision_id'], j).snapshot_json())['state']['players'][seat]['resources']
                    pl = snap['state']['board']['hexes'][a['coord']]['planet']['planet_type']
                    print(f"row{i} {a['type']} {a['coord']} {a.get('to') or ''} {pl} cost o{r['ore']-q['ore']} c{r['credits']-q['credits']} q{r['qic']-q['qic']}")
        env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
    assert snap['player'] == seat, snap['player']
    st = snap['state']
    print('structures', [(s['hex'], s['kind']) for s in st['players'][seat]['structures']])
    for name, swaps in SWAPS:
        sub = json.loads(Environment.from_state_json(json.dumps(move(st, seat, swaps)), 2000).snapshot_json())
        feds = sorted({(len(c['action']['satellite_hexes']), len(c['action']['hexes']), tuple(sorted(c['action']['hexes'])))
                       for c in sub['candidates'] if c['action'].get('type') == 'FormFederation'})
        print(f'{name}: min satellites {feds[0][0] if feds else None}', feds[:1])


main()
