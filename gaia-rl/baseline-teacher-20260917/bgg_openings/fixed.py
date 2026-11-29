"""Approved quartet coaching openings, not engine rules or PPO action masks.

The target is a minimum milestone, not an instruction to pass or stop developing
once it is built. BGG's aggregate AC count is deliberately NOT used: these three
factions must build the Science academy.
"""
import copy
import json

from current_actions.conservation import BLOCKED, PREFIX, blocked, identity

TARGETS = {'Xenos': 'Science', 'HadschHallas': 'Science',
           'Taklons': 'Science', 'Terrans': 'PlanetaryInstitute'}
# A small teacher-utility loss at the R1 boundary, never deducted from native VP.
MISSED_TARGET_COST = 3.0


def target_kind(faction):
    target = TARGETS.get(faction)
    return {'Academy': target} if target == 'Science' else target


def completed(player):
    target = target_kind(player['faction'])
    return target is not None and any(s['kind'] == target for s in player['structures'])


def start_structures(faction):
    """Structures a faction starts with (native data, cached by profiles())."""
    from faction_teachers.profiles import profiles
    return profiles()[faction].starting_structures


def extra_mine_pending(player):
    """The one optional post-core mine: a core upgrade replaces a structure, so the
    count equals the start count until a mine is added; a mine already built before
    the core (when the core was unfundable) uses up this extra mine."""
    return len(player['structures']) == start_structures(player['faction'])


def boundary_loss(before, after, actor):
    if before['round'] == 1 and after['round'] > 1:
        player = before['players'][actor]
        if player['faction'] in TARGETS and not completed(player):
            return MISSED_TARGET_COST
    return 0.0


def _preview(env, snapshot, index):
    return json.loads(env.preview_state_json(snapshot['decision_id'], index))


def _burn_uses(env, snapshot, index):
    """Prove a newly payable main power spend, not just a larger bowl III.

    Loose liquidation alone is not a use. Final-round settlement retains its
    existing separate policy. Native transitions handle Brainstone and costs.
    """
    actor = snapshot['player']
    already = {identity(c['action']) for c in snapshot['candidates']}
    branch = env.fork(snapshot['decision_id'], index)
    after = json.loads(branch.snapshot_json())
    if after['player'] != actor:
        return set()
    power = after['state']['players'][actor]['resources']['power']['bowl3']
    targets = set()
    for j, candidate in enumerate(after['candidates']):
        action = candidate['action']
        if action['type'] in ('FreeAction', 'Pass') or identity(action) in already:
            continue
        end = _preview(branch, after, j)
        if end['players'][actor]['resources']['power']['bowl3'] < power:
            targets.add(identity(action))
    return targets


def _burn_funding_routes(env, snapshot, index):
    """Burn -> power conversion -> optional minimum QIC -> paid opening core.

    Bounded to these two free links; never enumerate arbitrary conversion loops.
    Native candidates prove every link. Reuse the existing critical-QIC policy.
    """
    actor = snapshot['player']
    player = snapshot['state']['players'][actor]
    core = target_kind(player['faction'])
    if snapshot['state']['round'] != 1 or any(s['kind'] == core for s in player['structures']):
        return {}
    already = {identity(c['action']) for c in snapshot['candidates']}
    branch = env.fork(snapshot['decision_id'], index)
    after = json.loads(branch.snapshot_json())
    proofs = {}

    def ready(s):
        return {identity(c['action']) for c in s['candidates'] if c['action']['type'] == 'Upgrade'
                and c['action'].get('to') == core and identity(c['action']) not in already}

    for j, candidate in enumerate(after['candidates']):
        action = candidate['action']
        if (action['type'] != 'FreeAction' or action.get('kind') not in ('PowerToOre', 'PowerToCredit')
                or identity(action) in already):
            continue
        converted = branch.fork(after['decision_id'], j)
        middle = json.loads(converted.snapshot_json())
        if middle['player'] != actor:
            continue
        terminal = ready(middle)
        if terminal:
            proofs.setdefault(identity(after), set()).add(identity(action))
            proofs.setdefault(identity(middle), set()).update(terminal)
        for k, next_candidate in enumerate(middle['candidates']):
            qic = next_candidate['action']
            if qic['type'] != 'FreeAction' or qic.get('kind') != 'QicToOre':
                continue
            funded = converted.fork(middle['decision_id'], k)
            end = json.loads(funded.snapshot_json())
            from four_factions.teacher import critical_proofs
            protected = critical_proofs(converted, middle, k, funded, end)
            terminal = ready(end) & protected.get(identity(end), set())
            if terminal:
                proofs.setdefault(identity(after), set()).add(identity(action))
                proofs.setdefault(identity(middle), set()).add(identity(qic))
                proofs.setdefault(identity(end), set()).update(terminal)
    return proofs


