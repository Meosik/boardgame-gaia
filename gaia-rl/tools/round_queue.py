"""round_queue (user 2026-12-04 「연방 큐 말고 행동 큐 안만들거야 그래서?」, E536-E537; research/strategy/round-plan-design.md D): think once, then
play the winning comparison's own moves of the round.

A rollout already plays our round to its end and the search kept only its first move.  Here the moves of the plan that was chosen stay
in the memory ('_round_queue'): our turns' actions with every choice in them (tech tile, track, federation token, satellites) and the
placements that follow from them (Lost Planet).  Charges, the income order and the pass are left out and decided when they come.

Saved per seat: {'round', 'todo': [action, ...], 'fed': a federation could be declared when we thought, 'seen': the [mines, satellites]
of every first-federation queue (fed_queue) already compared this round}.
Thought over again: a move left can no longer be played, a federation not in the queue became possible, a better first-federation queue
came into view (E538, once each), the queue is empty, a new round."""
import json

from fed_queue import NAME as FED_QUEUE, _kind, action_phase, declared

OUTSIDE = ('ChargePower', 'TaklonsChargePower', 'ChooseIncomeOrder')        # faction_teachers.clock.REACTIONS
KEY = '_round_queue'


def ours(snapshot):
    """Our own move is asked for: no charge and no income order."""
    return snapshot.get('player') is not None and bool(snapshot['candidates']) and 'Setup' not in str(snapshot['state'].get('phase')) \
        and not all(c['action']['type'] in OUTSIDE for c in snapshot['candidates'])


def moves(plan, rnd):
    """The plan's own moves of this round up to the pass, its first one included."""
    todo = []
    for entry in plan.get('actions') or ():
        action = entry['action']
        if entry['round'] != rnd or action['type'] == 'Pass':
            break
        if action['type'] not in OUTSIDE:
            todo.append(action)
    return todo


def chosen(audit, before, index):
    """The completed comparison with the played first move that has the highest value; the plan the search named only decides between plans of
    equal highest value; None without one.  Why: teacher_patches._value_max keeps the old name when the best plan has the same first move, so
    the named plan can be a worse one (lab 162 row 15: the queue played the 224.1 plan instead of the 235.6 one; E557)."""
    if not audit or audit.get('decision_id') != before['decision_id']:
        return None
    plans = [p for p in audit.get('plans') or () if p.get('complete') and p.get('first') == index]
    if not plans:
        return None
    best = max(p['value'] for p in plans)
    plans = [p for p in plans if p['value'] == best]
    selected = str(audit.get('selected', ''))
    return next((p for p in plans if selected.endswith(str(p['goal']))), plans[0])


def federation_open(snapshot, live):
    return any(snapshot['candidates'][i]['action']['type'] == 'FormFederation' for i in live)


def first_federation(player, todo):
    """[mines, satellites] of the first federation these moves declare, smaller = better (the order of fed_queue.find); None without one."""
    kinds = {str(s['hex']): _kind(s) for s in player['structures']}
    for action in todo:
        if action['type'] == 'Upgrade':
            kinds[str(action['coord'])] = action['to']
        elif action['type'] == 'FormFederation':        # a hex not built on yet = a mine of this queue
            return [sum(kinds.get(str(h), 'Mine') == 'Mine' for h in action['hexes']), len(action.get('satellite_hexes') or ())]
    return None


def queue_federation(player, steps):
    """first_federation of a fed_queue's steps."""
    todo = []
    for step in steps or ():
        if step.target == 'FormFederation':
            todo.append({'type': 'FormFederation', 'hexes': declared(step)[0], 'satellite_hexes': range(step.level)})
        elif step.target == 'TradingStation':
            todo.append({'type': 'Upgrade', 'coord': step.coord, 'to': step.target})
    return first_federation(player, todo)


def compared(audit, before):
    """queue_federation of the first-federation queue among this decision's comparisons, as a list of one or none."""
    from four_factions.preparation import goal_from_dict
    player = before['state']['players'][before['player']]
    return [queue_federation(player, goal_from_dict(p['goal_spec']).steps) for p in audit.get('plans') or ()
            if p.get('goal') == FED_QUEUE and p.get('goal_spec')]


