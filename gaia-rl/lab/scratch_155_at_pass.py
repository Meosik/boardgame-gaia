"""Experiment 155 (its ONE game): every pass - pass order, turns taken that round, what is left, and the open / blocked real moves at that point
(engine replay, today's ranking of the 155 factory + fed_next, empty memory, no rollouts, read only).   scratch_155_at_pass.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_creditpaths_fednext')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    env, facs = Environment(result['seed'], 2000), result['factions']
    turns, order = Counter(), defaultdict(list)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        act = [c['action'] for c in snap['candidates']]
        a = act[row['index']]
        if seat is not None and 'ActionPhase' in str(st['phase']) and a['type'] not in ('FreeAction', 'ChargePower'):
            if a['type'] != 'Pass':
                turns[seat, st['round']] += 1
            else:
                order[st['round']].append(facs[seat])
                r = st['players'][seat]['resources']
                w = r['power']
                scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                best, shut = {}, Counter()
                for j, b in enumerate(act):
                    if b['type'] in ('Pass', 'FreeAction'):
                        continue
                    name = b['type']+(':'+('Academy' if isinstance(b['to'], dict) else b['to']) if b['type'] == 'Upgrade' else '')
                    if blocked(scores[j]):
                        shut[name, str(scores[j][1]).replace('conservation blocked: ', '')[:45]] += 1
                    else:
                        best[name] = max(best.get(name, -9999), round(scores[j][0], 1))
                print(f"R{st['round']} {len(order[st['round']])}. {facs[seat]} turns {turns[seat, st['round']]} left o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']}"
                      f" p{w['bowl1']}/{w['bowl2']}/{w['bowl3']} | open {best} | shut {dict(list(shut.items())[:4])}")
        env.step(row['decision_id'], row['index'])
    for rnd in range(1, 7):
        print('R', rnd, 'turns before the pass', {facs[s]: turns[s, rnd] for s in range(4)})


main()
