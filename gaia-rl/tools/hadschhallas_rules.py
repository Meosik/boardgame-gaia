"""hadschhallas_rules (E660, switch 'hadschhallas_rules'): the HadschHallas (하드쉬 할라) rules of
research/strategy/rules/hadschhallas-code-plan-20261213.md as bans and orders. Every path is gated on
_guide['hadschhallas_rules'] and a HadschHallas actor; teacher_patches calls the small hooks (guide tracks, niche
tracks, track targets, first booster, academy kind, token replay round, balance skip) and wraps Policies.rank with
`scores_adjust`.

D items: R4-2 guide tracks economy · navigation · terraforming (not science) · R4-3 Gaia 2 before Economy 2 in rounds
1-2 only with no Gaia faction among the rivals and a free Transdim planet in reach, else no Gaia research while Gaia
is 0, and no Gaia-mine VP standard tile as the first tile; niche_tracks without Gaia · R7-2/R7-3 token replay from
round 5 (owner 2026-12-13 「5R 좋네」) · R8-1/R8-2 the 2-ore balance lift stays on until the institute stands.
A items: R2-1 setup booster ore + knowledge · R6-1 knowledge academy only · R6-2 a mine before a trading-station
upgrade outside the trading-station round · R5-3/R5-4/R5-6/R5-7/R5-9 advanced tile order."""
import json

NAME = 'hadschhallas_rules'
FACTION = 'HadschHallas'
TRACKS = ('economy', 'navigation', 'terraforming')
NICHE = ('Terraforming', 'ArtificialIntelligence')
GAIA_LAST_ROUND = 2
GAIA_TARGET = 2
GAIA_MINE_TILE = 8                 # standard: VP per Gaia mine (engine id 8)
SETUP_BOOSTER = 13                 # ore + knowledge (same as bescods_rules R2-1)
REPLAY_FROM_ROUND = 5
ACADEMY = 'Science'
LEAD_ADVANCED = (21, 20, 4, 22)    # 3-ore action, 3-knowledge action, 3 VP per mine built, 5 credits + QIC action
AVOID_ADVANCED = (3, 7)            # 3 VP per trading-station upgrade, 3 VP per research lab at pass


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


def _best(scores, indices):
    return max(indices, key=lambda i: (scores[i][0], -i))


def _swap_to(scores, mine, top, why):
    lifted = list(scores)
    _tp()._swap(lifted, list(scores), mine, top, why)
    return lifted


def _institute(player):
    return any(_tp()._structure_kind(s) == 'PlanetaryInstitute' for s in player.get('structures', ()))


# ── hooks read by teacher_patches ─────────────────────────────────────────────────────────────────────────────────
def guide_tracks(player):
    return TRACKS


def niche_tracks(player):
    return NICHE


def first_boosters(player):
    return (SETUP_BOOSTER,)


def academy_only(player):
    return ACADEMY


def replay_allowed(state):
    return (state.get('round') or 0) >= REPLAY_FROM_ROUND


def balance_skip(player):
    """BALANCE_SKIP for HadschHallas: no 2-ore lift only once the institute stands (R8-1/R8-2)."""
    return frozenset({'ore'}) if _institute(player) else frozenset()


def gaia_ok(state, actor):
    """R4-3 condition (bot's reading): no Gaia faction among the rivals and a free Transdim planet within reach."""
    tp = _tp()
    from strategy_teacher import distance
    if not tp._guide.get('solo_view') and any(      # E689: no other seat is read
            p['faction'] in tp.GAIA_FACTIONS for i, p in enumerate(state['players']) if i != actor):
        return False
    player = state['players'][actor]
    coords = [s['hex'] for s in player.get('structures', ())]
    reach = tp._reach(player)
    for c, cell in (state.get('board') or {}).get('hexes', {}).items():
        if tp._free_planet(cell) and cell['planet'].get('planet_type') == 'Transdim' \
                and any(distance(h, c) <= reach for h in coords):
            return True
    return False


def track_targets(state, actor):
    """Gaia 2 first in rounds 1-2 when gaia_ok, as an engine track name list; None: the usual targets apply."""
    player = state['players'][actor]
    levels = player.get('research_tracks') or {}
    if (state.get('round') or 0) <= GAIA_LAST_ROUND and levels.get('gaia', 0) < GAIA_TARGET and gaia_ok(state, actor):
        return ['GaiaProject']
    return None


# ── R4-3: no Gaia research outside the condition; no Gaia-mine tile first ────────────────────────────────────────
def _variant_track(state, choice):
    import bescods_rules
    return bescods_rules._variant_track(state, choice)


def gaia_ban_scores(snapshot, scores, player):
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = set(_live(scores))
    out = set()
    no_gaia = (player.get('research_tracks') or {}).get('gaia', 0) == 0 and not gaia_ok(state, snapshot['player'])
    if no_gaia:
        out |= {i for i in live if act[i].get('type') == 'ResearchAdvance' and act[i].get('track') == 'GaiaProject'}
    first_tile = not (player.get('tech_tiles') or ())
    groups = {}
    for i in live:
        choice = act[i].get('tech_tile_choice')
        if isinstance(choice, dict) and choice.get('kind') in ('Standard', 'Advanced'):
            groups.setdefault(json.dumps({**act[i], 'tech_tile_choice': None}, sort_keys=True), []).append(i)
    for group in groups.values():
        def bad(i):
            choice = act[i]['tech_tile_choice']
            if no_gaia and _variant_track(state, choice) == 'GaiaProject':
                return True
            return first_tile and choice.get('kind') == 'Standard' and choice.get('tile') == GAIA_MINE_TILE
        banned = {i for i in group if bad(i)}
        if banned and len(banned) < len(group):
            out |= banned
    if not out:
        return scores
    result = _tp()._block_out(scores, out, 'hadschhallas_rules R4-3: no Gaia outside the condition, no Gaia-mine tile first')
    if result is not scores:
        _hit(snapshot)
    return result


# ── R6-2: a mine before a trading-station upgrade outside the trading-station round ───────────────────────────────
def mine_first_scores(snapshot, scores):
    tp = _tp()
    state = snapshot['state']
    if not _acting(state) or tp._round_condition(state) == 'UpgradeTradingStation':
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    if not live:
        return scores
    best = _best(scores, live)
    if tp._upgrade_target(act[best]) != 'TradingStation':
        return scores
    mines = [i for i in live if act[i].get('type') == 'Build' and act[i].get('coord') is not None]
    if not mines:
        return scores
    _hit(snapshot)
    return _swap_to(scores, _best(scores, mines), best, 'hadschhallas_rules R6-2: a mine before a trading station')


# ── R5-3, R5-4, R5-6, R5-7, R5-9: advanced tiles ──────────────────────────────────────────────────────────────────
def advanced_tile_scores(snapshot, scores):
    import bescods_rules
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
        tile = bescods_rules._advanced_tile(state, choice)
        if tile is None:
            continue
        tiles[i] = tile
        groups.setdefault(json.dumps({**action, 'tech_tile_choice': None}, sort_keys=True), []).append(i)
    changed = scores
    for members in groups.values():
        if len({tiles[i] for i in members}) < 2:
            continue
        changed = bescods_rules._order_variants(snapshot, changed, members, tiles, LEAD_ADVANCED, AVOID_ADVANCED,
                                                'hadschhallas_rules R5-3..R5-9: advanced tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = gaia_ban_scores(snapshot, scores, player)
    scores = mine_first_scores(snapshot, scores)
    return advanced_tile_scores(snapshot, scores)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_hadschhallas_rules', scores_adjust)
