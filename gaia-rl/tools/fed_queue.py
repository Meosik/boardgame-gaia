"""fed_queue (user 2026-12-04 「큐 구현 안할거야?」, E534-E535): the first federation as one queue, "mines / trading stations, then the
declaration", found by the engine, compared once and then played to its end.

Lab 159: Bescods round 2 turned the ore of the trading station that fed_ts_first led into a power token and declared five mines;
Itars round 3 declared first and built the two mines of the same round afterwards, so both joined the federation.

A queue is a Goal: family 'root' (a single move for search, never a remembered plan), first = the candidate of its first step,
level = its round, steps = the builds / upgrades and the declaration.  Which steps are done is read from the state, so the same
queue works at the root, in a rollout and after the opponents' moves.  Opponents do not move while a queue is looked for.
Looked for: ordinary mines ('Build') and mine -> trading station ('Upgrade'), at most MOST_STEPS, rounds 1-6, before the first
federation.  Not looked for: power actions, ship and booster builds, conversions.

fed_queue_wide (E578, off by default): also looked for are the 2-ore and 7-credit power actions and the academy's action (at most
MOST_RESOURCES, before the builds), the builds of the booster and of the terraforming power actions, and a conversion when the next step
is not legal without it.  Conversions are no steps: open_now finds the one the next step needs.  The next federation is compared by what
it still costs (fed_next_cost, free planets included) instead of by the power our buildings outside hold."""
import hashlib
import json
from itertools import groupby

NAME = 'fed-queue'
MOST_STEPS = 2          # builds / upgrades before the declaration (as fed_ts_two)
TRIES = 4               # best queues checked against the teacher's bans, in order
SPARES = 20             # queues whose power left outside is worked out, fewest mines and satellites first (as FED_SPARE_MOST)
SHARED = ('board', 'research_board', 'used_power_actions', 'used_spaceship_actions', 'spaceship_boards')
_memo = {}            # digest of (state, actor, root bans) -> steps or None


MOST_RESOURCES = 2
RESOURCE_ACTIONS = (3, 4)       # power actions: 2 ore, 7 credits
WIDE_BUILDS = ('RoundBoosterTerraformBuild', 'RoundBoosterRangeBuild', 'PowerAction')
CONVERSIONS = ('PowerToCredit', 'GaiaformerToQic', 'PowerToOre', 'QicToOre', 'PowerToQic')      # tried in this order, small counts first
WAYS = 4                # ways to the same buildings checked against the bans for each of the TRIES federations, cheapest first
NODES = 150           # positions built on in one wide search, fewest steps first


def wide():
    import teacher_patches as tp
    return bool(tp._guide.get('fed_queue_wide'))


def conversion(action):
    return action.get('type') == 'FreeAction' and action.get('kind') in CONVERSIONS


def _kind(structure):
    return next(iter(structure['kind'])) if isinstance(structure['kind'], dict) else structure['kind']


def action_phase(snapshot):
    phase = snapshot['state'].get('phase')
    return snapshot.get('player') is not None and isinstance(phase, dict) and 'ActionPhase' in phase


def step_of(action):
    """The queue step a candidate is, or None."""
    from four_factions.preparation import Goal
    if action.get('type') == 'Build' and action.get('coord'):
        return Goal(f"mine@{action['coord']}", 'fed-step', str(action['coord']), 'Mine')
    if action.get('type') == 'Upgrade' and action.get('to') == 'TradingStation':
        return Goal(f"station@{action['coord']}", 'fed-step', str(action['coord']), 'TradingStation')
    if not wide():
        return None
    if action.get('type') in WIDE_BUILDS and action.get('coord'):       # payoff: the move that builds it
        return Goal(f"mine@{action['coord']}", 'fed-step', str(action['coord']), 'Mine', payoff=action['type'])
    if action.get('type') == 'PowerAction' and action.get('id') in RESOURCE_ACTIONS:
        return Goal(f"power@{action['id']}", 'fed-step', target='PowerAction', level=action['id'])
    if action.get('type') == 'AcademyQicAction':
        return Goal('academy', 'fed-step', target='AcademyQicAction')
    return None