# Engine power actions (engine.rs power_action_cost / apply): id -> (power, resource, amount).
POWER_FUNDING = {1: (7, 'knowledge', 3), 3: (4, 'ore', 2), 4: (4, 'credits', 7), 5: (4, 'knowledge', 2)}


def chain_need(snapshot, coord, target):
    """Cost of every remaining upgrade of the core site (mine -> TS -> lab -> academy),
    not only the next one; `next` is the next step's cost, `lab` whether a lab (and its
    tech tile with a free research step) is still ahead."""
    from four_factions.preparation import Goal, funding_need, next_upgrade
    actor, state = snapshot['player'], snapshot['state']
    player = copy.deepcopy(state['players'][actor])
    players = list(state['players'])
    players[actor] = player
    view = {**snapshot, 'state': {**state, 'players': players}}
    goal = Goal('fixed-opening-core', 'upgrade', coord, target)
    core = {'Academy': target} if target in ('Science', 'Qic') else target
    total, first, lab = {'ore': 0, 'credits': 0}, None, False
    for _ in range(4):
        site = next(s for s in player['structures'] if s.get('hex') == coord)
        if site['kind'] == core:
            break
        kind = next_upgrade(player, goal)
        need = funding_need(view, goal)
        first = need if first is None else first
        for key in total:
            total[key] += need.get(key, 0)
        lab = lab or kind == 'ResearchLab'
        site['kind'] = kind
    return {'next': first or {}, 'total': total, 'lab': lab}


def _spendable_power(power):
    # Bowl III plus what burning bowl II can bring there (Brainstone not counted).
    return power.get('bowl3', 0) + power.get('bowl2', 0)//2


def _gaiaformer_qic(player):
    if player['faction'] != 'BalTaks':
        return 0
    return max(0, player.get('gaiaformers_total', 0)-player.get('gaiaformers_deployed', 0)
               - player.get('gaiaformers_in_gaia_area', 0)-player['resources'].get('spent_gaia_formers', 0))


def _cover(player, need, res=None, power=None):
    """Power left after paying `need` with free conversions only (QIC/BalTaks gaiaformer
    -> ore, 3 power -> ore, knowledge/spare ore/power -> credits); None when impossible.
    One shared power budget for ore and credits."""
    res = res or player['resources']
    power = _spendable_power(res['power']) if power is None else power
    ore, credits = res['ore'], res['credits']
    short_ore = max(0, need.get('ore', 0)-ore)
    short_ore -= min(short_ore, res.get('qic', 0)+_gaiaformer_qic(player))
    power -= 3*short_ore
    short_credits = max(0, need.get('credits', 0)-credits)
    short_credits -= min(short_credits, res.get('knowledge', 0))
    short_credits -= min(short_credits, max(0, ore-need.get('ore', 0)))
    power -= short_credits
    return power if power >= 0 else None


def r1_reachable(state, player, chain):
    """Can the whole remaining chain be paid inside round 1 (no income)? Tries every set
    of unused funding power actions, then terraforming 0->1 (+2 ore) by research (4
    knowledge) or by the lab's tech tile, then free conversions on what power is left."""
    res = player['resources']
    power = _spendable_power(res['power'])
    used = set(state.get('used_power_actions', []))
    free = [a for a in POWER_FUNDING if a not in used]
    tf0 = player.get('research_tracks', {}).get('terraforming', 0) == 0
    for mask in range(1 << len(free)):
        acts = [a for n, a in enumerate(free) if mask >> n & 1]
        cost = sum(POWER_FUNDING[a][0] for a in acts)
        if cost > power:
            continue
        base = {k: res.get(k, 0) for k in ('ore', 'credits', 'knowledge', 'qic')}
        base['power'] = res['power']
        for a in acts:
            base[POWER_FUNDING[a][1]] += POWER_FUNDING[a][2]
        options = [dict(base)]
        if tf0 and base['knowledge'] >= 4:
            options.append({**base, 'knowledge': base['knowledge']-4, 'ore': base['ore']+2})
        if tf0 and chain['lab']:
            options.append({**base, 'ore': base['ore']+2})
        if any(_cover(player, chain['total'], option, power-cost) is not None for option in options):
            return True
    return False


