"""xenos_rules (E669, switch 'xenos_rules'): the Xenos (제노스) rules of
research/strategy/rules/xenos-code-plan-20261213.md as bans and orders. Every path is gated on _guide['xenos_rules']
and a Xenos actor; teacher_patches calls the small hooks (Gaia lead and rival set, extra guide tracks, Navigation cap,
prune tile class, tech-federation opening branch, natural-Gaia QIC, third start mine, first / banned boosters) next to
the existing Xenos code (niche_tracks_scores' Xenos branch, _plan_tracks' X3, the mj01 AI branch of track_set_scores,
place_pref's Xenos count) and wraps Policies.rank with `scores_adjust`.

D items: D-1 R4-8/R4-9 the Gaia factions are Terrans, Itars, Ivits, BalTaks (GAIA_FACTIONS itself is untouched: Terrans
T2 reads it); niche_tracks' Xenos Gaia lead also needs (ㄱ) no opponent at Gaia 1+ and (ㄴ) a free Transdim planet
within basic range + 1 of our buildings; _plan_tracks drops Gaia by the same set · D-2 R4-8 the 3 VP per Gaia mine tile
(8) leaves 'avoid' (class ok) with Gaia 1+ and a standard tile already held (the first-tile avoid stays, as
range_tile_scores' GAIA_VP_TILE) · D-3 R5-3 on a federation-scoring game (A-9) with fewer than 2 federations the
big-buildings power-4 tile (6) is 'good' · D-4 R6-1/R6-3 the round-1 tech-federation branch (TECH_FEDERATION_OPENINGS,
institute first) stands down: RESOLVED_OPENINGS' lab order applies · D-5 R8-4a no mine on a natural Gaia planet that
needs a range QIC (prune P4/P2 exception closed; a planet we formed pays no QIC and is not touched).
A items: A-1 R1-1 the third start mine leads places within 2 of an opponent's structure whose home is Volcanic or Swamp
(the neighbours of Desert on the ring) · A-2 R2-1 starting booster 2 credits + QIC (9) first, from the 4th seat of a
4-player game terraform (12) and range +3 (8) first; the trading-station booster (7) banned at the pick · A-3 R3-1 round
1, while the tech-tile QIC action is open, no Gaia mine that drops QIC below its cost; its tile variants raising AI or
Navigation lead · A-4 R4-2 AI joins the guide tracks while rebellion_reachable · A-5 R4-6 Science joins them when the
AI column's advanced tile is 2 VP per research step (8) · A-6 R4-7 Navigation cap 2 · A-8 R5-4 standard tiles: 4
credits (3) first, then by the plan: academy or 2 labs knowledge + credit (5), federation-scoring game charge-4 (10),
tech QIC action ore + QIC (4), else (lab + mines) ore + charge (2) · A-9 R6-3 no institute before round 6, on a
federation-scoring game from round 3 · A-10 R8-2a/R9-1 a burn only when burn -> one free conversion opens a non-free
move (build, upgrade, research, power action, ship, artifact) that the same conversions without the burn do not
(nevlas_rules' A-6 method).
Not coded: A-7 R5-1 the advanced tile preference order (LEAD_ADVANCED 22 · 21 · 20 then 7 · 11 · 4) waits for a
separate analysis (owner 12-13); cut_bad (BAD_ADVANCED) is unchanged for Xenos (Q-cutbad-1). C items stay with the search.

Bot's readings: "연방 점수가 큰 판" = a FormFederation round tile in rounds 3-6 (round tile 5). "4QIC 기술 행동" = the
Lost Fleet tech-tile QIC action, the Rebellion's RebellionGainTechTile (engine REBELLION_GAIN_TECH_TILE_QIC_COST 3; the
base game's 4-QIC action spaces are not on the Lost Fleet board), "the opening took it" = round 1 and the action is a
legal candidate now. A-1 distance 2 to the opponent's structure. A-2 "4번 자리" = seat index 3 of 4 players. A-8 plan
from buildings: an academy (built or upgraded now) or a 2nd lab = the academy / 2-lab opening; a Rebellion explored or
in reach = the tech QIC action opening. D-1 (ㄱ) looks at the opponents' Gaia level now in rounds 1-3 (the niche lead
ends after round 3).

Engine ids checked in gaia-engine/src/rules/engine.rs (12-13): boosters (apply_round_booster_income 9462,
round_booster_pass_vp 8039) 7 = ore + 2 VP per trading station, 8 = charge 2 + range +3, 9 = 2 credits + QIC, 11 = 4
credits + 1 VP per Gaia planet at pass (the plan's "4돈+가이아 부스터", C), 12 = 2 credits + terraform action; standard
tiles 2 ore + charge, 3 four credits, 5 knowledge + credit (apply_tech_tile_income 9517), 4 ore + QIC, 6 big buildings
power 4, 8 3 VP per Gaia mine (3405), 10 charge-4 action; advanced 8 = 2 VP per research step (3414), 16 = 4 VP per
QIC action (the plan's "QIC 행동당 4점", 3401, C and cut_bad); round tile 5 = FormFederation (game_state.rs 1301)."""
NAME = 'xenos_rules'
FACTION = 'Xenos'
GAIA_FACTIONS = frozenset({'Terrans', 'Itars', 'Ivits', 'BalTaks'})   # D-1 (R4-9): Gleens out, Ivits in
GAIA_REACH_EXTRA = 1               # D-1 (ㄴ): basic range + 1
THIRD_MINE_HOMES = frozenset({'Volcanic', 'Swamp'})                   # A-1: orange, brown
THIRD_MINE_RANGE = 2
THIRD_MINE_LEAD = 100              # the A-1 count leads the existing Xenos place count
QIC_BOOSTER = 9                    # 2 credits + QIC
LAST_SEAT_BOOSTERS = (12, 8)       # terraform, range +3
LAST_SEAT, LAST_SEAT_PLAYERS = 3, 4
BAD_BOOSTER = 7                    # ore + VP per trading station
TECH_QIC_ACTION = 'RebellionGainTechTile'
TECH_QIC_COST = 3                  # engine REBELLION_GAIN_TECH_TILE_QIC_COST (teacher_patches.REBELLION_TECH_QIC)
TECH_QIC_TRACKS = ('ArtificialIntelligence', 'Navigation')
RESEARCH_STEP_TILE = 8             # advanced: 2 VP per research step
NAV_CAP = 2
CREDIT_TILE, KNOWLEDGE_TILE, CHARGE4_TILE, ORE_QIC_TILE, ORE_CHARGE_TILE = 3, 5, 10, 4, 2
BIG_POWER_TILE = 6
GAIA_MINE_TILE = 8                 # standard: 3 VP per Gaia mine
FED_BIG_POWER_BEFORE = 2           # D-3: until the second federation
FED_SCORING, FED_ROUNDS = 'FormFederation', (3, 4, 5, 6)
COUNCIL_FROM_FED, COUNCIL_FROM = 3, 6
# A-7 LEAD_ADVANCED (advanced tiles 22 · 21 · 20 then 7 · 11 · 4, 11 out with an Ivits opponent) is not coded: it waits
# for a separate analysis (owner 12-13).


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


