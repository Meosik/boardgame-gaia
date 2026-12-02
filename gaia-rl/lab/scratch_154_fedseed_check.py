"""154 replay with the real ranking of the ..._tsfirst_fedseed factory: at every action before a seat's first federation, the
strongest group, the move fed_seed picks, its rank, whether 154 compared it and whether it was played, and its place in the
rebuilt task list (parallel_search._planned_tasks; memory of the replay is empty, so no remembered plan).
Rank only, no rollouts, read only.
  scratch_154_fedseed_check.py <game dir>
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
    return f"{a.get('type')} {a.get('coord') or a.get('track') or a.get('ship') or ''} {a.get('to') or ''}".strip()


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_tsfirst_fedseed')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    import parallel_search as ps
    env = Environment(result['seed'], 2000)
    facs, count = result['factions'], Counter()
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if seat is not None and 'ActionPhase' in str(st['phase']) and not st['players'][seat].get('federated_hexes'):
            cands, who = snap['candidates'], facs[seat]
            pol = Policies({}, cache=PolicyCache(), shared_factions=True)
            scores = pol.rank(env, snap)
            pick = tp.fed_seed_index(snap, scores)
            count[who, 'decisions'] += 1
            if pick is not None:
                order = sorted((j for j in range(len(scores)) if not blocked(scores[j])), key=lambda j: (-scores[j][0], j))
                tasks, _ = ps._planned_tasks(env, snap, pol.memory, scores, pol, {'shared_factions': True, 'bgg_openings': True})
                place = next((k for k, t in enumerate(tasks) if t.first == pick), None)
                compared = pick in {c.get('first') for c in row.get('compared') or []}
                new = not compared
                count[who, 'pick'] += 1
                count[who, 'new'] += new
                count[who, 'place>3'] += place is None or place > 3
                print(f"row{i} {who} R{st['round']} groups {[sorted(g) for g in tp.fed_seed_groups(st['players'][seat])]} | pick {short(cands[pick]['action'])} "
                      f"rank {order.index(pick)} task {place} | 154 compared {compared} | played {short(row['chosen']['action'])}{' SAME' if pick == row['index'] else ''}{' NEW' if new else ''}")
        env.step(row['decision_id'], row['index'])
    for key in sorted(count):
        print(*key, count[key])


main()
