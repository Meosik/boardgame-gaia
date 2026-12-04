"""qic_ore (user 2026-12-04 「QIC를 광석으로 바꿔 쓰는건 자주 있는 건데?」, E562-E563): 1 QIC -> 1 ore for a mine or a trading station.

The pruning tables kept QicToOre only toward a lab, institute or academy.  Now it also stays when the last ore of a mine or a trading station is
missing and everything else is there.  It ranks behind every other move, so the current choice still keeps the QIC; the way "convert and build at
once" gets one comparison against it, and the value decides.
For: every QIC left in round 6 becomes ore (B01-S51), the 2 credits + 1 QIC booster counts as ore (B03-S51, PG06-S16).
Against: in the Lost Fleet the QIC has better uses, 3-QIC action and range (LF1-05).
Not when a legal power action gives the ore (user 2026-11-26: power action first), nor more than one QIC (user 2026-11-28)."""
import json

KEY, NAME, KEEP_NAME = '_qic_ore', 'qic-ore', 'qic-kept'
WHY = 'qic_ore: this comparison builds at once with the ore of the QIC (E563)'


def last_ore(player, cost):
    """Whether one QIC turned into ore makes `cost` payable: 1 ore short, nothing else, a QIC left over."""
    r = player['resources']
    return cost.get('ore', 0)-r.get('ore', 0) == 1 and r.get('qic', 0) > cost.get('qic', 0) \
        and all(r.get(k, 0) >= cost.get(k, 0) for k in ('credits', 'knowledge'))


def conversion(snapshot):
    """Index of QIC -> ore, count 1; None."""
    return next((i for i, c in enumerate(snapshot['candidates']) if c['action'].get('type') == 'FreeAction'
                 and c['action'].get('kind') == 'QicToOre' and (c['action'].get('count') or 1) == 1), None)


def identity(action):
    return json.dumps(action, sort_keys=True)


def _builds(action):
    from economy.teacher import BUILD_TYPES
    return action['type'] in BUILD_TYPES or action['type'] == 'Upgrade' \
        or (action['type'] == 'PowerAction' and action.get('id') in (2, 6) and bool(action.get('coord')))


def opened(env, snapshot, index):
    """(snapshot after the conversion, identities of the buildings that only it makes legal)."""
    after = json.loads(env.fork(snapshot['decision_id'], index).snapshot_json())
    if after.get('player') != snapshot['player']:
        return after, set()
    before = {identity(c['action']) for c in snapshot['candidates']}
    return after, {identity(c['action']) for c in after['candidates'] if _builds(c['action'])}-before


def buildings(player):
    """Changes with every mine and upgrade."""
    return sorted(identity([s['hex'], s['kind']]) for s in player['structures'])
