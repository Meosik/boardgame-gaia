"""E578: at every own main turn before the seat's first federation: the queue fed_queue finds, narrow and wide, under the teacher's bans (empty memory), with its
time; and the recorded first federation: mines, satellites and what the next one still costs (fed_next_cost: moves, price).
No rollouts: which queue a search would play is not asked.  Run with scratch_162_run.py (161, 162) or scratch_163_run.py (163).   scratch_queue_wide.py <run dir>"""
import gzip
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import fed_next_cost  # noqa: E402
import fed_queue  # noqa: E402
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402

run = Path(sys.argv[1])
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_qicore_fedwide')))(result['seed'], bgg_openings=True, shared_factions=True)
from current_actions.conservation import blocked  # noqa: E402
from four_factions.preparation import Policies, PolicyCache  # noqa: E402

env = Environment(result['seed'], 2000)
snap = json.loads(env.snapshot_json())
times = {False: [], True: []}


def fed_cost(state, seat, hexes, places):
    c = fed_next_cost.cost(state, state['players'][seat], hexes, places)
    return 'none' if c >= fed_next_cost.NONE else f'{c//fed_next_cost.MOVE} moves + {c % fed_next_cost.MOVE}'


for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
    row, seat, state = json.loads(line), snap['player'], snap['state']
    a = snap['candidates'][row['index']]['action']
    if seat is not None and fed_queue.action_phase(snap) and not state['players'][seat].get('federated_hexes'):
        who = result['factions'][seat]
        if a['type'] == 'FormFederation':
            kinds = {str(s['hex']): fed_queue._kind(s) for s in state['players'][seat]['structures']}
            print(f"{i} R{state['round']} {who} RECORDED {len(a['hexes'])} buildings, {sum(kinds.get(str(h)) == 'Mine' for h in a['hexes'])} mines, "
                  f"{len(a['satellite_hexes'])} satellites, next {fed_cost(state, seat, a['hexes'], a['satellite_hexes'])}")
        if any(c['action']['type'] == 'Pass' for c in snap['candidates']):
            tp._guide['fed_queue_wide'] = True
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            live, found = {j for j, s in enumerate(scores) if not blocked(s)}, {}
            for broad in (False, True):
                tp._guide['fed_queue_wide'] = broad
                start = time.perf_counter()
                found[broad] = fed_queue.find(snap, live, tp._fed_queue_allowed)
                times[broad].append((round(time.perf_counter()-start, 2), i, who))
            if found[True] or found[False]:
                text = {b: [s.name for s in steps[:-1]]+[f'{len(fed_queue.declared(steps[-1])[0])} buildings {steps[-1].level} satellites'] if steps else None for b, steps in found.items()}
                same = found[True] == found[False]
                print(f"{i} R{state['round']} {who} {'same' if same else 'DIFFERENT'} narrow {text[False]}"+('' if same else f' wide {text[True]}')+f" | played {a['type']} {a.get('coord') or a.get('id') or ''}")
                if not same:
                    for b, steps in found.items():
                        if steps:
                            hexes, places = fed_queue.declared(steps[-1])
                            print(f"      {'wide' if b else 'narrow'}: {sorted(hexes)} next {fed_cost(state, seat, hexes, places)} (price from today's buildings)")
    env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
for b, t in times.items():
    print('wide' if b else 'narrow', 'turns', len(t), 'total', round(sum(x[0] for x in t), 1), 's, longest', sorted(t, reverse=True)[:4])
