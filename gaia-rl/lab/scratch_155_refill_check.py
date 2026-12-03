"""155 replay with ..._creditpaths_fednext (E498), rank only, read only: after the first federation every decision where fed_refill
blocks power -> credit or gives action 7 (3 power -> 2 tokens) a comparison place.  The game itself stays as 155 played it.
  scratch_155_refill_check.py <game dir>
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
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_creditpaths_fednext')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache, best_index
    env, facs, count = Environment(result['seed'], 2000), result['factions'], Counter()
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        act = [c['action'] for c in snap['candidates']]
        if seat is not None and st['players'][seat]['federated_hexes'] and act[row['index']].get('type') != 'ChargePower':
            p, name = st['players'][seat], facs[seat]
            count['decisions'] += 1
            is_short = tp._fed_refill_short(st, p)
            count[f'{name} R{st["round"]} short'] += is_short
            seven = next((j for j, a in enumerate(act) if a.get('type') == 'PowerAction' and a.get('id') == 7), None)
            p2c = [j for j, a in enumerate(act) if tp._free_kind(a, 'PowerToCredit')]
            if is_short and (seven is not None or p2c) or tp._free_kind(act[row['index']], 'PowerToCredit') \
                    or row['index'] == seven:
                ranks = []
                rule = tp._fed_refill_short
                for off in (True, False):
                    if off:
                        tp._fed_refill_short = lambda state, player: False
                    ranks.append(Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap))
                    tp._fed_refill_short = rule
                a, b = (best_index(s, range(len(s))) for s in ranks)
                out = [j for j, s in enumerate(ranks[1]) if 'fed_refill' in str(s[1]) and blocked(s)]
                tp._credit_root[0], goals = None, []
                tp.fed_refill_slot(snap, ranks[1], goals)
                count['all blocked'] += all(blocked(s) for s in ranks[1])
                count['power->credit blocked'] += bool(out)
                count['played move blocked'] += row['index'] in out
                count['top changed'] += a != b
                count['action 7 gets a place'] += bool(goals)
                w = p['resources']['power']
                print(f"row{i} {name} R{st['round']} bowls {w['bowl1']}/{w['bowl2']}/{w['bowl3']} short {is_short} played {short(act[row['index']])}"
                      f"{' BLOCKED' if row['index'] in out else ''} | blocked {len(out)}/{len(p2c)} | 7 legal {seven is not None}"
                      f" place {bool(goals)} | top {short(act[a])}{' -> '+short(act[b]) if a != b else ''}")
        env.step(row['decision_id'], row['index'])
    print({k: v for k, v in count.items() if v})


main()
