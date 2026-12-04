"""E558: 162 from Nevlas' first move of R2 (lab + 4 mines, no institute, bowls 4/0/1) with keep_token or without.  Nevlas think as in the game (4 comparisons,
60 s), the others play the first of the quick ranking.  One scene, no verdict.  Run with scratch_162_run.py (engine copy).
  scratch_162_keep.py on|off [last round=3]"""
import gzip
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    arm, last = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import parallel_search
    import teacher_patches as tp
    from gaia_rl import Environment
    import four_factions.preparation as p
    budget_teacher.install(4, max_seconds=60)
    budget_teacher.set_horizon(1)
    teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_order_idlecredit'+('_keeptoken' if arm == 'on' else ''))))('e362-20388', bgg_openings=True, shared_factions=True)
    parallel_search.install(2)
    env = Environment.from_state_json(json.dumps(json.loads(gzip.decompress((ROOT/'tools/fixtures/keep_token_162.json.gz').read_bytes()))['70']), 2000)
    snap, began = json.loads(env.snapshot_json()), time.time()
    teacher.bind(env)
    me, line = snap['player'], []
    print('##', arm, flush=True)
    while snap['state']['round'] <= last and snap.get('player') is not None:
        if snap['player'] == me:
            _, index = teacher.choose(snap)
            a, w = snap['candidates'][index]['action'], snap['state']['players'][me]['resources']['power']
            line.append(f"[{w['bowl1']}/{w['bowl2']}/{w['bowl3']}] "+' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id', 'ship', 'accept')
                                                                             if a.get(k) not in (None, '')))
        else:
            scores = p.Policies({}, cache=p.PolicyCache(), shared_factions=True).rank(env, snap)
            index = p.best_index(scores, range(len(scores)))
        before = snap['state']['round']
        env.step(snap['decision_id'], index)
        now = json.loads(env.snapshot_json())
        teacher.observe(snap, index, now)
        snap = now
        if snap['state']['round'] != before:
            q = snap['state']['players'][me]
            r = q['resources']
            print(f"R{before}: {' > '.join(line)}\n  start of R{snap['state']['round']}: {[s['kind'] for s in q['structures']]} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} "
                  f"power {r['power']['bowl1']}/{r['power']['bowl2']}/{r['power']['bowl3']} tiles {q['tech_tiles']} vp{q['vp']} tracks {q['research_tracks']} ({time.time()-began:.0f}s)", flush=True)
            line = []


main()
