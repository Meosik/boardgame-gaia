"""bescods_rules (E653, switch 'bescods_rules'): the decided Bescods (매드 안드로이드) rules of
research/strategy/rules/bescods-code-plan-20261213.md as bans and orders. Every path is gated on
_guide['bescods_rules'] and a Bescods actor; teacher_patches calls the small hooks (track_steps, first_boosters,
skips the institute due and its own tile prefs) and wraps Policies.rank with `scores_adjust`.

Items: R6-6 no fixed institute round (hook in building_due_scores) · R6-4/R6-5 second lab by round 2 · R6-8 institute
below another big upgrade under 5 planets · R3-1/R3-3/R4-5 track targets by grey rush (hook in track_step_targets) ·
R4-4/R5-7 no Gaia / Terraforming research in rounds 1-2 · R4-1 faction ability before a paid advance · R5-2/R5-4 standard
tiles · R5-5..R5-10 advanced tiles · R2-1 setup booster 13 (hook) · R2-2/R2-4 pass booster · R8-3 decline big charges
after the institute."""
import json

NAME = 'bescods_rules'
GREY_HOMES = frozenset({'Ice', 'Swamp'})
GREY_FACTIONS = frozenset({'Itars', 'Nevlas', 'Taklons', 'Ambas'})
STEPS_GREY = ((1, 'navigation', 2), (2, 'science', 2), (2, 'economy', 2), (3, 'gaia', 1))
STEPS_OTHER = ((1, 'science', 3), (2, 'economy', 2), (3, 'navigation', 2), (3, 'gaia', 1))
BAN_TRACKS = frozenset({'GaiaProject', 'Terraforming'})
BAN_LAST_ROUND = 2
SETUP_BOOSTER = 13
BAD_PASS_BOOSTER, BIG_BOOSTER, BIG_BOOSTER_ROUND = 2, 4, 5
AVOID_STANDARD = (3, 8)
PREFER_STANDARD, PREFER_STANDARD_2LAB = (5, 4, 6), (2, 5, 4, 6)
LEAD_ADVANCED, AVOID_ADVANCED = (11, 8, 10), (7, 4, 3, 1)
INSTITUTE_PLANETS = 5
CHARGE_DECLINE_FROM = 4


def _tp():
    import teacher_patches
    return teacher_patches


def ours(snapshot):
    """The Bescods player of the decision with the switch on, else None."""
    tp = _tp()
    actor, state = snapshot.get('player'), snapshot['state']
    if actor is None or not tp._guide.get(NAME):
        return None
    player = state['players'][actor]
    return player if player['faction'] == 'Bescods' else None


def _acting(state):
    phase = state.get('phase')
    return isinstance(phase, (dict, str)) and 'ActionPhase' in phase


def _kinds(player):
    return [_tp()._structure_kind(s) for s in player.get('structures', ())]


def grey_rival(state, actor):
    """An opponent whose home planet is Ice or Swamp (white / brown), else by the four factions that live there."""
    tp = _tp()
    if tp._guide.get('solo_view'):                                  # E689: no other seat is read
        return False
    for i, other in enumerate(state['players']):
        if i == actor:
            continue
        try:
            if tp._home_type(other) in GREY_HOMES:
                return True
        except Exception:
            if other['faction'] in GREY_FACTIONS:
                return True
    return False


def track_steps(state, actor):
    return STEPS_GREY if grey_rival(state, actor) else STEPS_OTHER


def first_boosters(player):
    return (SETUP_BOOSTER,)


def _swap_to(scores, mine, top, why):
    lifted = list(scores)
    _tp()._swap(lifted, list(scores), mine, top, why)
    return lifted


def _hit(snapshot):
    _tp().switch_hit(NAME, snapshot)


def _live(scores):
    from current_actions.conservation import blocked
    return [i for i, s in enumerate(scores) if not blocked(s)]


def _best(scores, indices):
    return max(indices, key=lambda i: (scores[i][0], -i))


# ── R4-4, R5-7: no paid Gaia / Terraforming research in rounds 1-2 ────────────────────────────────────────────────
def _variant_track(state, choice):
    tp = _tp()
    if not isinstance(choice, dict):
        return None
    if choice.get('kind') == 'Standard':
        return tp._tile_track(state, choice)
    if choice.get('kind') == 'Advanced':
        return choice.get('track')
    return None


