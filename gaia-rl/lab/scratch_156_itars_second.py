"""156 (E512): Itars in round 6 ended with 7 power outside and a federation four satellites away, but 2 power tokens (6 spent on an artifact, row244).
From row244: instead of the artifact (a) own free actions (at most 8) and the trading station of row251 at once, (b) the tile button first, then
the same at the next turn. How many tokens are left, and is the federation then legal at the turn after it with the opponents' real moves?
Every step is checked by the engine.  Read only.
  scratch_156_itars_second.py <game dir> [row]
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]


def snap_of(env):
    return json.loads(env.snapshot_json())


def step(state, action):
    from gaia_rl import Environment
    env = Environment.from_state_json(json.dumps(state), 2000)
    s = snap_of(env)
    for i, c in enumerate(s['candidates']):
        if c['action'] == action:
            env.step(s['decision_id'], i)
            return snap_of(env)


def to_next_turn(snap, seat, real, i):
    """Opponents play their recorded moves until `seat` decides again: (snapshot, next row) or (None, why)."""
    while snap.get('player') != seat:
        while i < len(real) and real[i][0] != snap.get('player'):
            i += 1
        if i >= len(real):
            return None, 'no recorded move left'
        nxt = step(snap['state'], real[i][1])
        if nxt is None:
            return None, f'row{i} is not legal here: {json.dumps(real[i][1])[:120]}'
        snap, i = nxt, i+1
    return snap, i


def stations(first, seat):
    """[(free actions, upgrade, snapshot before it)], fewest free actions first."""
    todo, seen, found = [(first, [])], set(), []
    while todo:
        s, path = todo.pop(0)
        for c in s['candidates']:
            a = c['action']
            if a.get('type') == 'Upgrade' and a.get('coord') in ('1,-3', '5,-2') and 'TradingStation' in str(a.get('to')):
                found.append((path, a, s))
            elif a.get('type') == 'FreeAction' and len(path) < 8:
                n = step(s['state'], a)
                key = n and json.dumps(n['state']['players'][seat]['resources'], sort_keys=True)
                if n and n.get('player') == seat and key not in seen:
                    seen.add(key)
                    todo.append((n, path+[a]))
    return found


def brief(p):
    r, w = p['resources'], p['resources']['power']
    return f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"


def main():
    from gaia_rl import Environment
    game, start = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 244
    result = json.loads((game/'result.json').read_text())
    rows = [json.loads(x) for x in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    env, real = Environment(result['seed'], 2000), []
    for i, row in enumerate(rows):
        s = snap_of(env)
        if i == start:
            first = s
        real.append((s.get('player'), s['candidates'][row['index']]['action']))
        env.step(row['decision_id'], row['index'])
    seat = first['player']
    print('at the start', brief(first['state']['players'][seat]), 'tiles', first['state']['players'][seat].get('tech_tiles'))
    starts = [('at once', first, start+1)]
    for c in first['candidates']:
        if c['action']['type'] == 'TechTileSpecialAction':
            n, i = to_next_turn(step(first['state'], c['action']), seat, real, start+1)
            print('button', json.dumps(c['action']), '->', brief(n['state']['players'][seat]) if n else i)
            if n:
                starts.append(('after the button', n, i))
    for name, s, i in starts:
        ways = stations(s, seat)
        print(name, 'ways to a trading station', len(ways))
        for path, up, before in ways[:4]:
            built = step(before['state'], up)
            mine = brief(built['state']['players'][seat])
            now, j = to_next_turn(built, seat, real, i)
            feds = [len(c['action']['satellite_hexes']) for c in now['candidates'] if c['action']['type'] == 'FormFederation'] if now else j
            print('  ', [a.get('kind') or a for a in path], '-> TS', up['coord'], mine, '| next turn: satellites of the legal federations', feds)


main()
