"""darkanians_rules (E676, switch 'darkanians_rules'): the Darkanians (다카니안) rules of
research/strategy/rules/darkanians-code-plan-20261213.md (classes A and D) as bans and orders. Every path is gated on
_guide['darkanians_rules'] and a Darkanians actor; teacher_patches calls the small hooks (supply count in
darkanian_terraforming, starting boosters in _faction_first_boosters and booster_tier_value, caps in _track_caps /
prune_tracks, the counted Economy income in _track_income_excess, the academy kind in academy_kind_scores) next to the
existing Darkanian code (DARKANIAN_OPENINGS, TRACK_STEPS, ECONOMY_COUNTED, MJ_TRACK_CAPS, MJ_FACTION_TRACKS,
PRUNE_TILE_TABLE, BAD_ADVANCED - all left as they are) and wraps Policies.rank with `scores_adjust`.

D items: D-1 R4-1/R4-3a Economy cap 4 (the mj01 cap 2 is lifted when Economy 4 pays at once; income counted to 4 then:
track_caps, economy_counted) · D-2 R4-2 the mj01 Terraforming cap 0 is lifted (track_caps; Terraforming is not put on the
guide tracks).
A items: A-1 R2-1 starting boosters: the 1-terraforming booster (12) first, the instant Gaia booster (5) next, when
T F Mars lies within the setup range of our buildings and no Moweyds sits at the table (first_boosters, booster_pref);
the supply count of darkanian_terraforming counts booster 5 too (supply_boosters) · A-2 R4-3b with an academy and no
institute the tracks other than Economy and Navigation stop at 3 unless 3 -> 4 pays at once (track_caps) · A-3 R5-1b
the QIC academy once Rebellion is explored, else the knowledge academy only (academy_only) · A-4 R5-2 the research of
Economy / Navigation first while the advanced tile above it is a pass tile (research_scores, tp._lead_tracks) · A-5 R9-1
the T F Mars 1-terraforming / instant forming action leads every other live move once T F Mars is explored and no
Moweyds explored it (tfmars_scores; the bowl-token rule stays above: blocked moves are never led) · A-6 R10-2 from
round 2 the planet-types booster (10) leads the pass boosters at 4 or more planet types (pass_scores).
Not coded: the advanced tile preference order (LEAD_ADVANCED / AVOID_ADVANCED, owner 12-13) - cut_bad (BAD_ADVANCED)
stays as it is for Darkanians, so the R10-2 pass advanced tile 19 first and the R5-2 tile order are left out; R10-2
"pressed the 1-terraforming action in 2 or more rounds" (the engine keeps no per-round record of past actions, only the
planet types count is read); advanced tiles with income (the engine has none: only pass tiles 7, 11, 14, 19 count);
class B and C items.

Bot's readings: "쓸 수 있는 공급" for A-1 = T F Mars tile within SHIP_SETUP_RANGE of a start building and no Moweyds
player; "바로 이득" (D-1, A-2) = the advanced tile above the track is a pass tile (7, 11, 14, 19) or one of GOOD_ADVANCED,
or this round's round tile scores a research step; "모웨이드 경쟁" = a Moweyds player at the table (A-1) or one that
explored T F Mars (A-5); the pass tile track order Economy before Navigation when both qualify; 1-terraforming action of
T F Mars = TFMarsGaiaFormation and SpaceshipCreditTerraform (the engine's Appendix II 1-step action);
planet types = distinct planet types under our planets (a formed Gaia planet counts as Gaia).

Engine ids: booster 12 = 1 terraforming step, 5 = instant Gaia, 10 = VP per planet type at pass; advanced tiles 7 =
3 VP per lab at pass, 11 = 3 VP per federation, 14 = 2 VP per asteroid, 19 = 1 VP per planet type; ship ids Rebellion 1,
T F Mars 2; academy kinds 'Qic' / 'Science'; round tile condition ResearchAdvance."""
NAME = 'darkanians_rules'
FACTION = 'Darkanians'
TERRAFORM_BOOSTER, INSTANT_BOOSTER = 12, 5                    # A-1
BOOSTER_ORDER = {TERRAFORM_BOOSTER: 2000.0, INSTANT_BOOSTER: 1000.0}   # A-1: tier value inside the first boosters
SUPPLY_BOOSTERS = (TERRAFORM_BOOSTER, INSTANT_BOOSTER)        # A-1 supply count
ECONOMY_CAP = 4                                               # D-1
TRACK_CAP_THREE = 3                                           # A-2
CAPPED_TRACKS = ('terraforming', 'ai', 'gaia', 'science')     # A-2: not Economy, not Navigation
PASS_TILES = frozenset({7, 11, 14, 19})                       # A-4: advanced tiles scoring at the pass
PASS_TRACKS = ('economy', 'navigation')                       # A-4
ADVANCED_LEVEL = 4                                            # the level whose advance takes the advanced tile
REBELLION_SHIP, TFMARS_SHIP = 1, 2
ACADEMY_QIC, ACADEMY_KNOWLEDGE = 'Qic', 'Science'             # A-3
TFMARS_ACTIONS = frozenset({'TFMarsGaiaFormation', 'SpaceshipCreditTerraform'})   # A-5
PLANET_TYPES_BOOSTER, PLANET_TYPES_NEEDED, PASS_FROM_ROUND = 10, 4, 2             # A-6
RESEARCH_CONDITION = 'ResearchAdvance'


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
    tp = _tp()
    return {tp._structure_kind(s) for s in player.get('structures', ())}


