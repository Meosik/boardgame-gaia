"""E517 on recorded games (ranking only, no rollouts, empty memory, read only): start_spread - every starting place it blocks, was it played;
keep_two - decisions where a faction other than BalTaks now gets a mine compared (below two mines, rounds 2-5) and what was played;
fed_ts_two - decisions with a federation open where two trading stations lead although one does not.  Seconds of the slowest of these.
  scratch_156_rest_check.py <game dir> [<game dir> ...]
"""
import gzip
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))


def main():
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    from four_factions.preparation import Policies, PolicyCache, best_index
    factory = getattr(tp, next(n for n in dir(tp) if n.endswith('_fednext_passalt_tsonward')))
    total = Counter()
    for game in map(Path, sys.argv[1:]):
        result = json.loads((game/'result.json').read_text())
        factory(result['seed'], bgg_openings=True, shared_factions=True)
        env, facs, count, slow = Environment(result['seed'], 2000), result['factions'], Counter(), 0
        print('##', game.parts[-3])
        for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
            row = json.loads(line)
            snap = json.loads(env.snapshot_json())
            st, seat, act = snap['state'], snap.get('player'), [c['action'] for c in snap['candidates']]
            if seat is None:
                env.step(row['decision_id'], row['index'])
                continue
            p, head = st['players'][seat], f"row{i} {facs[seat]} R{st['round']} o{st['players'][seat]['resources']['ore']} c{st['players'][seat]['resources']['credits']}"
            policies = lambda: Policies({}, cache=PolicyCache(), shared_factions=True)
            if act[0]['type'] == 'PlaceStartingStructure' and p['structures']:
                tp._guide['start_spread'] = False
                off = policies().rank(env, snap)
                tp._guide['start_spread'] = True
                on = tp.start_spread_scores(env, snap, off)
                out = [j for j in range(len(act)) if blocked(on[j]) and not blocked(off[j])]
                count['starting places'] += 1
                count['starts with a place blocked'] += bool(out)
                count['starts played, now blocked'] += row['index'] in out
                if out:
                    print(head, 'START blocked', [act[j]['coord'] for j in out], 'played', act[row['index']]['coord'], '| left',
                          [(act[j]['coord'], round(on[j][0], 1)) for j in range(len(act)) if not blocked(on[j])])
            elif 'ActionPhase' in str(st['phase']) and any(a['type'] == 'Pass' for a in act):
                if facs[seat] != 'BalTaks' and tp.keep_two_time(st, p):
                    scores = policies().rank(env, snap)
                    count['below two mines'] += 1
                    mine = tp.target_mine_index(snap, scores)
                    if mine is not None and mine != best_index(scores, range(len(scores))):
                        count['mine newly compared'] += 1
                        before = mine in {c['first'] for c in row.get('compared') or []}
                        count['of these compared in the game'] += before
                        print(head, 'KEEP_TWO', short(act[mine]), '| compared then' if before else '', '| played', short(act[row['index']]))
                if any(a['type'] == 'FormFederation' for a in act):
                    tp._guide.update(fed_ts_first=False)
                    scores = policies().rank(env, snap)
                    picks = []
                    for two in (False, True):
                        tp._guide.update(fed_ts_first=True, fed_ts_two=two)
                        tp._fed_ts_memo.clear()
                        start = time.time()
                        picks.append(tp.fed_ts_first_index(env, snap, scores))
                        slow = max(slow, time.time()-start)
                    count['federation open'] += 1
                    count['one station leads'] += picks[0] is not None
                    count['two stations lead'] += picks[0] is None and picks[1] is not None
                    if picks[0] != picks[1]:
                        print(head, 'TWO', short(act[picks[1]]), '| played', short(act[row['index']]))
            env.step(row['decision_id'], row['index'])
        print(dict(count), f'slowest station search {slow:.2f}s')
        total += count
    print('all', dict(total))


main()
