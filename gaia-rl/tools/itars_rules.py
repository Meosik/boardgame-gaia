"""itars_rules (E668, switch 'itars_rules'): the Itars (아이타) rules of
research/strategy/rules/itars-code-plan-20261213.md as bans and orders. Every path is gated on _guide['itars_rules']
and an Itars actor; teacher_patches calls the small hooks (guide tracks, openings, Gaia cap, opening track steps,
the institute's Gaia-phase tile order next to itars_ability_order, cut_bad tile 9) and wraps Policies.rank with
`scores_adjust`.

D items: D-1 R3-7/R4-8a/R5-9 institute tile order (itars_ability_order stands down to `ability_order`): (ㄱ) on the
institute plan with Gaia 1+, rounds 1-3 lead the 3 VP per Gaia mine tile (8), then charge-4 (10) or 4 credits (3),
then the other income tiles, then the late tiles; (ㄴ) the Gaia-tile rivals are BalTaks only (Terrans no longer drop
8); (ㄷ) on the academy opening, the round-1 academy's standard tile 8 leads (order) · D-2 R4-1 guide tracks by plan:
institute ('gaia', 'science', 'economy', 'terraforming'), academy ('economy', 'science', 'gaia', 'terraforming') · D-3
R6-4 with the knowledge academy and Science at or below Economy, knowledge + credit (5) goes after the late tiles.
A items: A-1 R3-4a/R10-6/R10-7 one opening pair by condition (guide labels and the opening goals; covers
OPENING_NEEDS_KEEP_ORDER in this arm): a late (round 4-6) terraforming-step round tile or a big-building round tile
in rounds 3-4 -> academy ('1AC+1M', '1AC+2M'); a big-building round tile in rounds 5-6 -> institute ('1PI+2M',
'1PI+1M'); else institute when a round-1 Gaia formation is possible, academy when not · A-2 R4-7/R4-8 the academy
opening adds Gaia 1 from round 2 (until the institute; then its own Gaia-1 entry applies) · A-3 R4-8b Gaia cap 1 with
a BalTaks opponent · A-4 R4-6a no paid research (ResearchAdvance) on a track whose column standard tile we do not hold
(ban) · A-6 R6-3 after 4 uses of the institute's tile ability, FinishGaiaDecision leads a 5th (order) · A-7 R8-1a
with Gaia 1+ and a free former, rounds 1-5: no burn leaving fewer bowl tokens than the next formation + 2 (ban) ·
A-8 E817 with the institute, rounds 1-5, best move Pass: burn up to a multiple of 4 Gaia-area tokens when bowl II holds 2 per token (order).
cut_bad (Q-cutbad-1, open-questions.md: "아이타 9" released without a condition): advanced tile 9 (2 VP per Gaia planet)
is not cut for Itars under the switch; the other cut_bad tiles stay cut.
Not coded: A-5 (R5-4/R5-5/R5-6) the advanced tile preference order (LEAD_ADVANCED) waits for a separate analysis
(owner 12-13).

Bot's readings: the plan form is the academy one while an academy stands without the institute, else the institute
one (D-1 (ㄱ), D-2; before any big building the institute one, as FACTION_TRACKS leads Gaia). "1R 가이아포밍이 되면"
(A-1) = a free Transdim planet within range of our buildings and 2+ bowl tokens left after a Gaia-1 formation (6).
A-2 keeps Economy 2 in round 1 (R3-4b/R4-4, B items) and adds Gaia 1 from round 2. A-4: every standard tile is
taken as still on the board (one copy each player); exempt are the advance track_step_targets leads now (the
opening's Gaia 1 / Economy 2) and an advance to level 4+ with a green federation token (the level-5 / advanced tile
race opens at once); also exempt is Terraforming 1 in round 1 before any academy or institute stands (its 2 ore pays
the opening building; owner 2026-12-16). A-6 uses = tiles held (standard incl. covered + advanced) minus labs and academies. A-7 counts
bowls 1-3; round 6 is free (no formation completes after it, FORM_TOKENS).

Engine ids checked in gaia-engine/src (12-13): round tiles (game_state.rs RoundTile::from_id 1295) 2 =
TerraformingStep 2 VP, 6 = UpgradeLargeBuilding 5 VP (the institute or an academy); Gaia formation cost by level
GAIA_POWER_COST (engine.rs 136) = teacher_patches.FORM_TOKENS_COST; standard tiles 3 four credits, 5 knowledge +
credit, 8 3 VP per Gaia mine (3405), 10 charge-4 action (3260); advanced 9 = 2 VP per Gaia planet (3199);
FinishGaiaDecision / ItarsGaiaTechChoice rules/actions.rs 223-234."""
NAME = 'itars_rules'
FACTION = 'Itars'
COUNCIL_TRACKS = ('gaia', 'science', 'economy', 'terraforming')
ACADEMY_TRACKS = ('economy', 'science', 'gaia', 'terraforming')
COUNCIL_OPENINGS = ('1PI+2M', '1PI+1M')
ACADEMY_OPENINGS = ('1AC+1M', '1AC+2M')
TERRA_SCORING, TERRA_ROUNDS = 'TerraformingStep', (4, 5, 6)          # round tile 2
BIG_SCORING, BIG_EARLY, BIG_LATE = 'UpgradeLargeBuilding', (3, 4), (5, 6)   # round tile 6
FORM_KEEP = 2                      # bowl tokens left after a formation (user 12-03 / 12-04)
COUNCIL_STEPS = ((1, 'gaia', 1),)                      # TRACK_BY_OPENING's institute entry
ACADEMY_STEPS = ((1, 'economy', 2), (2, 'gaia', 1))    # A-2: Economy 2 kept, Gaia 1 from round 2
GAIA_RIVALS = frozenset({'BalTaks'})                   # D-1 (ㄴ), A-3
GAIA_CAP_RIVAL = 1
GAIA_MINE_TILE = 8                 # standard: 3 VP per Gaia mine
SECOND_TILES = frozenset({10, 3})  # charge-4 action, 4 credits income
KNOWLEDGE_TILE = 5                 # standard: knowledge + credit income
ADVANCE_RACE_LEVEL = 4
ABILITY_USES = 4
BURN_LAST_ROUND = 5
GAIA_PLANET_TILE = 9               # advanced: 2 VP per Gaia planet (cut_bad release)
# A-5 LEAD_ADVANCED (institute plan 9 · 22 · 20 then 4 · 10 · 1; academy plan 9 · 4 · 10 · 1 then 22 · 20; 7 · 3 · 19
# last) is not coded: it waits for a separate analysis (owner 12-13).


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


