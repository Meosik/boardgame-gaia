"""E570: the turns of E569 where a seat was short, did not burn, and 1-2 burns would have opened the 2-ore / 7-credit power action: three lines from that turn
to the start of round 4.   none: no burn by the seat in that round   burn: burn + the action at once   refill: the same, then ore -> as many tokens as burned
at the seat's next turn in the round (if it holds the ore).  After the forced moves no line burns again in that round.  Everything else, all four seats, is the first
of the quick ranking with the rules of the 163 teacher: no comparisons, so no verdict.
Run with scratch_162_run.py (engine copy).   scratch_burn_lines.py list|<first>:<last> <run dir> [...]   (scene numbers; results as JSON lines)"""
import gzip
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment  # noqa: E402
from four_factions.value import production  # noqa: E402

ACTION = {'ore': 3, 'credits': 4}


def scenes(runs):
    """The seat-rounds of scratch_fill_short whose best state is 'only by burning', never taken in the round, at the first turn with the fewest burns (1-2)."""
    found = []
    for run in map(Path, runs):
        for file in sorted(run.glob('**/result.json')):
            result = json.loads(file.read_text())
            env = Environment(result['seed'], 2000)
            s, best, out, ours = json.loads(env.snapshot_json()), {}, set(), set()
            for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt'):
                row, st, me = json.loads(line), s['state'], s['player']
                rnd, acts = st['round'], [c['action'] for c in s['candidates']]
                if rnd > 3:
                    break
                a = acts[row['index']]
                if rnd >= 1 and any(x['type'] == 'Pass' for x in acts):
                    p = st['players'][me]
                    inc, w = production(st, p, include_booster=False), p['resources']['power']
                    o, c = p['resources']['ore']+inc[0], p['resources']['credits']+inc[1]
                    need = 'credits' if c < o else 'ore' if c > 2*o else None
                    if need:
                        i, key = ACTION[need], (me, rnd, need)
                        if any(x['type'] == 'PowerAction' and x.get('id') == i for x in acts):
                            out.add(key)
                        elif i not in set(st.get('used_power_actions') or ()):
                            each = 2 if p['faction'] == 'Nevlas' and any(x['kind'] == 'PlanetaryInstitute' for x in p['structures']) else 1
                            burns = max(0, 4//each-w['bowl3'])
                            held = w['bowl1']+w['bowl2']+w['bowl3']
                            if burns and 2*burns <= w['bowl2'] and held-burns >= 2 and burns < best.get(key, (9,))[0]:
                                best[key] = (burns, row['step'], json.dumps(st), held)
                if a['type'] == 'PowerAction':
                    ours.add((me, rnd, a.get('id')))
                env.step(row['decision_id'], row['index'])
                s = json.loads(env.snapshot_json())
            for (me, rnd, need), (burns, step, state, held) in best.items():
                if (me, rnd, need) not in out and (me, rnd, ACTION[need]) not in ours and burns <= 2:
                    found.append({'game': run.name[4:7], 'who': result['factions'][me], 'me': me, 'round': rnd, 'need': need, 'burns': burns, 'row': step, 'held': held, 'state': state})
    return found


def stock(p):
    r, w = p['resources'], p['resources']['power']
    return {'ore': r['ore'], 'credits': r['credits'], 'knowledge': r['knowledge'], 'qic': r['qic'], 'bowls': [w['bowl1'], w['bowl2'], w['bowl3']],
            'tokens': w['bowl1']+w['bowl2']+w['bowl3']+(w.get('gaia_bowl') or 0)+(w.get('gaia_forming') or 0),
            'buildings': len(p['structures']), 'tracks': sum(p['research_tracks'].values())}


def play(scene, line, p, tp, cr):
    env, me, rnd = Environment.from_state_json(scene['state'], 2000), scene['me'], scene['round']
    snap, began = json.loads(env.snapshot_json()), time.time()
    assert snap['player'] == me
    todo = [] if line == 'none' else ['BurnPower']*scene['burns']+['action']
    refill, feds, moves, at_pass, forced = scene['burns'] if line == 'refill' else 0, 0, [], None, 0
    while snap.get('player') is not None and not cr.round_started(snap['state'], 4):
        acts, seat, here = [c['action'] for c in snap['candidates']], snap['player'], snap['state']['round']
        index, own = None, seat == me and any(a['type'] == 'Pass' for a in acts)
        if own and here == rnd and todo:
            kind = todo[0]
            if kind == 'action':
                index = next(i for i, a in enumerate(acts) if a['type'] == 'PowerAction' and a.get('id') == ACTION[scene['need']])
                todo.pop(0)
            else:
                index = next(i for i, a in enumerate(acts) if a.get('kind') == 'BurnPower' and (a.get('count') or 1) == 1)
                todo.pop(0)
        elif own and here == rnd and refill:
            index = next((i for i, a in enumerate(acts) if a.get('kind') in ('OreToPower', 'OreToPowerBowl3') and (a.get('count') or 1) == 1), None)
            refill -= index is not None
        if index is None:
            scores = p.Policies({}, cache=p.PolicyCache(), shared_factions=True).rank(env, snap)
            allowed = [i for i in range(len(acts)) if not (seat == me and here == rnd and acts[i].get('kind') == 'BurnPower')]
            index = p.best_index(scores, allowed)
            if index is None:       # the rules leave nothing but a burn: played, and the line is marked
                index = p.best_index(scores, range(len(acts)))
                forced += 1
        a = acts[index]
        if seat == me and 'Charge' not in a['type'] and a['type'] != 'ChooseIncomeOrder':
            moves.append(f"R{here} "+' '.join(str(a[k]) for k in ('type', 'kind', 'id', 'to', 'track', 'ship', 'coord') if a.get(k) not in (None, '')))
            feds += a['type'] == 'FormFederation'
            if a['type'] == 'Pass' and here == rnd:
                at_pass = stock(snap['state']['players'][me])
        env.step(snap['decision_id'], index)
        snap = json.loads(env.snapshot_json())
    keep = {k: tp._guide.get(k) for k in ('qic_reach', 'track_income', 'lf_tables')}
    tp._guide.update(qic_reach=False, track_income=False, lf_tables=True)      # the settings of charge_rounds.main
    value = cr.charges(snap['state'], me)
    tp._guide.update(keep)
    return {'charges': round(value, 1), 'feds': feds, 'not refilled': refill, 'forced burns': forced, 'pass': at_pass, 'R4': stock(snap['state']['players'][me]), 'seconds': round(time.time()-began), 'moves': moves}


def main():
    which, runs = sys.argv[1], sys.argv[2:]
    found = scenes(runs)
    if which == 'list':
        for i, s in enumerate(found):
            print(i, {k: v for k, v in s.items() if k != 'state'})
        return
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import charge_rounds as cr
    import teacher_patches as tp
    import four_factions.preparation as p
    budget_teacher.install(4, max_seconds=60)
    budget_teacher.set_horizon(1)
    getattr(tp, next(n for n in dir(tp) if n.endswith('_idlecredit_keeptoken_nevlastracks_qicore')))('e362-20388', bgg_openings=True, shared_factions=True)
    first, last = map(int, which.split(':'))
    for i in range(first, min(last, len(found))):
        for line in ('none', 'burn', 'refill'):
            try:
                got = play(found[i], line, p, tp, cr)
            except Exception as error:
                got = {'error': f'{type(error).__name__}: {error}'[:200]}
            with open(f'/tmp/burn_lines_{first}.jsonl', 'a' if (i, line) != (first, 'none') else 'w') as out:
                out.write(json.dumps({'scene': i, **{k: v for k, v in found[i].items() if k != 'state'}, 'line': line, **got})+'\n')
            print(i, line, got.get('charges'), got.get('error', ''), flush=True)


main()
