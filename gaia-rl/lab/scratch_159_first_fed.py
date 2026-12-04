"""E533 (a): could the first federation have tied fewer buildings?  From a recorded decision, every order of up to N own builds / upgrades /
ore conversions (opponents do not move; power actions, ships and research are not tried), and the federations legal after each.
Per building mix: fewest satellites, buildings left outside, the moves, what is left.  Engine only, no rollouts, read only.
  scratch_159_first_fed.py <game dir> <row,row,...> [depth]
"""
import copy
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
SHORT = {'Mine': 'M', 'TradingStation': 'TS', 'ResearchLab': 'RL', 'PlanetaryInstitute': 'PI', 'Academy': 'AC'}
import teacher_patches as tp
CONV = ('OreToCredit', 'OreToPower')


def kind(s):
    return next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']


def stock(p):
    r, w = p['resources'], p['resources']['power']
    return f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} tokens {w['bowl1']+w['bowl2']+w['bowl3']}"


def short(a):
    to = a.get('to')
    return f"{a['type']} {a.get('coord') or a.get('kind') or ''}{'>'+(to if isinstance(to, str) else 'Academy') if to else ''}{' tile '+json.dumps(a['tech_tile_choice']) if a.get('tech_tile_choice') else ''} ({a['left']})"


def main():
    from gaia_rl import Environment
    game, want, depth = Path(sys.argv[1]), set(map(int, sys.argv[2].split(','))), int(sys.argv[3]) if len(sys.argv) > 3 else 3
    result = json.loads((game/'result.json').read_text())
    env = Environment(result['seed'], 2000)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        if i in want:
            explore(Environment, env, i, result, depth)
        env.step(row['decision_id'], row['index'])


def explore(Environment, env, i, result, depth):
    root = json.loads(env.snapshot_json())
    seat, base = root['player'], root['state']
    print(f"## row{i} {result['factions'][seat]} R{base['round']} {stock(base['players'][seat])} | "
          f"{[(s['hex'], SHORT.get(kind(s), kind(s))) for s in base['players'][seat]['structures']]}")
    best, seen, todo = {}, set(), [(env, root, [])]
    while todo:
        at, snap, path = todo.pop(0)
        st = snap['state']
        p = st['players'][seat]
        built = {s['hex']: SHORT.get(kind(s), kind(s)) for s in p['structures']}
        for c in snap['candidates']:
            a = c['action']
            if a['type'] == 'FormFederation':
                names = Counter(built.get(h, '?') for h in a['hexes'])
                tokens = sum(p['resources']['power'][b] for b in ('bowl1', 'bowl2', 'bowl3'))-len(a['satellite_hexes'])
                key = '+'.join(f'{n}{k}' for k, n in sorted(names.items()))
                fed = {str(h) for h in (*a['hexes'], *a['satellite_hexes'])}; near = {str(n) for h in fed for n in tp._hex_neighbors(h)}; out = Counter(k+(' touching' if h in near else ' free') for h, k in built.items() if h not in fed)
                value = (-sum(n for k, n in out.items() if 'free' in k), len(a['satellite_hexes']), len(path))
                if key not in best or value < best[key][0]:
                    best[key] = (value, names['M'], dict(out), [short(x) for x in path], stock(p), tokens)
        if len(path) >= depth:
            continue
        for j, c in enumerate(snap['candidates']):
            a = c['action']
            if not (a['type'] in ('Build', 'Upgrade') or a['type'] == 'FreeAction' and a.get('kind') in CONV and a.get('count', 1) == 1):
                continue
            after = json.loads(at.fork(snap['decision_id'], j).snapshot_json())['state']
            again = copy.deepcopy(st)
            again['players'][seat] = after['players'][seat]
            again['board'] = after['board']
            q = again['players'][seat]
            key = json.dumps([sorted((s['hex'], kind(s)) for s in q['structures']), q['resources']], sort_keys=True)
            if key in seen:
                continue
            seen.add(key)
            try:
                nxt = Environment.from_state_json(json.dumps(again), 2000)
                todo.append((nxt, json.loads(nxt.snapshot_json()), path+[{**a, 'left': stock(q)}]))
            except Exception as error:
                print('   skipped', a['type'], str(error)[:80])
    print(f'   states {len(seen)+1}, mixes {len(best)} (satellites, mines tied, left outside, moves first, stock before forming, tokens after)')
    for key, (value, mines, out, path, left, tokens) in sorted(best.items(), key=lambda x: (x[1][1], x[1][0]))[:12]:
        print(f'   {key}: sat {value[1]} mines {mines} outside {out} | {path} | {left} | tokens after {tokens}')


main()
