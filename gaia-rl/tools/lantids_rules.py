"""lantids_rules (E670, switch 'lantids_rules'): the Lantids (란티다) rules of
research/strategy/rules/lantids-code-plan-20261213.md as bans and orders. Every path is gated on _guide['lantids_rules']
and a Lantids actor; teacher_patches calls the small hooks (round targets in track_step_targets and _plan_tracks, guide
tracks in _faction_tracks and prune_tracks, the Economy cap, the start-booster preference, the charge-4 tile avoid in
tile_prefs_scores and _tile_class, the first 4-credit tile in _prune_tile, the academy kind, the token replay goal) next
to the existing Lantids code (TRACK_STEPS / TRACK_STEPS_SRC, FACTION_TRACKS, TILE_PREFS, PRUNE_TILE_TABLE, booster_prefs,
OPENING_ONLY, INSTITUTE_FIRST, PLACE_NEIGHBOUR_FACTIONS — all left as they are) and wraps Policies.rank with
`scores_adjust`.

D items: D-1 R4-1/R4-2 round targets by neighbour (replace TRACK_STEPS' unconditional Navigation 2 and
TRACK_STEPS_SRC' Economy 2): a neighbour -> Economy 2, then (round 1 only) the third advance Science 1 (Economy 3 when
the advanced tile on top of Economy is in GOOD_ADVANCED, R4-4); no neighbour -> Navigation 1, Economy 2, and Navigation
2 once the institute stands · D-2 R4-3/R4-4/R4-6 guide tracks economy/science/ai (was navigation/science/ai), the
Economy cap 2 (mj01 MJ_ECONOMY_CAP; prune_tracks gets it too) lifted to 3 with a good advanced tile on top of Economy ·
D-3 R2-2 the big-building booster (4) loses booster_prefs' -1.5 (0) at the start pick · D-4 R5-3b the charge-4 tile (10)
leaves TILE_PREFS' and the prune's avoid when (ㄱ) the bowls hold 6+ tokens or (ㄴ) the 7-credit power action (4) is
free this round and a charge of 4 would leave bowl 3 at 4+; the Gaia-mine tile (8) stays avoided (R4-8).
A items: A-1 R3-4 round 1: no declining an offered charge · A-2 R3-2b/R3-6/R8-1b round 1: a power action on top gives
way to 7 credits (4) / 2 ore (3) — which of the two is balance_scores' — then to 2 knowledge (5) · A-4 R6-1/R6-2 rounds
1-5: no 7th cohabiting (parasite) mine · A-5 R7-2 no federation holding one of our mines on our own planet · A-6 R7-5
no federation with more than 2 satellites, the first one at most 1; the first federation token: the tech-tile token (12),
else a credit token (5 base 7 VP + 6 credits, 8 LF 8 VP + 8 credits), else 2 ore (4) · A-7 R6-4 QIC academy only · A-8
R7-8 the token replay is compared first whenever it is legal (replay_first_goal, without the HadschHallas institute
gate) · R5-3a (B, TILE_PREFS prefers 3): the 4-credit tile as the first standard tile is kept at prune tier 0 (E667 lesson:
an order only sees what the prune left).
Not coded: A-3 R5-1/R5-2/R5-5 the advanced tile preference order waits for a separate analysis (owner 12-13); cut_bad
(BAD_ADVANCED) is unchanged for Lantids (Q-cutbad-1). C items stay with the search (R8-1a "3구역 3이면 광석으로" and the
R4-4 Terraforming exception for a desperate ore need among them).

Bot's readings: D-1 "사거리 1로 기생할 이웃" = an opponent's structure within distance 1 of one of our structures on our
own planets (cohabiting mines left out so the reading holds after the first parasite); "의회가 선 뒤" = a
PlanetaryInstitute among our structures. D-4 (ㄱ) counts bowls 1-3 now (the 2-token booster's tokens are in the bowls
once its income is paid); (ㄴ) 4 not in used_power_actions. A-4 a cohabiting mine = a mine on a hex where another
player's structure stands or whose planet another player owns (engine is_lantids_cohabitation, engine.rs 2057); 6 of them
block the 7th build in rounds 1-5. A-5 "우리 일반 광산" = our Mine on a hex that is not cohabiting. A-6 "첫 연방" =
_federations_formed 0.

Engine ids checked in gaia-engine/src (12-13): power actions (apply_power_effect, engine.rs 10353) 3 = 2 ore, 4 = 7
credits, 5 = 2 knowledge; federation tokens (federation_token_kind 4531) 4 = 7 VP + 2 ore, 5 = 7 VP + 6 credits, 8 = LF
8 VP + 8 credits, 12 = LF tech tile of choice; standard tile 10 = charge-4 action, 3 = 4 credits; booster 4 = power 4 +
big buildings (BIG_BUILDING_BOOSTER); AcademyType Qic (game_state.rs 213). The plan's "번호 미확인" base-game QIC action that
scores a federation token again does not exist in the engine (rules/actions.rs GameAction has no base QIC action: the
Lost Fleet board replaces them); the replay is Twilight's 3-QIC TwilightReplayFederationToken (teacher_patches
TWILIGHT_REPLAY), as for HadschHallas."""
NAME = 'lantids_rules'
FACTION = 'Lantids'
GUIDE_TRACKS = ('economy', 'science', 'ai')              # D-2 (FACTION_TRACKS keeps navigation/science/ai)
NEIGHBOUR_RANGE = 1                                      # D-1
ECONOMY_CAP, ECONOMY_CAP_GOOD = 2, 3                     # D-2 / R4-4
THIRD_SCIENCE = 1                                        # R4-4: the third round-1 advance on Science
BIG_BOOSTER, BIG_BOOSTER_PREF = 4, 0.0                   # D-3
CHARGE4_TILE, CHARGE4_TOKENS, CHARGE4 = 10, 6, 4         # D-4
CREDIT_ACTION, CREDIT_ACTION_COST = 4, 4                 # power action 4: 7 credits for 4 power
CREDIT_TILE = 3                                          # R5-3a
POWER_FIRST, POWER_NEXT = (4, 3), (5,)                   # A-2: 7 credits / 2 ore, then 2 knowledge
PARASITE_MAX, PARASITE_LAST_ROUND = 6, 5                 # A-4
MAX_SATELLITES, FIRST_MAX_SATELLITES = 2, 1              # A-6
FIRST_TOKENS = ((12,), (5, 8), (4,))                     # A-6: tech tile, credits, 2 ore
ACADEMY = 'Qic'                                          # A-7
# A-3 (advanced tiles 4 · 11 · 5 then 2 · 10 · 3 · 8 · 17 · 7 · 14, 9 last) is not coded: the advanced tile preference
# order waits for a separate analysis (owner 12-13).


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


