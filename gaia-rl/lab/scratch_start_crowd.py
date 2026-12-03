"""Starting mines after the first one (known-bad 27, 28, E377): every unblocked place with its root score now, distance to our first mine, nearest opponent
building, near an opponent / near a home planet an opponent still has to choose, and what was played. Ranking only, read only.
  scratch_start_crowd.py <game dir> [<game dir> ...]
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
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    from four_factions.preparation import Policies, PolicyCache
    factory = getattr(tp, next(n for n in dir(tp) if n.endswith('_fednext_passalt_tsonward')))
    for game in map(Path, sys.argv[1:]):
        result = json.loads((game/'result.json').read_text())
        factory(result['seed'], bgg_openings=True, shared_factions=True)
        env, facs = Environment(result['seed'], 2000), result['factions']
        print('##', game.parts[-3])
        for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
            row = json.loads(line)
            snap = json.loads(env.snapshot_json())
            st, seat = snap['state'], snap.get('player')
            act = [c['action'] for c in snap['candidates']]
            if act[0]['type'] != 'PlaceStartingStructure':
                if i > 12:
                    break
                env.step(row['decision_id'], row['index'])
                continue
            own = [s['hex'] for s in st['players'][seat]['structures']]
            if own:
                theirs = [s['hex'] for j, p in enumerate(st['players']) if j != seat for s in p['structures']]
                sites = tp._future_opponent_sites(st, seat)
                rank = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                compared = {c['first']: round(c['value'], 1) for c in row.get('compared') or [] if c.get('complete')}
                print(f"row{i} {facs[seat]} first {own} near opponent {[tp._next_to_opponent(st, seat, h) for h in own]}")
                for j in sorted(range(len(act)), key=lambda j: -rank[j][0]):
                    c = act[j]['coord']
                    print('  ', '*' if j == row['index'] else ' ', c, 'blocked' if blocked(rank[j]) else rank[j][0], str(rank[j][1])[:70], 'own', min(tp._hex_distance(c, h) for h in own),
                          'opp', min((tp._hex_distance(c, h) for h in theirs), default=None), 'next', tp._next_to_opponent(st, seat, c),
                          'site', bool(tp._near_sites(st, seat, c, sites)), 'room', tp.expansion_room(st, seat, c), 'rollout', compared.get(j))
            env.step(row['decision_id'], row['index'])


main()
