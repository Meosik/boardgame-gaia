"""The root ranking of one round-1 decision by the deployed factory after 1, 50, 100, ... factory calls (rooms) in one process: seconds or the error.
  scratch_many_rooms.py <game dir> <row> <rooms> [off]      (off: without the E518 fix)
"""
import gzip
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    import fast_teacher
    fast_teacher.install()
    import teacher_patches as tp
    from gaia_rl import Environment
    from four_factions.preparation import Policies, PolicyCache
    if 'off' in sys.argv:
        tp._fresh_tree = lambda: None
    game, stop, rooms = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    env = Environment(json.loads((game/'result.json').read_text())['seed'], 2000)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        if i == stop:
            break
        row = json.loads(line)
        env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
    for n in range(1, rooms+1):
        tp.guide_r1_charge3_lf_more_vm_lf_ts_ships(f'room-{n}', bgg_openings=True, shared_factions=True)
        if n == 1 or n % 50 == 0:
            start = time.time()
            try:
                rank = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                print(n, 'rooms', f'{time.time()-start:.2f}s', 'best', max((s[0], -j) for j, s in enumerate(rank)))
            except RecursionError as error:
                print(n, 'rooms', 'RecursionError', str(error)[:80])
                break


main()
