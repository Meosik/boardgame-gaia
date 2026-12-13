"""taklons_rules (E671, switch 'taklons_rules'): the Taklons (타클론) rules of
research/strategy/rules/taklons-code-plan-20261213.md as bans and orders. Every path is gated on _guide['taklons_rules']
and a Taklons actor; teacher_patches calls the small hooks (round targets in track_step_targets and _plan_tracks, guide
tracks in _faction_tracks and prune_tracks, the start-booster first pick, the charge-4 tile under Gaia through
_nevlas_gaia_ok) next to the existing Taklons code (TRACK_STEPS, FACTION_TRACKS, TILE_PREFS, PRUNE_TILE_TABLE,
RESOLVED_OPENINGS, POWER_PREFS, MJ_TRACK_CAPS, BAD_ADVANCED - all left as they are) and wraps Policies.rank with
`scores_adjust`.

D items: D-1 R4-1/R5-1 guide tracks economy / science / terraforming (FACTION_TRACKS keeps navigation / economy /
science; prune_tracks then keeps Economy and Science, so the charge-4 tile under Science is no longer pruned) ·
D-2 R5-2a the charge-4 tile under Gaia is allowed when a Gaia-1 former can be thrown in rounds 1-2 (an empty Transdim
planet in range, 2+ tokens left after the forming): nevlas_rules.charge4_under_gaia_ok, the same condition as Nevlas.
A items: A-1 R2-1/R2-2 start boosters power 4 + big buildings (4) and 1 knowledge + research lab (1) first; pass
boosters: 4 credits + Gaia (11) / ore + trading station (7) / ore + mine (3) behind, terraforming + 2 credits (12) /
ore + 2 tokens (2) in the middle · A-2 R3-3/R5-5 round targets Science 3 (round 1), Economy 2 (round 2); Economy 2
first, then Science 3 when the charge-4 tile (10) sits under Economy or the 3 VP per mine advanced tile (4) is on
Economy (the Economy cap 2 stays) · A-5 R3-5/R6-1a/R6-2/R6-3/R8-6b no institute upgrade in rounds 1-3 except (ㄱ) the
round scores big buildings, (ㄴ) the big-building booster (4) is held, (ㄷ) a Gaia plan (Gaia 1+ or an idle former),
(ㄹ) the next federation lacks tokens (_fed_refill_short); with a MostSatellites final tile the institute leads the
big-building upgrades from round 5 · A-6 R8-1a/R8-1b before the institute: with no Gaia plan no burn that leaves fewer
than 3 bowl tokens (brainstone included), with a Gaia plan no burn, except a burn that makes the 3-knowledge power action (cost 7, bowl 3) affordable while
knowledge < 4 <= knowledge + 3 · A-4 R8-4 when a Pass leads: with knowledge 1-3 the live 3-knowledge power action (id 1)
goes first if a research step (track < 5, under its cap) would then be affordable; with 4+ knowledge the best live
ResearchAdvance goes first · A-1 R2-1 the range booster (8) is the second start-booster choice: booster_pref adds +10
(RANGE_BOOSTER_BONUS) when a target only the range +3 reaches exists (_range_booster_target).
Not coded: A-3 R5-4 the advanced tile preference order (waits for a separate analysis, owner 12-13); cut_bad
(BAD_ADVANCED) is unchanged for Taklons (Q-cutbad-1).

Bot's readings: "가이아 계획" = Gaia track 1+ or an idle Gaia former; "의회 뒤" = a PlanetaryInstitute among our
structures; the council ban is rounds 1-3 only (4R on is the search's); "이번 라운드 점수가 큰 건물" = the round tile of
the current round is UpgradeLargeBuilding; A-6's floor 3 counts the bowls and the brainstone (_bowl_tokens).

Engine ids: standard tile 10 = charge-4 action, 6 = big-buildings power 4; advanced tile 4 = 3 VP per mine built; booster
4 = power 4 + big buildings (BIG_BUILDING_BOOSTER), 1 = 1 knowledge + research lab 3 VP; final scoring condition
'MostSatellites' (game_state.rs FinalScoringCondition)."""
NAME = 'taklons_rules'
FACTION = 'Taklons'
GUIDE_TRACKS = ('economy', 'science', 'terraforming')            # D-1
FIRST_BOOSTERS = (4, 1)                                          # A-1
BACK_PASS_BOOSTERS, MIDDLE_PASS_BOOSTERS = (11, 7, 3), (12, 2)   # A-1 (order only)
SCIENCE_FIRST_STEPS = ((1, 'science', 3), (2, 'economy', 2))     # A-2 default
ECONOMY_FIRST_STEPS = ((1, 'economy', 2), (2, 'science', 3))     # A-2 with 10 under Economy or advanced 4 on Economy
CHARGE4_TILE, MINE_ADVANCED = 10, 4
BIG_BOOSTER = 4
COUNCIL_LAST_ROUND = 3                                           # A-5
SATELLITE_FINAL, SATELLITE_ROUND = 'MostSatellites', 5           # A-5
BURN_FLOOR = 3                                                   # A-6
KNOWLEDGE_ACTION, KNOWLEDGE_ACTION_GAIN = 1, 3                   # A-4 power action 1 = 3 knowledge (POWER_ACTION_KNOWLEDGE)
KNOWLEDGE_ACTION_COST = 7                                        # engine power_action_cost(1) = 7
RESEARCH_COST = 4                                                # knowledge per research step
RESEARCH_TRACKS = ('terraforming', 'navigation', 'ai', 'gaia', 'economy', 'science')
RANGE_BOOSTER_BONUS = 10.0                                       # A-1: 8 = 9.0 + 1 target + 10 clears 9.4 + pass-count terms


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


