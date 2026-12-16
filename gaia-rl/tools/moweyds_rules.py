"""moweyds_rules (E677, switch 'moweyds_rules'): the Moweyds (모웨이드) rules of
research/strategy/rules/moweyds-code-plan-20261213.md (classes A and D) as bans and orders. Every path is gated on
_guide['moweyds_rules'] and a Moweyds actor; teacher_patches calls the small hooks (the guide tracks in _faction_tracks and
prune_tracks, the artifact token floor in artifact_tokens_scores) next to the existing Moweyds code (FACTION_TRACKS,
TECH_FEDERATION_OPENINGS, LOST_FLEET_OPENINGS, PRUNE_TILE_TABLE, BAD_ADVANCED - all left as they are) and wraps
Policies.rank with `scores_adjust`.

D items: D-1 R6-1 the guide tracks (SH-MW lab start: Navigation 2, Gaia, AI; institute by round 3; E817) after a lab opening (a lab or academy stands, no institute),
Science, AI after a council start (guide_tracks; track_set_scores no longer swaps Navigation research for Science / AI) ·
D-2 R9-3a/R9-4 the artifact token floor 4 (MJ01-09) is lowered to 2 for Moweyds when the tokens left in the bowls plus the
next income tokens are 3 or more (artifact_ok; ExamineArtifact is the only artifact candidate type).
A items: A-2 R7-1a the tech federation token (12) leads the other tokens of the same federation (same hexes and satellites)
(fed_token_scores) · A-3 R9-1 rounds 1-3 the Rebellion tech tile action leads the other ship 3 QIC actions (T F Mars tech
bonus, Eclipse planet type bonus, Twilight replay of a federation token), from round 4 it follows them (ship_scores);
only the order among these four moves changes, whether to spend the QIC stays with the search.
Not coded: A-1 R5-1/R5-2 the advanced tile preference order (LEAD_ADVANCED, owner 12-13) - cut_bad (BAD_ADVANCED) stays
as it is for Moweyds; the order among T F Mars, Eclipse and Twilight ("good federation" condition); class B and C items.

Bot's readings: "연구소 스타트" = a Research Lab or Academy of ours stands and no Planetary Institute (the guide tracks fall
back to the council start once an institute is built); "다음 수입 토큰" of D-2 = 1 for a built Planetary Institute only
(the held booster is returned at pass, so its tokens are not sure income); "4R 이후" = round 4 included; the round-1-3 rule has no exemption, the round limit is
round >= 4 for the order behind. Power actions per player this round are not needed here.

Engine ids: federation token 12 = the tech tile token; booster 2 = ore + 2 power tokens; GameAction names
RebellionGainTechTile, TFMarsTechBonus, EclipsePlanetTypeBonus, TwilightReplayFederationToken, FormFederation,
ExamineArtifact."""
NAME = 'moweyds_rules'
FACTION = 'Moweyds'
TRACKS_LAB = ('navigation', 'gaia', 'ai')                      # D-1 SH-MW lab start: Navigation 2, Gaia, AI (E817)
NAV_LAB_FLOOR = 2                                              # D-1 E817
INSTITUTE_DUE_ROUND = 3                                        # D-1 E817
TRACKS_COUNCIL = ('science', 'ai')                             # D-1
LAB_KINDS = frozenset({'ResearchLab', 'Academy'})              # D-1
INSTITUTE = 'PlanetaryInstitute'
ARTIFACT_DISCARD_FLOOR = 2                                     # D-2
ARTIFACT_TOKENS_NEEDED = 3                                     # D-2 bowl tokens left + next income tokens
INSTITUTE_TOKEN_INCOME = 1                                     # D-2
TECH_FED_TOKEN = 12                                            # A-2
REBELLION = 'RebellionGainTechTile'                            # A-3
OTHER_SHIPS = frozenset({'TFMarsTechBonus', 'EclipsePlanetTypeBonus', 'TwilightReplayFederationToken'})
SHIP_ACTIONS = OTHER_SHIPS | {REBELLION}
REBELLION_LAST_LEAD_ROUND = 3                                  # A-3: rounds 1-3 lead, from round 4 behind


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


