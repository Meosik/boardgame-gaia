"""Every federation formed in one or more games: what the buildings left outside can make next (power one federation can hold with at most
5 satellites, its satellites), for the federation formed and for every other legal one at that decision; and whether two federations of
the threshold were there at once.  Engine previews, no rollouts, read only.
  scratch_fed_split.py <run dir> [<run dir> ...]     (a run dir holds pair-*/game-*)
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
from gaia_rl import Environment
import fed_reach
import teacher_patches as tp

SHORT = {'Mine': 'M', 'TradingStation': 'TS', 'ResearchLab': 'RL', 'PlanetaryInstitute': 'PI', 'Academy': 'AC'}


def outside(p):
    fed = {str(h) for h in p['federated_hexes']}
    return {str(s['hex']): tp._fed_power(p, s) for s in p['structures'] if tp._structure_power(s) and str(s['hex']) not in fed}


def mix(p, hexes):
    kinds = {str(s['hex']): SHORT.get(tp._structure_kind(s), '?') for s in p['structures']}
    return '+'.join(f'{n}{k}' for k, n in sorted(Counter(kinds[h] for h in hexes if h in kinds).items())) or '-'


total = Counter()
for run in sys.argv[1:]:
    for game in sorted(Path(run).glob('pair-*/game-*')):
        result = json.loads((game/'result.json').read_text())
        env, facs = Environment(result['seed'], 2000), result['factions']
        print('#', Path(run).name)
        try:
            for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
                row = json.loads(line)
                snap = json.loads(env.snapshot_json())
                st, seat = snap['state'], snap.get('player')
                act = [c['action'] for c in snap['candidates']]
                if act[row['index']] != row['chosen']['action']:
                    raise RuntimeError(f'row {i}: replay differs')
                if seat is not None and act[row['index']].get('type') == 'FormFederation' and facs[seat] != 'Ivits':
                    p = st['players'][seat]
                    own = outside(p)
                    shapes = {}
                    for j, a in enumerate(act):
                        if a.get('type') == 'FormFederation':
                            shapes.setdefault((tuple(sorted(a['hexes'])), tuple(sorted(a['satellite_hexes']))), j)
                    played = act[row['index']]
                    mine = tuple(sorted(played['hexes'])), tuple(sorted(played['satellite_hexes']))
                    shapes[mine] = row['index']
                    rank = {}
                    for key, j in shapes.items():
                        after = json.loads(env.preview_state_json(snap['decision_id'], j))
                        q = after['players'][seat]
                        power, sats, _ = tp._fed_next(after, q, outside(q), 5)
                        rank[key] = power, -sats, len(outside(q)), -len(key[1]), mix(p, outside(q))
                    best = max(rank, key=lambda k: rank[k][:4])
                    total['federations'] += 1
                    total['total power >= 14'] += sum(own.values()) >= 14
                    total['more legal shapes'] += len(shapes) > 1
                    better = rank[best][0] > rank[mine][0]
                    total['another shape left more power together'] += better
                    two = fed_reach.plan([h for h, c in st['board']['hexes'].items() if not c.get('planet') and not c.get('structures')],
                                         own, 12, tp._fed_threshold(p), 2)
                    both = len(two) == 2 and two[1][0] >= tp._fed_threshold(p)
                    total['two at once'] += both
                    print(f"row{i} {facs[seat]} R{st['round']} outside power {sum(own.values())} {mix(p, own)} shapes {len(shapes)} | formed {mix(p, mine[0])} "
                          f"sats {len(mine[1])} leaves {rank[mine][4]} next {rank[mine][0]} (sats {-rank[mine][1]})"
                          + (f" | BETTER {mix(p, best[0])} sats {len(best[1])} leaves {rank[best][4]} next {rank[best][0]} (sats {-rank[best][1]})" if better else '')
                          + (' | TWO AT ONCE' if both else ''))
                env.step(row['decision_id'], row['index'])
        except (RuntimeError, KeyError) as error:
            print('   stopped:', error)
print(dict(total))