def _phase(state, name):
    phase = state.get('phase')
    return isinstance(phase, (dict, str)) and name in phase


def _hit(snapshot):
    _tp().switch_hit(NAME, snapshot)


def _live(scores):
    from current_actions.conservation import blocked
    return [i for i, s in enumerate(scores) if not blocked(s)]


def _levels(player):
    return player.get('research_tracks') or {}


def _kinds(player):
    return [_tp()._structure_kind(s) for s in player.get('structures', ())]


def _bowls(player):
    power = (player.get('resources') or {}).get('power') or {}
    return sum(power.get(k) or 0 for k in ('bowl1', 'bowl2', 'bowl3'))


def academy_plan(player):
    """The academy plan: an academy stands and the institute does not (bot's reading)."""
    kinds = _kinds(player)
    return 'Academy' in kinds and 'PlanetaryInstitute' not in kinds


def knowledge_academy(player):
    return any(isinstance(s.get('kind'), dict) and s['kind'].get('Academy') == 'Science'
               for s in player.get('structures', ()))


# ── hooks read by teacher_patches ─────────────────────────────────────────────────────────────────────────────────
def guide_tracks(player):
    """D-2 (R4-1): guide tracks by plan."""
    return ACADEMY_TRACKS if academy_plan(player) else COUNCIL_TRACKS


def _round_scores(state, condition, rounds):
    tiles = state.get('round_tiles') or []
    return any(1 <= r <= len(tiles) and isinstance(tiles[r - 1], dict) and tiles[r - 1].get('condition') == condition
               for r in rounds)


def gaia_ok(state, player):
    """A-1 (ㄷ) "1R 가이아포밍이 되면": a free Transdim planet within range and 2+ bowl tokens after a Gaia-1 formation."""
    tp = _tp()
    from strategy_teacher import distance
    if _bowls(player) - tp.FORM_TOKENS_COST[1] < FORM_KEEP:
        return False
    coords = [s['hex'] for s in player.get('structures', ())]
    reach = tp._reach(player)
    return any(tp._free_planet(cell) and cell['planet'].get('planet_type') == 'Transdim'
               and any(distance(h, c) <= reach for h in coords)
               for c, cell in (state.get('board') or {}).get('hexes', {}).items())


def opening_side(state, player):
    """A-1: 'academy' or 'council' (R10-7 first, then R10-6, then R3-4)."""
    if _round_scores(state, TERRA_SCORING, TERRA_ROUNDS) or _round_scores(state, BIG_SCORING, BIG_EARLY):
        return 'academy'
    if _round_scores(state, BIG_SCORING, BIG_LATE):
        return 'council'
    return 'council' if gaia_ok(state, player) else 'academy'


def openings(snapshot):
    player = snapshot['state']['players'][snapshot['player']]
    return ACADEMY_OPENINGS if opening_side(snapshot['state'], player) == 'academy' else COUNCIL_OPENINGS


