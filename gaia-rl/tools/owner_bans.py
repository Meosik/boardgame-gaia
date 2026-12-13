"""Owner hard bans, always on in teacher_current (not a switch). Owner order 2026-12-13 ("다시는 그런일 없게"), E688.

1. ts_cheap: no trading station upgrade that pays 6 credits (no opponent structure within distance 2, so the
   cheap 3-credit price is not available). Lab 183 scan: 44 of 179 trading stations paid 6 credits, 26 of them
   with a 3-credit one legal (lab/scratch_183b_scan.py).
2. nav_first: no move that pays QIC for range while one Navigation research step (4 knowledge, legal now)
   would reduce that QIC. Lab 183 scan: with knowledge >= 4 and a range-adding Navigation step, 27 of 155 QIC moves.

3. fed_sat5: no federation with more than 5 satellites, the first one more than 3 (owner 2026-12-13, E690 · E691). Lab 183: 20 of 90 federations had 6+ satellites; 18 of 48 first federations had 4+.

All are hard bans through teacher_patches._block_out, which never empties the menu."""
RANGE_TYPES = ('Build', 'RoundBoosterTerraformBuild', 'GaiaFormation', 'EclipseAsteroidMine')
NAV_COST = 4
NAV_MAX = 5
FED_SAT_MAX = 5
FED_SAT_FIRST_MAX = 3


def _tp():
    import teacher_patches
    return teacher_patches


def _acting(snapshot):
    """(state, actor) when an action-phase decision of a player is open, else None."""
    actor = snapshot.get('player')
    state = snapshot.get('state') or {}
    if actor is None or 'ActionPhase' not in str(state.get('phase')):
        return None
    return state, actor


def _remember(tp, snapshot, result, out):
    """The ban wrapper sits outside fed_remember_scores: keep the ranking federation-N goals read banned too (184 Ambas R3)."""
    remembered = tp._fed_scores.get(id(snapshot))
    if remembered is not None and len(remembered) == len(result):
        tp._fed_scores[id(snapshot)] = [result[i] if i in out else s for i, s in enumerate(remembered)]


def ts_cheap_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    from economy.teacher import neighbors
    from strategy_teacher import kind
    state, actor = found
    player = state['players'][actor]
    out = set()
    for i, candidate in enumerate(snapshot['candidates']):
        action = candidate['action']
        if action.get('type') == 'Upgrade' and kind(action.get('to')) == 'TradingStation' \
                and not neighbors(state, player, action['coord']):
            out.add(i)
    if not out:
        return scores
    tp = _tp()
    result = tp._block_out(scores, out, 'owner 2026-12-13: no 6-credit trading station (no neighbour within 2)')
    if result is not scores:
        tp.switch_hit('ts_cheap', snapshot)
        _remember(tp, snapshot, result, out)
    return result


def nav_first_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    from current_actions.conservation import blocked
    from economy.teacher import range_qic
    state, actor = found
    player = state['players'][actor]
    level = player['research_tracks']['navigation']
    if player['resources']['knowledge'] < NAV_COST or level >= NAV_MAX:
        return scores
    actions = [c['action'] for c in snapshot['candidates']]
    if not any(a.get('type') == 'ResearchAdvance' and a.get('track') == 'Navigation' and not blocked(scores[j])
               for j, a in enumerate(actions)):
        return scores
    plus = dict(player, research_tracks=dict(player['research_tracks'], navigation=level + 1))
    out = set()
    for i, action in enumerate(actions):
        coord = action.get('coord')
        if not coord or not (action.get('type') in RANGE_TYPES or action.get('type') == 'PowerAction'):
            continue
        try:
            if range_qic(state, player, coord) > range_qic(state, plus, coord):
                out.add(i)
        except Exception:
            continue
    if not out:
        return scores
    tp = _tp()
    result = tp._block_out(scores, out, 'owner 2026-12-13: Navigation first, not QIC for range (knowledge >= 4)')
    if result is not scores:
        tp.switch_hit('nav_first', snapshot)
        _remember(tp, snapshot, result, out)
    return result