def ban_scores(snapshot, scores):
    state = snapshot['state']
    if not _acting(state) or not 1 <= (state.get('round') or 0) <= BAN_LAST_ROUND:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = set(_live(scores))
    out = {i for i in live if act[i].get('type') == 'ResearchAdvance' and act[i].get('track') in BAN_TRACKS}
    groups = {}
    for i in live:
        choice = act[i].get('tech_tile_choice')
        if isinstance(choice, dict) and choice.get('kind') in ('Standard', 'Advanced'):
            groups.setdefault(json.dumps({**act[i], 'tech_tile_choice': None}, sort_keys=True), []).append(i)
    for group in groups.values():
        banned = {i for i in group if _variant_track(state, act[i]['tech_tile_choice']) in BAN_TRACKS}
        if banned and len(banned) < len(group):
            out |= banned
    if not out:
        return scores
    result = _tp()._block_out(scores, out, 'bescods_rules R4-4 R5-7: no Gaia or Terraforming research in rounds 1-2')
    if result is not scores:
        _hit(snapshot)
    return result


# ── R6-4, R6-5, R6-8: big-building upgrade order ──────────────────────────────────────────────────────────────────
def _big(snapshot, scores):
    tp = _tp()
    cands = snapshot['candidates']
    return [i for i in _live(scores) if tp._upgrade_target(cands[i]['action']) in tp.BIG_BUILDINGS]


def second_lab_scores(snapshot, scores, player):
    tp = _tp()
    state = snapshot['state']
    active = set(player.get('tech_tiles') or ()) - set(player.get('covered_tech_tiles') or ())
    if (state.get('round') or 0) < 2 or not _acting(state) or _kinds(player).count('ResearchLab') != 1 or 3 in active:
        return scores
    big = _big(snapshot, scores)
    lead = [i for i in big if tp._upgrade_target(snapshot['candidates'][i]['action']) == 'ResearchLab']
    if not lead or len(big) < 2:
        return scores
    best = _best(scores, big)
    if best in lead:
        return scores
    _hit(snapshot)
    return _swap_to(scores, _best(scores, lead), best, 'bescods_rules R6-4 R6-5: second research lab by round 2')


def institute_late_scores(snapshot, scores, player):
    tp = _tp()
    if not _acting(snapshot['state']) or len(player.get('structures', ())) >= INSTITUTE_PLANETS:
        return scores
    big = _big(snapshot, scores)
    if not big:
        return scores
    best = _best(scores, big)
    if tp._upgrade_target(snapshot['candidates'][best]['action']) != 'PlanetaryInstitute':
        return scores
    others = [i for i in big if tp._upgrade_target(snapshot['candidates'][i]['action']) != 'PlanetaryInstitute']
    if not others:
        return scores
    _hit(snapshot)
    return _swap_to(scores, _best(scores, others), best, 'bescods_rules R6-8: institute after the other big building under 5 planets')


# ── R4-1: the faction ability before a paid advance ───────────────────────────────────────────────────────────────
def ability_scores(snapshot, scores):
    if not _acting(snapshot['state']):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    if not live:
        return scores
    best = _best(scores, live)
    if act[best].get('type') != 'ResearchAdvance' and not isinstance(act[best].get('tech_tile_choice'), dict):
        return scores
    ability = [i for i in live if act[i].get('type') == 'BescodsLowestResearchAdvance']
    if not ability:
        return scores
    _hit(snapshot)
    return _swap_to(scores, _best(scores, ability), best, 'bescods_rules R4-1: free lowest-track advance before a paid one or a tile advance')


# ── R5-2, R5-4: standard tiles; R5-5..R5-10: advanced tiles ───────────────────────────────────────────────────────
def _order_variants(snapshot, scores, members, tile, prefer, avoid, why):
    top = _best(scores, members)
    wanted = next(([i for i in members if tile[i] == t] for t in prefer if any(tile[i] == t for i in members)), [])
    if wanted and top not in wanted:
        return _swap_to(scores, _best(scores, wanted), top, why % tile[_best(scores, wanted)])
    if tile[top] in avoid:
        allowed = [i for i in members if tile[i] not in avoid]
        if allowed:
            return _swap_to(scores, _best(scores, allowed), top, why % ('not ' + str(tile[top])))
    return scores


