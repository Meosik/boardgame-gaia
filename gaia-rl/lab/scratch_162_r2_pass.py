"""E561: play 162 from row 43 as scratch_162_rest.py does, stop before Nevlas' pass of round 2 and of round 3, save those states as
tools/fixtures/nevlas_tracks.json.gz ({"R2": state, "R3": state}), and print the bans on burns, power -> knowledge and research there.
Run with scratch_162_run.py (engine copy)."""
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
    import teacher_patches as tp
    from gaia_rl import Environment
    import four_factions.preparation as p
    budget_teacher.install(4, max_seconds=60)
    budget_teacher.set_horizon(1)
    teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_order_idlecredit_keeptoken')))('e362-20388', bgg_openings=True, shared_factions=True)
    parallel_search.install(2)
    env = Environment.from_state_json(json.dumps(json.loads(gzip.decompress((ROOT/'tools/fixtures/big_first_162.json.gz').read_bytes()))['43']), 2000)
    snap, out = json.loads(env.snapshot_json()), {}
    teacher.bind(env)
    me = snap['player']
    while snap['state']['round'] <= 3 and 'R3' not in out:
        if snap['player'] == me:
            _, index = teacher.choose(snap)
            name = f"R{snap['state']['round']}"
            if snap['candidates'][index]['action']['type'] == 'Pass' and name != 'R1':
                out[name] = snap['state']
                scores = p.Policies({}, cache=p.PolicyCache(), shared_factions=True).rank(env, snap)
                r = snap['state']['players'][me]['resources']
                print(name, 'ore', r['ore'], 'credits', r['credits'], 'knowledge', r['knowledge'], 'qic', r['qic'], r['power'], snap['state']['players'][me]['research_tracks'])
                for c, s in zip(snap['candidates'], scores):
                    print('   ', json.dumps(c['action'])[:110], round(s[0], 1) if s[0] > -1e9 else 'BANNED', str(s[1])[:120])
        else:
            scores = p.Policies({}, cache=p.PolicyCache(), shared_factions=True).rank(env, snap)
            index = p.best_index(scores, range(len(scores)))
        env.step(snap['decision_id'], index)
        now = json.loads(env.snapshot_json())
        teacher.observe(snap, index, now)
        snap = now
    target = ROOT/'tools/fixtures/nevlas_tracks.json.gz'
    target.write_bytes(gzip.compress(json.dumps(out, separators=(',', ':')).encode(), mtime=0))
    print('wrote', target, sorted(out))


main()