def declaration(hexes, places):
    """The declaration of these buildings with exactly these satellites: another route of the same length can touch, and so absorb, a
    building the queue keeps outside for the next federation."""
    from four_factions.preparation import Goal
    return Goal('declare', 'fed-step', target='FormFederation', level=len(places),
                payoff='|'.join(' '.join(sorted(map(str, part))) for part in (hexes, places)))


def declared(step):
    """(buildings, satellites) of a declaration step."""
    hexes, _, places = step.payoff.partition('|')
    return set(hexes.split()), set(places.split())


def matches(step, action):
    if step.target == 'FormFederation':
        return (action.get('type') == 'FormFederation'
                and (set(map(str, action['hexes'])), set(map(str, action.get('satellite_hexes') or ()))) == declared(step))
    other = step_of(action)
    return other is not None and _key(other) == _key(step)


def _key(step):
    return step.target, step.coord or '', step.level, step.payoff or ''


def done(state, actor, step):
    player = state['players'][actor]
    if step.target == 'FormFederation':
        return declared(step)[0] <= {str(h) for h in player.get('federated_hexes') or ()}
    if step.target == 'PowerAction':        # taken by somebody else it counts as done too: the steps after it then say whether it was needed
        return step.level in (state.get('used_power_actions') or ())
    if step.target == 'AcademyQicAction':
        return bool(player.get('academy_qic_action_used_this_round'))
    kind = next((_kind(s) for s in player['structures'] if str(s['hex']) == step.coord), None)
    return kind is not None and (step.target == 'Mine' or kind != 'Mine')


def pending(state, actor, goal):
    """Steps still to play; none once the round of the queue is over."""
    if state.get('round') != goal.level:
        return []
    return [step for step in goal.steps if not done(state, actor, step)]


def after(env, snapshot, index, tokens=None):
    """(env, snapshot) with our move `index` made and our turn again: our player and what all share (SHARED: a power action we took is
    closed) from the engine's fork, the opponents and the turn as they were.  `tokens`: only that many power tokens, so that the engine lists few federations (as _after_upgrade)."""
    from gaia_rl import Environment
    state, actor = snapshot['state'], snapshot['player']
    forked = json.loads(env.fork(snapshot['decision_id'], index).snapshot_json())['state']
    player = forked['players'][actor]
    if tokens is not None:
        power = player['resources']['power']
        few = {**power, 'bowl1': min(tokens, sum(power[b] for b in ('bowl1', 'bowl2', 'bowl3'))), 'bowl2': 0, 'bowl3': 0}
        player = {**player, 'resources': {**player['resources'], 'power': few}}
    players = list(state['players'])
    players[actor] = player
    again = Environment.from_state_json(json.dumps({**state, 'players': players, **{k: forked[k] for k in SHARED if k in forked}}), 2000)
    return again, json.loads(again.snapshot_json())


def open_now(env, snapshot, goal, allowed=lambda env, snapshot: None):
    """Candidates that play the queue's next step, when every step left can still be played in order; else [].
    `allowed(env, snapshot)`: the indices the teacher's bans leave, or None for all."""
    actor, todo = snapshot['player'], pending(snapshot['state'], snapshot['player'], goal)
    found, converted = None, False
    while todo:
        live = allowed(env, snapshot)
        now = [i for i, c in enumerate(snapshot['candidates']) if matches(todo[0], c['action']) and (live is None or i in live)]
        change = not now and not converted and wide()
        if change:
            now = needed(env, snapshot, todo[0], live)
        if not now:
            return []
        found, converted = now if found is None else found, change
        todo = todo if change else todo[1:]
        if todo:
            env, snapshot = after(env, snapshot, now[0])
            if snapshot.get('player') != actor:
                return []
    return found or []


def conversions(snapshot, live=None):
    """Indices of the conversions a queue may use, in the order they are tried."""
    found = [(a['kind'], a.get('count') or 1, i) for i, a in ((i, c['action']) for i, c in enumerate(snapshot['candidates']))
             if conversion(a) and (live is None or i in live)]
    return [i for _, _, i in sorted(found, key=lambda f: (CONVERSIONS.index(f[0]), f[1]))]