def _shortfall(player, need):
    return sum(max(0, need.get(k, 0)-player['resources'][k]) for k in ('ore', 'credits'))


def _knowledge_for_terraforming(before, after):
    """Knowledge gained toward the terraforming 0->1 research (2 ore) while still short."""
    tf0 = before.get('research_tracks', {}).get('terraforming', 0) == 0
    return tf0 and before['resources']['knowledge'] < 4 and after['resources']['knowledge'] > before['resources']['knowledge']


def enforce(env, snapshot, scores, memory):
    """Prefer real opening progress/funding; retain ordinary play when complete.

    Returns policy scores and a diagnostic. Never changes a native candidate,
    game reward, historical opening target, or a conservation prohibition.
    """
    actor = snapshot['player']
    state = snapshot['state']
    player = state['players'][actor]
    target = TARGETS.get(player['faction'])
    result = list(scores)
    audit = {'target': target, 'extra_mine': 'optional-once', 'completed': completed(player),
             'mode': 'ordinary-continuation', 'missed_target_utility_cost': MISSED_TARGET_COST}
    if target is None or 'ActionPhase' not in state['phase']:
        return result, audit

    # Honor a proven immediate spend after our own burn; never let a later
    # baseline turn the newly enabled action into a pass or further stockpiling.
    required = memory.get('_burn_uses', {}).get(identity(snapshot))
    if required:
        allowed = [i for i, c in enumerate(snapshot['candidates'])
                   if identity(c['action']) in required and not blocked(result[i])]
        if allowed:
            result = _restrict(result, allowed, 'complete verified power spend')
            if not (state['round'] == 1 and all(snapshot['candidates'][i]['action']['type'] == 'Upgrade'
                                              for i in allowed)):
                return result, {**audit, 'mode': 'verified-burn-spend', 'eligible_indices': allowed}
            memory.pop('_burn_uses', None)
            return result, {**audit, 'mode': 'verified-burn-spend', 'eligible_indices': allowed,
                            'verified_burn_chain': True}
    memory.pop('_burn_uses', None)

    burns = [i for i, c in enumerate(snapshot['candidates']) if not blocked(result[i])
             and c['action'].get('kind') == 'BurnPower' and c['action']['type'] == 'FreeAction']
    uses = {}
    seen = set()
    if state['round'] < 6:
        for i in sorted(burns, key=lambda j: snapshot['candidates'][j]['action'].get('count', 1)):
            targets = _burn_uses(env, snapshot, i)
            routes = _burn_funding_routes(env, snapshot, i)
            after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())
            targets.update(routes.get(identity(after), set()))
            fresh = targets-seen
            seen.update(targets)
            if fresh:
                uses[i] = fresh
                memory.setdefault('_burn_uses', {})[identity(after)] = sorted(fresh)
                for key, actions in routes.items():
                    if key != identity(after):
                        memory['_burn_uses'][key] = sorted(set(memory['_burn_uses'].get(key, ())) | actions)
            else:
                result[i] = (BLOCKED, PREFIX+'no new minimum-burn main power spend')

    if state['round'] != 1:
        return result, audit

    resources = player['resources']
    previews = {}
    eligible = [i for i, score in enumerate(result) if not blocked(score)]
    if audit['completed']:
        # Academy done: one extra mine only if payable right now, never funded.
        if extra_mine_pending(player):
            mines = sum(s['kind'] == 'Mine' for s in player['structures'])
            payable = [i for i in eligible if sum(
                s['kind'] == 'Mine' for s in _preview(env, snapshot, i)['players'][actor]['structures']) > mines]
            if payable:
                audit.update(mode='extra-mine', eligible_indices=payable)
                return _restrict(result, payable, 'one payable extra mine after the core'), audit
        return result, audit
    after_states = {}
    for i in eligible:
        after_states[i] = _preview(env, snapshot, i)
        previews[i] = after_states[i]['players'][actor]

    direct, funded, needs = [], [], []
    # Finish the most advanced existing core instead of opening more labs.
    stages = {'Mine': 0, 'TradingStation': 1, 'ResearchLab': 2}
    sites = [s for s in player['structures'] if isinstance(s['kind'], str)
             and s['kind'] in stages and not (target == 'PlanetaryInstitute' and s['kind'] == 'ResearchLab')]
    furthest = max((stages[s['kind']] for s in sites), default=-1)
    sites = [s for s in sites if stages[s['kind']] == furthest]
    from four_factions.preparation import Goal, next_upgrade
    # E398 (user 2026-11-30): push the academy in round 1 whenever a round-1 funding
    # route to the whole remaining chain exists (terraforming 0->1 for 2 ore included);
    # without such a route, ordinary free choice (E392).
    routes = [(site, chain_need(snapshot, site['hex'], target)) for site in sites]
    routes = [(site, chain) for site, chain in routes if r1_reachable(state, player, chain)]
    audit['r1_route'] = [site['hex'] for site, _ in routes]
    for site, chain in routes:
        goal = Goal('fixed-opening-core', 'upgrade', site['hex'], target)
        next_kind = next_upgrade(player, goal)
        need = chain['next']
        needs.append(need)
        missing = {k: v-resources[k] for k, v in need.items() if v > resources[k]}
        for i in eligible:
            action = snapshot['candidates'][i]['action']
            after = previews[i]
            if any(s['hex'] == site['hex'] and s['kind'] == next_kind for s in after['structures']):
                # Only tech choices (lab tile research) that keep the rest of the chain
                # payable this round (debate 1/1).
                rest = chain_need({'player': actor, 'state': after_states[i]}, site['hex'], target)
                if not rest['next'] or r1_reachable(after_states[i], after, rest):
                    direct.append(i)
            elif action['type'] == 'Pass':
                continue
            elif action['type'] == 'FreeAction':
                # A conversion only in the turn it pays the next upgrade, never stockpiling,
                # and never one that breaks the round-1 route (e.g. power a power action needs).
                gains = {k: after['resources'][k]-resources[k] for k in missing}
                if (action.get('kind') != 'BurnPower' and any(v > 0 for v in gains.values())
                        and _cover(after, need) is not None
                        and r1_reachable(after_states[i], after, chain)):
                    funded.append(i)
            elif not r1_reachable(after_states[i], after, chain):
                continue
            elif (_shortfall(after, chain['total']) < _shortfall(player, chain['total'])
                  or _knowledge_for_terraforming(player, after)):
                # Research (terraforming 1 = 2 ore), power/tech actions that add ore,
                # credits or the knowledge for that research. Spending elsewhere (a second
                # lab, a mine) raises the shortfall and stays blocked.
                funded.append(i)
            elif action['type'] == 'TechTileSpecialAction' and 'ore' in missing:
                # Charge toward the shared ore action only while unused.
                # Actual useful funding is reconsidered after every turn.
                if 3 not in state.get('used_power_actions', []) and sum(
                    n*after['resources']['power'][b] for n, b in ((1, 'bowl2'), (2, 'bowl3'))) > sum(
                    n*resources['power'][b] for n, b in ((1, 'bowl2'), (2, 'bowl3'))):
                    funded.append(i)

    # A burn may fund a needed ore/credit action, but only with a paid-use proof.
    for i, targets in uses.items():
        # Newly available actions aren't in the root menu; check their real gains.
        branch = env.fork(snapshot['decision_id'], i)
        after = json.loads(branch.snapshot_json())
        for j, c in enumerate(after['candidates']):
            if identity(c['action']) not in targets:
                continue
            end = _preview(branch, after, j)['players'][actor]['resources']
            if any(any(resources[k] < n and end[k] > resources[k] for k, n in need.items()) for need in needs):
                funded.append(i)
                break

    # A payable cash/knowledge action alone does not justify burning while the
    # opening lacks ore. Keep only burns that actually fund this goal.
    for i in burns:
        if state['round'] < 6 and i not in funded:
            result[i] = (BLOCKED, PREFIX+'burn does not fund unfinished opening')

    allowed = sorted(set(direct or funded))
    if allowed:
        audit.update(mode='core-or-mine-progress' if direct else 'fund-opening', eligible_indices=allowed)
        return _restrict(result, allowed, 'fixed opening takes priority'), audit

    # No proof is not impossibility. Do not invent an action or force a pass.
    audit['mode'] = 'no-funded-progress-found'
    return result, audit


def _restrict(scores, indices, reason):
    allowed = set(indices)
    return [score if i in allowed else (BLOCKED, PREFIX+reason) for i, score in enumerate(scores)]
