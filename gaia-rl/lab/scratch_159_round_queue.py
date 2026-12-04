"""E537, a diagnosis of the implementation (no game, no verdict): one round of 159 from a seat's first turn, with the action queue or
thinking on every turn; the others play the first of the quick ranking.  The end value is the teacher's own leaf value at the next
round's first state, as its rollouts take it.
  scratch_159_round_queue.py <game dir> <row> queue|bigfirst|order|think plain|steal|nocharge
 steal: once the seat has moved, the power action next in its queue (else the first free one) is marked used; nocharge: it declines every charge."""
import gzip
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    if a['type'] == 'FormFederation':
        return f"FormFederation {len(a['hexes'])}b {len(a['satellite_hexes'])}s"
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))


def main():
    game, row, mode, what = Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import parallel_search
    import round_queue
    import teacher_patches as tp
    from gaia_rl import Environment
    import four_factions.preparation as p
    from four_factions.preparation import Policies, PolicyCache, best_index
    result = json.loads((game/'result.json').read_text())
    budget_teacher.install(4, max_seconds=60)
    budget_teacher.set_horizon(1)
    end = {'queue': '_fedqueue_roundqueue', 'bigfirst': '_roundqueue_bigfirst', 'order': '_bigfirst_order', 'think': '_fedpower_fedqueue'}[mode]
    teacher = getattr(tp, next(n for n in dir(tp) if n.endswith(end)))(result['seed'], bgg_openings=True, shared_factions=True)
    parallel_search.install(2)
    env = Environment(result['seed'], 2000)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        r = json.loads(line)
        if i == row:
            break
        env.step(r['decision_id'], r['index'])
    env = Environment.from_state_json(json.dumps(json.loads(env.snapshot_json())['state']), 2000)
    snap = json.loads(env.snapshot_json())
    me, rnd, start = snap['player'], snap['state']['round'], snap['state']['players'][snap['player']]
    teacher.bind(env)
    seconds, thought, moved, stolen = 0.0, 0, False, None
    print('##', result['factions'][me], 'R', rnd, mode, what)
    while snap['state']['round'] == rnd and snap.get('player') is not None:
        if snap['player'] == me:
            kept = teacher.memory.get(round_queue.KEY, {}).get(str(me))
            if moved and what == 'steal' and stolen is None and round_queue.ours(snap):
                used = snap['state']['used_power_actions']
                queued = [a['id'] for a in (kept or {}).get('todo', []) if a['type'] == 'PowerAction']
                stolen = next((a for a in (*queued, *range(1, 8)) if a not in used))
                env = Environment.from_state_json(json.dumps({**snap['state'], 'used_power_actions': [*used, stolen]}), 2000)
                snap = json.loads(env.snapshot_json())
                teacher.bind(env)
                teacher.prefix = []
                print('  ** power action taken:', stolen, '(in the queue)' if stolen in queued else '(not in a queue)')
            if not round_queue.ours(snap) and what == 'nocharge' and any(c['action'].get('accept') is False for c in snap['candidates']):
                index = next(i for i, c in enumerate(snap['candidates']) if c['action'].get('accept') is False)
                print('  charge declined')
            else:
                began = time.time()
                _, index = teacher.choose(snap)
                seconds += time.time()-began
                plans = len(teacher.last_audit.get('plans', []))
                thought += plans > 0
                if round_queue.ours(snap):
                    res = snap['state']['players'][me]['resources']
                    print(f"  o{res['ore']} c{res['credits']} k{res['knowledge']} q{res['qic']} {time.time()-began:4.1f}s plans {plans} "
                          f"{short(snap['candidates'][index]['action'])} | before it, queue {[short(a) for a in (kept or {}).get('todo', [])]}")
                    w = res['power']
                    print(f"      power {w['bowl1']}/{w['bowl2']}/{w['bowl3']}", teacher.last_audit.get('selected') if plans else '',
                          ' '.join(f"{q['goal']}={q['value']:.1f}" + (f"({q['order']}, was {q.get('unordered_value', q['value']):.1f})" if q.get('order') else '')
                                   for q in teacher.last_audit.get('plans', []) if q.get('complete')))
                    moved = True
        else:
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            index = best_index(scores, range(len(scores)))
        env.step(snap['decision_id'], index)
        now = json.loads(env.snapshot_json())
        teacher.observe(snap, index, now)
        snap = now
    q = snap['state']['players'][me]
    print(f"end: value {p.leaf_value(snap, me, start):.1f}  thought {thought} times, {seconds:.0f}s  buildings {len(q['structures'])} federated "
          f"{sum(s['hex'] in q['federated_hexes'] for s in q['structures'])} o{q['resources']['ore']} c{q['resources']['credits']}")


main()
