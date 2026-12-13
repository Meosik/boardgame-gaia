"""gleens_rules (E662, switch 'gleens_rules'): the Gleens (글린) rules of
research/strategy/rules/gleens-code-plan-20261213.md as bans and orders. Every path is gated on
_guide['gleens_rules'] and a Gleens actor; teacher_patches calls the small hooks (opening labels, prune tile row,
first booster) and wraps Policies.rank with `scores_adjust`.

D items: R3-2/R3-4 openings mines only (6M, 7M) · R5-1/R5-6 prune 'good' tiles 4 credits, charge-4 action, ore +
charge, big buildings power 4 (not the Gaia VP tile).
A items: R2-1 setup booster range +3 (8) · R2-4 no 2 credits + QIC booster (9) · R3-2/R3-3 round 1 no upgrades,
round 2 no lab or academy, while Gaia is 0 (non-Gaia Gleens only, debate 1/1) · R4-4 no paid Terraforming / AI /
Economy / Science research until the TRACK_STEPS target (Navigation 2) is met (owner 12-13, debate 1/1) · R5-1/R5-2
standard tile order · R5-4/R5-5 advanced tile order · R6-3a/R6-3b institute only with its reasons · R8-2 a burn only
when it opens a power action · R11-2 no Gaia research with a Gaia faction among the rivals."""
import json

NAME = 'gleens_rules'
FACTION = 'Gleens'
OPENINGS = ('6M', '7M')
PRUNE_GOOD = (3, 10, 2, 6)
SETUP_BOOSTER = 8
BAD_BOOSTER = 9
ROUND1_BANNED = frozenset({'TradingStation', 'ResearchLab', 'Academy', 'PlanetaryInstitute'})
ROUND2_BANNED = frozenset({'ResearchLab', 'Academy'})
OFF_TRACKS = frozenset({'Terraforming', 'ArtificialIntelligence', 'Economy', 'Science'})
PREFER_STANDARD, AVOID_STANDARD = (3, 10, 2, 6), (5, 4)
LEAD_ADVANCED = (11, 10, 6, 7, 4)
AVOID_ADVANCED, AVOID_ADVANCED_NO_GAIA = (3,), (3, 9)
INSTITUTE_ROUNDS = frozenset({'FormFederation', 'UpgradeLargeBuilding'})
BIG_POWER_TILE = 6
INSTITUTE_TRACK_LEVEL = 4          # Navigation 4: the federation token takes the navigation advanced tile (R5-4)
GAIA_RIVALS = frozenset({'Terrans', 'Itars', 'BalTaks', 'Ivits'})


def _tp():
    import teacher_patches
    return teacher_patches


def on(player):
    return bool(_tp()._guide.get(NAME)) and player.get('faction') == FACTION


def ours(snapshot):
    actor = snapshot.get('player')
    if actor is None:
        return None
    player = snapshot['state']['players'][actor]
    return player if on(player) else None


def _acting(state):
    phase = state.get('phase')
    return isinstance(phase, (dict, str)) and 'ActionPhase' in phase


def _hit(snapshot):
    _tp().switch_hit(NAME, snapshot)


def _live(scores):
    from current_actions.conservation import blocked
    return [i for i, s in enumerate(scores) if not blocked(s)]


def _levels(player):
    return player.get('research_tracks') or {}


def _active_tiles(player):
    return set(player.get('tech_tiles') or ()) - set(player.get('covered_tech_tiles') or ())


# ── hooks read by teacher_patches ─────────────────────────────────────────────────────────────────────────────────
def openings(player):
    return OPENINGS


def prune_good(player):
    return PRUNE_GOOD


def first_boosters(player):
    return (SETUP_BOOSTER,)


def targets_met(state, actor):
    """TRACK_STEPS['Gleens'] reached (every step whose round has come)."""
    tp = _tp()
    levels = _levels(state['players'][actor])
    return all(levels.get(t, 0) >= level for start, t, level in tp.TRACK_STEPS.get(FACTION, ()))


def gaia_rival(state, actor):
    if _tp()._guide.get('solo_view'):                               # E689: no other seat is read
        return False
    return any(p['faction'] in GAIA_RIVALS for i, p in enumerate(state['players']) if i != actor)


def institute_reason(state, player):
    """R6-3a: a federation or big-building round tile now, the big-buildings power-4 tile, or Navigation 4."""
    tp = _tp()
    return (tp._round_condition(state) in INSTITUTE_ROUNDS or BIG_POWER_TILE in _active_tiles(player)
            or _levels(player).get('navigation', 0) >= INSTITUTE_TRACK_LEVEL)


# ── bans: boosters, buildings, tracks, Gaia, institute ───────────────────────────────────────────────────────────
def _variant_track(state, choice):
    import bescods_rules
    return bescods_rules._variant_track(state, choice)


