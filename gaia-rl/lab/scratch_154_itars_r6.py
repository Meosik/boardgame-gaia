"""154 Itars: could the second federation still be made in round 6 (row221) or round 5 (row184)?  Engine moves only: free actions
ore -> credit / ore -> token, then -10,1, -8,-1, -10,-1 to trading stations, then FormFederation; the opponents do not move between
our turns (our player and the changed hexes are copied back into the state).  Also the round scoring tiles.
  scratch_154_itars_r6.py <game dir>
"""
import copy
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env = Environment(result['seed'], 2000)
seat = result['factions'].index('Itars')


def stock(st):
    r = st['players'][seat]['resources']
    w = r['power']
    return f"o{r['ore']} c{r['credits']} q{r['qic']} bowls {w['bowl1']}/{w['bowl2']}/{w['bowl3']}"


def play(st, want):
    """One action of ours; None when it is not legal. The turn stays ours."""
    e = Environment.from_state_json(json.dumps(st), 2000)
    snap = json.loads(e.snapshot_json())
    for j, c in enumerate(snap['candidates']):
        if isinstance(c['action'], dict) and want(c['action']):
            after = json.loads(e.preview_state_json(snap['decision_id'], j))
            new = copy.deepcopy(st)
            new['players'][seat] = after['players'][seat]
            coord = c['action'].get('coord')
            if coord:
                new['board']['hexes'][coord] = after['board']['hexes'][coord]
            return new, c['action']
    return None, None


def free(kind):
    return lambda a: a.get('type') == 'FreeAction' and a.get('kind') == kind and a.get('count', 1) == 1


def up(coord):
    return lambda a: a.get('type') == 'Upgrade' and a['coord'] == coord and a['to'] == 'TradingStation'


def feds(st):
    snap = json.loads(Environment.from_state_json(json.dumps(st), 2000).snapshot_json())
    return sorted({(len(c['action']['satellite_hexes']), tuple(sorted(c['action']['hexes']))) for c in snap['candidates']
                   if isinstance(c['action'], dict) and c['action'].get('type') == 'FormFederation'})


for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    if i in (184, 221):
        st = snap['state']
        if i == 184:
            print('round scoring', {k: v for k, v in st.items() if 'scor' in k})
        print(f'row{i}', stock(st), 'free actions', dict(Counter((c['action'].get('kind'), c['action'].get('count')) for c in snap['candidates']
                                                                 if c['action'].get('type') == 'FreeAction')))
        for coord in ('-10,1', '-8,-1', '-10,-1'):
            new, _ = play(st, up(coord))
            while new is None:
                paid, _ = play(st, free('OreToCredit'))
                if paid is None:
                    break
                st = paid
                print('   ore -> credit', stock(st))
                new, _ = play(st, up(coord))
            if new is None:
                print('   cannot upgrade', coord, stock(st))
                break
            st = new
            print('   TS', coord, stock(st), 'legal federations', feds(st)[:3])
        else:
            while not feds(st):
                paid, action = play(st, lambda a: a.get('type') == 'FreeAction' and str(a.get('kind')).startswith('OreToPower')
                                    and a.get('count', 1) == 1)
                if paid is None:
                    print('   no ore -> token', stock(st))
                    break
                st = paid
                print('  ', action, stock(st), 'legal federations', feds(st)[:3])
    if i > 221:
        break
    env.step(row['decision_id'], row['index'])
