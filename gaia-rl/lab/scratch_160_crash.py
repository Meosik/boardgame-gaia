"""160: queue_order.takeable puts a seat number into ActionPhase.active_player, which the engine reads as a position in turn_order.
Replays the log; on every own action-phase decision (round 1+) asks, per opponent still in the round, which seat the engine answers for
with the seat number and with the position in turn_order.  Read only.
  scratch_160_crash.py <game dir>"""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env, count, per_round = Environment(result['seed'], 2000), collections.Counter(), collections.defaultdict(collections.Counter)


def asked(state, active):
    try:
        e = Environment.from_state_json(json.dumps({**state, 'phase': {'ActionPhase': {'active_player': active}}}), 2000)
        return json.loads(e.snapshot_json())['player']
    except RuntimeError as error:
        return str(error)


def look(snap, show=False):
    state, actor = snap['state'], snap['player']
    if not state.get('round') or 'ActionPhase' not in state['phase']:
        return
    order, wrong, errors = state['turn_order'], 0, 0
    for other, player in enumerate(state['players']):
        if other == actor or player.get('passed'):
            continue
        old, new = asked(state, other), asked(state, order.index(other))
        kind = 'old: right seat' if old == other else 'old: error' if isinstance(old, str) else 'old: the actor itself' if old == actor else 'old: another opponent'
        count[kind] += 1
        count['new: right seat' if new == other else 'new: wrong'] += 1
        wrong, errors = wrong+(old != other), errors+isinstance(old, str)
        if show:
            print('  opponent', other, result['factions'][other], '| seat number ->', old, '| position ->', new)
    per_round[state['round']]['decisions'] += 1
    per_round[state['round']]['with a wrong seat'] += bool(wrong)
    per_round[state['round']]['with an error'] += bool(errors)


for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    look(json.loads(env.snapshot_json()))
    env.step(r['decision_id'], r['index'])
snap = json.loads(env.snapshot_json())
state = snap['state']
print('crash position: step', result['step'], 'round', state['round'], 'to move', snap['player'], result['factions'][snap['player']], 'phase', state['phase'])
print('turn_order', state['turn_order'], 'passed', [p.get('passed') for p in state['players']], 'candidates', len(snap['candidates']))
look(snap, show=True)
print(dict(count))
for rnd, c in sorted(per_round.items()):
    print('R', rnd, dict(c))
print('federations', {f: len(p.get('federations') or p.get('federation_tokens') or []) for f, p in zip(result['factions'], state['players'])})
