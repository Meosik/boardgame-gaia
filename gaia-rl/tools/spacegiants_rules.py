"""spacegiants_rules (E678, switch 'spacegiants_rules'): the Space Giants (스페이스 자이언트) rules of
research/strategy/rules/spacegiants-code-plan-20261213.md (classes A and D) as bans and orders. Every path is gated on
_guide['spacegiants_rules'] and a SpaceGiants actor; teacher_patches calls the small hooks (the guide tracks in
_faction_tracks, the Terraforming cap in _track_caps) next to the existing Space Giants code (MJ_TRACK_CAPS,
MJ_FACTION_TRACKS, FACTION_TRACKS, LOST_FLEET_OPENINGS, PRUNE_TILE_TABLE, BAD_ADVANCED - all left as they are) and wraps
Policies.rank with `scores_adjust`.

D items: D-1 R4-1/R7-3b the mj01 Terraforming cap 0 is lifted (track_caps) and the mj01 guide tracks become Navigation,
Terraforming, Gaia (guide_tracks; only with the mj01 part on, the only arm where the table disagrees; the default
FACTION_TRACKS already has Navigation, Terraforming; prune_tracks needs no hook: it reads FACTION_TRACKS and takes two
attack tracks, so the third track never enters it).
A items: A-1 R3-1b round 1 the Rebellion tech tile action (RebellionGainTechTile, 3 QIC) leads every other live move while
we hold 3 or more QIC (rebellion_scores) · A-3 R9-1 the Eclipse research boost (EclipseResearchBoost, 3 power 2 knowledge)
on a planned track (the D-1 list) leads every round and the Eclipse planet type action (EclipsePlanetTypeBonus, 2 QIC)
leads in rounds 5 and 6 (eclipse_scores; when both are live the order between them stays with the search; the bowl-token
rule KEEP_TOKENS stays above: blocked moves are never led) · A-4 R11-2 the Pass is banned while the council mine
(SpaceGiantsBuildMine, once a round; the candidate exists only when it is unused and a cell is legal) is live
(mine_pass_scores; every round, no exemption).
Not coded: the advanced tile preference order (A-2 R5-1/R5-2, LEAD_ADVANCED / AVOID_ADVANCED, owner 12-13) - cut_bad
(BAD_ADVANCED) stays as it is for Space Giants, so tile 15 stays out; the QIC refill for A-1 (left to the search); the
ore-paid 3-step mine and the Gaia planet of A-4 (left to the search); class B and C items. Power actions per player this
round are not needed here.

Bot's readings: "가능하면" of A-1 = the engine offers the Rebellion tech tile action (Rebellion explored, tile free) and we hold
at least 3 QIC now; "후반" of A-3 = round 5 on, "5-6R" = rounds 5 and 6 only; "계획 트랙" = the faction's guide tracks
(_faction_tracks); "라운드마다" = no round exemption.

Engine ids: ship ids Rebellion 1, Eclipse 3; REBELLION_GAIN_TECH_TILE_QIC_COST 3; action space 8 = Eclipse research boost,
7 = Eclipse planet type bonus; GameAction names RebellionGainTechTile, EclipseResearchBoost, EclipsePlanetTypeBonus,
SpaceGiantsBuildMine, Pass; track names Terraforming, Navigation, GaiaProject."""
NAME = 'spacegiants_rules'
FACTION = 'SpaceGiants'
TRACKS = ('navigation', 'terraforming', 'gaia')                # D-1
REBELLION = 'RebellionGainTechTile'                            # A-1
REBELLION_QIC = 3                                              # A-1
REBELLION_ROUND = 1                                            # A-1
RESEARCH_BOOST = 'EclipseResearchBoost'                        # A-3 (g)
PLANET_BONUS = 'EclipsePlanetTypeBonus'                        # A-3 (n)
PLANET_BONUS_ROUNDS = (5, 6)                                   # A-3 (n)
MINE = 'SpaceGiantsBuildMine'                                  # A-4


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


# ── D-1 R4-1/R7-3b: Terraforming is no longer banned, the guide tracks carry it ────────────────────────────────────
def track_caps(caps):
    caps = dict(caps)
    if caps.get('terraforming') == 0:                      # the mj01 ban of Terraforming is lifted
        del caps['terraforming']
    return caps


def guide_tracks():
    return TRACKS


# ── order helper ────────────────────────────────────────────────────────────────────────────────────────────────────
def _lead(snapshot, scores, lead, why):
    import bescods_rules
    if not lead:
        return scores
    best = bescods_rules._best(scores, _live(scores))
    if best in lead:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best, why)


# ── A-1 R3-1b: round 1 the Rebellion tech tile action first ────────────────────────────────────────────────────────
def rebellion_scores(snapshot, scores, player):
    state = snapshot['state']
    if not _acting(state) or (state.get('round') or 0) != REBELLION_ROUND \
            or (player.get('resources') or {}).get('qic', 0) < REBELLION_QIC:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    lead = [i for i in _live(scores) if act[i].get('type') == REBELLION]
    return _lead(snapshot, scores, lead, 'spacegiants_rules R3-1b: the Rebellion tech tile action first in round 1')


# ── A-3 R9-1: the Eclipse actions ───────────────────────────────────────────────────────────────────────────────────
def planned_tracks(player):
    tp = _tp()
    return {tp.TRACK_NAMES[t] for t in tp._faction_tracks(player) if t in tp.TRACK_NAMES}


def eclipse_scores(snapshot, scores, player):
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    planned = planned_tracks(player)
    late = (state.get('round') or 0) in PLANET_BONUS_ROUNDS
    lead = [i for i in _live(scores)
            if (act[i].get('type') == RESEARCH_BOOST and act[i].get('track') in planned)
            or (late and act[i].get('type') == PLANET_BONUS)]
    return _lead(snapshot, scores, lead, 'spacegiants_rules R9-1: the Eclipse research / planet type action first')


# ── A-4 R11-2: no pass while the council mine is unused ────────────────────────────────────────────────────────────
def mine_pass_scores(snapshot, scores, player):
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    if not any(act[i].get('type') == MINE for i in live):
        return scores
    out = {i for i in live if act[i].get('type') == 'Pass'}
    result = _tp()._block_out(scores, out, 'spacegiants_rules R11-2: the council mine before the pass')
    if result is not scores:
        _hit(snapshot)
    return result


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = mine_pass_scores(snapshot, scores, player)
    scores = rebellion_scores(snapshot, scores, player)
    return eclipse_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_spacegiants_rules', scores_adjust)
