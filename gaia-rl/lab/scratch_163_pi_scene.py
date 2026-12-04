"""E571: lab 163 from row 23 (Nevlas, round 1) to the start of round 4, pi_now on or off.  Nevlas think as in the game (4 comparisons, 60 s), the others play the first
of the quick ranking, so this is not the game.  One scene, no verdict.  Run with scratch_163_run.py (engine copy).   scratch_163_pi_scene.py on|off"""
import gzip
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def brief(a):
    t = a.get('tech_tile_choice') or {}
    if a['type'] == 'FormFederation':
        return f"FormFederation {len(a['hexes'])} buildings {len(a['satellite_hexes'])} satellites"
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id', 'ship') if a.get(k) not in (None, ''))+(f" tile{t.get('tile')}+{t.get('advance_track')}" if t else '')


def main():
    arm = sys.argv[1]
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import charge_rounds as cr
    import parallel_search
    import teacher_patches as tp
    from gaia_rl import Environment
    import four_factions.preparation as p
    budget_teacher.install(4, max_seconds=60)
    budget_teacher.set_horizon(1)
    teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_qicore_pinow' if arm == 'on' else '_nevlastracks_qicore')))('e362-20388', bgg_openings=True, shared_factions=True)
    parallel_search.install(2)
    env = Environment.from_state_json(json.dumps(json.loads(gzip.decompress((ROOT/'tools/fixtures/pi_now_163.json.gz').read_bytes()))['23']), 2000)
    snap, began = json.loads(env.snapshot_json()), time.time()
    teacher.bind(env)
    me = snap['player']

    def value(state):
        keep = {k: tp._guide.get(k) for k in ('qic_reach', 'track_income', 'lf_tables')}
        tp._guide.update(qic_reach=False, track_income=False, lf_tables=True)      # the settings of charge_rounds.main
        out = cr.charges(state, me)
        tp._guide.update(keep)
        return out

    start = value(snap['state'])
    print('##', arm, 'pi_now', tp._guide.get('pi_now'), 'charges at row 23', round(start, 1), flush=True)
    while snap.get('player') is not None and not cr.round_started(snap['state'], 4):
        rnd = snap['state']['round']
        if snap['player'] == me:
            _, index = teacher.choose(snap)
            a, r = snap['candidates'][index]['action'], snap['state']['players'][me]['resources']
            w = r['power']
            print(f"  R{rnd} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} [{w['bowl1']}/{w['bowl2']}/{w['bowl3']}] {brief(a)}", flush=True)
        else:
            scores = p.Policies({}, cache=p.PolicyCache(), shared_factions=True).rank(env, snap)
            index = p.best_index(scores, range(len(scores)))
            a = snap['candidates'][index]['action']
            if a['type'] == 'PowerAction' and a.get('id') in (3, 4):
                print(f"      R{rnd} {snap['state']['players'][snap['player']]['faction']} takes power action {a['id']}", flush=True)
        env.step(snap['decision_id'], index)
        now = json.loads(env.snapshot_json())
        teacher.observe(snap, index, now)
        snap = now
        if snap['state']['round'] != rnd:
            q = snap['state']['players'][me]
            print(f"after R{rnd}: {[next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind'] for s in q['structures']]} tracks {q['research_tracks']} charges {value(snap['state']):.1f} ({time.time()-began:.0f}s)", flush=True)
    q = snap['state']['players'][me]
    print('start of R4', q['resources'], 'buildings', len(q['structures']), 'vp', q['vp'], 'charges', round(value(snap['state']), 1), 'gained since row 23', round(value(snap['state'])-start, 1))


main()
