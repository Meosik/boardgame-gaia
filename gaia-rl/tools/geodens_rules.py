"""geodens_rules (E673, switch 'geodens_rules'): the Geodens (기오덴) rules of
research/strategy/rules/geodens-code-plan-20261213.md as bans and orders. Every path is gated on _guide['geodens_rules']
and a Geodens actor; teacher_patches calls the small hooks (round-1 opening order in _guide_opening_labels, the booster
preference in booster_tier_value, the menu track steps in _menu_track_steps and the round-1 research order in
geodens_r1_goals, the track plan in _plan_tracks, the late knowledge tile in tile_prefs_scores and _tile_class, the
institute round in building_due_scores) next to the existing Geodens code (RESOLVED_OPENINGS, FACTION_BOOSTER_PREFS,
MENU_TRACK_STEPS, TILE_PREFS, PRUNE_TILE_TABLE, UIQOO_OPENINGS, BAD_ADVANCED - all left as they are) and wraps
Policies.rank with `scores_adjust`.

D items: D-1 R3-1/R3-2/R6-3a opening order academy + 2 mines, lab + trading station + 2 mines, council + trading
station + 2 mines (openings) · D-2 R2-1/R2-3 the terraforming booster (12) -1.0 and the range +3 booster (8) +1.0
(booster_pref) · D-3 R4-4a the Terraforming 3 / Navigation 2 menu steps and the round-1 research order only from the
institute on (menu_steps, keep_late) · D-4 R5-2 the knowledge-per-type tile (9) late from round 6 in the tile
preference and the prune table (TILE_LATE_FROM, PRUNE_LATE).
A items: A-1 R2-6a from round 2 the ore + 1 VP per mine pass booster (3) leads (pass_scores) · A-2 R4-4b with a
MostPlanetTypes final tile Terraforming 3 leads the track plan once the institute stands (track_steps) · A-4 R6-1
without the institute no mine on a planet type with none of our buildings (new_type_scores) · A-5 R6-2b/R7-2/R6-4
Terraforming 3 then Navigation 2 as the track plan order, no cap added (track_steps) · A-6 R6-3b the institute round by
the round tiles: a big-building tile in round 1 or 2 institute in round 2 (due), in round 3 institute in round 3 (due
and the ban of rounds 1-2 in institute_scores), else academy opening round 3 and lab opening round 2 (institute_due).
E779 (owner 2026-12-16, 「ㄱ + ㄷ인데, qic를 남발해서 쓰지는 말고」): before the institute a Gaia-planet mine spending at most
1 QIC is not blocked by A-4 (ㄱ), and in rounds 1-5 Pass is blocked while a mine on an owned type (0 QIC) or on a Gaia
planet (at most 1 QIC) is live (ㄷ, mine_before_pass_scores).
Not coded: A-3 R5-4/R5-5 the advanced tile preference order (owner 12-13: not coded; cut_bad BAD_ADVANCED unchanged
for Geodens); the track step targets of track_step_targets (the plan hook only); A-4 covers the bundled-coord mine
actions (Build, range and terraform booster builds, credit terraform, power actions 2/6) in every round.

Bot's readings: "새 유형" = a planet type (a formed Gaia planet counts as the Gaia type) under none of our buildings
(the home type is ours from the start); only non-ActionPhase placement is exempt; "큰 건물 타일" = round tile condition
UpgradeLargeBuilding; the track plan order is Terraforming 3, Navigation 2, appended after the other steps, in front of
them with a MostPlanetTypes final tile; "의회가 있을 때" = a PlanetaryInstitute among our structures.

Engine ids: booster 3 = ore + 1 VP per mine at pass, 8 = range +3, 12 = terraforming 1 step; standard tile 9 = knowledge
per planet type; final scoring tile condition MostPlanetTypes; round tile condition UpgradeLargeBuilding."""
NAME = 'geodens_rules'
FACTION = 'Geodens'
OPENINGS = ('1AC+2M', '1RL+1TS+2M', '1PI+1TS+2M')               # D-1
BOOSTER_PREFS = {12: -1.0, 8: 1.0}                              # D-2
MENU_TRACKS = ('terraforming', 'navigation')                    # D-3
TILE_LATE_FROM = 6                                              # D-4 (tile_prefs late_from)
PRUNE_LATE = {9: 6}                                             # D-4 (prune table late)
PASS_BOOSTER, PASS_FROM_ROUND = 3, 2                            # A-1
FINAL_TILE = 'MostPlanetTypes'                                  # A-2
STEPS = (('terraforming', 3), ('navigation', 2))                # A-2 / A-5
BIG_BUILDING_ROUND = 'UpgradeLargeBuilding'                     # A-6
INSTITUTE = 'PlanetaryInstitute'
DUE_ACADEMY_OPENING, DUE_LAB_OPENING, DUE_BIG_TILE = 3, 2, 2    # A-6
MINE_ACTIONS = frozenset({'Build', 'TwilightRangeBuild', 'RoundBoosterRangeBuild', 'RoundBoosterTerraformBuild',
                          'SpaceshipCreditTerraform', 'EclipseAsteroidMine'})   # A-4: one-step actions that bundle a coord
