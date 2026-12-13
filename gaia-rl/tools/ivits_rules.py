"""ivits_rules (E674, switch 'ivits_rules'): the Ivits (하이브) rules of
research/strategy/rules/ivits-code-plan-20261213.md as bans and orders. Every path is gated on _guide['ivits_rules']
and an Ivits actor; teacher_patches calls the small hooks (round-1 opening order in _guide_opening_labels, the guide
tracks in _faction_tracks, _plan_tracks and prune_tracks, the track caps in _track_caps and prune_tracks, the round
steps in track_step_targets and _plan_tracks, the tile preference in tile_prefs_scores and _tile_class) next to the
existing Ivits code (UIQOO_OPENINGS, FACTION_TRACKS, TRACK_CAPS, TRACK_STEPS, SCIENCE_WHEN, TILE_PREFS,
PRUNE_TILE_TABLE, BAD_ADVANCED - all left as they are) and wraps Policies.rank with `scores_adjust`.

D items: D-1 R4-1/R4-2/R4-3/R4-3x Navigation cap 0 (research and standard tiles on the Navigation column), and the
Navigation 2 the prune adds for every faction is not added (track_caps, prune_tracks; the range +1 tile 12 keeps its
rules) · D-2 R2-4/R2-5/R5-10 the standard tile preference 4, 3, 10, 2, 5, 9 and the prune table's good tiles
4, 3, 2, 5, 10, 6, 9 (TILE_PREFS, prune_tiles) · D-3 R3-3 the opening without a mine ('1PI+1RL') leaves the list
(openings) · D-4 R8-4 the Gaia cap 1 is lifted with no other Gaia faction and three free Transdim planets in reach
(gaia_cap).
A items: A-1 R3-2 no BurnPower in round 1 (burn_scores) · A-2 R4-5/R8-3/R8-7 the guide
tracks Science, Economy, AI until Science 5, then Terraforming, Economy, AI; Gaia in front from round 3 with Gaia 0
(guide_tracks) · A-3 R4-6 AI 1 in round 2, 2 in round 3, 3 in round 4 as round steps (track_steps) · A-5 R5-3/R5-4 the
lab to academy upgrade with the federation 3 VP advanced tile over Science leads from the end of round 2 with a
federation token (academy_fed_scores) · A-6 R5-9 the big-buildings power 4 standard tile behind as the first tile of
round 1, ahead with the second academy (standard_tile_scores).
Not coded: A-4 R5-5..R5-8 the advanced tile preference order (owner 12-13: not coded; cut_bad BAD_ADVANCED unchanged
for Ivits); A-2 (ㄹ) the track under a wanted advanced tile (it hangs on A-4); A-5 "another track's top tile with the lab
and academy builds" (no tile named); R5-3 first federation in rounds 1-2 (the search's).

Bot's readings: "첫 파워 행동" = the player's power_actions_this_round (engine count per player per round) is 0; a
state without the key (old engine build) keeps the burn ban for all of round 1; "2R 끝 또는 3R 첫 행동" =
round 2 once every rival has passed, or round 3 on; "중반" of A-2 (ㄷ) = round 3, one Gaia step (the plan cap stays 1);
the AI steps are order only (the first unmet of the three); "1R 첫 타일" = round 1 with no tech tile of ours yet;
"두 번째 아카데미" = an academy upgrade while an academy stands; D-4 the Gaia cap lifts with no other seat among
GAIA_FACTIONS and 3 free Transdim planets within the range plus one QIC (2) of our buildings.

Engine ids: standard tiles 3 = 4 credits income, 2 = ore + charge income, 4 = ore + QIC now, 5 = knowledge + credit
income, 6 = big buildings power 4, 9 = knowledge per planet type, 10 = charge-4 action, 12 = navigation +1; advanced
tile 11 = 3 VP per federation at pass; BurnPower free action."""
NAME = 'ivits_rules'
FACTION = 'Ivits'
OPENINGS = ('1PI+1RL+1M', '1PI+1RL+2M')                         # D-3
NAVIGATION_CAP = 0                                              # D-1
TILE_PREFS = {'prefer': (4, 3, 10, 2, 5, 9), 'avoid': ()}       # D-2
GOOD_TILES = (4, 3, 2, 5, 10, 6, 9)                             # D-2
GAIA_RIVAL_FREE_PLANETS = 3                                     # D-4
GAIA_TOP = 5                                                    # A-2 the Gaia track's last level (cap lifted)
GAIA_PLAN_FROM_ROUND = 3                                    # A-2 (ㄷ)
SCIENCE_TOP = 5                                                 # A-2
TRACKS_SCIENCE = ('science', 'economy', 'ai')                   # A-2 (ㄱ)
TRACKS_TOP = ('terraforming', 'economy', 'ai')                  # A-2 (ㄴ)
AI_STEPS = ((2, 'ai', 1), (3, 'ai', 2), (4, 'ai', 3))           # A-3 (round, track, level)
FED_TILE = 11                                                   # A-5 advanced: 3 VP per federation
FED_ROUND_ONE, FED_FROM_ROUND = 2, 3                            # A-5
BIG_POWER_TILE = 6                                              # A-6 standard: big buildings power 4
QIC_RANGE = 2                                                   # D-4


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
    return [_tp()._structure_kind(s) for s in player.get('structures', ())]


