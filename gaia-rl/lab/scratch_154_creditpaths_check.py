"""154 replay with the ranking of the ..._formtokens_creditpaths factory (E485), rank and task order only, no rollouts, read only:
  every action decision where a ship build without credits (Rebellion trading station, Twilight lab) is legal - whether the rule
  fires, and the first four places of the task list with the rule off / on.
  scratch_154_creditpaths_check.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    return f"{a.get('type')}{a.get('id') or ''} {a.get('coord') or a.get('track') or a.get('ship') or ''}".strip()


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    getattr(tp, next(n for n in dir(tp) if n.endswith('_formtokens_creditpaths')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    import parallel_search as ps
    env, facs = Environment(result['seed'], 2000), result['factions']
    legal = fired = 0
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if seat is not None and 'ActionPhase' in str(st['phase']) and any(c['action'].get('type') in tp.CREDIT_PATHS for c in snap['candidates']):
            legal += 1
            cands, p = snap['candidates'], st['players'][seat]
            pol = Policies({}, cache=PolicyCache(), shared_factions=True)
            scores = pol.rank(env, snap)
            ship, seven = tp.credit_paths_index(snap, scores)
            print(f"row{i} {facs[seat]} R{st['round']} c{p['resources']['credits']} o{p['resources']['ore']} bowl3 {p['resources']['power']['bowl3']} "
                  f"next short {tp._credits_short_next(st, p)} | played {short(row['chosen']['action'])} | "
                  + ('no' if ship is None else f"ship {short(cands[ship]['action'])}, 7 credits {'yes' if seven is not None else 'no'}"))
            if ship is not None:
                fired += 1
                for on in (False, True):
                    tp._guide['credit_paths'] = on
                    tasks, _ = ps._planned_tasks(env, snap, pol.memory, scores, pol, {'shared_factions': True, 'bgg_openings': True})
                    print('     ', 'on ' if on else 'off', [(t.name, short(cands[t.first]['action']) if t.first is not None else '') for t in tasks[:4]])
        env.step(row['decision_id'], row['index'])
    print('legal decisions', legal, 'fired', fired)


main()