TERRAFORM_POWER_ACTIONS = frozenset({2, 6})                     # A-4: PowerAction ids that build a mine with free steps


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


def _kinds(player):
    return {_tp()._structure_kind(s) for s in player.get('structures', ())}


def institute(player):
    return INSTITUTE in _kinds(player)


# ── D-1 R3-1/R3-2/R6-3a: openings ─────────────────────────────────────────────────────────────────────────────────
def openings(snapshot):
    return OPENINGS


# ── D-2 R2-1/R2-3: boosters ───────────────────────────────────────────────────────────────────────────────────────
def booster_pref(booster, pref):
    return BOOSTER_PREFS.get(booster, pref)


# ── D-3 R4-4a: the Terraforming / Navigation targets wait for the institute ───────────────────────────────────────
def menu_steps(player, steps):
    """The menu track steps (Terraforming 3, Navigation 2) only once the institute stands."""
    return steps if institute(player) else []


def keep_late(player):
    """geodens_r1_goals keeps Terraforming-3 / Navigation-2 behind the colony plans until the institute stands."""
    return not institute(player)


# ── A-2 R4-4b, A-5 R6-2b/R7-2/R6-4: the track plan order ──────────────────────────────────────────────────────────
def planet_types_final(state):
    return any(isinstance(t, dict) and t.get('condition') == FINAL_TILE for t in state.get('final_scoring_tiles') or ())


def track_steps(state, player, steps):
    """Terraforming 3 then Navigation 2 once the institute stands: first with a MostPlanetTypes final tile, else after
    the steps already planned (order only)."""
    if not institute(player):
        return steps
    levels = player.get('research_tracks') or {}
    mine = [(t, level) for t, level in STEPS if levels.get(t, 0) < level]
    rest = [s for s in steps if s not in mine]
    return [*mine, *rest] if planet_types_final(state) else [*rest, *mine]


# ── A-6 R6-3b: the institute round ────────────────────────────────────────────────────────────────────────────────
def _tile_rounds(state):
    """Rounds (1-based) whose round tile asks for large building upgrades."""
    return [n for n, t in enumerate(state.get('round_tiles') or (), 1) if isinstance(t, dict)
            and t.get('condition') == BIG_BUILDING_ROUND]


def institute_due(state, player):
    """The round the institute is due: round 2 with a big-building tile in round 1 or 2, round 3 with one in round 3,
    else by the opening (academy 3, lab 2); None for an unknown opening."""
    big = _tile_rounds(state)
    if 1 in big or 2 in big:
        return (INSTITUTE, DUE_BIG_TILE)
    if 3 in big:
        return (INSTITUTE, 3)
    kinds = _kinds(player)
    if 'Academy' in kinds:
        return (INSTITUTE, DUE_ACADEMY_OPENING)
    if 'ResearchLab' in kinds:
        return (INSTITUTE, DUE_LAB_OPENING)
    return None


def institute_scores(snapshot, scores, player):
    """A big-building tile in round 3 (and none in rounds 1-2): no institute in rounds 1-2."""
    tp = _tp()
    state = snapshot['state']
    big = _tile_rounds(state)
    if not _acting(state) or institute(player) or 3 not in big or 1 in big or 2 in big \
            or (state.get('round') or 0) >= 3:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if tp._upgrade_target(act[i]) == INSTITUTE}
    result = tp._block_out(scores, out, 'geodens_rules R6-3b: the institute waits for the round-3 big-building tile')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-4 R6-1: no new planet type before the institute ─────────────────────────────────────────────────────────────
# Owner 2026-12-16 (E779): 「ㄱ + ㄷ인데, qic를 남발해서 쓰지는 말고」. (ㄱ) a mine on a Gaia planet is not a "new type" when
# the move spends at most 1 QIC (gaia_mine_ok); (ㄷ) rounds 1-5 before the institute no pass while a mine on an owned
# type (0 QIC) or a Gaia planet (<= 1 QIC) is live (mine_before_pass_scores, idle_mine_ok).
GAIA_MINE_QIC_MAX = 1
MINE_BEFORE_PASS_REASON = 'geodens_rules: mine the home type or a Gaia planet (at most 1 QIC) before passing (owner 2026-12-16, E779)'
def _type_key(planet):
    return 'Gaia' if planet.get('is_gaia_formed') else planet.get('planet_type')