def _advanced_above(state, track):
    """The advanced tile above a track (engine key), None when taken or absent."""
    tp = _tp()
    seq = (state.get('research_board') or {}).get('advanced_tech_tiles') or []
    slot = tp.TRACK_ORDER.index(tp.TRACK_NAMES[track])
    return seq[slot] if len(seq) > slot else None


def _round_scores_research(state):
    tiles = state.get('round_tiles') or []
    rnd = state.get('round') or 0
    tile = tiles[rnd - 1] if 1 <= rnd <= len(tiles) and isinstance(tiles[rnd - 1], dict) else {}
    return tile.get('condition') == RESEARCH_CONDITION


def pays(state, track):
    """D-1 / A-2 (bot's reading of "바로 이득"): the advance to level 4 of `track` pays at once - a pass tile or a
    GOOD_ADVANCED tile above it, or a research-step round tile this round."""
    tile = _advanced_above(state, track)
    if tile is not None and (tile in PASS_TILES or tile in _tp().GOOD_ADVANCED):
        return True
    return _round_scores_research(state)


# ── D-1 R4-1/R4-3a, D-2 R4-2, A-2 R4-3b: track caps ────────────────────────────────────────────────────────────────
def track_caps(state, player, caps):
    caps = dict(caps)
    if caps.get('terraforming') == 0:                      # D-2: the mj01 ban of Terraforming is lifted
        del caps['terraforming']
    if 'economy' in caps and pays(state, 'economy'):       # D-1: Economy 4 when it pays at once
        caps['economy'] = max(caps['economy'], ECONOMY_CAP)
    kinds = _kinds(player)
    if 'Academy' in kinds and 'PlanetaryInstitute' not in kinds:    # A-2: academy build, no institute
        for track in CAPPED_TRACKS:
            if not pays(state, track):
                caps[track] = min(caps.get(track, 5), TRACK_CAP_THREE)
    return caps


def economy_counted(state, player, cap):
    """D-1: the Economy level the income counts to under the mj01 cap `cap`: 4 while Economy 4 still pays at once (track_caps
    raises the research cap on that condition); a level already reached above `cap` counts up to min(level, 4) even when
    the tile slot is empty (taking the tile empties it)."""
    if pays(state, 'economy'):
        return max(cap, ECONOMY_CAP)
    level = (player.get('research_tracks') or {}).get('economy', 0)
    return max(cap, min(level, ECONOMY_CAP)) if level > cap else cap