def filter_goals(snapshot, goals):
    """A-1: the other side's opening goals leave; all stay when none of the chosen side is proposed."""
    keep = openings(snapshot)
    other = set(COUNCIL_OPENINGS + ACADEMY_OPENINGS) - set(keep)
    kept = [g for g in goals if getattr(g, 'target', None) not in other]
    if not any(getattr(g, 'target', None) in keep for g in kept):
        return goals
    if len(kept) != len(goals):
        _hit(snapshot)
    return kept


def opening_steps(player):
    """A-2: the track steps of the opening built (None before a big building)."""
    kinds = _kinds(player)
    if 'PlanetaryInstitute' in kinds:
        return COUNCIL_STEPS
    if 'Academy' in kinds:
        return ACADEMY_STEPS
    return None


def gaia_rival(state, player):
    if _tp()._guide.get('solo_view'):                               # E689: no other seat is read
        return False
    return any(p.get('faction') in GAIA_RIVALS for p in state.get('players', ()))


def gaia_cap(state, player, caps):
    """A-3 (R4-8b): Gaia cap 1 with a BalTaks opponent."""
    if not gaia_rival(state, player):
        return caps
    return {**caps, 'gaia': min(caps.get('gaia', 5), GAIA_CAP_RIVAL)}


def gaia_tile(state, player):
    """_itars_gaia_tile with BalTaks as the only Gaia rival (D-1 (ㄴ))."""
    if any(isinstance(t, dict) and t.get('condition') == 'MostGaiaPlanets' for t in state.get('final_scoring_tiles') or ()):
        return True
    return _levels(player).get('gaia', 0) >= 1 and not gaia_rival(state, player)


def ability_order(state, player):
    """D-1 / D-3: tile groups (frozensets, best first) for the institute's Gaia-phase tile (as itars_ability_order)."""
    tp = _tp()
    late = [frozenset({t}) for t in ((6, 8, 4, 10, 7) if gaia_tile(state, player) else (6, 4, 10, 7))]
    if state['round'] + 1 > tp.ITARS_INCOME_ROUNDS:
        return late
    levels = _levels(player)
    tail = []
    if levels.get('science', 0) > levels.get('economy', 0):
        income = [{5}, {2, 3}]
    else:
        income = [{3}, {2}, {5}] if tp._credits_short_next(state, player) else [{2, 3}, {5}]
        if knowledge_academy(player):                                   # D-3 (R6-4)
            income = [g for g in income if g != {KNOWLEDGE_TILE}]
            tail = [frozenset({KNOWLEDGE_TILE})]
    if not academy_plan(player) and levels.get('gaia', 0) >= 1:          # D-1 (ㄱ)
        income = [{GAIA_MINE_TILE}, set(SECOND_TILES)] + [g - SECOND_TILES for g in income if g - SECOND_TILES]
    return [*map(frozenset, income), *late, *tail]


def release_gaia_tile(state, player):
    """Q-cutbad-1: cut_bad does not cut advanced tile 9 for Itars (no condition in open-questions.md)."""
    return on(player)


