"""The first decisions of one game by the deployed teacher as the live worker runs it, alone or after other rooms were made, with the E518 fix or
without it (off): decisions, comparison values and seconds.  Read only.
  scratch_two_rooms.py <other rooms> <decisions> <processes> [off] [<factory suffix>]
"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    rooms, decisions, processes = map(int, sys.argv[1:4])
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import parallel_search
    import teacher_patches as tp
    from gaia_rl import Environment
    if 'off' in sys.argv[4:]:
        tp._fresh_tree = lambda: None
    suffix = next((a for a in sys.argv[4:] if a != 'off'), '_lf_ts_ships')
    factory = getattr(tp, next(n for n in dir(tp) if n.endswith(suffix)))
    budget_teacher.install(2, max_seconds=None)
    budget_teacher.set_horizon(1)
    seed = 'geo-quartet-9840'
    env = Environment(seed, 2000)
    for i in range(rooms):
        factory(f'other-{i}', bgg_openings=True, shared_factions=True)
        parallel_search.install(processes)
    teacher = factory(seed, bgg_openings=True, shared_factions=True)
    parallel_search.install(processes)
    teacher.bind(env)
    snap, out, start = json.loads(env.snapshot_json()), [], time.time()
    while len(out) < decisions and time.time()-start < 90:
        decision, index = teacher.choose(snap)
        audit = teacher.last_audit or {}
        out.append((index, [round(p.get('value') or 0, 4) for p in audit.get('plans') or []]))
        before = snap
        env.step(decision, index)
        snap = json.loads(env.snapshot_json())
        teacher.observe(before, index, snap)
    print(f'{rooms} other rooms, {"old" if "off" in sys.argv else "fixed"}: {len(out)} decisions {time.time()-start:.1f}s', [i for i, _ in out],
          'values', hash(json.dumps(out)) if False else [v for _, v in out if v][:3], 'sum', round(sum(sum(v) for _, v in out), 3))


main()
