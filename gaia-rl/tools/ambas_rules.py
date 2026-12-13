"""ambas_rules (E667, switch 'ambas_rules'): the Ambas (앰바스) rules of
research/strategy/rules/ambas-code-plan-20261213.md as bans and orders. Every path is gated on _guide['ambas_rules']
and an Ambas actor; teacher_patches calls the small hooks (guide tracks, openings, Gaia cap and track, round-1
Navigation 2, prune tile class, institute due round, power action order, knowledge academy) and wraps Policies.rank
with `scores_adjust`.

D items: D-1 R4-1/R4-2/R4-3 guide tracks navigation · terraforming · science · D-2 R3-2 the trading-station opening
1TS+6M joins OPENING_ONLY (1RL+1TS+2M stays out) · D-3 R4-4/R10-3 Gaia cap 3 (and Gaia counted as a guide track)
when (ㄱ) no free cheap planet (terraform 1 step or less) within range + one QIC, or (ㄴ) this round's, next round's
or round 6's tile scores a mine on Gaia; else cap 1 as before (bot's reading of "싼 행성").
A items: A-1 R3-1 Navigation 2 in round 1 on every plan (track_steps; ambas_nav2 stands down under the switch) ·
A-2 R5-2/R5-3/R5-4 standard tiles: 4 credits first at the first lab / academy, else big buildings power 4, 4 credits,
knowledge + credit, ore + QIC, 7 VP; ore + charge, charge 4, VP per Gaia mine last; knowledge per planet type first
from round 5 — order (tile_prefs stands down) and prune good (3, 6, 5, 4, 7) avoid (2, 10, 8) · A-4 R6-1/R6-3 the
institute leads the big upgrades from round 3 with the big-buildings power-4 tile, else round 4 (building_due) ·
A-5 R7-5b an advanced tile does not cover the power-4 tile when another cover is offered (ban) · A-6 R8-2 rounds
2-5: with one trading station left, no lab or institute upgrade (ban; bot's reading of "최소 1~2개" as 1) · A-7 R8-4
power actions 7 credits then 2 knowledge, round 2 the other way (order) · A-8 R2-4b/R10-3 knowledge academy only,
no academy in round 6 (ban).
Not coded: A-3 (R5-5..R5-9) the advanced tile preference order waits for a separate analysis (owner 12-13); cut_bad
(BAD_ADVANCED) is unchanged for Ambas (Q-cutbad-1).

Engine ids checked in gaia-engine/src/rules/engine.rs (12-13): power actions (apply_power_effect 10352) 4 = 7
credits, 5 = 2 knowledge; standard tiles 4 = ore + QIC (3126), 7 = 7 VP (3141), 9 = knowledge per planet type
(3151), 10 = charge-4 action (3260), 2/3/5/6/8 as PRUNE_TILE_TABLE's comment (8 = 3 VP per Gaia mine, 3405); the
plan's "번호 미확인" advanced tiles (A-3, not coded): 20 = 3 knowledge action, 21 = 3 ore action (3270-3277),
1 = 4 VP per trading station, 2 = 5 VP per federation token, 5 = ore per sector (3196-3216); 1 and 5 are cut_bad.
Round tile condition for Gaia: BuildMineOnGaia (game_state.rs RoundCondition; the only Gaia round scoring)."""
import json

NAME = 'ambas_rules'
FACTION = 'Ambas'
TRACKS = ('navigation', 'terraforming', 'science')
OPENINGS = ('1RL+4M', '1AC+2M', '1RL+5M', '1RL+6M', '1TS+6M')
GAIA_CAP_OPEN, GAIA_CAP = 3, 1
GAIA_SCORING = 'BuildMineOnGaia'
LAST_ROUND = 6
TRACK_STEPS = ((1, 'navigation', 2),)
CREDIT_TILE = 3                    # standard: 4 credits income
BIG_POWER_TILE = 6                 # standard: big buildings power 4
PLANET_TYPE_TILE, PLANET_TYPE_ROUND = 9, 5
PREFER_FIRST = (3, 6, 5, 4, 7)     # first lab / academy: 4 credits "반드시" (R5-2)
PREFER_STANDARD = (6, 3, 5, 4, 7)
AVOID_STANDARD = (2, 10, 8)
PRUNE_GOOD = (3, 6, 5, 4, 7)
PRUNE_AVOID = (2, 10, 8)
INSTITUTE_EARLY, INSTITUTE_LATE = 3, 4
TS_KEEP_FIRST, TS_KEEP_LAST, TS_KEEP = 2, 5, 1
POWER_ORDER = (4, 5)               # 7 credits, then 2 knowledge
POWER_ORDER_ROUND2 = (5, 4)
ACADEMY = 'Science'
# A-3 LEAD_ADVANCED (advanced tiles 11 · 10 · 6 · 22 above Navigation · 20 first, 9 by Gaia planets, 21 last) is not
# coded: it waits for a separate analysis (owner 12-13).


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


def _tiles(player):
    return set(player.get('tech_tiles') or ()) - set(player.get('covered_tech_tiles') or ())


def _kinds(player):
    return [_tp()._structure_kind(s) for s in player.get('structures', ())]


# ── hooks read by teacher_patches ─────────────────────────────────────────────────────────────────────────────────
def guide_tracks(player):
    return TRACKS


def openings():
    return OPENINGS


def track_steps(state, player):
    """A-1 (R3-1): unmet (track, level) round targets now."""
    levels = _levels(player)
    return [t for start, t, level in TRACK_STEPS if start <= (state.get('round') or 0) and levels.get(t, 0) < level]