def _kinds(player):
    return [_tp()._structure_kind(s) for s in player.get('structures', ())]


def _me(state, player):
    pid = player.get('player_id')
    return pid if pid is not None else next((n for n, p in enumerate(state['players']) if p is player), None)


def cohabiting(state, player, coord):
    """A-4: the hex holds another player's structure or its planet belongs to another player."""
    me = _me(state, player)
    cell = ((state.get('board') or {}).get('hexes') or {}).get(str(coord)) or {}
    if any(s.get('owner') not in (None, me) for s in cell.get('structures') or ()):
        return True
    owner = (cell.get('planet') or {}).get('owner')
    return owner is not None and owner != me


def parasites(state, player):
    return sum(1 for s in player.get('structures', ())
               if _tp()._structure_kind(s) == 'Mine' and cohabiting(state, player, s['hex']))


# ── hooks read by teacher_patches ─────────────────────────────────────────────────────────────────────────────────
def guide_tracks(player):
    """D-2 (R4-3/R4-6): Economy, Science, AI."""
    return GUIDE_TRACKS


def economy_top_good(state):
    """R4-4: the advanced tile on top of Economy is in GOOD_ADVANCED."""
    tp = _tp()
    board = ((state or {}).get('research_board') or {}).get('advanced_tech_tiles') or []
    slot = tp.TRACK_ORDER.index('Economy')
    return len(board) > slot and board[slot] in tp.GOOD_ADVANCED