def better_federation(snapshot, saved, steps):
    """Is the first-federation queue found now better than the kept moves' own federation and not one compared before?  It need not
    beat those compared: they lost in a position that is gone, and may not be possible any more (159 Itars round 3)."""
    player = snapshot['state']['players'][snapshot['player']]
    found, own = queue_federation(player, steps), first_federation(player, saved['todo'])
    return found is not None and found not in saved['seen'] and (own is None or found < own)


def new(audit, before, index):
    """What to keep after our move `index`, the moves after it only; None when nothing was compared or nothing is left."""
    plan = chosen(audit, before, index)
    todo = moves(plan, before['state']['round']) if plan else []
    if len(todo) < 2 or todo[0] != before['candidates'][index]['action']:
        return None
    from current_actions.conservation import blocked
    live = [i for i, s in enumerate(audit.get('scores') or ()) if not blocked(s)]
    return {'round': before['state']['round'], 'todo': todo[1:], 'fed': federation_open(before, live), 'seen': compared(audit, before)}


def _find(snapshot, action):
    return next((i for i, c in enumerate(snapshot['candidates']) if c['action'] == action), None)


def _charged(state, actor):
    """The same position with all our power in bowl III: the most the charges still to come can give."""
    player = state['players'][actor]
    power = player['resources']['power']
    full = {**power, 'bowl1': 0, 'bowl2': 0, 'bowl3': sum(power[b] for b in ('bowl1', 'bowl2', 'bowl3'))}
    if power.get('brainstone') in ('Area1', 'Area2'):
        full['brainstone'] = 'Area3'
    players = list(state['players'])
    players[actor] = {**player, 'resources': {**player['resources'], 'power': full}}
    return {**state, 'players': players}


def playable(env, snapshot, todo, strict=False):
    """Can every move be played in this order?  Opponents do not move.  A move that fails only for power counts as playable: the plan
    expected charges that may still come; when they do not, the move fails on its own turn.  `strict`: no charge is expected."""
    from gaia_rl import Environment

    def position(state):
        env = Environment.from_state_json(json.dumps(state), 2000)
        return env, json.loads(env.snapshot_json())
    actor, turn = snapshot['player'], {k: snapshot['state'].get(k) for k in ('phase', 'current_player')}
    for n, action in enumerate(todo):
        index = _find(snapshot, action)
        if index is None and n and not strict:
            env, snapshot = position(_charged(snapshot['state'], actor))
            index = _find(snapshot, action)
        if index is None:
            return False
        if n == len(todo)-1:
            return True
        if not action_phase(snapshot):
            return True             # a placement is asked for at the root: the turn after it is not known here
        env = env.fork(snapshot['decision_id'], index)
        snapshot = json.loads(env.snapshot_json())
        if snapshot.get('player') != actor or not ours(snapshot):
            env, snapshot = position({**snapshot['state'], **turn})
        elif not action_phase(snapshot):        # a placement of ours in the middle of the queue
            index = _find(snapshot, todo[n+1])
            if index is None:
                return False
            after = json.loads(env.fork(snapshot['decision_id'], index).snapshot_json())
            env, snapshot = position({**after['state'], **turn})
            return playable(env, snapshot, todo[n+2:], strict)
    return True


def next_index(env, snapshot, saved, live):
    """The candidate of the queue's next move, or None when it is to be thought over again.  `live` = what the teacher's bans leave."""
    if not saved or not saved['todo'] or saved['round'] != snapshot['state'].get('round') or not ours(snapshot):
        return None
    index = _find(snapshot, saved['todo'][0])
    if index is None or index not in live:
        return None
    if not saved['fed'] and federation_open(snapshot, live) and all(a['type'] != 'FormFederation' for a in saved['todo']):
        return None
    return index if playable(env, snapshot, saved['todo']) else None


def after_move(saved, audit, before, index):
    """The seat's entry after its own move: the queue without the move played, or a new one when it was thought over again."""
    fresh = new(audit, before, index)
    if fresh is not None and saved and saved['round'] == fresh['round']:
        fresh['seen'] = saved['seen']+[k for k in fresh['seen'] if k not in saved['seen']]
    if fresh is not None or any(p.get('complete') for p in (audit or {}).get('plans') or ()
                                if audit.get('decision_id') == before['decision_id']):
        return fresh
    if saved and saved['todo'] and saved['round'] == before['state']['round'] and saved['todo'][0] == before['candidates'][index]['action'] \
            and len(saved['todo']) > 1:
        return {**saved, 'todo': saved['todo'][1:]}
    return None
