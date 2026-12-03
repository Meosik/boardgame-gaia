"""155: at given rows, every legal mine -> trading station (and lab / academy on a building outside federations) with the score and reason the
ranking of the same factory gives it, and the top of the ranking.  Rank only, fresh policy memory, no rollouts, read only.
  scratch_155_idle_upgrades.py <game dir> <row> [<row> ...]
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
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))


def main():
    game, want = Path(sys.argv[1]), {int(x) for x in sys.argv[2:]}
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_formtokens_creditpaths')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    env, facs = Environment(result['seed'], 2000), result['factions']
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        if i in want:
            snap = json.loads(env.snapshot_json())
            st, seat = snap['state'], snap['player']
            p = st['players'][seat]
            inside = set(p['federated_hexes'])
            r = p['resources']
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            act = [c['action'] for c in snap['candidates']]
            print(f"== row{i} {facs[seat]} R{st['round']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} played {short(act[row['index']])}")
            print('   compared', [(c['goal'], c.get('value')) for c in row.get('compared') or []], 'menu_tie', row.get('menu_tie'))
            seen = set()
            for j in sorted(range(len(act)), key=lambda j: -scores[j][0]):
                a = act[j]
                key = (short(a), str(scores[j][1])[:60] if blocked(scores[j]) else 'open')
                if a.get('type') == 'Upgrade' and a['coord'] not in inside and key not in seen:
                    seen.add(key)
                    print('   outside', short(a), '|', round(scores[j][0], 2) if not blocked(scores[j]) else 'BLOCKED', '|', str(scores[j][1])[:170])
            for j in sorted(range(len(act)), key=lambda j: -scores[j][0])[:5]:
                print('   top', short(act[j]), round(scores[j][0], 2), str(scores[j][1])[:110])
        env.step(row['decision_id'], row['index'])


main()
