"""155 replay with ..._creditpaths_fednext (E494), rank only, read only: after the first federation every decision where fed_site blocks
something - the places blocked and kept, whether the move 155 played is now blocked, the top of the ranking without / with the rule and
the move fed_seed compares.  Also: no decision may end with every candidate blocked.
  scratch_155_fedsite_check.py <game dir>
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
        if seat is not None and st['players'][seat]['federated_hexes'] and st['round'] < 6 and act[row['index']].get('type') != 'ChargePower':
            ranks = []
            for limit in (None, tp.FED_SITE_SATELLITES):
                keep, tp.FED_PROGRESS_GOAL = tp.FED_PROGRESS_GOAL, tp.FED_PROGRESS_GOAL
                site = tp._fed_sites
                if limit is None:       # rule without effect: nothing is closed and everything is near
                    tp._fed_sites = lambda state, actor: (set(), set(), {})
                ranks.append(Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap))
                tp._fed_sites = site
            off, on = ranks
            count['decisions'] += 1
            count['all blocked'] += all(blocked(s) for s in on)
            out = [j for j, s in enumerate(on) if 'fed_site' in str(s[1]) and blocked(s)]
            if out:
                count['fires'] += 1
                count['played move blocked'] += row['index'] in out
                a, b = (best_index(s, range(len(s))) for s in (off, on))
                count['top changed'] += a != b
                kept = sorted({short(x) for j, x in enumerate(act) if x.get('coord') and not blocked(on[j]) and
                               ('Build' in x['type'] or 'Formation' in x['type'] or 'Mine' in x['type'])})
                seed = tp.fed_seed_index(snap, on)
                print(f"row{i} {facs[seat]} R{st['round']} played {short(act[row['index']])}{' BLOCKED' if row['index'] in out else ''} "
                      f"| blocked {sorted({short(act[j]) for j in out})} | kept {kept} | top {short(act[a])}{' -> '+short(act[b]) if a != b else ''} "
                      f"| seed {short(act[seed]) if seed is not None else None}")
        env.step(row['decision_id'], row['index'])
    print(dict(count))


main()
