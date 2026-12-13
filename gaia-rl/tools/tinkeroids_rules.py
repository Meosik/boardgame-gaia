"""tinkeroids_rules (E679, switch 'tinkeroids_rules'): the Tinkeroids (팅커로이드) rules of
research/strategy/rules/tinkeroids-code-plan-20261213.md (classes A and D) as bans and orders. Every path is gated on
_guide['tinkeroids_rules'] and a Tinkeroids actor; teacher_patches calls the small hooks (the guide tracks in
track_set_scores and prune_tracks, the good standard tiles in _tile_class, the starting boosters in
_faction_first_boosters and booster_tier_value) next to the existing Tinkeroids code (FACTION_TRACKS,
LOST_FLEET_OPENINGS, PRUNE_TILE_TABLE, BAD_ADVANCED - all left as they are) and wraps Policies.rank with `scores_adjust`.

D items: D-1 R4-1b from round 4 the AI track joins the guide tracks Science, Terraforming (with_ai; track_set_scores no
longer swaps AI research for Science / Terraforming from round 4, and the prune counts AI as a third attack track) · D-2
R6-1b the good standard tiles are 6, 11 in round 1 and from round 4 (the table as it is) and 2, 3, 5, 11 in rounds 2-3
(prune_good).
A items: A-1 R2-1 starting boosters: with the opening goal '1PI+4M' the 1-terraforming booster (12) first and the instant
Gaia booster (5) next, 5 only where instant_gaia_spot holds around our buildings (first_boosters, booster_pref) · A-2 R3-1
round 1 the Tinkering tile 1 (1 free terraforming step mine) leads the tile selection (tile_scores) · A-3 R5-2/R10-2b when a
round tile of rounds 4-6 scores 2 VP per terraforming step, the Tinkering tile 5 (3 free terraforming steps mine) leads in
that round and is kept off the top before it, unless we hold the advanced tile 17 (terraforming step 2 VP; tile_scores) ·
A-5 R7-1a the tech federation token (12) leads the other tokens of the same federation (same hexes and satellites;
fed_token_scores).
Not coded: A-4 R5-1a the advanced tile preference order (LEAD_ADVANCED / AVOID_ADVANCED, owner 12-13) - cut_bad
(BAD_ADVANCED) stays as it is for Tinkeroids, so tile 15 stays out; the order of tiles 2, 3 in rounds 2-3 and 4, 6, 5 outside
the A-3 condition (left to the search); TECH_FEDERATION_OPENINGS for Tinkeroids (the source names no opening); class B
and C items. Power actions per player this round are not needed here.

Bot's readings: "땅 4개 목표" of A-1 = the faction's first opening label is '1PI+4M' (_first_opening_labels; the default table
puts '1PI+1TS+2M' first, so the rule is on only where another table order or a guide opening makes '1PI+4M' the goal);
"후반" of D-1 = round 4 on, and the hooks need the state (no state: the tracks stay as they are); "2점" of A-3 = a round tile
of rounds 4-6 (rounds[3:6]) with the condition TerraformingStep (and vp_per_unit 2 when the tile states it); with tile 17
held tile 5 may go first in any round, the lead in the scoring round stays; "앞/먼저" = swap with the best live move, never
a block (the engine lists only the tiles still unused); the token rule has no round exemption.

Engine ids: Tinkering tiles 1 = mine + 1 free terraforming step, 2 = 1 QIC, 3 = charge 4, 4 = 2 QIC, 5 = mine + 3 free
terraforming steps, 6 = 3 knowledge (rounds 1-3: 1, 2, 3; rounds 4-6: 4, 5, 6); GameAction SelectTinkeringTile; boosters 12 =
1 terraforming step, 5 = instant Gaia; standard tiles 2, 3, 5, 6, 11; advanced tile 17; federation token 12 = the tech tile
token; round condition TerraformingStep; GameAction FormFederation."""
import json

NAME = 'tinkeroids_rules'
FACTION = 'Tinkeroids'
AI_FROM_ROUND = 4                                              # D-1
GOOD_EARLY = (2, 3, 5, 11)                                     # D-2 rounds 2-3
GOOD_EARLY_ROUNDS = (2, 3)                                     # D-2
TERRAFORM_BOOSTER, INSTANT_BOOSTER = 12, 5                     # A-1
BOOSTER_ORDER = {TERRAFORM_BOOSTER: 2000.0, INSTANT_BOOSTER: 1000.0}   # A-1: tier value inside the first boosters
GOAL_LABEL = '1PI+4M'                                          # A-1
SELECT_TILE = 'SelectTinkeringTile'                            # A-2/A-3
FIRST_TILE, FIRST_TILE_ROUND = 1, 1                            # A-2
TERRAFORM_TILE = 5                                             # A-3
TERRAFORM_CONDITION = 'TerraformingStep'                       # A-3
TERRAFORM_VP = 2                                               # A-3
LATE_ROUNDS = (4, 5, 6)                                        # A-3
STEP_ADVANCED_TILE = 17                                        # A-3: advanced tile, 2 VP per terraforming step
TECH_FED_TOKEN = 12                                            # A-5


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