# ── hooks read by teacher_patches ─────────────────────────────────────────────────────────────────────────────────
def gaia_rival(state, actor):
    """D-1: an opponent of the Xenos Gaia-faction set."""
    if _tp()._guide.get('solo_view'):                               # E689: no other seat is read
        return False
    return any(p.get('faction') in GAIA_FACTIONS for i, p in enumerate(state['players']) if i != actor)


def gaia_lead(state, actor):
    """D-1: no Gaia rival, (ㄱ) no opponent at Gaia 1+, (ㄴ) a free Transdim planet within basic range + 1."""
    tp = _tp()
    from strategy_teacher import distance
    if gaia_rival(state, actor):
        return False
    if not tp._guide.get('solo_view') and any(
            _levels(p).get('gaia', 0) >= 1 for i, p in enumerate(state['players']) if i != actor):
        return False
    player = state['players'][actor]
    coords = [s['hex'] for s in player.get('structures', ())]
    reach = tp._reach(player) + GAIA_REACH_EXTRA
    return any(tp._free_planet(cell) and cell['planet'].get('planet_type') == 'Transdim'
               and any(distance(h, c) <= reach for h in coords)
               for c, cell in (state.get('board') or {}).get('hexes', {}).items())


def extra_tracks(state, actor):
    """A-4 (R4-2) AI while rebellion_reachable; A-5 (R4-6) Science with 2 VP per research step on top of AI."""
    tp = _tp()
    extra = []
    if tp.rebellion_reachable({'state': state, 'player': actor}):
        extra.append('ai')
    board = (state.get('research_board') or {}).get('advanced_tech_tiles') or []
    if len(board) > tp.AI_SLOT and board[tp.AI_SLOT] == RESEARCH_STEP_TILE:
        extra.append('science')
    return tuple(extra)