def fed_sat_limit(state, actor):
    first = _tp()._federations_formed(state['players'][actor]) == 0
    return FED_SAT_FIRST_MAX if first else FED_SAT_MAX


def fed_sat_ok(state, actor, action):
    """False for a FormFederation over the satellite cap; also used by capped_critical_paths (E693)."""
    if action.get('type') != 'FormFederation':
        return True
    return len(action.get('satellite_hexes') or []) <= fed_sat_limit(state, actor)


def capped_critical_paths(env, snapshot, index):
    """conservation.critical_paths minus over-cap federations (fed_sat5 leak, lab 184b Xenos R3, E693).

    The QIC-to-ore follow-up proof could still name a federation over the satellite cap and so unblock the
    QIC conversion. The baseline teacher is frozen (FROZEN.json), so install() patches it from here.
    Same logic as the original, with fed_sat_ok filters on the after-candidates loop and the ore->power branch.
    """
    import json
    from current_actions import conservation
    critical = conservation.critical
    identity = conservation.identity
    construction_cost = conservation.construction_cost
    if env is None:
        return {}
    action = snapshot['candidates'][index]['action']
    count = action.get('count', 1)
    actor = snapshot['player']
    before = snapshot['state']['players'][actor]
    branch = env.fork(snapshot['decision_id'], index)
    after = json.loads(branch.snapshot_json())
    if after['player'] != actor:
        return {}
    resources = after['state']['players'][actor]['resources']
    if (resources['ore'] - before['resources']['ore'] != count or
            before['resources']['qic'] - resources['qic'] != count):
        return {}
    already = {identity(c['action']) for c in snapshot['candidates']}
    paths = {}
    targets = set()
    for candidate in after['candidates']:
        target = candidate['action']
        if not critical(target) or identity(target) in already:
            continue
        if not fed_sat_ok(snapshot['state'], actor, target):
            continue
        cost = construction_cost(snapshot['state'], before, target)
        if cost and cost.ore - before['resources']['ore'] == count:
            targets.add(identity(target))
    has_federation = any(c['action']['type'] == 'FormFederation' for c in snapshot['candidates'])
    if not has_federation:
        for j, candidate in enumerate(after['candidates']):
            token = candidate['action']
            if (token['type'] != 'FreeAction' or token.get('kind') != 'OreToPowerBowl3'
                    or token.get('count', 1) != count or before['resources']['ore'] != 0):
                continue
            last = json.loads(branch.fork(after['decision_id'], j).snapshot_json())
            if last['player'] != actor:
                continue
            federations = {identity(c['action']) for c in last['candidates']
                           if c['action']['type'] == 'FormFederation'
                           and fed_sat_ok(last['state'], actor, c['action'])}
            if federations:
                targets.add(identity(token))
                paths[identity(last)] = federations
    if targets:
        paths[identity(after)] = targets
    return paths


def fed_sat5_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    tp = _tp()
    out = set()
    for i, candidate in enumerate(snapshot['candidates']):
        if not fed_sat_ok(state, actor, candidate['action']):
            out.add(i)
    if not out:
        return scores
    result = tp._block_out(scores, out, 'owner 2026-12-13: federation satellites at most 3 (first) / 5')
    if result is not scores:
        tp.switch_hit('fed_sat5', snapshot)
        _remember(tp, snapshot, result, out)
    return result


def install():
    tp = _tp()
    tp._guide['ts_cheap'] = True
    tp._guide['nav_first'] = True
    tp._guide['fed_sat5'] = True
    from current_actions import conservation
    conservation.critical_paths = capped_critical_paths
    tp._wrap_rank('_fed_sat5', fed_sat5_scores)
    tp._wrap_rank('_ts_cheap', ts_cheap_scores)
    tp._wrap_rank('_nav_first', nav_first_scores)