def track_caps(state, caps):
    """D-2: the Economy cap (mj01's 2) is 3 with a good advanced tile on top of Economy."""
    if 'economy' in caps and state is not None and economy_top_good(state):
        return {**caps, 'economy': max(caps['economy'], ECONOMY_CAP_GOOD)}
    return caps


def prune_caps(state, caps):
    """D-2 for prune_tracks (TRACK_CAPS only there): Economy 2, 3 with the good tile on top."""
    return {**caps, 'economy': ECONOMY_CAP_GOOD if state is not None and economy_top_good(state) else ECONOMY_CAP}


def neighbour(state, actor):
    """D-1: an opponent's structure within distance 1 of our structures on our own planets."""
    from strategy_teacher import distance
    if _tp()._guide.get('solo_view'):                               # E689: no other seat is read
        return False
    player = state['players'][actor]
    own = [s['hex'] for s in player.get('structures', ()) if s.get('hex') and not cohabiting(state, player, s['hex'])]
    return any(distance(s['hex'], h) <= NEIGHBOUR_RANGE for i, p in enumerate(state['players']) if i != actor
               for s in p.get('structures', ()) if s.get('hex') for h in own)


def track_steps(state, actor):
    """D-1/D-2: unmet (track, level) round targets now, in order."""
    player = state['players'][actor]
    levels, rnd = _levels(player), state.get('round') or 0
    if rnd < 1:
        return []
    if neighbour(state, actor):
        steps = [('economy', ECONOMY_CAP)]
        if rnd == 1:                                                   # R4-4 the third round-1 advance
            steps.append(('economy', ECONOMY_CAP_GOOD) if economy_top_good(state) else ('science', THIRD_SCIENCE))
    else:
        steps = [('navigation', 1), ('economy', ECONOMY_CAP)]
        if 'PlanetaryInstitute' in _kinds(player):
            steps.append(('navigation', 2))
    return [(t, level) for t, level in steps if levels.get(t, 0) < level]


def booster_pref(booster, pref):
    """D-3 (R2-2): no booster_prefs penalty on the big-building booster."""
    return BIG_BOOSTER_PREF if booster == BIG_BOOSTER else pref


def charge4_ok(state, player):
    """D-4 (R5-3b): (ㄱ) 6+ tokens in the bowls, or (ㄴ) the 7-credit action free and bowl 3 at 4+ after a charge of 4."""
    bowls = (player.get('resources') or {}).get('power') or {}
    b1, b2, b3 = (bowls.get(k) or 0 for k in ('bowl1', 'bowl2', 'bowl3'))
    if b1 + b2 + b3 >= CHARGE4_TOKENS:
        return True
    if CREDIT_ACTION in (state.get('used_power_actions') or ()):
        return False
    first = min(b1, CHARGE4)
    b2 += first
    b3 += min(b2, CHARGE4 - first)
    return b3 >= CREDIT_ACTION_COST


def tile_avoid(state, player, avoid):
    """D-4 for TILE_PREFS' avoid tuple."""
    return tuple(t for t in avoid if t != CHARGE4_TILE) if charge4_ok(state, player) else tuple(avoid)


def prune_tiles(state, player, good, avoid):
    """D-4 for the prune table: the charge-4 tile leaves 'avoid' under the condition."""
    avoid = set(avoid)
    if charge4_ok(state, player):
        avoid.discard(CHARGE4_TILE)
    return set(good), avoid


def first_credit_tile(player, tile):
    """R5-3a: the 4-credit tile as the first standard tile (the prune keeps it at tier 0)."""
    return tile == CREDIT_TILE and not (player.get('tech_tiles') or ())


def academy_only(player):
    return ACADEMY


def replay_first(player):
    """A-8 (R7-8): the token replay goal without the institute gate."""
    return on(player)


# ── A-1 R3-4: every round-1 charge is taken ───────────────────────────────────────────────────────────────────────
def charge_scores(snapshot, scores):
    state = snapshot['state']
    phase = state.get('phase')
    if (state.get('round') or 0) != 1 or not isinstance(phase, dict) or 'ChargePowerPending' not in phase:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    if not any(act[i].get('type') == 'ChargePower' and act[i].get('accept') for i in live):
        return scores
    out = {i for i in live if act[i].get('type') == 'ChargePower' and act[i].get('accept') is False}
    result = _tp()._block_out(scores, out, 'lantids_rules R3-4: every round-1 charge is taken')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-2 R3-2b/R3-6/R8-1b: round-1 power actions 7 credits / 2 ore, then 2 knowledge ─────────────────────────────────
