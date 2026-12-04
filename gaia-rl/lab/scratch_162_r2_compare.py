"""E561: the comparisons of the teacher (nevlas_tracks on) at Nevlas' pass of round 2 of the E560 scene: value, own moves of the round, stock at the end.
Own memory is empty.  Estimates of the teacher, one income ahead.  Run with scratch_162_run.py (engine copy).   scratch_162_r2_compare.py [incomes=1]"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import parallel_search
    import round_queue
    import teacher_patches as tp
    from gaia_rl import Environment
    budget_teacher.install(6, max_seconds=120)
    budget_teacher.set_horizon(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_keeptoken_nevlastracks')))('e362-20388', bgg_openings=True, shared_factions=True)
    parallel_search.install(2)
    env = Environment.from_state_json(json.dumps(json.loads(gzip.decompress((ROOT/'tools/fixtures/nevlas_tracks.json.gz').read_bytes()))['R2']), 2000)
    snap = json.loads(env.snapshot_json())
    teacher.bind(env)
    _, index = teacher.choose(snap)
    print('chosen', snap['candidates'][index]['action'])
    for g in teacher.last_audit['plans']:
        p = g.get('end_player') or {}
        r = p.get('resources') or {}
        print(g['goal'], g.get('complete'), round(g['value'], 1) if g.get('value') is not None else None, [(a.get('kind') or a['type'], a.get('track')) for a in round_queue.moves(g, 2)],
              'end R', g.get('end_round'), {k: r.get(k) for k in ('ore', 'credits', 'knowledge', 'qic', 'power')}, p.get('research_tracks'), 'buildings', len(p.get('structures') or ()))


main()
