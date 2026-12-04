"""queue_order (user 2026-12-04 「큐가 규칙대로 정해져야지」, E542-E543; research/strategy/round-plan-design.md): the moves of a compared plan
are put in the user's order of a round before the plans are compared.

A rollout gives the plan's own moves of this round.  The moves stay, their order becomes: what an opponent can take before our next turn
(a planet, a power action, a ship's action space), the power action when 4 power is ready or everything is in bowl III, the Gaia
forming, the rest as it was.  With everything in bowl III and a first move that is no power action, one power becomes a credit before
it, unless a power action of the plan needs it.  When the order changed the plan is rolled out again in that order and that value is
compared (teacher_patches.install_queue_order); when that order cannot be played the first rollout stands.  Terrans are left alone."""
import hashlib
import json

import round_queue
from fed_queue import action_phase

KEY = '_queue_order'
EXCEPT = frozenset({'Terrans'})
POWER_READY = 4                 # the user's number (E505)
PLACED = frozenset({'PlaceLostPlanet'})         # asked for after the move before it
ONE_CREDIT = {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': 1}
_memo = {}                      # digest of a position -> what the opponents can take


def applies(snapshot):
    return action_phase(snapshot) and (snapshot['state'].get('round') or 0) >= 1 \
        and snapshot['state']['players'][snapshot['player']]['faction'] not in EXCEPT


def full(player):
    power = player['resources']['power']
    return power['bowl1']+power['bowl2'] == 0 and power['bowl3'] > 0


def power_ready(player):
    return player['resources']['power']['bowl3'] >= POWER_READY or full(player)


def groups(todo):
    """[[free actions..., the turn's action, placements...], ...]; free actions after the last action are a group of their own."""
    out, now = [], []
    for action in todo:
        if action['type'] in PLACED and out and not now:
            out[-1].append(action)
            continue
        now.append(action)
        if action['type'] != 'FreeAction':
            out.append(now)
            now = []
    return out+[now] if now else out


def main(group):
    return next((a for a in group if a['type'] not in PLACED and a['type'] != 'FreeAction'), group[0])


def forming(action):
    return action['type'].endswith('GaiaFormation') and not action['type'].startswith('TFMars')      # TF Mars: no tokens are moved


def _spaces(env, snapshot, index):
    """The ship action spaces a move uses up."""
    before = snapshot['state'].get('used_spaceship_actions') or []
    after = json.loads(env.preview_state_json(snapshot['decision_id'], index)).get('used_spaceship_actions') or []
    return {('ship', i) for i in after if i not in before}


def _claims(action, own):
    """The planet and the power action a move takes; `own` = hexes we already stand on (an upgrade takes nothing)."""
    out = {('power', action['id'])} if action['type'] == 'PowerAction' else set()
    if action.get('coord') and str(action['coord']) not in own and action['type'] not in PLACED:
        out.add(('planet', str(action['coord'])))
    return out


def takeable(snapshot):
    """Every planet, power action and ship space some opponent still in the round could take if it were its turn now.
    Power it can burn counts; other conversions and charges still to come do not."""
    from gaia_rl import Environment
    state, actor = snapshot['state'], snapshot['player']
    digest = hashlib.sha1(json.dumps([actor, state], sort_keys=True, default=str).encode()).digest()
    if digest in _memo:
        return _memo[digest]
    out = set()
    for other, player in enumerate(state['players']):
        if other == actor or player.get('passed'):
            continue
        power, players = player['resources']['power'], list(state['players'])
        burnt = {**power, 'bowl2': power['bowl2'] % 2, 'bowl3': power['bowl3']+power['bowl2']//2}       # burning is free, in the same turn
        players[other] = {**player, 'resources': {**player['resources'], 'power': burnt}}
        env = Environment.from_state_json(json.dumps({**state, 'players': players, 'current_player': other,
                                                      'phase': {'ActionPhase': {'active_player': state['turn_order'].index(other)}}}), 2000)  # a position in turn_order, not a seat
        snap = json.loads(env.snapshot_json())
        own, seen = {str(s['hex']) for s in player['structures']}, set()
        for i, candidate in enumerate(snap['candidates']):
            action = candidate['action']
            out |= _claims(action, own)
            if action['type'] not in seen and action['type'] not in ('FormFederation', 'FreeAction', 'Pass', 'Build', 'Upgrade', 'PowerAction'):
                seen.add(action['type'])            # one type = one space
                out |= _spaces(env, snap, i)
    if len(_memo) > 500:
        _memo.clear()
    _memo[digest] = out
    return out


def urgent(env, snapshot, todo):
    """Indices of the groups of `todo` that take something an opponent can take before our next turn."""
    open_, own = takeable(snapshot), {str(s['hex']) for s in snapshot['state']['players'][snapshot['player']]['structures']}
    out = []
    for n, group in enumerate(groups(todo)):
        action = main(group)
        claims = _claims(action, own)
        index = round_queue._find(snapshot, action)
        if index is not None and action['type'] != 'PowerAction':
            claims |= _spaces(env, snapshot, index)
        if claims & open_:
            out.append(n)
    return out


def order(env, snapshot, todo, live):
    """The moves in the user's order, or None when that is the order they have or it cannot be played.  `live` = candidates the bans leave."""
    player, parts = snapshot['state']['players'][snapshot['player']], groups(todo)
    rush = urgent(env, snapshot, todo)
    power = [n for n, g in enumerate(parts) if main(g)['type'] == 'PowerAction'][:1] if power_ready(player) else []
    form = [n for n, g in enumerate(parts) if forming(main(g))]

    def fits(moves, strict=False):
        first = round_queue._find(snapshot, moves[0])
        return first is not None and first in live and round_queue.playable(env, snapshot, moves, strict)

    def placed(front):
        ranks = [*front, *(n for n in range(len(parts)) if n not in front)]
        return ranks, [a for n in ranks for a in parts[n]]
    front, (ranks, new) = [], placed([])
    for n in dict.fromkeys([*rush, *power, *form]):     # a move that cannot be played that early keeps its place, the others still move
        tried = placed([*front, n])
        if tried[1] == new or fits(tried[1]):
            front, (ranks, new) = [*front, n], tried
    if not new:
        return None
    if ranks[0] in rush and full(player) and main(parts[ranks[0]])['type'] != 'PowerAction' and new[0]['type'] != 'FreeAction':
        needs = any(a['type'] == 'PowerAction' for a in new)
        if fits([ONE_CREDIT, *new], strict=needs):
            new = [ONE_CREDIT, *new]
    return new if new != todo else None


def power_start(snapshot, scores, live):
    """The best power action when power is ready and the first choice is something else: it gets one of the comparisons."""
    if not applies(snapshot) or not power_ready(snapshot['state']['players'][snapshot['player']]) or not live:
        return None
    kind = lambda i: snapshot['candidates'][i]['action']['type']
    best = lambda found: max(found, key=lambda i: (scores[i][0], -i), default=None)
    return None if kind(best(live)) == 'PowerAction' else best([i for i in live if kind(i) == 'PowerAction'])