def _cheap_in_reach(state, player):
    tp = _tp()
    from strategy_teacher import distance
    home = tp._home_type(player)
    coords = [s['hex'] for s in player.get('structures', ())]
    reach = tp._reach(player) + tp.QIC_RANGE
    return any(tp._free_planet(cell) and tp._cheap_planet(home, cell['planet'].get('planet_type'))
               and any(distance(h, c) <= reach for h in coords)
               for c, cell in (state.get('board') or {}).get('hexes', {}).items())


def gaia_open(state, player):
    """D-3: (ㄴ) this, next or the last round's tile scores a mine on Gaia, or (ㄱ) no cheap planet within range + QIC."""
    rnd = state.get('round') or 0
    tiles = state.get('round_tiles') or []
    picks = {r for r in (rnd, rnd + 1, LAST_ROUND) if 1 <= r <= len(tiles)}
    if any(isinstance(tiles[r - 1], dict) and tiles[r - 1].get('condition') == GAIA_SCORING for r in picks):
        return True
    return bool(player.get('structures')) and not _cheap_in_reach(state, player)


def gaia_cap(state, player):
    return GAIA_CAP_OPEN if gaia_open(state, player) else GAIA_CAP


def with_gaia(state, player, tracks):
    """D-3: Gaia joins the guide tracks below its open cap."""
    if 'gaia' in tracks or _levels(player).get('gaia', 0) >= GAIA_CAP_OPEN or not gaia_open(state, player):
        return tracks
    return (*tracks, 'gaia') if isinstance(tracks, tuple) else [*tracks, 'gaia']


def prune_good(state):
    good = PRUNE_GOOD
    if (state.get('round') or 0) >= PLANET_TYPE_ROUND:
        good = (*good, PLANET_TYPE_TILE)
    return good


def institute_due(player):
    """A-4 (R6-1): the institute from round 3 with the big-buildings power-4 tile, else round 4."""
    return 'PlanetaryInstitute', INSTITUTE_EARLY if BIG_POWER_TILE in _tiles(player) else INSTITUTE_LATE


def power_order(state):
    return POWER_ORDER_ROUND2 if (state.get('round') or 0) == 2 else POWER_ORDER


def academy_only(player):
    return ACADEMY


# ── A-2 R5-2/R5-3/R5-4: standard tile order ──────────────────────────────────────────────────────────────────────
def _first_building(player, action):
    """True when the action upgrades to the first ResearchLab or Academy."""
    building = _tp()._upgrade_target(action)
    return building in ('ResearchLab', 'Academy') and building not in _kinds(player)


def first_building_credit_tile(player, action, tile):
    """A-2 R5-2: the 4-credit tile at the first lab / academy (the prune keeps it at tier 0)."""
    return tile == CREDIT_TILE and _first_building(player, action)


def standard_tile_scores(snapshot, scores, player):
    import bescods_rules
    tp = _tp()
    state = snapshot['state']
    if not _acting(state):
        return scores
    late = (state.get('round') or 0) >= PLANET_TYPE_ROUND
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
        first = _first_building(player, cands[members[0]]['action'])
        prefer = PREFER_FIRST if first else PREFER_STANDARD
        if late and not first:
            prefer = (PLANET_TYPE_TILE, *prefer)
        changed = bescods_rules._order_variants(snapshot, changed, members, tiles, prefer, AVOID_STANDARD,
                                                'ambas_rules R5-2 R5-3 R5-4: standard tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


# ── A-5 R7-5b: the advanced tile does not cover the power-4 tile ─────────────────────────────────────────────────
def cover_scores(snapshot, scores):
    if not _acting(snapshot['state']):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    groups = {}
    for i in _live(scores):
        choice = act[i].get('tech_tile_choice')
        if isinstance(choice, dict) and 'covered_tile' in choice:
            key = json.dumps({**act[i], 'tech_tile_choice': {**choice, 'covered_tile': None}}, sort_keys=True)
            groups.setdefault(key, []).append(i)
    out = set()
    for members in groups.values():
        covering = {i for i in members if act[i]['tech_tile_choice']['covered_tile'] == BIG_POWER_TILE}
        if covering and len(covering) < len(members):
            out |= covering
    result = _tp()._block_out(scores, out, 'ambas_rules R7-5b: keep the big-buildings power-4 tile uncovered')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-6 R8-2: keep a trading station in rounds 2-5 ───────────────────────────────────────────────────────────────
def trading_station_scores(snapshot, scores, player):
    tp = _tp()
    state = snapshot['state']
    if not _acting(state) or not TS_KEEP_FIRST <= (state.get('round') or 0) <= TS_KEEP_LAST:
        return scores
    if _kinds(player).count('TradingStation') > TS_KEEP:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if tp._upgrade_target(act[i]) in ('ResearchLab', 'PlanetaryInstitute')}
    result = tp._block_out(scores, out, 'ambas_rules R8-2: the last trading station stays in rounds 2-5')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-8 R10-3: no academy in round 6 ─────────────────────────────────────────────────────────────────────────────
def academy_round6_scores(snapshot, scores):
    tp = _tp()
    state = snapshot['state']
    if not _acting(state) or (state.get('round') or 0) < LAST_ROUND:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if tp._upgrade_target(act[i]) == 'Academy'}
    result = tp._block_out(scores, out, 'ambas_rules R10-3: no academy in round 6')
    if result is not scores:
        _hit(snapshot)
    return result


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = academy_round6_scores(snapshot, scores)
    scores = trading_station_scores(snapshot, scores, player)
    scores = cover_scores(snapshot, scores)
    return standard_tile_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_ambas_rules', scores_adjust)
