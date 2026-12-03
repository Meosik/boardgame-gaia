"""Experiment 155 (its ONE game): at every pass, which real moves become legal after 1-3 free actions (conversions, burns), and does the teacher
block the conversion or the move itself (engine forks, today's ranking of the 155 factory + fed_next, empty memory, no rollouts, read only).
  scratch_155_convert_at_pass.py <game dir> [rounds, default 123456]
Per move kind the best status over all routes: FREE = nothing blocked; MOVE = conversions allowed, move blocked; CONV = a conversion is blocked.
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
DEPTH = int(sys.argv[3]) if len(sys.argv) > 3 else 3  # third argument: most free actions on a route; a pass whose routes were cut there prints CUT


def key(a):
    return json.dumps(a, sort_keys=True)


def name(a):
    if a['type'] == 'Upgrade':
        return 'Upgrade:'+('Academy' if isinstance(a['to'], dict) else a['to'])
    return a['type']+(':'+key(a.get('action') or a.get('power_action') or '')[:30] if 'Action' in a['type'] else '')


def short(a):
    return key({k: v for k, v in a.items() if k != 'type'})[:60]


def main():
    game, rounds = Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else '123456'
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_creditpaths_fednext')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    env, facs, total = Environment(result['seed'], 2000), result['factions'], Counter()

    def rank(e, snap):
        return Policies({}, cache=PolicyCache(), shared_factions=True).rank(e, snap)

    for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        acts = [c['action'] for c in snap['candidates']]
        if seat is not None and 'ActionPhase' in str(st['phase']) and acts[row['index']]['type'] == 'Pass' and str(st['round']) in rounds:
            root_scores = rank(env, snap)
            root = {key(a): blocked(root_scores[j]) for j, a in enumerate(acts)}  # a move blocked now counts when a route unblocks it
            root_shut = sum(v for k, v in root.items() if json.loads(k)['type'] not in ('Pass', 'FreeAction'))
            root_open = sorted({name(a) for j, a in enumerate(acts) if a['type'] not in ('Pass', 'FreeAction') and not blocked(root_scores[j])})
            found, seen, queue, nodes, cut = {}, set(), [(env, snap, root_scores, [], '')], 0, False
            while queue:
                e, s, scores, path, shut = queue.pop(0)
                nodes += 1
                for j, c in enumerate(s['candidates']):
                    a = c['action']
                    why = str(scores[j][1]).replace('conservation blocked: ', '')[:60] if blocked(scores[j]) else ''
                    if a['type'] == 'FreeAction':
                        if len(path) == DEPTH:
                            cut = True
                            continue
                        f = e.fork(s['decision_id'], j)
                        t = json.loads(f.snapshot_json())
                        if t.get('player') != seat:
                            continue
                        # a route with no blocked conversion is kept apart from one with a blocked conversion
                        mark = (key(t['state']['players'][seat]),bool(shut or why))
                        if mark in seen:
                            continue
                        seen.add(mark)
                        queue.append((f, t, rank(f, t), path+[short(a)], shut or why))
                    elif path and a['type'] != 'Pass' and (key(a) not in root or root[key(a)] and not why):
                        status = (2, shut) if shut else (1, why) if why else (0, '')
                        if name(a) not in found or status[0] < found[name(a)][0]:
                            found[name(a)] = (*status, path+(['UNBLOCKED'] if key(a) in root else [])
                                              + [f"at {a.get('coord')} score {scores[j][0]:.1f}, best pass {max(scores[n][0] for n, x in enumerate(s['candidates']) if x['action']['type'] == 'Pass'):.1f}"])
            r = st['players'][seat]['resources']
            w = r['power']
            best = min((v[0] for v in found.values()), default=3)
            total[st['round'], 'root open' if root_open else 'root none', ('FREE', 'MOVE', 'CONV', 'nothing')[best]] += 1
            print(f"R{st['round']} {facs[seat]} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} p{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"
                  f" nodes {nodes} {'CUT' if cut else 'all'} | open now {root_open} blocked now {root_shut}")
            for n, (k, why, path) in sorted(found.items(), key=lambda x: x[1][0]):
                print('   ', ('FREE', 'MOVE', 'CONV')[k], n, path, why)
        env.step(row['decision_id'], row['index'])
    for k, v in sorted(total.items()):
        print(*k, v)


main()
