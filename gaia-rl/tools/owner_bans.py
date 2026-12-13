"""Owner hard bans, always on in teacher_current (not a switch). Owner order 2026-12-13 ("다시는 그런일 없게"), E688.

1. ts_cheap: no trading station upgrade that pays 6 credits (no opponent structure within distance 2, so the
   cheap 3-credit price is not available). Lab 183 scan: 44 of 179 trading stations paid 6 credits, 26 of them
   with a 3-credit one legal (lab/scratch_183b_scan.py).
2. nav_first: no move that pays QIC for range while one Navigation research step (4 knowledge, legal now)
   would reduce that QIC. Only for factions whose guide tracks include Navigation (owner 2026-12-13 clarification:
   a faction that normally goes Navigation must not pay QIC to reach a place one Navigation step would reach). Lab 183 scan: with knowledge >= 4 and a range-adding Navigation step, 27 of 155 QIC moves.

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
    tp = _tp()
    if 'navigation' not in tp._faction_tracks(player):
        return scores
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


def capped_paths(snapshot, paths):
    """A follow-up proof (state identity -> required action identities) without federations over the satellite cap
    (fed_sat5 leak, lab 184b Xenos R3, E693). A state whose required federations are all over the cap is dropped;
    when no federation state is left, the ore->power steps that only led there go too. Other keys stay as they are
    (free_conversions' "allowed, no follow-up" key holds an empty set and is kept)."""
    import json
    if not paths:
        return paths
    actor = snapshot['player']
    state = snapshot['state']
    def over(identity):
        try:
            action = json.loads(identity)
        except (TypeError, ValueError):
            return False
        return isinstance(action, dict) and not fed_sat_ok(state, actor, action)
    out, dropped_fed_state, kept_fed_state = {}, False, False
    for key, required in paths.items():
        kept = {r for r in required if not over(r)}
        if required and not kept:
            dropped_fed_state = True
            continue
        if any(json.loads(r).get('type') == 'FormFederation' for r in kept if r.startswith('{')):
            kept_fed_state = True
        out[key] = kept
    if dropped_fed_state and not kept_fed_state:
        for key, required in list(out.items()):
            rest = {r for r in required if '"OreToPowerBowl3"' not in r}
            if required and not rest:
                del out[key]
            else:
                out[key] = rest
    return out


def _capped(fn, fallback):
    """Wrap a proof function; when the cap empties a real proof and fn is free_conversions' wrapper, return its
    "allowed, no follow-up" answer instead of an empty (= blocked) one."""
    inner = getattr(fn, '__wrapped__', None)
    def wrapped(env, snapshot, *rest):
        result = capped_paths(snapshot, fn(env, snapshot, *rest))
        if not result and inner is not None:
            return {fallback: set()}
        return result
    wrapped.__wrapped__ = inner if inner is not None else fn
    wrapped._fed_sat5 = True
    return wrapped


def install_follow_up_cap():
    """Patch every holder of the QIC follow-up proofs (the baseline is frozen, FROZEN.json): conservation and
    resource_plans.funding share critical_paths (as install_free_conversions does), four_factions.teacher has
    critical_proofs for the native factions."""
    from current_actions import conservation
    import resource_plans.funding as funding
    import four_factions.teacher as native
    fallback = getattr(_tp(), '_NOT_BLOCKED', '')
    if not getattr(conservation.critical_paths, '_fed_sat5', False):
        paths = _capped(conservation.critical_paths, fallback)
        conservation.critical_paths = paths
        funding.critical_paths = paths
    if not getattr(native.critical_proofs, '_fed_sat5', False):
        native.critical_proofs = _capped(native.critical_proofs, fallback)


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
    install_follow_up_cap()
    tp._wrap_rank('_fed_sat5', fed_sat5_scores)
    tp._wrap_rank('_ts_cheap', ts_cheap_scores)
    tp._wrap_rank('_nav_first', nav_first_scores)
