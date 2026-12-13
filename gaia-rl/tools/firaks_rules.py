"""firaks_rules (E675, switch 'firaks_rules'): the Firaks (파이락) rules of
research/strategy/rules/firaks-code-plan-20261213.md as bans and orders. Every path is gated on _guide['firaks_rules']
and a Firaks actor; teacher_patches calls the small hooks (round-1 opening order in _guide_opening_labels, the opening
booster needs in opening_need_missing and opening_needs_boosters, the guide tracks in _plan_tracks and prune_tracks, the
economy cap in _track_caps, the round steps in _track_steps_table, the tile preference in tile_prefs_scores and
_tile_class, the cut_bad release in _bad_advanced) next to the existing Firaks code (OPENING_NEEDS, OPENING_ONLY,
TRACK_STEPS, MJ_TRACK_STEPS, FACTION_TRACKS, PRUNE_TILE_TABLE, BAD_ADVANCED - all left as they are) and wraps
Policies.rank with `scores_adjust`.

D items: D-1 R4-3/R6-1a the mj01 Economy cap 2 is lifted for Firaks (track_caps) and the round steps are TRACK_STEPS
(Economy 4 first, Navigation 2 from round 3), not MJ_TRACK_STEPS (track_steps_table) · D-2 R5-1 the prune table's good
tiles 2, 5, 10, 4, 6 (prune_tiles) and the standard tile preference 2, 5, 10 with 3 avoided (TILE_PREFS).
A items: A-1 R2-1 the '1PI+1TS' opening needs the credits + QIC booster (9) or an ore income booster (ORE_BS)
(needs) · A-2 R3-7 the round-1 opening order by the round tiles (openings) · A-3 R4-5 AI joins the guide tracks from
round 4 with Economy 4 (guide_tracks) · A-4 R4-7/R4-2 the Gaia round steps 1 in round 3, 3 in round 4, 4 in round 5
behind Economy 4 and Navigation 2 (GAIA_STEPS in track_steps_table) · A-6 R6-3 with the institute, a lab on the board
and the downgrade not used this round no upgrade that builds the last trading station (last_ts_scores); with no
trading station left the trading station to lab upgrade leads the other big buildings (lab_lead_scores) · A-7 R8-1 the
2 ore power action leads in rounds 1-2 (ore_action_scores), the 2 knowledge power action fills the 4th knowledge when
the pass leads (knowledge_scores) · cut_bad (Q-cutbad-1, 12-13) advanced tile 1 (4 VP per trading station) is released
from BAD_ADVANCED for Firaks (release_trading_tile).
Not coded: A-5 R5-3..R5-7/R5-10/R5-12a the advanced tile preference order (owner 12-13: not coded; every other cut_bad
tile stays blocked for Firaks); R2-1 "하이브·타클론·아이타가 없을 때만" (the source's own limit); the large-building
4 VP booster (4) and the first-action burn of R2-1 (the search's).

Bot's readings: "광석+1 부스터" of A-1 = every ore income booster (ORE_BS); "라운드 첫 행동" of A-7 = no per-player
power action record exists (used_power_actions is a global list of action ids, no player index; no history in the
state), so the 2 ore action leads whenever it is open in rounds 1-2 and 2+ tokens stay in the bowls (a power action
only turns tokens, KEEP_TOKENS); the order of A-7 is a Policies.rank lift, not a search goal; the 4th knowledge of A-7
= knowledge 2 or 3 (the 2 knowledge action reaches 4 or more) with the pass leading the live moves, no round limit;
"마지막 교역소" of A-6 = the 4th trading station (MAX_TRADING_STATIONS 4), "이미 남은 교역소가 0" = 4 on the board,
"이번 라운드 강등 능력을 아직 안 썼으면" = faction_special_action_used_this_round false; Rebellion's free trading
station and Twilight's free lab count as the upgrades they are; A-3 "경제 4 이상" = Economy level 4 or more, AI behind
the three base tracks (and only where a state is at hand); the income valuation cap of mj01 (MJ_ECONOMY_CAP in
_track_income_excess) is left as it is.

Engine ids: standard tiles 2 = ore + charge income, 3 = 4 credits income, 4 = ore + QIC now, 5 = knowledge + credit
income, 6 = big buildings power 4, 8 = VP per Gaia mine, 10 = charge-4 action; boosters 9 = 2 credits + 1 QIC, ORE_BS
= 2, 3, 6, 7, 10, 13; advanced tile 1 = 4 VP per trading station at pass; power actions 3 = 2 ore, 5 = 2 knowledge;
round conditions UpgradeTradingStation, UpgradeLargeBuilding; FiraksDowngradeResearchLab."""
NAME = 'firaks_rules'
FACTION = 'Firaks'
OPENING_PI = '1PI+1TS'                                          # A-1 / A-2
OPENING_LAB = '1RL+1TS+2M'                                      # A-2
CREDIT_QIC_BOOSTER = 9                                          # A-1
TILE_PREFS = {'prefer': (2, 5, 10), 'avoid': (3,)}              # D-2
GOOD_TILES = (2, 5, 10, 4, 6)                                   # D-2
GAIA_STEPS = ((3, 'gaia', 1), (4, 'gaia', 3), (5, 'gaia', 4))   # A-4 (round, track, level)
AI_FROM_ROUND, AI_ECONOMY = 4, 4                                # A-3
TRADING_STATION_LEFT = 4                                        # A-6: MAX_TRADING_STATIONS in engine.rs
ORE_ACTION, KNOWLEDGE_ACTION = 3, 5                             # A-7 power action ids
ORE_ACTION_ROUNDS = (1, 2)                                      # A-7
KNOWLEDGE_FOUR = 4                                              # A-7
RELEASED_ADVANCED = 1                                           # cut_bad: 4 VP per trading station
SCORE_CONDITIONS = ('UpgradeTradingStation', 'UpgradeLargeBuilding')   # A-2
BIG_BUILDING_CONDITION = 'UpgradeLargeBuilding'                 # A-2
BIG_TARGETS = ('PlanetaryInstitute', 'Academy')                 # A-6
SEARCH_FROM_ROUND = 6                                           # A-6: round 6 is left to the search (R6-4 C)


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
    return list(_tp()._structure_kinds(player).values())


