"""E557: 162 from row 15 (Nevlas' first move of round 1) with the two repairs or without.  Nevlas think as in the game (4 comparisons, 60 s), the others play
the first of the quick ranking, so their charges and moves are not those of the game.  One scene, no verdict.  Run with scratch_162_run.py (engine copy).
  scratch_162_scene.py old|new|queue|rule [last round=1] [row=15, or 43]        queue / rule: only that repair"""
import gzip
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def old_chosen(audit, before, index):
    if not audit or audit.get('decision_id') != before['decision_id']:
        return None
    plans = [p for p in audit.get('plans') or () if p.get('complete') and p.get('first') == index]
    if not plans:
        return None
    selected = str(audit.get('selected', ''))
    return next((p for p in plans if selected.endswith(str(p['goal']))), None) or max(plans, key=lambda p: p['value'])


def brief(a):
    t = a.get('tech_tile_choice') or {}
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id', 'ship') if a.get(k) not in (None, ''))+(f" tile{t.get('tile')}" if t else '')


def main():
    arm, last = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1
    import fast_teacher
    fast_teacher.install()
    import big_first
    import budget_teacher
    import parallel_search
    import round_queue
    import teacher_patches as tp
    from gaia_rl import Environment
    import four_factions.preparation as p
    if arm in ('old', 'rule'):
        round_queue.chosen = old_chosen
    if arm in ('old', 'queue'):
        big_first._terraforming_banned = lambda state, actor: False
    budget_teacher.install(4, max_seconds=60)
    budget_teacher.set_horizon(1)
    teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_bigfirst_order_idlecredit')))('e362-20388', bgg_openings=True, shared_factions=True)
    parallel_search.install(2)
    env = Environment.from_state_json(json.dumps(json.loads(gzip.decompress((ROOT/'tools/fixtures/big_first_162.json.gz').read_bytes()))[sys.argv[3] if len(sys.argv) > 3 else '15']), 2000)
    snap, began = json.loads(env.snapshot_json()), time.time()
    teacher.bind(env)
    me = snap['player']
    print('##', arm, flush=True)
    while (snap['state'].get('round') or 0) <= last and snap.get('player') is not None:
        acts = [c['action'] for c in snap['candidates']]
        if snap['player'] == me:
            _, index = teacher.choose(snap)
            a, r = acts[index], snap['state']['players'][me]['resources']
            w, audit = r['power'], teacher.last_audit or {}
            plans = [g for g in audit.get('plans') or () if g.get('complete')] if audit.get('decision_id') == snap['decision_id'] else []
            print(f"  R{snap['state']['round']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} p{w['bowl1']}/{w['bowl2']}/{w['bowl3']} {brief(a)} | "
                  +' '.join(f"{g['goal']}={g['value']:.1f}" for g in plans), flush=True)
            for g in plans:
                print(f"       {g['goal']}:", ' > '.join(brief(x) for x in round_queue.moves(g, snap['state']['round']))[:330], flush=True)
        else:
            scores = p.Policies({}, cache=p.PolicyCache(), shared_factions=True).rank(env, snap)
            index = p.best_index(scores, range(len(scores)))
        before = snap['state'].get('round')
        env.step(snap['decision_id'], index)
        now = json.loads(env.snapshot_json())
        teacher.observe(snap, index, now)
        snap = now
        if snap['state'].get('round') != before:
            q = snap['state']['players'][me]
            print(f"start of R{snap['state'].get('round')}: {[(s['hex'], s['kind']) for s in q['structures']]} {q['resources']} tiles {q['tech_tiles']} ({time.time()-began:.0f}s)", flush=True)


main()