def _institute(player):
    return any(_tp()._structure_kind(s) == 'PlanetaryInstitute' for s in player.get('structures', ()))


def gaia_plan(player):
    """Gaia track 1+ or an idle Gaia former (bot's reading of R6-3)."""
    if _levels(player).get('gaia', 0) >= 1:
        return True
    res = player.get('resources') or {}
    idle = (player.get('gaiaformers_total', 0) - player.get('gaiaformers_deployed', 0)
            - player.get('gaiaformers_in_gaia_area', 0) - res.get('spent_gaia_formers', 0))
    return idle > 0


# ── hooks read by teacher_patches ─────────────────────────────────────────────────────────────────────────────────
def guide_tracks(player):
    """D-1 (R4-1/R5-1): Economy, Science, Terraforming."""
    return GUIDE_TRACKS


def first_boosters(player):
    """A-1 (R2-1/R2-2): the power 4 + big buildings booster and the 1 knowledge + lab booster."""
    return FIRST_BOOSTERS


def _column(state, key, track):
    tp = _tp()
    seq = (state.get('research_board') or {}).get(key) or []
    slot = tp.TRACK_ORDER.index(track)
    return seq[slot] if len(seq) > slot else None


def economy_first(state):
    """A-2 (R5-5): the charge-4 tile under Economy, or the 3 VP per mine advanced tile on Economy."""
    return _column(state, 'tech_tile_slots', 'Economy') == CHARGE4_TILE \
        or _column(state, 'advanced_tech_tiles', 'Economy') == MINE_ADVANCED


def track_steps(state, actor):
    """A-2: unmet (track, level) round targets now, in order."""
    levels, rnd = _levels(state['players'][actor]), state.get('round') or 0
    steps = ECONOMY_FIRST_STEPS if economy_first(state) else SCIENCE_FIRST_STEPS
    return [(t, level) for start, t, level in steps if start <= rnd and levels.get(t, 0) < level]


def charge4_under_gaia_ok(state, actor):
    """D-2 (R5-2a): the Nevlas condition (rounds 1-2, Gaia 0, a free Transdim planet in range, 2+ tokens after)."""
    import nevlas_rules
    return nevlas_rules.charge4_under_gaia_ok(state, actor)


# ── A-1 R2-2: pass boosters ───────────────────────────────────────────────────────────────────────────────────────
def _pass_tier(booster):
    return 2 if booster in BACK_PASS_BOOSTERS else 1 if booster in MIDDLE_PASS_BOOSTERS else 0


def pass_scores(snapshot, scores):
    import bescods_rules
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    passes = [i for i in _live(scores) if act[i].get('type') == 'Pass']
    if len(passes) < 2:
        return scores
    best = bescods_rules._best(scores, passes)
    low = min(_pass_tier(act[i].get('booster_id')) for i in passes)
    if _pass_tier(act[best].get('booster_id')) <= low:
        return scores
    lead = [i for i in passes if _pass_tier(act[i].get('booster_id')) == low]
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best,
                                  'taklons_rules R2-2: pass booster order (credits/Gaia, trading station, mine behind)')


# ── A-5 R3-5/R6-1a/R6-2/R6-3/R8-6b: council ───────────────────────────────────────────────────────────────────────
def council_open(state, player):
    """Exceptions (ㄱ)-(ㄹ) to the rounds 1-3 institute ban."""
    tp = _tp()
    return tp._round_condition(state) == tp.BIG_BUILDING_ROUND or player.get('booster') == BIG_BOOSTER \
        or gaia_plan(player) or bool(tp._fed_refill_short(state, player))


def _satellite_final(state):
    return any(isinstance(t, dict) and t.get('condition') == SATELLITE_FINAL
               for t in state.get('final_scoring_tiles') or ())