def needed(env, snapshot, step, live=None):
    """[index] of the one conversion after which `step` is legal, or []."""
    for i in conversions(snapshot, live):
        sub = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())
        if any(matches(step, c['action']) for c in sub['candidates']):
            return [i]
    return []


def _shapes(snapshot, indices=None):
    """[(mines, satellites, hexes, routes)] of the federations offered: for each set of buildings the routes with the fewest satellites,
    without those that close (stand on or touch) all that another one closes: buildings, planets and the spaces the next federation's
    satellites need.  Those that touch the fewest of our other buildings come first."""
    import teacher_patches as tp
    player, best = snapshot['state']['players'][snapshot['player']], {}
    kinds = {str(s['hex']): _kind(s) for s in player['structures']}
    board = snapshot['state']['board']['hexes']
    for i, c in enumerate(snapshot['candidates']):
        a = c['action']
        if a.get('type') != 'FormFederation' or (indices is not None and i not in indices):
            continue
        hexes = frozenset(map(str, a['hexes']))
        places = frozenset(map(str, a['satellite_hexes']))
        if hexes not in best or len(places) < best[hexes][0]:
            best[hexes] = (len(places), set())
        if len(places) == best[hexes][0]:
            best[hexes][1].add(places)

    def kept(hexes, routes):
        closed = {}
        for r in sorted(routes, key=sorted):
            fed = hexes | r
            closed.setdefault(frozenset(h for h in fed | {str(n) for x in fed for n in tp._hex_neighbors(x)} if h in board), r)
        own = {c: sum(h in c for h in kinds) for c in closed}
        return [closed[c] for c in sorted(closed, key=own.get) if not any(o < c for o in closed)]
    return [(sum(kinds.get(h) == 'Mine' for h in hexes), n, hexes, kept(hexes, routes)) for hexes, (n, routes) in best.items()]


def _few(snapshot, tokens):
    """The snapshot with at most that many power tokens, so that the engine lists few federations."""
    from gaia_rl import Environment
    state, actor = snapshot['state'], snapshot['player']
    player = state['players'][actor]
    power = player['resources']['power']
    few = {**power, 'bowl1': min(tokens, sum(power[b] for b in ('bowl1', 'bowl2', 'bowl3'))), 'bowl2': 0, 'bowl3': 0}
    players = list(state['players'])
    players[actor] = {**player, 'resources': {**player['resources'], 'power': few}}
    return json.loads(Environment.from_state_json(json.dumps({**state, 'players': players}), 2000).snapshot_json())


def _wide_positions(env, snap, live, limit, enough):
    """[(ways, snapshot with at most `limit` tokens)] of fed_queue_wide, one for each set of buildings; ways = [(path, what it cost, credits left)].
    Resource actions first, then builds, each step with a conversion when it needs one.  `enough(state, builds)`: can so many more builds
    reach the power?  No step or conversion looked for here changes the number of power tokens, so the same buildings have the same
    federations whatever the way; which way is cheapest and which one the bans leave is asked in find.  Cost: what the builds and their
    conversions took from the stock; what a resource action gives is no gain of the queue, it can be taken after the declaration too."""
    import fed_next_cost
    actor, out, seen, built_on = snap['player'], {}, set(), 0

    def stock(snapshot):
        return fed_next_cost.stock(snapshot['state']['players'][actor])
    todo = [(env, snap, (), 0, 0)]
    while todo and built_on < NODES:
        env, snap, path, builds, spent = todo.pop(0)
        built_on += 1
        resources = len(path)-builds
        moves = {}                  # step -> (env, snapshot, index) that plays it

        def add(env, snap, allowed):
            for i, c in enumerate(snap['candidates']):
                step = step_of(c['action'])
                if step is None or (allowed is not None and i not in allowed) or step in path:
                    continue
                if builds == MOST_STEPS if step.coord else builds or resources == MOST_RESOURCES:
                    continue
                moves.setdefault(step, (env, snap, i))
        root = live if not path else None
        add(env, snap, root)
        for i in conversions(snap, root):
            sub = env.fork(snap['decision_id'], i)
            add(sub, json.loads(sub.snapshot_json()), None)
        for step, (env1, snap1, i) in sorted(moves.items(), key=lambda m: _key(m[0])):
            key = frozenset((*path, step))
            if key in seen:
                continue
            seen.add(key)
            more = builds+bool(step.coord)
            env2, snap2 = after(env1, snap1, i)
            if snap2.get('player') != actor or not enough(snap2['state'], MOST_STEPS-more):
                continue
            made = frozenset(s.coord+s.target for s in (*path, step) if s.coord)
            paid = spent+fed_next_cost.MOVE+(stock(snap)-stock(snap2) if step.coord else 0)
            if made and enough(snap2['state'], 0):
                if made not in out:
                    out[made] = ([], _few(snap2, limit))
                out[made][0].append(((*path, step), paid, snap2['state']['players'][actor]['resources']['credits']))
            if more < MOST_STEPS:
                todo.append((env2, snap2, (*path, step), more, paid))
    return list(out.values())


