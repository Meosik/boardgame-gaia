"""E555: Nevlas from the setup to the start of a round with big_first on or off.  Nevlas think, the others play the first of the quick ranking.
A diagnosis of one map, no game and no verdict.
  scratch_nevlas_r1.py <seed@factions> on|off [last round=1] [seconds per decision=20] [file for the round-1 positions]"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    seed, line = sys.argv[1], sys.argv[2]
    last, cap = int(sys.argv[3]) if len(sys.argv) > 3 else 1, int(sys.argv[4]) if len(sys.argv) > 4 else 20
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import parallel_search
    import big_first
    import teacher_patches as tp
    from gaia_rl import Environment
    import four_factions.preparation as p
    if line == 'off':
        big_first.FACTIONS.pop('Nevlas')
    budget_teacher.install(4, max_seconds=cap)
    budget_teacher.set_horizon(1)
    teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_bigfirst_order_idlecredit')))(seed, bgg_openings=True, shared_factions=True)
    parallel_search.install(2)
    env = Environment(seed, 2000)
    snap = json.loads(env.snapshot_json())
    teacher.bind(env)
    me, saved, began = None, [], time.time()
    print('##', line, flush=True)
    while (snap['state'].get('round') or 0) <= last and snap.get('player') is not None:
        players, actions = snap['state']['players'], [c['action'] for c in snap['candidates']]
        me = next((i for i, q in enumerate(players) if q['faction'] == 'Nevlas'), None)
        if snap['player'] == me:
            asked = time.time()
            _, index = teacher.choose(snap)
            a = actions[index]
            if 'Charge' not in a['type'] and a['type'] != 'ChooseIncomeOrder':
                q, w = players[me]['resources'], players[me]['resources']['power']
                if snap['state'].get('round') == 1:
                    saved.append(snap['state'])
                print(f"  R{snap['state'].get('round')} o{q['ore']} c{q['credits']} k{q['knowledge']} q{q['qic']} p{w['bowl1']}/{w['bowl2']}/{w['bowl3']} ",
                      ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id', 'ship') if a.get(k) not in (None, '')),
                      (a.get('tech_tile_choice') or ''), f'{time.time()-asked:.0f}s',
                      ' '.join(f"{g['goal']}={g['value']:.1f}" for g in (teacher.last_audit or {}).get('plans', []) if g.get('complete')), flush=True)
        else:
            scores = p.Policies({}, cache=p.PolicyCache(), shared_factions=True).rank(env, snap)
            index = p.best_index(scores, range(len(scores)))
        before = snap['state'].get('round')
        env.step(snap['decision_id'], index)
        now = json.loads(env.snapshot_json())
        teacher.observe(snap, index, now)
        snap = now
        if snap['state'].get('round') != before and before:
            q = snap['state']['players'][me]
            kinds = [next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind'] for s in q['structures']]
            r = q['resources']
            print(f"start of R{snap['state'].get('round')}: { {k: kinds.count(k) for k in sorted(set(kinds))} } o{r['ore']} c{r['credits']} k{r['knowledge']} "
                  f"q{r['qic']} power {r['power']['bowl1']}/{r['power']['bowl2']}/{r['power']['bowl3']} ({time.time()-began:.0f}s)", flush=True)
    if len(sys.argv) > 5:
        Path(sys.argv[5]).write_text(json.dumps(saved))


main()
