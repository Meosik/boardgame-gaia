"""idle_credit (user 2026-12-04 「4파워 4돈은 손해가 맞잖아. 그걸로 뭘 했길래」, E550-E551): in rounds 1-5 power is not turned into credits that
buy nothing.  161 BalTaks round 4: 4 power -> 4 credits, pass; 0/8/0 instead of 0/0/8 at the next round, and the credits were never used.

A conversion of n stays open when
1. n credits or more, up to all the power in bowl III, make a new action possible (not a pass or a free action), and the n-th is still needed;
2. the next income charges so much that bowl III is not lower after it than without the conversion (0/0/4 and 8 charges: the credits are free);
3. everything is in bowl III and n = 1: the user's "urgent: one power to a credit, then the urgent move" (E505, queue_order), room for a charge.
The income is the engine's own: the others have passed, we pass with the booster ranked first.  Charges from opponents are not counted."""
import hashlib
import json

LAST_ROUND = 5
IDLE = ('Pass', 'FreeAction')
_memo = {}


def _position(state):
    from gaia_rl import Environment
    env = Environment.from_state_json(json.dumps(state), 2000)
    return env, json.loads(env.snapshot_json())


def _actions(snapshot):
    return {json.dumps(c['action'], sort_keys=True) for c in snapshot['candidates'] if c['action']['type'] not in IDLE}


def needed(snapshot, most):
    """The largest n <= most whose n-th credit makes an action possible that was not there with n-1; 0 without one."""
    state, actor = snapshot['state'], snapshot['player']
    player, seen, last = state['players'][actor], _actions(snapshot), 0
    for n in range(1, most+1):
        res = player['resources']
        moved = min(n, res['power']['bowl3'])
        power = {**res['power'], 'bowl1': res['power']['bowl1']+moved, 'bowl3': res['power']['bowl3']-moved}
        players = list(state['players'])
        players[actor] = {**player, 'resources': {**res, 'credits': res['credits']+n, 'power': power}}
        found = _actions(_position({**state, 'players': players})[1])
        if found-seen:
            last = n
        seen |= found
    return last


def bowl3_after_income(state, actor, booster):
    """Power in bowl III at the start of the next round's actions when we pass now and the others have passed; None when that cannot be played."""
    players = [p if i == actor else {**p, 'passed': True} for i, p in enumerate(state['players'])]
    env, snap = _position({**state, 'players': players})
    for _ in range(12):
        now = snap['state']
        if now['round'] > state['round'] and 'ActionPhase' in now['phase']:
            power = now['players'][actor]['resources']['power']
            return power['bowl3']+3*(power.get('brainstone') == 'Area3')
        acts = [c['action'] for c in snap['candidates']]
        if now['round'] == state['round'] and snap.get('player') == actor and 'ActionPhase' in now['phase']:
            index = next((i for i, a in enumerate(acts) if a['type'] == 'Pass' and a.get('booster_id') == booster), None)
        else:       # tokens before the charge, as the teachers choose it
            index = next((i for i, a in enumerate(acts) if a['type'] == 'ChooseIncomeOrder' and not a['charge_first']), 0 if acts else None)
        if index is None:
            return None
        env.step(snap['decision_id'], index)
        snap = json.loads(env.snapshot_json())
    return None


def idle(env, snapshot, convs, booster):
    """Indices among convs {candidate: n} that buy nothing and cost power at the next income."""
    state, actor = snapshot['state'], snapshot['player']
    digest = hashlib.sha1(json.dumps([actor, booster, sorted(convs.items()), state], sort_keys=True, default=str).encode()).digest()
    if digest in _memo:
        return _memo[digest]
    power = state['players'][actor]['resources']['power']
    full = power['bowl1']+power['bowl2'] == 0 and power.get('brainstone') not in ('Area1', 'Area2')
    left = {i: n for i, n in convs.items() if not (full and n == 1)}
    if left:
        most = max([*left.values(), power['bowl3']+3*(power.get('brainstone') == 'Area3')])
        need = needed(snapshot, most)
        left = {i: n for i, n in left.items() if n > need}
    if left:
        kept = bowl3_after_income(state, actor, booster)
        after = {i: bowl3_after_income(json.loads(env.preview_state_json(snapshot['decision_id'], i)), actor, booster) for i in left} if kept is not None else {}
        left = {i: n for i, n in left.items() if after.get(i) is not None and after[i] < kept}
    if len(_memo) > 2000:
        _memo.clear()
    _memo[digest] = set(left)
    return _memo[digest]
