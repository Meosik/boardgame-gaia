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


def _key(state, actor):
    res = state['players'][actor]['resources']
    return res['credits'], json.dumps(res['power'], sort_keys=True)


def double(player):
    """Nevlas with the institute: a token in bowl III pays 2, so 2 credits at once take one token and 1 credit twice takes two."""
    return player['faction'] == 'Nevlas' and any(s['kind'] == 'PlanetaryInstitute' for s in player['structures'])


def opening(env, snapshot, convs):
    """Candidates of convs {index: n} after which, at once or after further conversions, an action is possible that fewer than n credits do
    not give.  Every position is the engine's own: which tokens a conversion takes depends on the Brainstone (3 or more, or too few others)
    and on Nevlas' institute (double)."""
    actor, here = snapshot['player'], _key(snapshot['state'], snapshot['player'])
    before, nodes, todo = _actions(snapshot), {}, [(env, snapshot, here)]
    while todo:                     # every position conversions lead to: {key: (its new actions, the positions after one conversion)}
        at, snap, key = todo.pop()
        if key in nodes:
            continue
        player, nexts = snap['state']['players'][actor], []
        bundles = double(player) or player['resources']['power'].get('brainstone') == 'Area3'
        for j, c in enumerate(snap['candidates']):
            a = c['action']
            if a['type'] == 'FreeAction' and a.get('kind') == 'PowerToCredit' and (bundles or a.get('count', 1) == 1):     # else n = n times 1
                branch = at.fork(snap['decision_id'], j)
                after = json.loads(branch.snapshot_json())
                nexts.append(_key(after['state'], actor))
                todo.append((branch, after, nexts[-1]))
        nodes[key] = (_actions(snap)-before, nexts)
    first = {}
    for (credits, _), (found, _) in nodes.items():
        for action in found:
            first[action] = min(first.get(action, credits), credits)

    def reach(key):
        seen, queue = set(), [key]
        while queue:
            k = queue.pop()
            if k not in seen:
                seen.add(k)
                queue += nodes[k][1]
        return set().union(*(nodes[k][0] for k in seen))
    starts = {i: _key(json.loads(env.preview_state_json(snapshot['decision_id'], i)), actor) for i in convs}
    return {i for i, n in convs.items() if starts[i] in nodes and any(first[a] >= here[0]+n for a in reach(starts[i]))}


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
    full = power['bowl1']+power['bowl2'] == 0 < power['bowl3'] and power.get('brainstone') not in ('Area1', 'Area2')      # never the Brainstone for 1
    left = {i: n for i, n in convs.items() if not (full and n <= 1+double(state['players'][actor]))}      # one token
    if left:
        useful = opening(env, snapshot, left)
        left = {i: n for i, n in left.items() if i not in useful}
    if left:
        kept = bowl3_after_income(state, actor, booster)
        after = {i: bowl3_after_income(json.loads(env.preview_state_json(snapshot['decision_id'], i)), actor, booster) for i in left} if kept is not None else {}
        left = {i: n for i, n in left.items() if after.get(i) is not None and after[i] < kept}
    if len(_memo) > 2000:
        _memo.clear()
    _memo[digest] = set(left)
    return _memo[digest]
