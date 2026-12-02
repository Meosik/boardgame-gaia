"""154 R1-R3, one seat: every own decision, the legal mine builds (distance to the nearest own building, links = empty
hexes a minimum spanning tree over all own buildings plus this one would need), the real ranking (Policies.rank of the
154 factory, no rollouts), the logged compared plans and what was played.  Read only.
  scratch_154_firaks_mines.py <game dir> [faction] [last round]
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def links(tp, hexes):
    """Upper bound on the satellites joining all hexes: minimum spanning tree, each edge = distance - 1."""
    left, total = list(hexes), 0
    seen = [left.pop()]
    while left:
        d, h = min((min(tp._hex_distance(a, b) for a in seen), b) for b in left)
        total += d-1
        seen.append(h)
        left.remove(h)
    return total


def main():
    game = Path(sys.argv[1])
    who = sys.argv[2] if len(sys.argv) > 2 else 'Firaks'
    last = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    from economy.teacher import BUILD_TYPES
    from four_factions.preparation import Policies, PolicyCache
    getattr(tp, next(n for n in dir(tp) if n.endswith('_fedup2_targetmine')))(result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    seat = result['factions'].index(who)
    shown = False
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st = snap['state']
        if st['round'] > last:
            break
        a = row['chosen']['action']
        if snap.get('player') == seat and a.get('type') != 'ChargePower':
            if not shown:
                print('row keys', sorted(row), '| BUILD_TYPES', sorted(BUILD_TYPES))
                shown = True
            p = st['players'][seat]
            own = [s['hex'] for s in p['structures']]
            r, w = p['resources'], p['resources']['power']
            print(f"row{i} R{st['round']} PLAYED {json.dumps(a)[:150]} | o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} "
                  f"pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']} own {own} links {links(tp, own) if own else '-'}")
            mines = [j for j, c in enumerate(snap['candidates']) if isinstance(c['action'], dict) and c['action'].get('coord')
                     and (c['action'].get('type') in BUILD_TYPES or c['action'].get('type') == 'PowerAction')]
            if mines and own and 'ActionPhase' in str(st['phase']):
                scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                order = sorted(range(len(scores)), key=lambda j: (blocked(scores[j]), -scores[j][0], j))
                for j in mines:
                    b = snap['candidates'][j]['action']
                    h = st['board']['hexes'].get(b['coord'], {})
                    after = json.loads(env.fork(snap['decision_id'], j).snapshot_json())['state']['players'][seat]['resources']
                    print(f"     {'*' if j == row['index'] else ' '} {b['type']} {b['coord']} {str(h.get('planet') or h.get('planet_type') or '')[:14]} "
                          f"near {min(tp._hex_distance(b['coord'], x) for x in own)} links {links(tp, own+[b['coord']])} "
                          f"cost o{r['ore']-after['ore']} c{r['credits']-after['credits']} q{r['qic']-after['qic']} | "
                          f"rank {order.index(j)} blocked {blocked(scores[j])} {scores[j][0]:.2f} {str(scores[j][1])[:70]}")
                print('     top', [(snap['candidates'][j]['action'].get('type'), snap['candidates'][j]['action'].get('coord') or snap['candidates'][j]['action'].get('track'), round(scores[j][0], 2), str(scores[j][1])[:40]) for j in order[:3]])
            print('     compared', json.dumps([{k: v for k, v in c.items() if k in ('goal', 'value', 'score', 'index', 'first')} for c in row.get('compared') or []])[:420])
        env.step(row['decision_id'], row['index'])


main()