# ── D-1 (ㄷ): the round-1 academy's tile 8 ────────────────────────────────────────────────────────────────────────
def academy_tile_scores(snapshot, scores, player):
    import bescods_rules
    tp = _tp()
    state = snapshot['state']
    if not _phase(state, 'ActionPhase') or (state.get('round') or 0) != 1 or 'PlanetaryInstitute' in _kinds(player):
        return scores
    cands = snapshot['candidates']
    groups, tiles = {}, {}
    for i in _live(scores):
        if tp._upgrade_target(cands[i]['action']) != 'Academy':
            continue
        found = tp._tile_choice(cands[i]['action'])
        if found is None:
            continue
        tiles[i] = found[1]
        groups.setdefault(found[0], []).append(i)
    changed = scores
    for members in groups.values():
        if len({tiles[i] for i in members}) >= 2:
            changed = bescods_rules._order_variants(snapshot, changed, members, tiles, (GAIA_MINE_TILE,), (),
                                                    'itars_rules R4-8a: round-1 academy tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


# ── A-4 R4-6a: no paid research below an untaken column tile ─────────────────────────────────────────────────────
def research_scores(snapshot, scores, player):
    tp = _tp()
    state = snapshot['state']
    if not _phase(state, 'ActionPhase'):
        return scores
    slots = (state.get('research_board') or {}).get('tech_tile_slots') or []
    held = set(player.get('tech_tiles') or ()) | set(player.get('covered_tech_tiles') or ())
    levels = _levels(player)
    leads = set(tp.track_step_targets(state, snapshot['player']))
    act = [c['action'] for c in snapshot['candidates']]
    kinds = _kinds(player)
    opening = (state.get('round') == 1 and 'Academy' not in kinds and 'PlanetaryInstitute' not in kinds
               and levels.get('terraforming', 0) == 0)
    out = set()
    for i in _live(scores):
        track = act[i].get('track') if act[i].get('type') == 'ResearchAdvance' else None
        if track not in tp.TRACK_ORDER or track in leads:
            continue
        if track == 'Terraforming' and opening:
            continue  # owner 2026-12-16: Terraforming 1 (2 ore) pays the round-1 opening building
        index = tp.TRACK_ORDER.index(track)
        tile = slots[index] if index < len(slots) else None
        if tile is None or tile in held:
            continue
        if levels.get(tp.TRACK_KEYS[track], 0) + 1 >= ADVANCE_RACE_LEVEL and tp._green(player):
            continue
        out.add(i)
    result = tp._block_out(scores, out, 'itars_rules R4-6a: the column tile advances this track first')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-6 R6-3: a 5th institute tile only after FinishGaiaDecision ─────────────────────────────────────────────────
def ability_uses(player):
    # The exact counter comes from the engine (PlayerState.itars_ability_uses; E668, owner 12-13 "정확히 세").
    # Fallback for an engine build without the field: tile gains minus building gains (a lab 1, an academy 2).
    # Its known limit: a tile from the Rebellion ship's 3-QIC tech action is counted as an ability use.
    # The engine always serializes the field (also 0), so the fallback runs only on an old build (debate 1/1).
    if 'itars_ability_uses' in player:
        return player['itars_ability_uses']
    kinds = _kinds(player)
    tiles = len(player.get('tech_tiles') or ()) + len(player.get('advanced_tech_tiles') or ())
    return max(0, tiles - kinds.count('ResearchLab') - 2 * kinds.count('Academy'))


def ability_count_scores(snapshot, scores, player):
    import bescods_rules
    if not _phase(snapshot['state'], 'GaiaDecisionPending') or ability_uses(player) < ABILITY_USES:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    finish = [i for i in live if act[i].get('type') == 'FinishGaiaDecision']
    if not finish or not live:
        return scores
    best = bescods_rules._best(scores, live)
    if act[best].get('type') != 'ItarsGaiaTechChoice':
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, finish[0], best, 'itars_rules R6-3: no 5th institute tile unless sure')


# ── A-7 R8-1a: burns keep the next formation + 2 tokens ──────────────────────────────────────────────────────────
def burn_scores(snapshot, scores, player):
    tp = _tp()
    state = snapshot['state']
    gaia = _levels(player).get('gaia', 0)
    if not _phase(state, 'ActionPhase') or (state.get('round') or 0) > BURN_LAST_ROUND or gaia < 1 \
            or not tp._formers_free(player):
        return scores
    floor = tp.FORM_TOKENS_COST[min(gaia, len(tp.FORM_TOKENS_COST) - 1)] + FORM_KEEP
    tokens = _bowls(player)
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if tp._free_kind(act[i], 'BurnPower') and tokens - act[i].get('count', 1) < floor}
    result = tp._block_out(scores, out, 'itars_rules R8-1a: the bowls keep the next formation + 2 tokens')
    if result is not scores:
        _hit(snapshot)
    return result


def gaia_fill_scores(snapshot, scores, player):
    """A-8 E817: before a pass, burn to bring the Gaia area to a multiple of 4 (institute tile at the Gaia phase)."""
    tp = _tp()
    state = snapshot['state']
    if not _phase(state, 'ActionPhase') or not 1 <= (state.get('round') or 0) <= BURN_LAST_ROUND \
            or 'PlanetaryInstitute' not in _kinds(player) or ability_uses(player) >= ABILITY_USES:
        return scores
    power = (player.get('resources') or {}).get('power') or {}
    need = (-(power.get('gaia_forming') or 0)) % 4
    if need == 0 or (power.get('bowl2') or 0) < 2 * need:
        return scores
    import bescods_rules
    live = _live(scores)
    if not live:
        return scores
    best = bescods_rules._best(scores, live)
    act = [c['action'] for c in snapshot['candidates']]
    if act[best].get('type') != 'Pass':
        return scores
    burns = [i for i in range(len(act)) if tp._free_kind(act[i], 'BurnPower') and act[i].get('count', 1) <= need]
    if not burns:
        return scores
    i = max(burns, key=lambda j: act[j].get('count', 1))
    lifted = list(scores)
    lifted[i] = (scores[best][0] + 1e-6, 'itars_rules E817: burn to fill the Gaia area to 4 before passing (institute tile)',
                 *scores[i][2:])
    _hit(snapshot)
    return lifted


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = research_scores(snapshot, scores, player)
    scores = burn_scores(snapshot, scores, player)
    scores = gaia_fill_scores(snapshot, scores, player)
    scores = ability_count_scores(snapshot, scores, player)
    return academy_tile_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_itars_rules', scores_adjust)
