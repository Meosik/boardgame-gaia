"""E514 on recorded games (ranking only, no rollouts, empty memory, read only): every action decision of rounds 1-3 with a mine -> trading station
open - is the station that was PLAYED blocked by ts_onward, how many decisions lose one, what leads instead - and the fed_seed move with
fed_seed_cheap off / on (all rounds).
  scratch_156_tsonward_check.py <game dir> [<game dir> ...]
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


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))


def main():
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    from four_factions.preparation import Policies, PolicyCache, best_index
    factory = getattr(tp, next(n for n in dir(tp) if n.endswith('_fednext_passalt_tsonward')))
    for game in map(Path, sys.argv[1:]):
        result = json.loads((game/'result.json').read_text())
        factory(result['seed'], bgg_openings=True, shared_factions=True)
        env, facs, count = Environment(result['seed'], 2000), result['factions'], Counter()
        print('##', game.parts[-3])
        for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
            row = json.loads(line)
            snap = json.loads(env.snapshot_json())
            st, seat, act = snap['state'], snap.get('player'), [c['action'] for c in snap['candidates']]
            if seat is not None and 'ActionPhase' in str(st['phase']) and any(a['type'] == 'Pass' for a in act):
                r = st['players'][seat]['resources']
                head = f"row{i} {facs[seat]} R{st['round']} o{r['ore']} c{r['credits']}"
                tp._guide['ts_onward'] = False
                off = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                tp._guide['ts_onward'] = True
                stations = {j for j, a in enumerate(act) if (tp._fed_up_target(a) or (0, 0))[1] == 'TradingStation' and not blocked(off[j])}
                if st['round'] <= 3 and stations:
                    count['decisions with a station open'] += 1
                    on = tp.ts_onward_scores(env, snap, off)
                    out = {j for j in stations if blocked(on[j])}
                    count['decisions with a station blocked'] += bool(out)
                    count['only passes and conversions left'] += bool(out) and all(
                        act[j]['type'] in ('Pass', 'FreeAction') for j in range(len(act)) if not blocked(on[j]))
                    if row['index'] in stations:
                        count['stations played'] += 1
                        count['stations played, now blocked'] += row['index'] in out
                        print(head, 'played', short(act[row['index']]), '| BLOCKED, first now' if row['index'] in out else '| open',
                              short(act[best_index(on, range(len(on)))]) if row['index'] in out else '')
                seen = set()
                for j, a in enumerate(act):         # the ore the rules reckon with against the engine's
                    station = a['type'] in tp.TS_ORE and tp._fed_up_target(a)[1] == 'TradingStation'
                    mine = a['type'] in tp.TARGET_MINE_TYPES - {'EclipseAsteroidMine'} or (a['type'] == 'PowerAction' and a.get('id') in (2, 6))
                    if not (station or mine) or (a['type'], a.get('id'), a['coord']) in seen:
                        continue
                    seen.add((a['type'], a.get('id'), a['coord']))
                    planet = (st['board']['hexes'][a['coord']].get('planet') or {}).get('planet_type')
                    left = json.loads(env.fork(snap['decision_id'], j).snapshot_json())['state']['players'][seat]['resources']['ore']
                    want = tp.TS_ORE[a['type']] if station else (planet != 'Asteroid')+tp._terraform_ore(st, st['players'][seat], a)
                    count['engine ore checks'] += 1
                    if r['ore']-left != want:
                        count['engine ore differs'] += 1
                        print(head, 'ORE', short(a), planet, 'engine', r['ore']-left, 'rule', want)
                seeds = []
                for cheap in (False, True):
                    tp._guide['fed_seed_cheap'] = cheap
                    seeds.append(tp.fed_seed_index(snap, off))
                count['fed_seed decisions'] += seeds[0] is not None
                if seeds[0] != seeds[1]:
                    count['fed_seed changed'] += 1
                    print(head, 'fed_seed', short(act[seeds[0]]), tp._terraform_ore(st, st['players'][seat], act[seeds[0]]), 'ore ->', short(act[seeds[1]]),
                          '| played the dear one' if row['index'] == seeds[0] else '')
            env.step(row['decision_id'], row['index'])
        print(dict(count))


main()
