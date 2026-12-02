"""154 row196 (Firaks): profile of fed_ts_first_scores. Read only.  scratch_154_tsfirst_time.py <game dir> [row]"""
import cProfile
import gzip
import json
import os
import pstats
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]

game = Path(sys.argv[1])
stop = int(sys.argv[2]) if len(sys.argv) > 2 else 196
result = json.loads((game/'result.json').read_text())
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402
getattr(tp, next(n for n in dir(tp) if n.endswith('_formerqic_tsfirst')))(result['seed'], bgg_openings=True, shared_factions=True)
env = Environment(result['seed'], 2000)
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    if i == stop:
        snap = json.loads(env.snapshot_json())
        scores = tp.prune_scores(env, snap, [(0.0, 'flat')]*len(snap['candidates']))
        prof = cProfile.Profile()
        prof.enable()
        tp.fed_ts_first_scores(env, snap, scores)
        prof.disable()
        pstats.Stats(prof).sort_stats('cumtime').print_stats(14)
        break
    env.step(row['decision_id'], row['index'])