def _levels(player):
    return player.get('research_tracks') or {}


# ── D-3 R3-3: openings ────────────────────────────────────────────────────────────────────────────────────────────
def openings(snapshot):
    return OPENINGS


# ── D-2 R2-4/R2-5/R5-10: standard tiles ───────────────────────────────────────────────────────────────────────────
def prune_tiles(good, avoid):
    """The prune table's good tiles 4, 3, 2, 5, 10, 6, 9."""
    return set(good) | set(GOOD_TILES), set(avoid) - set(GOOD_TILES)


# ── D-4 R8-4: the Gaia cap by its condition ───────────────────────────────────────────────────────────────────────
def gaia_open(state, player):
    """No other Gaia faction at the table and three free Transdim planets within the range plus one QIC."""
    tp = _tp()
    from strategy_teacher import distance
    if not tp._guide.get('solo_view') and any(      # E689: no other seat is read
            p.get('faction') in tp.GAIA_FACTIONS for p in state['players'] if p.get('faction') != player.get('faction')):
        return False
    reach = tp._reach(player) + QIC_RANGE
    coords = [s['hex'] for s in player.get('structures', ())]
    near = [c for c, cell in (state.get('board') or {}).get('hexes', {}).items()
            if cell.get('planet') and tp._free_planet(cell) and cell['planet'].get('planet_type') == 'Transdim'
            and any(distance(h, c) <= reach for h in coords)]
    return len(near) >= GAIA_RIVAL_FREE_PLANETS


def track_caps(state, player, caps):
    """D-1 Navigation 0; D-4 the Gaia cap lifted when gaia_open (no state: the cap stays)."""
    caps = dict(caps)
    caps['navigation'] = NAVIGATION_CAP
    if state is not None and gaia_open(state, player):
        caps.pop('gaia', None)
    return caps


# ── A-2 R4-5/R8-3/R8-7: guide tracks ──────────────────────────────────────────────────────────────────────────────
def guide_tracks(player, state=None):
    """Science, Economy, AI until Science 5, then Terraforming, Economy, AI; Gaia in front from round 3 with Gaia 0,
    or while the Gaia level is below the track top when gaia_open lifted the cap (needs the state; without it the
    Gaia entry is left out)."""
    levels = _levels(player)
    tracks = TRACKS_SCIENCE if levels.get('science', 0) < SCIENCE_TOP else TRACKS_TOP
    if state is not None and (state.get('round') or 0) >= GAIA_PLAN_FROM_ROUND:
        gaia = levels.get('gaia', 0)
        if gaia == 0 or (gaia < GAIA_TOP and gaia_open(state, player)):
            return ('gaia', *tracks)
    return tracks