def own_types(state, actor):
    types = set()
    for cell in (state.get('board') or {}).get('hexes', {}).values():
        planet = cell.get('planet')
        if planet and planet.get('owner') == actor:
            types.add(_type_key(planet))
    return types


def gaia_mine_ok(type_key, qic_spent):
    """E779 (ㄱ): a mine on a Gaia planet before the institute is allowed when the move spends at most 1 QIC."""
    return type_key == 'Gaia' and qic_spent is not None and qic_spent <= GAIA_MINE_QIC_MAX


def idle_mine_ok(type_key, owned, qic_spent):
    """E779 (ㄷ): a mine that counts as 'open' before passing: an owned planet type at 0 QIC, or a Gaia planet at <= 1 QIC."""
    if qic_spent is None:
        return False
    if type_key == 'Gaia':
        return gaia_mine_ok(type_key, qic_spent)
    return type_key in owned and qic_spent <= 0


def _qic_spent(env, snapshot, i):
    """QIC the candidate i spends (by fork), or None when it cannot be measured."""
    if env is None:
        return None
    import json
    try:
        actor = snapshot['player']
        before = snapshot['state']['players'][actor]['resources']['qic']
        after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())['state']['players'][actor]['resources']['qic']
        return before - after
    except Exception:
        return None


def _mine_planet(state, action):
    kind = action.get('type')
    if kind not in MINE_ACTIONS and not (kind == 'PowerAction' and action.get('id') in TERRAFORM_POWER_ACTIONS):
        return None
    if action.get('coord') is None:
        return None
    return ((state.get('board') or {}).get('hexes', {}).get(str(action.get('coord'))) or {}).get('planet') or None


def new_type_scores(snapshot, scores, player, env=None):
    state, actor = snapshot['state'], snapshot['player']
    if not _acting(state) or institute(player):
        return scores
    have = own_types(state, actor)
    act = [c['action'] for c in snapshot['candidates']]

    def new_type(i):
        planet = _mine_planet(state, act[i])
        if not planet or _type_key(planet) in have:
            return False
        if _type_key(planet) == 'Gaia':
            return not gaia_mine_ok('Gaia', _qic_spent(env, snapshot, i))
        return True
    out = {i for i in _live(scores) if new_type(i)}
    result = _tp()._block_out(scores, out, 'geodens_rules R6-1: no mine on a new planet type before the institute')
    if result is not scores:
        _hit(snapshot)
    return result


def mine_before_pass_scores(env, snapshot, scores, player):
    """E779 (ㄷ): rounds 1-5 before the institute, no pass while a mine on an owned type (0 QIC) or a Gaia planet
    (at most 1 QIC) is live."""
    state, actor = snapshot['state'], snapshot['player']
    if not _acting(state) or institute(player) or env is None or not 1 <= (state.get('round') or 0) <= 5:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    passes = {i for i in live if act[i].get('type') == 'Pass'}
    if not passes:
        return scores
    have = own_types(state, actor)
    for i in live:
        if act[i].get('type') not in MINE_ACTIONS:
            continue
        planet = _mine_planet(state, act[i])
        if not planet or (_type_key(planet) != 'Gaia' and _type_key(planet) not in have):
            continue
        if idle_mine_ok(_type_key(planet), have, _qic_spent(env, snapshot, i)):
            result = _tp()._block_out(scores, passes, MINE_BEFORE_PASS_REASON)
            if result is not scores:
                _hit(snapshot)
            return result
    return scores


# ── A-1 R2-6a: the mine pass booster leads from round 2 ───────────────────────────────────────────────────────────
def pass_scores(snapshot, scores, player):
    import bescods_rules
    state = snapshot['state']
    if not _acting(state) or (state.get('round') or 0) < PASS_FROM_ROUND:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    passes = [i for i in _live(scores) if act[i].get('type') == 'Pass']
    lead = [i for i in passes if act[i].get('booster_id') == PASS_BOOSTER]
    if not lead:
        return scores
    best = bescods_rules._best(scores, passes)
    if best in lead:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best,
                                  'geodens_rules R2-6a: the ore + 1 VP per mine pass booster first')


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = institute_scores(snapshot, scores, player)
    scores = new_type_scores(snapshot, scores, player, env)
    scores = mine_before_pass_scores(env, snapshot, scores, player)
    return pass_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_geodens_rules', scores_adjust)