def _levels(player):
    return player.get('research_tracks') or {}


# ── A-1 R2-1: the '1PI+1TS' opening needs a credits + QIC or an ore income booster ───────────────────────────────
def needs(label, row):
    """The OPENING_NEEDS row of `label` with the boosters of A-1 on the '1PI+1TS' opening."""
    if label != OPENING_PI:
        return row
    return {**row, 'boosters': frozenset({CREDIT_QIC_BOOSTER}) | _tp().ORE_BS}


# ── A-2 R3-7: the round-1 opening order by the round tiles ───────────────────────────────────────────────────────
def _condition(state, n):
    tiles = state.get('round_tiles') or ()
    tile = tiles[n] if len(tiles) > n else None
    return tile.get('condition') if isinstance(tile, dict) else None


def openings(snapshot):
    """UIQOO order as it is, with '1RL+1TS+2M' first when round 1 does not score trading station / big building
    upgrades and round 2 scores big building upgrades."""
    labels = _tp().UIQOO_OPENINGS[FACTION]
    state = snapshot['state']
    if _condition(state, 0) in SCORE_CONDITIONS or _condition(state, 1) != BIG_BUILDING_CONDITION:
        return labels
    return (OPENING_LAB, *[label for label in labels if label != OPENING_LAB])


# ── D-1 R4-3/R6-1a: no Economy cap, the TRACK_STEPS round steps; A-4 R4-7/R4-2 the Gaia steps ────────────────────
def track_caps(caps):
    caps = dict(caps)
    caps.pop('economy', None)
    return caps


def track_steps_table():
    """TRACK_STEPS for Firaks (Economy 4, Navigation 2 from round 3) with the Gaia steps behind."""
    return (*_tp().TRACK_STEPS[FACTION], *GAIA_STEPS)


# ── A-3 R4-5: AI joins the guide tracks ──────────────────────────────────────────────────────────────────────────
def guide_tracks(player, state=None):
    """FACTION_TRACKS, with AI behind them from round 4 once Economy is 4 (needs the state)."""
    tracks = tuple(_tp().FACTION_TRACKS[FACTION])
    if state is not None and (state.get('round') or 0) >= AI_FROM_ROUND and _levels(player).get('economy', 0) >= AI_ECONOMY \
            and 'ai' not in tracks:
        return (*tracks, 'ai')
    return tracks


# ── D-2 R5-1: standard tiles ─────────────────────────────────────────────────────────────────────────────────────
def prune_tiles(good, avoid):
    """The prune table's good tiles 2, 5, 10, 4, 6."""
    return set(good) | set(GOOD_TILES), set(avoid) - set(GOOD_TILES)