# ── A-1 R2-1: starting boosters ─────────────────────────────────────────────────────────────────────────────────────
def tfmars_near(state, player):
    from strategy_teacher import distance
    mars = (state['board'].get('spaceship_tiles') or {}).get('TFMars')
    return mars is not None and any(distance(s['hex'], mars) <= _tp().SHIP_SETUP_RANGE
                                    for s in player.get('structures', ()))


def moweyds_seat(state):
    return any(p.get('faction') == 'Moweyds' for p in state.get('players', ()))


def first_boosters(snapshot, player):
    state = snapshot['state']
    if tfmars_near(state, player) and not moweyds_seat(state):
        return SUPPLY_BOOSTERS
    return ()


def booster_pref(snapshot, player, booster, pref):
    """A-1: inside the first boosters the 1-terraforming booster leads the instant Gaia booster."""
    if booster in first_boosters(snapshot, player):
        return pref + BOOSTER_ORDER.get(booster, 0.0)
    return pref


def supply_boosters():
    """A-1: the boosters darkanian_terraforming counts as a terraforming supply."""
    return SUPPLY_BOOSTERS


# ── A-3 R5-1b: the academy kind ─────────────────────────────────────────────────────────────────────────────────────
def academy_only(player):
    return ACADEMY_QIC if REBELLION_SHIP in (player.get('explored_ships') or ()) else ACADEMY_KNOWLEDGE


# ── A-4 R5-2: research the track under a pass advanced tile first ──────────────────────────────────────────────────
def pass_tile_tracks(state, player):
    levels = player.get('research_tracks') or {}
    tp = _tp()
    return [tp.TRACK_NAMES[t] for t in PASS_TRACKS
            if levels.get(t, 0) < ADVANCED_LEVEL and _advanced_above(state, t) in PASS_TILES]


def research_scores(snapshot, scores, player):
    state = snapshot['state']
    if not _acting(state):
        return scores
    wanted = pass_tile_tracks(state, player)
    if not wanted:
        return scores
    lifted = _tp()._lead_tracks(snapshot, scores, wanted,
                                'darkanians_rules R5-2: research under a pass advanced tile first (%s)')
    if lifted == list(scores):
        return scores
    _hit(snapshot)
    return lifted


# ── A-5 R9-1: the T F Mars action first ─────────────────────────────────────────────────────────────────────────────
def tfmars_scores(snapshot, scores, player):
    import bescods_rules
    state = snapshot['state']
    if not _acting(state) or TFMARS_SHIP not in (player.get('explored_ships') or ()):
        return scores
    if any(p is not player and p.get('faction') == 'Moweyds' and TFMARS_SHIP in (p.get('explored_ships') or ())
           for p in state.get('players', ())):
        return scores                                      # the Moweyds explored the same ship: no order
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    lead = [i for i in live if act[i].get('type') in TFMARS_ACTIONS]
    if not lead:
        return scores
    best = bescods_rules._best(scores, live)
    if best in lead:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best,
                                  'darkanians_rules R9-1: the T F Mars action before the other moves')


# ── A-6 R10-2: the planet-types pass booster ────────────────────────────────────────────────────────────────────────
def planet_types(state, actor):
    types = set()
    for cell in (state.get('board') or {}).get('hexes', {}).values():
        planet = cell.get('planet')
        if planet and planet.get('owner') == actor:
            types.add('Gaia' if planet.get('is_gaia_formed') else planet.get('planet_type'))
    return len(types)


def pass_scores(snapshot, scores, player):
    import bescods_rules
    state = snapshot['state']
    if not _acting(state) or (state.get('round') or 0) < PASS_FROM_ROUND \
            or planet_types(state, snapshot['player']) < PLANET_TYPES_NEEDED:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    passes = [i for i in _live(scores) if act[i].get('type') == 'Pass']
    lead = [i for i in passes if act[i].get('booster_id') == PLANET_TYPES_BOOSTER]
    if not lead:
        return scores
    best = bescods_rules._best(scores, passes)
    if best in lead:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best,
                                  'darkanians_rules R10-2: the planet-types pass booster first')


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = research_scores(snapshot, scores, player)
    scores = tfmars_scores(snapshot, scores, player)
    return pass_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_darkanians_rules', scores_adjust)