def power_scores(snapshot, scores):
    import bescods_rules
    state = snapshot['state']
    if not _acting(state) or (state.get('round') or 0) != 1:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    if not live:
        return scores
    top = bescods_rules._best(scores, live)
    if act[top].get('type') != 'PowerAction' or act[top].get('id') in POWER_FIRST:
        return scores
    for group in (POWER_FIRST, POWER_NEXT):
        if act[top].get('id') in group:
            return scores
        lead = [i for i in live if act[i].get('type') == 'PowerAction' and act[i].get('id') in group]
        if lead:
            _hit(snapshot)
            return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), top,
                                          'lantids_rules R3-6 R8-1: round-1 power action %s first' % (group,))
    return scores


# ── A-4 R6-1/R6-2: six cohabiting mines in rounds 1-5 ─────────────────────────────────────────────────────────────
def parasite_scores(snapshot, scores, player):
    from economy.teacher import BUILD_TYPES
    state = snapshot['state']
    if not _acting(state) or not 1 <= (state.get('round') or 0) <= PARASITE_LAST_ROUND:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    builds = [i for i in live if act[i].get('type') in BUILD_TYPES and act[i].get('coord')
              and cohabiting(state, player, act[i]['coord'])]
    if not builds or parasites(state, player) < PARASITE_MAX:
        return scores
    result = _tp()._block_out(scores, set(builds), 'lantids_rules R6-2: six cohabiting mines through round 5')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-5 R7-2, A-6 R7-5: federations ───────────────────────────────────────────────────────────────────────────────
def _own_mine_hexes(state, player):
    return {str(s['hex']) for s in player.get('structures', ())
            if _tp()._structure_kind(s) == 'Mine' and not cohabiting(state, player, s['hex'])}


def federation_scores(snapshot, scores, player):
    tp = _tp()
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    feds = [i for i in _live(scores) if act[i].get('type') == 'FormFederation']
    if not feds:
        return scores
    mines = _own_mine_hexes(state, player)
    limit = FIRST_MAX_SATELLITES if tp._federations_formed(player) == 0 else MAX_SATELLITES
    out = set()
    for i in feds:
        if len(act[i].get('satellite_hexes') or ()) > limit:
            out.add(i)
        elif mines & {str(h) for h in act[i].get('hexes') or ()}:
            out.add(i)
    result = tp._block_out(scores, out, 'lantids_rules R7-2 R7-5: no own-planet mine, satellites 2 (first 1)')
    if result is not scores:
        _hit(snapshot)
    return result


def _token(action):
    token = action.get('token')
    return token.get('kind') if isinstance(token, dict) else token


def first_token_scores(snapshot, scores, player):
    import json
    import bescods_rules
    tp = _tp()
    state = snapshot['state']
    if not _acting(state) or tp._federations_formed(player) != 0:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    groups = {}
    for i in _live(scores):
        if act[i].get('type') == 'FormFederation':
            groups.setdefault(json.dumps([act[i].get('hexes'), act[i].get('satellite_hexes')]), []).append(i)
    changed = scores
    for members in groups.values():
        if len(members) < 2:
            continue
        top = bescods_rules._best(changed, members)
        for tier in FIRST_TOKENS:
            lead = [i for i in members if _token(act[i]) in tier]
            if not lead:
                continue
            if top not in lead:
                changed = bescods_rules._swap_to(changed, bescods_rules._best(changed, lead), top,
                                                 'lantids_rules R7-5: first federation token %s' % (tier,))
            break
    if changed is not scores:
        _hit(snapshot)
    return changed


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = charge_scores(snapshot, scores)
    scores = parasite_scores(snapshot, scores, player)
    scores = federation_scores(snapshot, scores, player)
    scores = first_token_scores(snapshot, scores, player)
    return power_scores(snapshot, scores)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_lantids_rules', scores_adjust)