# ── cut_bad Q-cutbad-1 (12-13) ───────────────────────────────────────────────────────────────────────────────────
def release_trading_tile(state, player):
    """cut_bad does not cut advanced tile 1 (4 VP per trading station) for Firaks."""
    return on(player)


# ── A-6 R6-3: keep the last trading station for the downgrade ────────────────────────────────────────────────────
def _trading_stations(player):
    return _kinds(player).count('TradingStation')


def last_ts_scores(snapshot, scores, player):
    """With the institute and a lab on the board and the downgrade not used this round: no mine to trading station
    upgrade that builds the last trading station."""
    tp = _tp()
    state = snapshot['state']
    kinds = _kinds(player)
    if not _acting(state) or (state.get('round') or 0) >= SEARCH_FROM_ROUND or 'PlanetaryInstitute' not in kinds or 'ResearchLab' not in kinds \
            or player.get('faction_special_action_used_this_round') or _trading_stations(player) != TRADING_STATION_LEFT - 1:
        return scores
    cands = snapshot['candidates']
    out = {i for i in _live(scores) if (tp._fed_up_target(cands[i]['action']) or (None, None))[1] == 'TradingStation'}
    result = tp._block_out(scores, out, 'firaks_rules R6-3: the last trading station stays for the institute downgrade')
    if result is not scores:
        _hit(snapshot)
    return result


def lab_lead_scores(snapshot, scores, player):
    """With no trading station left to build, the trading station to lab upgrade leads the other big buildings."""
    import bescods_rules
    tp = _tp()
    state = snapshot['state']
    if not _acting(state) or (state.get('round') or 0) >= SEARCH_FROM_ROUND \
            or _trading_stations(player) < TRADING_STATION_LEFT:
        return scores
    cands = snapshot['candidates']
    kinds = tp._structure_kinds(player)
    labs, big = [], []
    for i in _live(scores):
        found = tp._fed_up_target(cands[i]['action'])
        if found is None:
            continue
        if found[1] == 'ResearchLab' and kinds.get(found[0]) == 'TradingStation':
            labs.append(i)
        elif found[1] in BIG_TARGETS:
            big.append(i)
    if not labs or not big:
        return scores
    best = bescods_rules._best(scores, labs + big)
    if best in labs:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, labs), best,
                                  'firaks_rules R6-3: the lab upgrade before the other big buildings')


# ── A-7 R8-1: the power actions for ore and for the 4th knowledge ────────────────────────────────────────────────
def _power_action(action, ident):
    return action.get('type') == 'PowerAction' and action.get('id') == ident


def _tokens_kept(player, action):
    tp = _tp()
    return tp._bowl_tokens(player) - tp._tokens_taken(player, action) >= tp.KEEP_TOKENS


def ore_action_scores(snapshot, scores, player):
    """Rounds 1-2: the 2 ore power action first when it is open and 2+ tokens stay in the bowls."""
    import bescods_rules
    state = snapshot['state']
    if not _acting(state) or (state.get('round') or 0) not in ORE_ACTION_ROUNDS:
        return scores
    cands = snapshot['candidates']
    lead = [i for i in _live(scores) if _power_action(cands[i]['action'], ORE_ACTION)
            and _tokens_kept(player, cands[i]['action'])]
    if not lead:
        return scores
    best = bescods_rules._best(scores, _live(scores))
    if best in lead:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best,
                                  'firaks_rules R8-1: the 2 ore power action first')


def knowledge_scores(snapshot, scores, player):
    """The 2 knowledge power action before the pass when it makes the 4th knowledge (knowledge 2 or 3)."""
    import bescods_rules
    state = snapshot['state']
    knowledge = (player.get('resources') or {}).get('knowledge', 0)
    if not _acting(state) or not KNOWLEDGE_FOUR - 2 <= knowledge < KNOWLEDGE_FOUR:
        return scores
    cands = snapshot['candidates']
    live = _live(scores)
    if not live:
        return scores
    best = bescods_rules._best(scores, live)
    if cands[best]['action'].get('type') != 'Pass':
        return scores
    lead = [i for i in live if _power_action(cands[i]['action'], KNOWLEDGE_ACTION)
            and _tokens_kept(player, cands[i]['action'])]
    if not lead:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best,
                                  'firaks_rules R8-1: the 2 knowledge power action fills the 4th knowledge')


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = last_ts_scores(snapshot, scores, player)
    scores = lab_lead_scores(snapshot, scores, player)
    scores = knowledge_scores(snapshot, scores, player)
    return ore_action_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_firaks_rules', scores_adjust)
