"""fed_queue (user 2026-12-04 「큐 구현 안할거야?」, E534-E535): the first federation as one queue, "mines / trading stations, then the
declaration", found by the engine, compared once and then played to its end.

Lab 159: Bescods round 2 turned the ore of the trading station that fed_ts_first led into a power token and declared five mines;
Itars round 3 declared first and built the two mines of the same round afterwards, so both joined the federation.

A queue is a Goal: family 'root' (a single move for search, never a remembered plan), first = the candidate of its first step,
level = its round, steps = the builds / upgrades and the declaration.  Which steps are done is read from the state, so the same
queue works at the root, in a rollout and after the opponents' moves.  Opponents do not move while a queue is looked for.
Looked for: ordinary mines ('Build') and mine -> trading station ('Upgrade'), at most MOST_STEPS, rounds 1-6, before the first
federation.  Not looked for: power actions, ship and booster builds, conversions."""
import hashlib
import json

NAME = 'fed-queue'
MOST_STEPS = 2          # builds / upgrades before the declaration (as fed_ts_two)
TRIES = 4               # best queues checked against the teacher's bans, in order
SPARES = 20             # queues whose power left outside is worked out, fewest mines and satellites first (as FED_SPARE_MOST)
SHARED = ('board', 'research_board', 'used_power_actions', 'used_spaceship_actions', 'spaceship_boards')
_memo = {}            # digest of (state, actor, root bans) -> steps or None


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
    return other is not None and (other.coord, other.target) == (step.coord, step.target)


def done(player, step):
    if step.target == 'FormFederation':
        return declared(step)[0] <={str(h) for h in player.get('federated_hexes') or ()}
    kind = next((_kind(s) for s in player['structures'] if str(s['hex']) == step.coord), None)
    return kind is not None and (step.target == 'Mine' or kind != 'Mine')


def pending(state, actor, goal):
    """Steps still to play; none once the round of the queue is over."""
    if state.get('round') != goal.level:
        return []
    return [step for step in goal.steps if not done(state['players'][actor], step)]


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
    found = None
    while todo:
        live = allowed(env, snapshot)
        now = [i for i, c in enumerate(snapshot['candidates']) if matches(todo[0], c['action']) and (live is None or i in live)]
        if not now:
            return []
        found = now if found is None else found
        todo = todo[1:]
        if todo:
            env, snapshot = after(env, snapshot, now[0])
            if snapshot.get('player') != actor:
                return []
    return found or []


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


def find(snapshot, live, allowed):
    """Steps of the best queue, or None.  `live` = candidates the root bans leave.  When a federation can be declared now, a queue
    must tie up no more mines, need no more satellites and leave no less power for the next federation, and be better in mines or
    satellites.  Among those: fewest mines, fewest satellites, most power left outside, fewest steps, most credits left."""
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
    digest = hashlib.sha1(json.dumps([actor, sorted(live), state], sort_keys=True, default=str).encode()).digest()
    if digest in _memo:
        return _memo[digest]

    def spare(st, hexes, routes):
        """(most power left for the next federation, the route that leaves it)."""
        best = None
        for r in routes:
            held = tp._fed_spare_power(st, st['players'][actor], hexes, r)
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
    limit = tp._fed_satellite_limit(state, player) if now is None else now[1]
    found, seen = [], set()
    todo = [(Environment.from_state_json(json.dumps(state), 2000), None, ())]
    todo[0] = (todo[0][0], json.loads(todo[0][0].snapshot_json()), ())
    while todo:
        env, snap, path = todo.pop(0)
        if path:
            drop = tp._menu_fed_out(state, snap['state']['players'][actor], snap['candidates'])
            keep = {i for i in range(len(snap['candidates'])) if i not in drop}
            credits = snap['state']['players'][actor]['resources']['credits']
            found += [(mines, sats, -credits, len(found)+n, hexes, routes, path, snap['state'])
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
    ranked = []
    for mines, sats, credits, n, hexes, routes, path, st in sorted(found, key=lambda f: f[:4])[:SPARES]:
        held, places = spare(st, hexes, routes)
        if now is None or held >= now[2]:
            ranked.append((mines, sats, -held, len(path), credits, n, (*path, declaration(hexes, places))))
    steps = None
    for option in sorted(ranked, key=lambda f: f[:6])[:TRIES]:
        goal = as_goal(state, option[-1])
        real = Environment.from_state_json(json.dumps(state), 2000)
        if open_now(real, json.loads(real.snapshot_json()), goal, allowed):
            steps = option[-1]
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
