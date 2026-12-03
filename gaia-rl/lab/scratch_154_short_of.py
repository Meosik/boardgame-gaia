"""154: at given rows, what is the seat short of?  Next-round ore / credits as balance_scores counts them (stock + income),
and for every build / research target of power_first (_pay_targets) the missing resources now.  Then the top move of the
current rules with power_first on and off.  Read only.
  scratch_154_short_of.py <game dir> <row,row,...>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game, rows = Path(sys.argv[1]), {int(x) for x in sys.argv[2].split(',')}
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_fedtokens_fedup2_targetmine')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    from four_factions.value import production
    env = Environment(result['seed'], 2000)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        if i > max(rows):
            break
        row = json.loads(line)
        if i in rows:
            snap = json.loads(env.snapshot_json())
            st, p = snap['state'], snap['state']['players'][snap['player']]
            r, inc = p['resources'], production(st, p, include_booster=False)
            have = {k: r[k] for k in ('ore', 'credits', 'knowledge', 'qic')}
            print(f"== row{i} R{st['round']} {p['faction']} have {have} power {r['power']['bowl1']}/{r['power']['bowl2']}/{r['power']['bowl3']} "
                  f"| next round ore {have['ore']+inc[0]} credits {have['credits']+inc[1]} knowledge {have['knowledge']+inc[2]} qic {have['qic']+inc[3]}")
            for name, cost, _big, _built in tp._pay_targets(st, p, snap['candidates']):
                miss = {k: cost[k]-have[k] for k in have if cost.get(k, 0) > have[k]}
                print('   target', name, 'cost', {k: v for k, v in cost.items() if v}, 'missing', miss or 'nothing')
            keep = tp._guide.get('power_first', True)
            for on in (True, False):
                tp._guide['power_first'] = on
                scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                top = max((j for j in range(len(scores)) if not blocked(scores[j])), key=lambda j: (scores[j][0], -j))
                a = snap['candidates'][top]['action']
                print(f"   power_first {on}: top {a['type']} {a.get('id') or a.get('coord') or a.get('track') or ''} {scores[top][0]:.2f} {str(scores[top][1])[80:300]}")
            tp._guide['power_first'] = keep
        env.step(row['decision_id'], row['index'])


main()
