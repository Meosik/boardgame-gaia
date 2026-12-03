"""fed_only (E504) on real positions of experiment 155: the real teacher (4 comparisons, 2 processes) chooses at the given rows, the game itself
goes on as recorded.  Prints every comparison with what its value is made of.   scratch_fed_only_check.py <game dir> <row> [<row> ...]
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
    import budget_teacher
    import fed_only_report
    import parallel_search
    import teacher_patches as tp
    from faction_teachers.clock import AdaptiveClock
    from gaia_rl import Environment
    from teacher_ab import compared_plans
    spec = json.loads((ROOT/'tools/teacher-a-search4-h1-all-tier-openingneeds-creditpaths-fednext-fedonly-cap60-p2.json').read_text())
    game, rows = Path(sys.argv[1]), {int(r) for r in sys.argv[2:]}
    result = json.loads((game/'result.json').read_text())
    budget_teacher.install(spec['comparisons'], max_seconds=spec['max_seconds'])
    budget_teacher.set_horizon(spec['horizon_incomes'])
    clock = AdaptiveClock()
    teacher = getattr(tp, spec['factory'].partition(':')[2])(result['seed'], target_seconds=clock.target_seconds,
                                                             maximum_seconds=clock.long_seconds, adaptive_clock=clock, **spec['kwargs'])
    parallel_search.install(spec['parallel'])
    env = Environment(result['seed'], 2000)
    teacher.bind(env)
    snap = json.loads(env.snapshot_json())
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        if i in rows:
            tick = time.monotonic()
            _, index = teacher.choose(snap)
            compared = compared_plans(teacher.last_audit or {})
            print(f"row{i} R{row['round']} {result['factions'][row['seat']]} {time.monotonic()-tick:.1f}s selected {teacher.last_audit.get('selected')}")
            for c in compared:
                print('  ', '*' if c['first'] == index else ' ', c['family'], c['value'], c.get('fed_only'),
                      json.dumps(snap['candidates'][c['first']]['action'])[:90])
            print('  ', dict(fed_only_report.summarize(compared) or {}), flush=True)
            if i == max(rows):
                return
        env.step(row['decision_id'], row['index'])
        after = json.loads(env.snapshot_json())
        teacher.observe(snap, row['index'], after)
        snap = after


if __name__ == '__main__':
    main()