def find(snapshot, live, allowed):
    """Steps of the best queue, or None.  `live` = candidates the root bans leave.  When a federation can be declared now, a queue
    must tie up no more mines, need no more satellites and leave no less power for the next federation, and be better in mines or
    satellites.  Among those: fewest mines, fewest satellites, most power left outside, fewest steps, most credits left."""
    import fed_next_cost
    import teacher_patches as tp
    from gaia_rl import Environment
    state, actor = snapshot['state'], snapshot['player']
    player = state['players'][actor]
    if (not action_phase(snapshot) or not 1 <= (state.get('round') or 0) <= 6 or player.get('federated_hexes')
            or tp._federations_formed(player) or player['faction'] in tp.FED_TS_FIRST_EXCEPT):
        return None
    need, each = tp._fed_threshold(player), 2 if player['faction'] == 'Bescods' else 1     # Bescods: a gray planet is worth 1 more

    def power(st):
        p = st['players'][actor]
        return sum(tp._fed_power(p, s, st) for s in tp._fed_buildings(st, p))
    if power(state)+each*MOST_STEPS < need:
        return None
    broad = wide()
    digest = hashlib.sha1(json.dumps([broad, fed_next_cost.MOVE, actor, sorted(live), state], sort_keys=True, default=str).encode()).digest()
    if digest in _memo:
        return _memo[digest]

    def spare(st, hexes, routes):
        """(most power left for the next federation - fed_queue_wide: minus what it still costs -, the route that leaves it)."""
        best, choices = None, fed_next_cost.options(st, st['players'][actor]) if broad else None
        for r in routes:
            held = -fed_next_cost.cost(st, st['players'][actor], hexes, r, choices) if broad else tp._fed_spare_power(st, st['players'][actor], hexes, r)
            if best is None or held > best[0]:
                best = (held, r)
            if held >= need:        # the most it can be
                break
        return best
    feds = sorted(_shapes(snapshot, live), key=lambda f: (f[0], f[1], sorted(f[2])))
    now = None
    if feds:
        best = [f for f in feds if f[:2] == feds[0][:2]][:SPARES]
        now = (*feds[0][:2], max(spare(state, f[2], f[3])[0] for f in best))
    limit = tp._fed_satellite_limit(state, player) if now is None else min(now[1], tp._fed_sat_caps(player)[0])    # E691
    found, seen = [], set()
    todo = [(Environment.from_state_json(json.dumps(state), 2000), None, ())]
    todo[0] = (todo[0][0], json.loads(todo[0][0].snapshot_json()), ())
    if broad:
        # ways: what their moves cost, in fed_next_cost's units, so that a move made early is no gain by itself
        for ways, snap in _wide_positions(*todo.pop()[:2], live, limit, lambda st, left: power(st)+each*left >= need):
            drop = tp._menu_fed_out(state, snap['state']['players'][actor], snap['candidates'])
            credits, built = max(w[2] for w in ways), {s.coord for s in ways[0][0] if s.coord}
            found += [(mines, sats, -credits, len(found)+n, hexes, routes, ways, snap['state'])
                      for n, (mines, sats, hexes, routes) in enumerate(_shapes(snap, {i for i in range(len(snap['candidates'])) if i not in drop}))
                      if sats <= limit and (now is None or mines <= now[0]) and built <= hexes]       # what stays outside can be built after the declaration
    while todo:
        env, snap, path = todo.pop(0)
        if path:
            drop = tp._menu_fed_out(state, snap['state']['players'][actor], snap['candidates'])
            keep = {i for i in range(len(snap['candidates'])) if i not in drop}
            credits = snap['state']['players'][actor]['resources']['credits']
            found += [(mines, sats, -credits, len(found)+n, hexes, routes, [(path, 0, credits)], snap['state'])
                      for n, (mines, sats, hexes, routes) in enumerate(_shapes(snap, keep))
                      if sats <= limit and (now is None or (mines <= now[0] and (mines, sats) != now[:2]))]
        if len(path) == MOST_STEPS:
            continue
        moves = {}
        for i, c in enumerate(snap['candidates']):
            step = step_of(c['action'])
            if step is not None and (path or i in live):
                moves.setdefault((step.target != 'Mine', step.coord), (i, step))       # a mine can be taken from us, so mines first
        for _, (i, step) in sorted(moves.items()):
            key = frozenset((s.coord, s.target) for s in (*path, step))
            if key in seen:
                continue
            seen.add(key)
            env2, snap2 = after(env, snap, i, limit)
            if snap2.get('player') == actor and power(snap2['state'])+each*(MOST_STEPS-len(path)-1) >= need:
                todo.append((env2, snap2, (*path, step)))
    steps, tries = None, 0
    for same, group in groupby(sorted(found, key=lambda f: f[:4])[:SPARES], key=lambda f: f[:2]):      # the next group only when this one gives nothing
        ranked = []
        for mines, sats, _, n, hexes, routes, ways, st in group:
            held, places = spare(st, hexes, routes)
            for path, spent, credits in ways:
                whole = spent-held
                # As many mines and satellites as a federation open now (fed_queue_wide only): worth the wait when it saves an ore or more.
                if now is None or (held >= now[2] if same != now[:2] else whole+max(fed_next_cost.MOVE, fed_next_cost.ORE) <= -now[2]):
                    ranked.append((whole, len(path), -credits, n, (*path, declaration(hexes, places))))
        feds = {}           # federation -> its ways, cheapest first; the bans can close one way and leave another
        for option in sorted(ranked, key=lambda f: f[:4]):
            feds.setdefault(option[3], []).append(option[-1])
        for ways in list(feds.values())[:TRIES-tries]:
            tries += 1
            for way in ways[:WAYS]:
                real = Environment.from_state_json(json.dumps(state), 2000)
                if open_now(real, json.loads(real.snapshot_json()), as_goal(state, way), allowed):
                    steps = way
                    break
            if steps:
                break
        if steps or tries == TRIES:
            break
    if len(_memo) > 2000:
        _memo.clear()
    _memo[digest] = steps
    return steps


def as_goal(state, steps, first=None):
    from four_factions.preparation import Goal
    return Goal(NAME, 'root', level=state['round'], first=first, steps=tuple(steps))


def won(audit, before, index):
    """The queue goal of this decision when its first step was played and no completed comparison had a higher value; else None."""
    from four_factions.preparation import goal_from_dict
    if not audit or audit.get('decision_id') != before['decision_id']:
        return None
    plans = [p for p in audit.get('plans') or () if p.get('complete') and isinstance(p.get('value'), (int, float))]
    mine = next((p for p in plans if p.get('goal') == NAME), None)
    if mine is None or mine['first'] != index or mine['value'] < max(p['value'] for p in plans):
        return None
    return goal_from_dict(mine['goal_spec'])
