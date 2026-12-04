"""E535: the first-federation queue (tools/fed_queue.py) on the two 159 scenes, no game.
 choose: our decision with the new teacher (4 comparisons, 60 s, 2 processes as in the lab; memory empty, the recorded one is not saved).
 play:   from the same position to the end of our round; we take the teacher's choice, or with `force` the queue is put in by hand;
         the opponents play the first of the quick ranking.  `steal <coord>`: that planet gets an opponent's mine after our first step.
  scratch_159_fed_queue.py <game dir> <row> find|choose|play|force [steal <coord>]
"""
import gzip
import json
import os
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    if a['type'] == 'FormFederation':
        return f"FormFederation {len(a['hexes'])} buildings {len(a['satellite_hexes'])} satellites"
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id') if a.get(k) not in (None, ''))


def names(goal):
    return [s.name if s.target != 'FormFederation' else f'declare {len(s.payoff.split())} buildings {s.level} satellites' for s in goal.steps]


def main():
    game, row, what = Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    steal = sys.argv[5] if len(sys.argv) > 5 else None
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import fed_queue
    import parallel_search
    import teacher_patches as tp
    from gaia_rl import Environment
    import four_factions.preparation as p
    from four_factions.preparation import Policies, PolicyCache, best_index, goal_from_dict
    from current_actions.conservation import blocked
    result = json.loads((game/'result.json').read_text())
    budget_teacher.install(4, max_seconds=60)
    budget_teacher.set_horizon(1)
    factory = getattr(tp, next(n for n in dir(tp) if n.endswith('_fedpower_fedqueue')))
    teacher = factory(result['seed'], bgg_openings=True, shared_factions=True)
    if what in ('choose', 'play'):
        parallel_search.install(2)
    env = Environment(result['seed'], 2000)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        r = json.loads(line)
        if i == row:
            break
        env.step(r['decision_id'], r['index'])
    env = Environment.from_state_json(json.dumps(json.loads(env.snapshot_json())['state']), 2000)      # a new prefix for observe
    snap = json.loads(env.snapshot_json())
    me, rnd = snap['player'], snap['state']['round']
    teacher.bind(env)
    print('row', row, result['factions'][me], 'R', rnd, 'recorded move', short(r['chosen']['action']))

    def quick(env, snap):
        return Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
    if what in ('find', 'force'):
        scores = quick(env, snap)
        began = time.time()
        steps = fed_queue.find(snap, {i for i, s in enumerate(scores) if not blocked(s)}, tp._fed_queue_allowed)
        print(f'found in {time.time()-began:.1f}s', steps and names(fed_queue.as_goal(snap['state'], steps)))
        if what == 'find' or not steps:
            return
        teacher.memory['_fed_queue'] = {str(me): asdict(fed_queue.as_goal(snap['state'], steps))}
    for n in range(60):
        snap = json.loads(env.snapshot_json())
        if snap['state']['round'] != rnd or snap.get('player') is None:
            break
        seat, held = snap['player'], (teacher.memory.get('_fed_queue') or {}).get(str(me))
        action = fed_queue.action_phase(snap)
        if seat == me and what == 'force':
            scores = Policies(teacher.memory, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            index = best_index(scores, range(len(scores)))
        elif seat == me:
            _, index = teacher.choose(snap)
            scores = teacher.last_scores
            for plan in teacher.last_audit.get('plans', []):
                print('     ', plan['goal'], short(snap['candidates'][plan['first']]['action']), plan.get('complete'), round(plan.get('value') or 0, 2))
            print('      selected', teacher.last_audit['selected'], f"{teacher.last_audit['timing']['seconds']:.1f}s")
        else:
            scores = quick(env, snap)
            index = best_index(scores, range(len(scores)))
        if seat == me:
            free = sum(c['action']['type'] == 'FreeAction' and not blocked(scores[i]) for i, c in enumerate(snap['candidates']))
            res = snap['state']['players'][me]['resources']
            print(f"  me o{res['ore']} c{res['credits']} q{res['qic']} queue {'kept' if held else '-'} | open moves {sum(not blocked(s) for s in scores)} "
                  f"conversions open {free} | {short(snap['candidates'][index]['action'])}")
        env.step(snap['decision_id'], index)
        now = json.loads(env.snapshot_json())
        teacher.observe(snap, index, now)
        if seat == me and what == 'choose':
            break
        if seat == me and action:
            left = teacher.memory.get('_fed_queue', {}).get(str(me))
            print('     queue after it:', left and names(replace(goal_from_dict(left), steps=tuple(fed_queue.pending(now['state'], me, goal_from_dict(left))))))
            if steal:
                state = now['state']
                other = next(q for q in range(4) if q != me)
                state['board']['hexes'][steal]['planet']['owner'] = other
                state['board']['hexes'][steal]['structures'] = [{'owner': other, 'kind': 'Mine', 'hex': steal}]
                state['players'][other]['structures'].append({'hex': steal, 'kind': 'Mine'})
                env = Environment.from_state_json(json.dumps(state), 2000)
                teacher.bind(env)
                teacher.prefix = []
                print('  ** planet taken by', result['factions'][other], steal)
                steal = None
    final = json.loads(env.snapshot_json())['state']['players'][me]
    inside = set(final['federated_hexes'])
    print('end: round', json.loads(env.snapshot_json())['state']['round'], 'federated buildings', sum(s['hex'] in inside for s in final['structures']),
          'outside', [s['hex'] for s in final['structures'] if s['hex'] not in inside])


main()
