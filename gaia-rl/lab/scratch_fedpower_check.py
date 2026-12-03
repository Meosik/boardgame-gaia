"""E531: the teacher's federation power with fed_engine_power against fed_plan.hex_power (the engine's formula) and against the
federations the engine formed, on recorded games (replay, read only).
  scratch_fedpower_check.py <run dir> [...]
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    import fed_plan
    import teacher_patches as tp
    from gaia_rl import Environment
    count, differ, under = Counter(), Counter(), {False: Counter(), True: Counter()}
    for run in map(Path, sys.argv[1:]):
        for file in sorted(run.glob('**/result.json')):
            game, result = file.parent, json.loads(file.read_text())
            if not result.get('factions') or not (game/'decisions.jsonl.gz').exists():
                continue
            env = Environment(result['seed'], 2000)
            try:
                for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
                    row, s = json.loads(line), json.loads(env.snapshot_json())
                    state, action = s['state'], s['candidates'][row['index']]['action']
                    p = state['players'][s['player']]
                    if action['type'] == 'FormFederation' and p['faction'] != 'Ivits':
                        for on in (False, True):
                            tp._guide['fed_engine_power'] = on
                            power = sum(tp._fed_power(p, b, state) for b in tp._fed_buildings(state, p) if str(b['hex']) in action['hexes'])
                            under[on][(p['faction'], power < tp._fed_threshold(p))] += 1
                    env.step(row['decision_id'], row['index'])
            except Exception as error:
                print('no replay', run.name, game.parent.name, str(error)[:80])
                continue
            state = json.loads(env.snapshot_json())['state']
            for p in state['players']:
                engine = sum(fed_plan.hex_power(state, p, c, False) for c in state['board']['hexes'])
                for on in (False, True):
                    tp._guide['fed_engine_power'] = on
                    teacher = sum(tp._fed_power(p, b, state) for b in tp._fed_buildings(state, p))
                    if teacher != engine:
                        differ[(on, p['faction'])] += 1
                count[p['faction']] += 1
    print('seats', sum(count.values()), dict(count))
    for on in (False, True):
        print('switch', on, '| final power differs:', {k[1]: n for k, n in differ.items() if k[0] == on},
              '| formed federations below the need:', {k[0]: n for k, n in under[on].items() if k[1]}, 'of', sum(under[on].values()))


main()