# ── A-3 R4-6: AI one step a round in rounds 2-4 ───────────────────────────────────────────────────────────────────
def track_steps(state, player, steps):
    """`steps` ([(track, level)]) with the first unmet AI round step added (order only)."""
    levels = _levels(player)
    rnd = state.get('round') or 0
    ai = next(((t, level) for start, t, level in AI_STEPS if start <= rnd and levels.get(t, 0) < level), None)
    if ai is None or any(t == ai[0] for t, _ in steps):
        return list(steps)
    return [*steps, ai]


def target_steps(state, player, steps):
    """The same for the (start, track, level) round targets of track_step_targets."""
    levels = _levels(player)
    rnd = state.get('round') or 0
    if any(t == 'ai' for _, t, _ in steps):
        return steps
    ai = next(((start, t, level) for start, t, level in AI_STEPS if start <= rnd and levels.get(t, 0) < level), None)
    return [*steps, ai] if ai else steps


# ── A-1 R3-2: no burn in round 1 before the first power action ────────────────────────────────────────────────────
def burn_scores(snapshot, scores):
    tp = _tp()
    state = snapshot['state']
    if not _acting(state) or (state.get('round') or 0) != 1:
        return scores
    me = state['players'][snapshot['player']] if snapshot.get('player') is not None else {}
    if me.get('power_actions_this_round', 0) != 0:      # the key missing (old engine build): banned all of round 1
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if tp._free_kind(act[i], 'BurnPower')}
    result = tp._block_out(scores, out, 'ivits_rules R3-2: no burn in round 1 before the first power action')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-6 R5-9: the power-4 tile ────────────────────────────────────────────────────────────────────────────────────
def standard_tile_scores(snapshot, scores, player):
    import bescods_rules
    tp = _tp()
    state = snapshot['state']
    if not _acting(state):
        return scores
    first = (state.get('round') or 0) == 1 and not player.get('tech_tiles')
    academy_stands = 'Academy' in _kinds(player)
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
        second = academy_stands and tp._upgrade_target(cands[members[0]]['action']) == 'Academy'
        if second:
            prefer, avoid = (BIG_POWER_TILE,), ()
        elif first:
            prefer, avoid = (), (BIG_POWER_TILE,)
        else:
            continue
        changed = bescods_rules._order_variants(snapshot, changed, members, tiles, prefer, avoid,
                                                'ivits_rules R5-9: standard tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


# ── A-5 R5-3/R5-4: the lab to academy upgrade with the federation tile ────────────────────────────────────────────
def _fed_turn(state):
    rnd = state.get('round') or 0
    if rnd >= FED_FROM_ROUND:
        return True
    if _tp()._guide.get('solo_view'):                               # E689: no opponent pass is read, wait for round 3
        return False
    return rnd == FED_ROUND_ONE and bool(state.get('players')) \
        and all(p.get('passed') for p in state['players'] if p.get('faction') != FACTION)


def academy_fed_scores(snapshot, scores, player):
    import bescods_rules
    tp = _tp()
    state = snapshot['state']
    board = (state.get('research_board') or {}).get('advanced_tech_tiles') or []
    science = tp.TRACK_ORDER.index('Science')
    if not _acting(state) or not player.get('federation_tokens') or len(board) <= science \
            or board[science] != FED_TILE or 'ResearchLab' not in _kinds(player) or not _fed_turn(state):
        return scores
    cands = snapshot['candidates']
    live = _live(scores)
    lead = []
    for i in live:
        action = cands[i]['action']
        choice = action.get('tech_tile_choice')
        if tp._upgrade_target(action) == 'Academy' and isinstance(choice, dict) and choice.get('kind') == 'Advanced' \
                and bescods_rules._advanced_tile(state, choice) == FED_TILE:
            lead.append(i)
    if not lead:
        return scores
    best = bescods_rules._best(scores, live)
    if best in lead:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best,
                                  'ivits_rules R5-3 R5-4: the academy with the federation 3 VP tile first')


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = burn_scores(snapshot, scores)
    scores = standard_tile_scores(snapshot, scores, player)
    return academy_fed_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_ivits_rules', scores_adjust)