def ban_scores(snapshot, scores, player):
    tp = _tp()
    state, actor = snapshot['state'], snapshot['player']
    act = [c['action'] for c in snapshot['candidates']]
    live = set(_live(scores))
    out = {i for i in live if act[i].get('type') in ('Pass', 'SelectStartingBooster')
           and act[i].get('booster_id') == BAD_BOOSTER}
    if _acting(state):
        rnd, levels = state.get('round') or 0, _levels(player)
        banned_tracks = set()
        if not targets_met(state, actor):
            banned_tracks |= OFF_TRACKS
        if gaia_rival(state, actor):
            banned_tracks.add('GaiaProject')
        out |= {i for i in live if act[i].get('type') == 'ResearchAdvance' and act[i].get('track') in banned_tracks}
        groups = {}
        for i in live:
            choice = act[i].get('tech_tile_choice')
            if isinstance(choice, dict) and choice.get('kind') in ('Standard', 'Advanced'):
                groups.setdefault(json.dumps({**act[i], 'tech_tile_choice': None}, sort_keys=True), []).append(i)
        tile_tracks = banned_tracks & {'GaiaProject'}       # off tracks ban paid research only, not tiles (debate 1/1)
        for group in groups.values():
            bad = {i for i in group if _variant_track(state, act[i]['tech_tile_choice']) in tile_tracks}
            if bad and len(bad) < len(group):
                out |= bad
        if levels.get('gaia', 0) == 0:
            limit = ROUND1_BANNED if rnd == 1 else ROUND2_BANNED if rnd == 2 else frozenset()
            out |= {i for i in live if tp._upgrade_target(act[i]) in limit}
        if not institute_reason(state, player):
            out |= {i for i in live if tp._upgrade_target(act[i]) == 'PlanetaryInstitute'}
    if not out:
        return scores
    result = tp._block_out(scores, out, 'gleens_rules: booster 9, rounds 1-2 buildings, off tracks, Gaia rival, institute reason')
    if result is not scores:
        _hit(snapshot)
    return result


# ── R8-2: a burn only when it opens a power action ───────────────────────────────────────────────────────────────
def _power_ids(candidates, live):
    return {json.dumps(candidates[i]['action'], sort_keys=True) for i in live
            if candidates[i]['action'].get('type') == 'PowerAction'}


def burn_scores(env, snapshot, scores):
    tp = _tp()
    if not _acting(snapshot['state']) or env is None:
        return scores
    cands = snapshot['candidates']
    live = _live(scores)
    burns = [i for i in live if tp._free_kind(cands[i]['action'], 'BurnPower')]
    if not burns:
        return scores
    now = _power_ids(cands, range(len(cands)))          # all legal moves before and after (debate 1/1)
    out = set()
    for i in burns:
        try:
            after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())
        except Exception:
            continue
        later = _power_ids(after.get('candidates') or [], range(len(after.get('candidates') or [])))
        if not later - now:
            out.add(i)
    if not out:
        return scores
    result = tp._block_out(scores, out, 'gleens_rules R8-2: a burn only when it opens a power action')
    if result is not scores:
        _hit(snapshot)
    return result


# ── R5-1, R5-2: standard tiles; R5-4, R5-5: advanced tiles ───────────────────────────────────────────────────────
def standard_tile_scores(snapshot, scores):
    import bescods_rules
    tp = _tp()
    if not _acting(snapshot['state']):
        return scores
    cands = snapshot['candidates']
    groups, tiles = {}, {}
    for i in _live(scores):
        found = tp._tile_choice(cands[i]['action'])
        if found is None:
            continue
        tiles[i] = found[1]
        groups.setdefault(found[0], []).append(i)
    changed = scores
    for members in groups.values():
        if len({tiles[i] for i in members}) >= 2:
            changed = bescods_rules._order_variants(snapshot, changed, members, tiles, PREFER_STANDARD, AVOID_STANDARD,
                                                    'gleens_rules R5-1 R5-2: standard tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


def advanced_tile_scores(snapshot, scores, player):
    import bescods_rules
    state = snapshot['state']
    if not _acting(state) or _tp()._guide.get('advanced_lead'):   # advanced_lead applies the order (E682)
        return scores
    avoid = AVOID_ADVANCED_NO_GAIA if _levels(player).get('gaia', 0) == 0 else AVOID_ADVANCED
    cands = snapshot['candidates']
    groups, tiles = {}, {}
    for i in _live(scores):
        action = cands[i]['action']
        choice = action.get('tech_tile_choice')
        if not isinstance(choice, dict) or choice.get('kind') != 'Advanced':
            continue
        tile = bescods_rules._advanced_tile(state, choice)
        if tile is None:
            continue
        tiles[i] = tile
        groups.setdefault(json.dumps({**action, 'tech_tile_choice': None}, sort_keys=True), []).append(i)
    changed = scores
    for members in groups.values():
        if len({tiles[i] for i in members}) >= 2:
            changed = bescods_rules._order_variants(snapshot, changed, members, tiles, LEAD_ADVANCED, avoid,
                                                    'gleens_rules R5-4 R5-5: advanced tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = ban_scores(snapshot, scores, player)
    scores = burn_scores(env, snapshot, scores)
    scores = standard_tile_scores(snapshot, scores)
    return advanced_tile_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_gleens_rules', scores_adjust)