def standard_tile_scores(snapshot, scores, player):
    tp = _tp()
    state = snapshot['state']
    if not _acting(state):
        return scores
    labs = _kinds(player).count('ResearchLab')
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
        if len({tiles[i] for i in members}) < 2:
            continue
        building = tp._upgrade_target(cands[members[0]]['action'])
        two = (state.get('round') or 0) == 1 and labs + int(building == 'ResearchLab') >= 2
        result = _order_variants(snapshot, changed, members, tiles, PREFER_STANDARD_2LAB if two else PREFER_STANDARD,
                                 AVOID_STANDARD, 'bescods_rules R5-2 R5-4: standard tile %s')
        changed = result
    if changed is not scores:
        _hit(snapshot)
    return changed


def _advanced_tile(state, choice):
    tp = _tp()
    board = (state.get('research_board') or {}).get('advanced_tech_tiles') or []
    track = choice.get('track')
    if track not in tp.TRACK_ORDER or len(board) <= tp.TRACK_ORDER.index(track):
        return None
    return board[tp.TRACK_ORDER.index(track)]


def advanced_tile_scores(snapshot, scores, player):
    state = snapshot['state']
    if not _acting(state) or _tp()._guide.get('advanced_lead'):   # advanced_lead applies the order (E682)
        return scores
    cands = snapshot['candidates']
    groups, tiles = {}, {}
    for i in _live(scores):
        action = cands[i]['action']
        choice = action.get('tech_tile_choice')
        if not isinstance(choice, dict) or choice.get('kind') != 'Advanced':
            continue
        tile = _advanced_tile(state, choice)
        if tile is None:
            continue
        tiles[i] = tile
        groups.setdefault(json.dumps({**action, 'tech_tile_choice': None}, sort_keys=True), []).append(i)
    changed = scores
    for members in groups.values():
        if len({tiles[i] for i in members}) < 2:
            continue
        changed = _order_variants(snapshot, changed, members, tiles, LEAD_ADVANCED, AVOID_ADVANCED,
                                  'bescods_rules R5-5..R5-10: advanced tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


# ── R2-2, R2-4: pass booster ──────────────────────────────────────────────────────────────────────────────────────
def pass_scores(snapshot, scores):
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    passes = [i for i in _live(scores) if act[i].get('type') == 'Pass']
    if len(passes) < 2:
        return scores

    def bad(i):
        booster = act[i].get('booster_id')
        return booster == BAD_PASS_BOOSTER or (booster == BIG_BOOSTER and (state.get('round') or 0) != BIG_BOOSTER_ROUND)
    best = _best(scores, passes)
    others = [i for i in passes if not bad(i)]
    if not bad(best) or not others:
        return scores
    _hit(snapshot)
    return _swap_to(scores, _best(scores, others), best, 'bescods_rules R2-2 R2-4: not the 2-token or big-building booster')


# ── R8-3: decline a big charge after the institute ────────────────────────────────────────────────────────────────
def charge_scores(snapshot, scores, player):
    state = snapshot['state']
    phase = state.get('phase')
    if not isinstance(phase, dict) or 'ChargePowerPending' not in phase or 'PlanetaryInstitute' not in _kinds(player):
        return scores
    queue = phase['ChargePowerPending'].get('queue', [])
    mine = (snapshot['player'], player.get('player_id'))
    entry = next((q for q in queue if q.get('player') in mine), None)
    if not entry:
        return scores
    bowls = (player.get('resources') or {}).get('power') or {}
    charge = min(entry.get('max_power') or 0, 2 * (bowls.get('bowl1') or 0) + (bowls.get('bowl2') or 0),
                 max(0, player.get('vp') or 0) + 1)
    if charge < CHARGE_DECLINE_FROM:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    answer = {a.get('accept'): i for i, a in enumerate(act) if a.get('type') == 'ChargePower'}
    yes, no = answer.get(True), answer.get(False)
    live = set(_live(scores))
    if yes is None or no is None or yes not in live or no not in live or scores[no][0] >= scores[yes][0]:
        return scores
    _hit(snapshot)
    return _swap_to(scores, no, yes, 'bescods_rules R8-3: decline a charge of 4 or more after the institute')


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed by teacher_current when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = ban_scores(snapshot, scores)
    scores = second_lab_scores(snapshot, scores, player)
    scores = institute_late_scores(snapshot, scores, player)
    scores = ability_scores(snapshot, scores)
    scores = standard_tile_scores(snapshot, scores, player)
    scores = advanced_tile_scores(snapshot, scores, player)
    scores = pass_scores(snapshot, scores)
    return charge_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_bescods_rules', scores_adjust)
