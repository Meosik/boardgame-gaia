"""E552, second model's objection: was a recorded burn needed?  From the position of every burn the recorded moves of all seats are played again in the
engine with the burn left out or smaller (k of n), to the seat's pass and on to the next round's first action phase.  Needed = a move of the seat
itself (no charge) is not possible any more.  Charge offers may differ: an offer not in the log is taken, a recorded one that is gone is left out.
  scratch_needed_burns.py <run dir> [...]"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment  # noqa: E402

REACT = ('ChargePower', 'TaklonsChargePower', 'ChooseIncomeOrder')


def bowls(state, seat):
    w = state['players'][seat]['resources']['power']
    return w['bowl1'], w['bowl2'], w['bowl3']


def again(state, seat, moves, k, kind='BurnPower'):
    """(result, bowls at the next round's start or None).  moves = [(seat, action)] after the burn."""
    env = Environment.from_state_json(json.dumps(state), 2000)
    snap, rnd, passed, todo = json.loads(env.snapshot_json()), state['round'], False, list(moves)
    if k:
        todo.insert(0, (seat, {'type': 'FreeAction', 'kind': kind, 'count': k}))
    for _ in range(400):
        now = snap['state']
        if snap.get('player') is None or (now['round'] > rnd and 'ActionPhase' in now['phase']):
            return 'same moves', bowls(now, seat)
        acts = [c['action'] for c in snap['candidates']]
        reacting = all(a['type'] in REACT for a in acts)
        while todo and todo[0][1]['type'] in REACT and not (reacting and todo[0][0] == snap['player']):
            todo.pop(0)                 # this offer is gone
        if not todo:
            return 'log ends', None
        if reacting and not (todo[0][0] == snap['player'] and todo[0][1]['type'] in REACT):
            index = next((i for i, a in enumerate(acts) if a.get('accept')), 0)           # an offer the log does not have
        else:
            who, action = todo.pop(0)
            index = next((i for i, a in enumerate(acts) if a == action), None) if who == snap['player'] else None
            if index is None and reacting:
                index = next((i for i, a in enumerate(acts) if a.get('accept') == action.get('accept')), 0)
            if index is None:
                if who == seat and not passed:
                    return f"needed for {action.get('kind') or action['type']}", None
                return f"other seat differs ({action['type']})" if passed else f"stops at another seat's {action['type']}", None
            passed |= who == seat and action['type'] == 'Pass'
        env.step(snap['decision_id'], index)
        snap = json.loads(env.snapshot_json())
    return 'too long', None


count, control = Counter(), Counter()
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        game, result = file.parent, json.loads(file.read_text())
        env, log, burns = Environment(result['seed'], 2000), [], []
        for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
            row, s = json.loads(line), json.loads(env.snapshot_json())
            a = s['candidates'][row['index']]['action']
            log.append((s['player'], a))
            if a.get('kind') == 'BurnPower' and s['state']['round']:
                burns.append((i, s['player'], a['count'], s['state']))
            env.step(row['decision_id'], row['index'])
        for i, seat, n, state in burns:
            faction, rnd, rest = result['factions'][seat], state['round'], log[i+1:]
            full = again(state, seat, rest, n)
            control[full[0]] += 1
            tries = [again(state, seat, rest, k) for k in range(n)]
            least = next((k for k, t in enumerate(tries) if t[0] == 'same moves'), n)
            group = 'Itars' if faction == 'Itars' else 'others'
            verdict = 'needed' if least == n and all(t[0].startswith('needed') for t in tries) else 'unclear' if least == n else 'not needed' if least == 0 else 'too many'
            if any('PowerToCredit' in t[0] for t in tries):
                rnd_rest = [m for j, m in enumerate(rest) if not (m[0] == seat and m[1].get('kind') == 'PowerToCredit' and all(
                    x[0] != seat or x[1].get('kind') == 'PowerToCredit' for x in rest[:j]))]         # those right after the burn
                bare = again(state, seat, rnd_rest, 0)
                print('   without the burn and its credits:', *bare)
                verdict += ', credits '+('needed' if bare[0].startswith('needed') else 'not needed' if bare[0] == 'same moves' else 'unclear')
            count[group, 'R1-5' if rnd < 6 else 'R6', verdict] += 1
            print(run.name[4:7], i, faction, f'R{rnd}', f'burn {n}', 'bowls', bowls(state, seat), verdict, f'| played {full[0]} {full[1]}', '|', [(k, *t) for k, t in enumerate(tries)])
print('control, the recorded burn played again:', dict(control))
for k, v in sorted(count.items()):
    print(k, v)
