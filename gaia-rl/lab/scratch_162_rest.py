"""E560: Nevlas of 162 with every rule up to E559 (keep_token floor 2), from a saved position to a last round: own moves with the stock before each,
buildings, tracks and tiles at every round start.  Nevlas think as in the game (4 comparisons, 60 s), the others play the first of the quick ranking.
One scene, no verdict.  Run with scratch_162_run.py (engine copy).   scratch_162_rest.py 15|43|70 <last round> [tracks] [file to go on from / save to]"""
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
        return f"FormFederation {len(a['hexes'])} buildings {len(a['satellite_hexes'])} satellites {a.get('token')}"
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id', 'ship', 'artifact', 'accept') if a.get(k) not in (None, '')) \
        + (f" tile{t.get('tile', t.get('covered_tile'))}+{t.get('advance_track')}" if t else '')


def main():
    row, last = sys.argv[1], int(sys.argv[2])
    more = '_nevlastracks' if 'tracks' in sys.argv[3:] else ''        # with the rules of E561
    save = next((Path(a) for a in sys.argv[3:] if a != 'tracks'), None)
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import parallel_search
    import teacher_patches as tp
    from gaia_rl import Environment
    import four_factions.preparation as p
    budget_teacher.install(4, max_seconds=60)
    budget_teacher.set_horizon(1)
    teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_order_idlecredit_keeptoken'+more)))('e362-20388', bgg_openings=True, shared_factions=True)
    parallel_search.install(2)
    if save and save.exists():
        state = json.loads(save.read_text())
    else:
        name = 'keep_token_162' if row == '70' else 'big_first_162'
        state = json.loads(gzip.decompress((ROOT/f'tools/fixtures/{name}.json.gz').read_bytes()))[row]
    env = Environment.from_state_json(json.dumps(state), 2000)
    snap, began = json.loads(env.snapshot_json()), time.time()
    teacher.bind(env)
    me = next(i for i, q in enumerate(snap['state']['players']) if q['faction'] == 'Nevlas')
    while snap.get('player') is not None and snap['state']['round'] <= last:
        if snap['player'] == me:
            _, index = teacher.choose(snap)
            a, r = snap['candidates'][index]['action'], snap['state']['players'][me]['resources']
            w = r['power']
            print(f"  R{snap['state']['round']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} [{w['bowl1']}/{w['bowl2']}/{w['bowl3']}] {brief(a)}", flush=True)
        else:
            scores = p.Policies({}, cache=p.PolicyCache(), shared_factions=True).rank(env, snap)
            index = p.best_index(scores, range(len(scores)))
        before = snap['state']['round']
        env.step(snap['decision_id'], index)
        now = json.loads(env.snapshot_json())
        teacher.observe(snap, index, now)
        snap = now
        if snap['state']['round'] != before or snap.get('player') is None:
            q = snap['state']['players'][me]
            print(f"after R{before}: {[s['kind'] for s in q['structures']]} tracks {q['research_tracks']} tiles {q['tech_tiles']} {q['advanced_tech_tiles']} vp{q['vp']} ({time.time()-began:.0f}s)", flush=True)
            if save:
                save.write_text(json.dumps(snap['state']))


main()