def _hit(snapshot):
    _tp().switch_hit(NAME, snapshot)


def _live(scores):
    from current_actions.conservation import blocked
    return [i for i, s in enumerate(scores) if not blocked(s)]


# ── D-1 R4-1b: AI joins the guide tracks from round 4 ──────────────────────────────────────────────────────────────
def with_ai(state, player, tracks, caps=None):
    """`tracks` plus AI from round 4 (below its cap when `caps` is given). No state: unchanged."""
    if state is None or (state.get('round') or 0) < AI_FROM_ROUND or 'ai' in tracks:
        return tuple(tracks)
    if caps is not None and (player.get('research_tracks') or {}).get('ai', 0) >= caps.get('ai', 99):
        return tuple(tracks)
    return tuple(tracks) + ('ai',)


# ── D-2 R6-1b: the good standard tiles by round ─────────────────────────────────────────────────────────────────────
def prune_good(state, good):
    """The table's good tiles, except rounds 2-3: 2, 3, 5, 11."""
    if (state.get('round') or 0) in GOOD_EARLY_ROUNDS:
        return set(GOOD_EARLY)
    return set(good)


# ── A-1 R2-1: starting boosters ─────────────────────────────────────────────────────────────────────────────────────
def goal_is_four_mines(snapshot, player):
    labels = _tp()._first_opening_labels(snapshot, player)
    return bool(labels) and labels[0] == GOAL_LABEL


def first_boosters(snapshot, player):
    tp = _tp()
    if not goal_is_four_mines(snapshot, player):
        return ()
    state = snapshot['state']
    spot = tp.instant_gaia_spot(state, snapshot['player'], [s['hex'] for s in player.get('structures', ())])
    return (TERRAFORM_BOOSTER, INSTANT_BOOSTER) if spot else (TERRAFORM_BOOSTER,)


def booster_pref(snapshot, player, booster, pref):
    """A-1: inside the first boosters the 1-terraforming booster leads the instant Gaia booster."""
    if booster in first_boosters(snapshot, player):
        return pref + BOOSTER_ORDER.get(booster, 0.0)
    return pref


# ── order helpers ───────────────────────────────────────────────────────────────────────────────────────────────────
def _lead(snapshot, scores, lead, why):
    import bescods_rules
    if not lead:
        return scores
    best = bescods_rules._best(scores, _live(scores))
    if best in lead:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best, why)


def _demote(snapshot, scores, off, why):
    """Keep the moves `off` from the top: the best live move outside them swaps places with the top when it is one."""
    import bescods_rules
    live = _live(scores)
    rest = [i for i in live if i not in off]
    if not rest:
        return scores
    best = bescods_rules._best(scores, live)
    if best not in off:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, rest), best, why)


# ── A-2 R3-1, A-3 R5-2/R10-2b: the Tinkering tile ───────────────────────────────────────────────────────────────────
def terraform_round(state):
    """The round of 4-6 whose round tile scores 2 VP per terraforming step, None without one."""
    tiles = state.get('round_tiles') or []
    for rnd in LATE_ROUNDS:
        tile = tiles[rnd - 1] if rnd <= len(tiles) else None
        if isinstance(tile, dict) and tile.get('condition') == TERRAFORM_CONDITION \
                and tile.get('vp_per_unit', TERRAFORM_VP) == TERRAFORM_VP:
            return rnd
    return None


def tile_scores(snapshot, scores, player):
    state = snapshot['state']
    act = [c['action'] for c in snapshot['candidates']]
    picks = {i: a.get('tile') for i, a in enumerate(act) if a.get('type') == SELECT_TILE}
    if not picks:
        return scores
    live = set(_live(scores))
    rnd = state.get('round') or 0
    if rnd == FIRST_TILE_ROUND:
        return _lead(snapshot, scores, [i for i, t in picks.items() if t == FIRST_TILE and i in live],
                     'tinkeroids_rules R3-1: round 1 the 1 terraforming step mine tile')
    target = terraform_round(state)
    if target is None or rnd not in LATE_ROUNDS:
        return scores
    five = [i for i, t in picks.items() if t == TERRAFORM_TILE and i in live]
    if rnd == target:
        return _lead(snapshot, scores, five, 'tinkeroids_rules R5-2: the 3 terraforming step mine tile in the round that scores steps')
    if STEP_ADVANCED_TILE in (player.get('advanced_tech_tiles') or ()):
        return scores                                          # tile 17 held: tile 5 may go first in any round
    return _demote(snapshot, scores, set(five), 'tinkeroids_rules R5-2: the 3 terraforming step mine tile kept for the scoring round')


# ── A-5 R7-1a: the tech federation token first ──────────────────────────────────────────────────────────────────────
def fed_token_scores(snapshot, scores, player):
    import bescods_rules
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
                                        'tinkeroids_rules R7-1a: the tech federation token first')
    if lifted is not scores:
        _hit(snapshot)
    return lifted


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = tile_scores(snapshot, scores, player)
    return fed_token_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_tinkeroids_rules', scores_adjust)
