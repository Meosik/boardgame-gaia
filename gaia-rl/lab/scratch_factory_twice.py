"""Does calling a teacher factory again in one process change the ranking?  Top scores of one decision after 1, 2, 3 calls of the same seed, and
after a call with another seed in between.  Read only.
  scratch_factory_twice.py <game dir> <row> <factory suffix> [<other game dir>]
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
    game, stop = Path(sys.argv[1]), int(sys.argv[2])
    factory = getattr(tp, next(n for n in dir(tp) if n.endswith(sys.argv[3])))
    seed = json.loads((game/'result.json').read_text())['seed']
    env = Environment(seed, 2000)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        if i == stop:
            break
        row = json.loads(line)
        env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())

    def look(name):
        rank = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
        best = sorted((j for j in range(len(rank)) if not blocked(rank[j])), key=lambda j: -rank[j][0])[:4]
        print(name, [(snap['candidates'][j]['action'].get('coord'), round(rank[j][0], 4)) for j in best])
    for n in (1, 2, 3):
        factory(seed, bgg_openings=True, shared_factions=True)
        look(f'{n} call(s)')
    look('same teacher, ranked again')
    if len(sys.argv) > 4:
        factory(json.loads((Path(sys.argv[4])/'result.json').read_text())['seed'], bgg_openings=True, shared_factions=True)
        look('after another seed')


main()
