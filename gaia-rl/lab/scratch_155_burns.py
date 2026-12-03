"""155, read only: the burns ranked first or played after the first federation - resources, the five best candidates, what becomes legal only
through that burn, and the seat's next moves in the game.
  scratch_155_burns.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import teacher_patches as tp
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
getattr(tp, next(n for n in dir(tp) if n.endswith('_creditpaths_fednext')))(result['seed'], bgg_openings=True, shared_factions=True)
from current_actions.conservation import blocked
from four_factions.preparation import Policies, PolicyCache, best_index


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'ship') if a.get(k) not in (None, ''))


rows = [json.loads(x) for x in gzip.open(game/'decisions.jsonl.gz', 'rt')]
env, facs = Environment(result['seed'], 2000), result['factions']
for i, row in enumerate(rows):
    snap = json.loads(env.snapshot_json())
    st, seat = snap['state'], snap.get('player')
    if seat is not None and st['players'][seat]['federated_hexes'] and row['chosen']['action'].get('type') != 'ChargePower':
        act = [c['action'] for c in snap['candidates']]
        burns = [j for j, a in enumerate(act) if tp._free_kind(a, 'BurnPower')]
        if burns:
            rank = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            top = best_index(rank, range(len(rank)))
            if top in burns or row['index'] in burns:
                j = row['index'] if row['index'] in burns else top
                p = st['players'][seat]
                r, w = p['resources'], p['resources']['power']
                after = json.loads(env.fork(snap['decision_id'], j).snapshot_json())
                have = {short(a) for a in act}
                new = sorted({short(c['action']) for c in after['candidates']} - have)
                order = sorted((k for k in range(len(act)) if not blocked(rank[k])), key=lambda k: -rank[k][0])
                best, seen = [], set()
                for k in order:
                    if short(act[k]) not in seen:
                        seen.add(short(act[k]))
                        best.append(f'{short(act[k])} {rank[k][0]:.1f}')
                print(f"row{i} {facs[seat]} R{st['round']} bowls {w['bowl1']}/{w['bowl2']}/{w['bowl3']} gaia {w.get('gaia_forming')} ore {r['ore']} credits {r['credits']} "
                      f"knowledge {r['knowledge']} qic {r['qic']} short {tp._fed_refill_short(st, p)}\n  top {best[:5]}\n  {short(act[j])} opens {new[:14]}")
                print('  played:', [f"{n}:{short(rows[n]['chosen']['action'])}" for n in range(i, len(rows)) if rows[n]['seat'] == seat][:5])
    env.step(row['decision_id'], row['index'])