def council_scores(snapshot, scores, player):
    tp = _tp()
    state = snapshot['state']
    if not _acting(state) or _institute(player):
        return scores
    rnd = state.get('round') or 0
    act = [c['action'] for c in snapshot['candidates']]
    target = {i: tp._upgrade_target(act[i]) for i in _live(scores)}
    if rnd <= COUNCIL_LAST_ROUND:
        if council_open(state, player):
            return scores
        out = {i for i, t in target.items() if t == 'PlanetaryInstitute'}
        result = tp._block_out(scores, out, 'taklons_rules R3-5 R6-2: no institute in rounds 1-3 without an exception')
        if result is not scores:
            _hit(snapshot)
        return result
    if rnd >= SATELLITE_ROUND and _satellite_final(state):          # R6-2: the institute leads from round 5
        big = [i for i, t in target.items() if t in tp.BIG_BUILDINGS]
        lead = [i for i in big if target[i] == 'PlanetaryInstitute']
        if lead and len(big) >= 2:
            best = max(big, key=lambda i: (scores[i][0], -i))
            if best not in lead:
                import bescods_rules
                _hit(snapshot)
                return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best,
                                              'taklons_rules R6-2: institute first with a satellites final tile')
    return scores


# ── A-6 R8-1a/R8-1b: burns before the institute ───────────────────────────────────────────────────────────────────
def burn_scores(snapshot, scores, player):
    tp = _tp()
    state = snapshot['state']
    if not _acting(state) or _institute(player):
        return scores
    plan = gaia_plan(player)
    held = tp._bowl_tokens(player)
    act = [c['action'] for c in snapshot['candidates']]
    bowl3 = ((player.get('resources') or {}).get('power') or {}).get('bowl3', 0)

    def action_burn(a):      # A-6 exception: the burn makes the 3-knowledge power action affordable (bowl 3 = 7)
        return _knowledge_short(player) and bowl3 < KNOWLEDGE_ACTION_COST <= bowl3 + a.get('count', 1)
    out = {i for i in _live(scores) if tp._free_kind(act[i], 'BurnPower')
           and (plan or held - act[i].get('count', 1) < BURN_FLOOR)
           and not (plan and action_burn(act[i]))}
    result = tp._block_out(scores, out, 'taklons_rules R8-1: burns before the institute keep 3 tokens, none with a Gaia plan')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-4 R8-4: the round-end 3-knowledge power action ──────────────────────────────────────────────────────────────
def _knowledge(player):
    return (player.get('resources') or {}).get('knowledge', 0)


def _knowledge_short(player):
    """Fewer than 4 knowledge, but 4+ after the 3-knowledge power action."""
    k = _knowledge(player)
    return k < RESEARCH_COST <= k + KNOWLEDGE_ACTION_GAIN


def _step_open(state, player):
    """A research track below 5 and not at its cap."""
    caps, levels = _tp()._track_caps(player, state=state), _levels(player)
    return any(levels.get(t, 0) < min(caps.get(t, 5), 5) for t in RESEARCH_TRACKS)


def research_scores(snapshot, scores, player):
    import bescods_rules
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    live = _live(scores)
    if not live:
        return scores
    best = bescods_rules._best(scores, live)
    if act[best].get('type') != 'Pass':
        return scores
    if _knowledge_short(player):
        power = [i for i in live if act[i].get('type') == 'PowerAction' and act[i].get('id') == KNOWLEDGE_ACTION]
        if power and _step_open(state, player):
            _hit(snapshot)
            return bescods_rules._swap_to(scores, bescods_rules._best(scores, power), best,
                                          'taklons_rules R8-4: 3 knowledge before the pass opens a research step')
    elif _knowledge(player) >= RESEARCH_COST:
        steps = [i for i in live if act[i].get('type') == 'ResearchAdvance']
        if steps:
            _hit(snapshot)
            return bescods_rules._swap_to(scores, bescods_rules._best(scores, steps), best,
                                          'taklons_rules R8-4: the research step before the pass')
    return scores


# ── A-1 R2-1: the range booster second ────────────────────────────────────────────────────────────────────────────
def booster_pref(snapshot, player, booster, pref):
    """The range booster (8) leads the other non-first boosters when a target only it reaches exists (the bonus
    exceeds BOOSTER_CHARGES 9.4 at most plus the pass-count terms)."""
    tp = _tp()
    if booster != tp.RANGE_BOOSTER:
        return pref
    state = snapshot['state']
    if not tp._range_booster_target(state, player, tp._gaia_one_in_round_one(state, player)):
        return pref
    return pref + RANGE_BOOSTER_BONUS


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = council_scores(snapshot, scores, player)
    scores = burn_scores(snapshot, scores, player)
    scores = research_scores(snapshot, scores, player)
    return pass_scores(snapshot, scores)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_taklons_rules', scores_adjust)