def track_caps(caps):
    """A-6 (R4-7): Navigation cap 2."""
    return {**caps, 'navigation': min(caps.get('navigation', 5), NAV_CAP)}


def federation_game(state):
    """A-9 (bot's reading of "연방 점수가 큰 판"): a FormFederation round tile in rounds 3-6."""
    tiles = state.get('round_tiles') or []
    return any(1 <= r <= len(tiles) and isinstance(tiles[r - 1], dict) and tiles[r - 1].get('condition') == FED_SCORING
               for r in FED_ROUNDS)


def prune_tiles(state, player, good, avoid):
    """D-2 (R4-8) / D-3 (R5-3): the prune table's good / avoid sets for Xenos."""
    good, avoid = set(good), set(avoid)
    if _levels(player).get('gaia', 0) >= 1 and (player.get('tech_tiles') or ()):
        avoid.discard(GAIA_MINE_TILE)
    if federation_game(state) and _tp()._federations_formed(player) < FED_BIG_POWER_BEFORE:
        good.add(BIG_POWER_TILE)
    return good, avoid


def tech_federation_off(faction):
    """D-4 (R6-1/R6-3): the round-1 tech-federation institute branch stands down for Xenos."""
    return faction == FACTION and bool(_tp()._guide.get(NAME))


def natural_gaia_ban(planet, qic):
    """D-5 (R8-4a): a natural Gaia planet that needs a range QIC on top of the Gaia QIC."""
    return planet.get('planet_type') == 'Gaia' and not planet.get('is_gaia_formed') and qic >= 1


def third_mine_pref(state, actor, coord, base):
    """A-1 (R1-1): the third start mine (two structures placed) leads places within 2 of a Volcanic / Swamp opponent."""
    tp = _tp()
    from strategy_teacher import distance
    player = state['players'][actor]
    if len(player.get('structures') or ()) != 2 or tp._guide.get('solo_view'):   # E689: no opponent is read
        return base
    near = any(tp._home_type(p) in THIRD_MINE_HOMES and any(distance(s['hex'], coord) <= THIRD_MINE_RANGE
                                                         for s in p.get('structures') or () if s.get('hex'))
               for i, p in enumerate(state['players']) if i != actor)
    return base + THIRD_MINE_LEAD * int(near)


def first_boosters(snapshot, player):
    """A-2 (R2-1): QIC booster first; from the 4th seat of 4 the terraform and range boosters."""
    state = snapshot['state']
    if snapshot.get('player') == LAST_SEAT and len(state.get('players') or ()) == LAST_SEAT_PLAYERS:
        return LAST_SEAT_BOOSTERS
    return (QIC_BOOSTER,)


def banned_boosters(player):
    return (BAD_BOOSTER,)


# ── A-2: no trading-station booster at the start ─────────────────────────────────────────────────────────────────
def booster_scores(snapshot, scores):
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if act[i].get('type') == 'SelectStartingBooster'
           and act[i].get('booster_id') == BAD_BOOSTER}
    result = _tp()._block_out(scores, out, 'xenos_rules R2-1: no trading-station booster')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-9 R6-3: no institute before round 6, on a federation game from round 3 ─────────────────────────────────────
def council_scores(snapshot, scores):
    tp = _tp()
    state = snapshot['state']
    if not _acting(state):
        return scores
    first = COUNCIL_FROM_FED if federation_game(state) else COUNCIL_FROM
    if (state.get('round') or 0) >= first:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if tp._upgrade_target(act[i]) == 'PlanetaryInstitute'}
    result = tp._block_out(scores, out, 'xenos_rules R6-3: three federations without the institute')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-3 R3-1: the round-1 tech QIC action before a Gaia mine ─────────────────────────────────────────────────────