# ── D-1 R6-1: the guide tracks by the opening ───────────────────────────────────────────────────────────────────────
def lab_start(player):
    kinds = _kinds(player)
    return INSTITUTE not in kinds and bool(kinds & LAB_KINDS)


def guide_tracks(player):
    return TRACKS_LAB if lab_start(player) else TRACKS_COUNCIL


def nav_floor(player):
    """SH-MW lab start: Navigation 2 (E817)."""
    return NAV_LAB_FLOOR if lab_start(player) else 0


def institute_due(player):
    """SH-MW lab start: the institute in rounds 3-4 (E817)."""
    return ('PlanetaryInstitute', INSTITUTE_DUE_ROUND) if lab_start(player) else None


# ── D-2 R9-3a/R9-4: the artifact token floor ────────────────────────────────────────────────────────────────────────
def next_income_tokens(player):
    """Sure next-income tokens only: the Planetary Institute's. The held booster does not count - at pass it is returned
    and a new one chosen (engine.rs pass), so its tokens are not guaranteed."""
    return INSTITUTE_TOKEN_INCOME if INSTITUTE in _kinds(player) else 0


def artifact_ok(player, left):
    """True when the artifact may be taken with `left` bowl tokens afterwards: the usual floor, or 2 or more tokens left
    with the next income tokens making 3."""
    tp = _tp()
    if left >= tp.ARTIFACT_TOKEN_FLOOR:
        return True
    return left >= ARTIFACT_DISCARD_FLOOR and left + next_income_tokens(player) >= ARTIFACT_TOKENS_NEEDED


# ── A-2 R7-1a: the tech federation token first ──────────────────────────────────────────────────────────────────────
def fed_token_scores(snapshot, scores, player):
    import json
    import bescods_rules
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    groups = {}
    for i in _live(scores):
        if act[i].get('type') == 'FormFederation':
            groups.setdefault(json.dumps([act[i].get('hexes'), act[i].get('satellite_hexes')]), []).append(i)
    lifted = scores
    for members in groups.values():
        lead = [i for i in members if (act[i].get('token') or {}).get('kind') == TECH_FED_TOKEN]
        if not lead or len(members) < 2:
            continue
        top = bescods_rules._best(scores, members)
        if top in lead:
            continue
        lifted = bescods_rules._swap_to(lifted, bescods_rules._best(scores, lead), top,
                                        'moweyds_rules R7-1a: the tech federation token first')
    if lifted is not scores:
        _hit(snapshot)
    return lifted


# ── A-3 R9-1: the ship 3 QIC actions ────────────────────────────────────────────────────────────────────────────────
def ship_scores(snapshot, scores, player):
    import bescods_rules
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    ships = [i for i in _live(scores) if act[i].get('type') in SHIP_ACTIONS]
    rebellion = [i for i in ships if act[i].get('type') == REBELLION]
    others = [i for i in ships if act[i].get('type') in OTHER_SHIPS]
    if not rebellion or not others:
        return scores
    top = bescods_rules._best(scores, ships)
    if (state.get('round') or 0) <= REBELLION_LAST_LEAD_ROUND:
        if top in rebellion:
            return scores
        mine, why = bescods_rules._best(scores, rebellion), 'moweyds_rules R9-1: rounds 1-3 the Rebellion tech tile action first'
    else:
        if top in others:
            return scores
        mine, why = bescods_rules._best(scores, others), 'moweyds_rules R9-1: from round 4 the Rebellion action behind the other ships'
    _hit(snapshot)
    return bescods_rules._swap_to(scores, mine, top, why)


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = fed_token_scores(snapshot, scores, player)
    return ship_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_moweyds_rules', scores_adjust)
