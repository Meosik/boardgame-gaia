"""159 Itars round 1 from row 21 (one trading station, ore 6, credits 11): the moves played, the institute, or the academy (terraforming
research + QIC -> ore), then the teacher thinks on every own turn to the start of round 3; the others play the first of the quick
ranking.  A diagnosis of one position, no game and no verdict.
  scratch_159_itars_r1.py <game dir> played|institute|academy|rule|queue [last round] [first row]     (rule: nothing forced, action queue + big_first, E541; queue: the action queue alone)"""
import gzip
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
LINES = {
    'rule': [],
    'queue': [],
    'played': [{'type': 'Upgrade', 'to': 'ResearchLab'}, {'type': 'RoundBoosterTerraformBuild', 'coord': '-12,4'}],
    'institute': [{'type': 'Upgrade', 'to': 'PlanetaryInstitute'}],
    'academy': [{'type': 'Upgrade', 'to': 'ResearchLab'}, {'type': 'ResearchAdvance', 'track': 'Terraforming'},
                {'type': 'FreeAction', 'kind': 'QicToOre'}, {'type': 'Upgrade', 'to': {'Academy': 'Science'}}],
}


def main():
    game, line, last = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2
    row = int(sys.argv[4]) if len(sys.argv) > 4 else 21
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import parallel_search
    import teacher_patches as tp
    from current_actions.conservation import blocked
    from gaia_rl import Environment
    import four_factions.preparation as p
    result = json.loads((game/'result.json').read_text())
    budget_teacher.install(4, max_seconds=60)
    budget_teacher.set_horizon(1)
    teacher = getattr(tp, next(n for n in dir(tp) if n.endswith({'rule': '_roundqueue_bigfirst', 'queue': '_fedqueue_roundqueue'}[line] if line in ('rule', 'queue') else '_fedpower_fedqueue')))(result['seed'], bgg_openings=True, shared_factions=True)
    parallel_search.install(2)
    env = Environment(result['seed'], 2000)
    for i, text in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        r = json.loads(text)
        if i == row:
            played = r['index']
            break
        env.step(r['decision_id'], r['index'])
    env = Environment.from_state_json(json.dumps(json.loads(env.snapshot_json())['state']), 2000)
    snap = json.loads(env.snapshot_json())
    recorded = snap['candidates'][played]['action']
    me, start = snap['player'], snap['state']['players'][snap['player']]
    teacher.bind(env)
    todo, began = list(LINES[line]), time.time()
    print('##', line)
    while (snap['state'].get('round') or 0) <= last and snap.get('player') is not None:
        actions = [c['action'] for c in snap['candidates']]
        if snap['player'] == me and not all('Charge' in a['type'] or a['type'] == 'ChooseIncomeOrder' for a in actions):
            q, w = snap['state']['players'][me]['resources'], snap['state']['players'][me]['resources']['power']
            how = ''
            if todo:
                scores = p.Policies({}, cache=p.PolicyCache(), shared_factions=True).rank(env, snap)
                fit = [i for i, a in enumerate(actions) if all(a.get(k) == v for k, v in todo[0].items())]
                if not fit:
                    print('  NOT POSSIBLE:', todo[0])
                    return
                index = next((i for i in fit if actions[i] == recorded), max(fit, key=lambda i: (not blocked(scores[i]), scores[i][0])))
                how = f"forced{' (the teacher bans it: ' + str(scores[index][1])[:90] + ')' if blocked(scores[index]) else ''}"
                todo.pop(0)
            else:
                asked = time.time()
                _, index = teacher.choose(snap)
                how = f'{time.time()-asked:.0f}s '+' '.join(f"{q_['goal']}={q_['value']:.1f}" for q_ in teacher.last_audit.get('plans', []) if q_.get('complete'))
            a = actions[index]
            print(f"  R{snap['state']['round']} o{q['ore']} c{q['credits']} k{q['knowledge']} q{q['qic']} p{w['bowl1']}/{w['bowl2']}/{w['bowl3']} ",
                  ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id', 'booster_id', 'ship') if a.get(k) not in (None, '')),
                  (a.get('tech_tile_choice') or ''), how)
        elif snap['player'] == me:
            _, index = teacher.choose(snap)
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
            kinds = [next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind'] for s in q['structures']]
            res = q['resources']
            print(f"start of R{snap['state'].get('round')}: value {p.leaf_value(snap, me, start):.1f}  "
                  f"{ {k: kinds.count(k) for k in sorted(set(kinds))} }  o{res['ore']} c{res['credits']} k{res['knowledge']} q{res['qic']} "
                  f"power {res['power']['bowl1']}/{res['power']['bowl2']}/{res['power']['bowl3']} ({time.time()-began:.0f}s)")


main()