def gaia_qic(state, player, action):
    """QIC a Gaia-planet build spends (range QIC + the natural Gaia QIC), None for any other move."""
    from economy.teacher import BUILD_TYPES, path_distance
    from four_factions.value import navigation
    coord = action.get('coord')
    planet = ((state.get('board') or {}).get('hexes', {}).get(coord) or {}).get('planet') \
        if action.get('type') in BUILD_TYPES and coord else None
    if not planet or planet.get('planet_type') != 'Gaia':
        return None
    starts = [s['hex'] for s in player['structures']]
    qic = max(0, (path_distance(state, starts, coord) - navigation(player) + 1) // 2) if starts else 0
    return qic + int(not planet.get('is_gaia_formed'))


def tech_qic_scores(snapshot, scores, player):
    import json
    import bescods_rules
    tp = _tp()
    state = snapshot['state']
    if not _acting(state) or (state.get('round') or 0) != 1:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    tech = [i for i in live if act[i].get('type') == TECH_QIC_ACTION]
    if not tech:
        return scores
    held = (player.get('resources') or {}).get('qic', 0)
    out = set()
    for i in live:
        spend = gaia_qic(state, player, act[i])
        if spend and held - spend < TECH_QIC_COST:
            out.add(i)
    changed = tp._block_out(scores, out, 'xenos_rules R3-1: the tech QIC action before a Gaia mine')
    groups = {}
    for i in tech:
        groups.setdefault(json.dumps({k: v for k, v in act[i].items() if k not in ('tile', 'track')},
                                     sort_keys=True), []).append(i)
    for members in groups.values():
        lead = [i for i in members if act[i].get('track') in TECH_QIC_TRACKS]
        top = bescods_rules._best(changed, members)
        if lead and top not in lead:
            changed = bescods_rules._swap_to(changed, bescods_rules._best(changed, lead), top,
                                             'xenos_rules R3-1: tech QIC tile raising AI or Navigation')
    if changed is not scores:
        _hit(snapshot)
    return changed


# ── A-8 R5-4: standard tile order ────────────────────────────────────────────────────────────────────────────────
def second_tile(state, player, building):
    """A-8: the plan's tile after 4 credits (bot's reading of the opening from buildings)."""
    tp = _tp()
    kinds = _kinds(player)
    labs = kinds.count('ResearchLab') + int(building == 'ResearchLab')
    if building == 'Academy' or 'Academy' in kinds or labs >= 2:
        return KNOWLEDGE_TILE
    if federation_game(state):
        return CHARGE4_TILE
    if rebellion_near(state, player):
        return ORE_QIC_TILE
    return ORE_CHARGE_TILE


def rebellion_near(state, player):
    """The Rebellion explored, or its tile within SHIP_SETUP_RANGE of our buildings (rebellion_reachable's first part)."""
    tp = _tp()
    from strategy_teacher import distance
    if tp.REBELLION in (player.get('explored_ships') or ()):
        return True
    at = ((state.get('board') or {}).get('spaceship_tiles') or {}).get('Rebellion')
    return at is not None and any(distance(s['hex'], at) <= tp.SHIP_SETUP_RANGE for s in player.get('structures', ()))


def standard_tile_scores(snapshot, scores, player):
    import bescods_rules
    tp = _tp()
    state = snapshot['state']
    if not _acting(state):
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
        if len({tiles[i] for i in members}) < 2:
            continue
        building = tp._upgrade_target(cands[members[0]]['action'])
        prefer = (CREDIT_TILE, second_tile(state, player, building))
        changed = bescods_rules._order_variants(snapshot, changed, members, tiles, prefer, (),
                                                'xenos_rules R5-4: standard tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


# ── A-10 R8-2a/R9-1: a burn only when it opens a move ────────────────────────────────────────────────────────────
def _now(env, snapshot):
    import nevlas_rules
    return nevlas_rules._with_conversions(env, snapshot)


def _after_burn(env, snapshot, index):
    import nevlas_rules
    return nevlas_rules._reachable(env, snapshot, index)


def burn_scores(env, snapshot, scores):
    tp = _tp()
    if not _acting(snapshot['state']) or env is None:
        return scores
    cands = snapshot['candidates']
    burns = [i for i in _live(scores) if tp._free_kind(cands[i]['action'], 'BurnPower')]
    if not burns:
        return scores
    try:                        # baseline: the same conversions without the burn
        now = _now(env, snapshot)
    except Exception:
        return scores
    out = set()
    for i in burns:
        try:
            reach = _after_burn(env, snapshot, i)
        except Exception:
            continue
        if not any(a.get('type') != 'Pass' for key, a in reach.items() if key not in now):
            out.add(i)
    result = tp._block_out(scores, out, 'xenos_rules R8-2a: a burn only when it opens a move')
    if result is not scores:
        _hit(snapshot)
    return result


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = booster_scores(snapshot, scores)
    scores = council_scores(snapshot, scores)
    scores = tech_qic_scores(snapshot, scores, player)
    scores = burn_scores(env, snapshot, scores)
    return standard_tile_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_xenos_rules', scores_adjust)
