"""terrans_rules (E672, switch 'terrans_rules'): the Terrans (테란) rules of
research/strategy/rules/terrans-code-plan-20261213.md as bans and orders. Every path is gated on _guide['terrans_rules']
and a Terrans actor; teacher_patches calls the small hooks (round-1 opening order in _guide_opening_labels, guide tracks
and caps in _plan_tracks / prune_tracks / _track_caps, standard tile classes in _tile_class and tile_prefs_scores, the
knowledge academy in academy_kind_scores, the early Gaia research in _early_terrans_gaia, the cut_bad release of advanced
tile 9 in _bad_advanced, the booster 2 preference in booster_tier_value) next to the existing Terrans code
(RESOLVED_OPENINGS, OPENING_NEEDS, FACTION_TRACKS, MJ_TRACK_CAPS, PRUNE_TILE_TABLE, FACTION_BOOSTER_PREFS - all left as
they are) and wraps Policies.rank with `scores_adjust`.

D items: D-1 R3-1/R3-6/R3-10/R3-13/R3-14 the council opening leads only when its condition holds (openings) -
otherwise the lab openings, then the academy; a bad map puts the academy before the lab · D-2 R3-11 the 1-3R Gaia
research is not held back (_early_terrans_gaia) on a council start · D-3 R4-1/R4-2/R4-6/R4-7 guide tracks Gaia, AI,
Navigation, Economy (+ Science on its condition) with no Gaia rival, Terraforming, AI, Navigation, Economy with one, and
the Gaia cap 1 only with a rival (guide_tracks, track_caps) · D-4 R2-2 the ore + 2 tokens booster (2) is no longer
avoided (booster_pref).
A items: A-1 R2-3 pass boosters: 4 credits + Gaia (11) first, the instant-Gaia booster (5) last once the institute
stands (pass_scores) · A-2 R3-1/R10-2 the lab opening list (1RL+1TS+2M added; 4 reachable planets: with the trading
station first, 5+: four mines first; a mine round tile: labs first; a big-building round tile: academy and council +
lab first; openings) · A-3 R3-8 knowledge academy only (academy_only) · A-4 R4-4 Terraforming cap 1 with no Gaia rival
(track_caps) · A-5 R5-1 standard tiles: charge-4 (10), Gaia mine (8) and 4 credits (3) good, knowledge per planet
type (9) avoided, the tile preference 10 over 9 (prune_tiles, TILE_PREFS) · A-7 R6-4 no institute upgrade from round 2
when no former is left (council_scores) · A-8 R7-3b a burn only when it opens a move that the same conversions without
it do not (burn_scores, nevlas_rules machinery, no exception list) · A-9 R9-5 no former on an Asteroid in rounds 1-4
(asteroid_scores) · cut_bad Q-cutbad-1: advanced tile 9 is released for Terrans (release_gaia_tile).
Not coded: A-6 R5-7/R5-8 the advanced tile preference order (waits for a separate analysis, owner 12-13) - only the
cut_bad release of tile 9 is coded; the covering order of tile 4 (no covering hook); R4-8 Economy in the track list
(Economy is already in both guide lists); the QIC academy exception of R6-2 (the search's); the former plan hook of
_opened_colonies for the round-4 asteroid hold (only the build ban).

Bot's readings: "가이아 경쟁자" = BalTaks, Gleens or Itars among the opponents (GAIA_FACTIONS without Terrans);
council opening condition = (2 Transdim planets within 1 of the start buildings, or 1 plus one more within 1 + a QIC),
both start buildings with a rival within 2, bowl tokens + 3 >= 10 + 2 kept; a bad map = fewer than 4 planets within
the navigation range + a QIC; a science condition = the charge-4 (10) or Gaia mine (8) tile under Science in rounds
1-3, or advanced tile 9 above Science; "쓸 포머 0" = gaiaformers_total - spent_gaia_formers == 0 from round 2; the
Gaia 2nd stage token count is 3 as the plan writes it (GAIA2_TOKENS).

Engine ids: standard tile 10 = charge-4 action, 8 = VP per Gaia mine, 3 = 4 credits income, 9 = knowledge per planet
type, 4 = ore + QIC; advanced tile 9 = 2 VP per Gaia planet at pass; booster 11 = 4 credits + 1 VP per Gaia planet,
5 = instant Gaia, 2 = ore + 2 tokens; round tile conditions BuildMine, UpgradeLargeBuilding."""
NAME = 'terrans_rules'
FACTION = 'Terrans'
GAIA_RIVALS = frozenset({'BalTaks', 'Gleens', 'Itars'})          # D-3 (GAIA_FACTIONS without Terrans, Itars by reading)
TRACKS_NO_RIVAL = ('gaia', 'ai', 'navigation', 'economy')       # D-3
TRACKS_RIVAL = ('terraforming', 'ai', 'navigation', 'economy')  # D-3
SCIENCE_TRACK = 'science'
SCIENCE_TILES, SCIENCE_ROUNDS = (10, 8), 3                      # D-3: standard tiles under Science early
SCIENCE_ADVANCED = 9                                            # D-3: advanced tile 9 above Science
COUNCIL_OPENINGS = ('1PI+2M', '1PI+1TS+2M')                     # D-1
LAB_OPENINGS_FIVE = ('1RL+4M', '1RL+1TS+2M')                    # A-2: 5+ planets reachable
LAB_OPENINGS_FOUR = ('1RL+1TS+2M', '1RL+4M')                    # A-2: exactly 4
ACADEMY_OPENINGS = ('1AC+1M',)
COUNCIL_LAB_OPENINGS = ('1PI+1RL',)                             # A-2: council + lab (a label the catalog lacks is not proposed)
NEAR_REACH = 1                                                  # D-1: Transdim planets within 1 of the start buildings
NEAR_PLANETS = 2
CHEAP_STARTS = 2                                                # D-1: both start buildings beside a rival
FORM_TOKENS, KEEP_TOKENS, GAIA2_TOKENS = 10, 2, 3               # D-1
GOOD_MAP_PLANETS, FOUR_PLANETS = 4, 4                           # D-1 bad map / A-2
GOOD_TILES, AVOID_TILES = (10, 8, 3), (9,)                      # A-5
TILE_PREFS = {'prefer': (10,), 'avoid': (9,)}                   # A-5
ACADEMY = 'Science'                                             # A-3
TERRAFORMING_CAP = 1                                            # A-4
GAIA_CAP = 1                                                    # D-3 with a rival
PASS_FRONT, PASS_BACK = 11, 5                                   # A-1
COUNCIL_FROM_ROUND = 2                                          # A-7
ASTEROID_LAST_ROUND = 4                                         # A-9
CUT_BAD_TILE = 9                                                # cut_bad release
SEED_BOOSTER, SEED_BOOSTER_PREF = 2, 0.0                        # D-4: ore + 2 tokens, was -1.5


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


def gaia_rival(state, player):
    if _tp()._guide.get('solo_view'):                               # E689: no other seat is read
        return False
    return any(p.get('faction') in GAIA_RIVALS for p in state.get('players', ()))


def _column(state, key, track):
    seq = (state.get('research_board') or {}).get(key) or []
    slot = _tp().TRACK_ORDER.index(track)
    return seq[slot] if len(seq) > slot else None


# ── D-3 R4-1/R4-2/R4-6/R4-7, A-4 R4-4: tracks and caps ────────────────────────────────────────────────────────────
def science_ok(state):
    """R4-7: the charge-4 / Gaia mine tile under Science in the early rounds, or advanced tile 9 above Science."""
    if (state.get('round') or 0) <= SCIENCE_ROUNDS and _column(state, 'tech_tile_slots', 'Science') in SCIENCE_TILES:
        return True
    return _column(state, 'advanced_tech_tiles', 'Science') == SCIENCE_ADVANCED


def guide_tracks(state, player):
    """D-3: the guide tracks by the Gaia rivals (no state: the no-rival list)."""
    if state is None:
        return TRACKS_NO_RIVAL
    if gaia_rival(state, player):
        return TRACKS_RIVAL
    return (*TRACKS_NO_RIVAL, SCIENCE_TRACK) if science_ok(state) else TRACKS_NO_RIVAL


def track_caps(state, player, caps):
    """D-3 / A-4: the Gaia cap 1 only with a rival (no cap otherwise), the Terraforming cap 1 with none."""
    caps = dict(caps)
    if gaia_rival(state, player):
        caps['gaia'] = min(caps.get('gaia', 5), GAIA_CAP)
        caps.pop('terraforming', None)
    else:
        caps.pop('gaia', None)
        caps['terraforming'] = min(caps.get('terraforming', 5), TERRAFORMING_CAP)
    return caps


# ── D-1 R3-x, A-2: round-1 openings ───────────────────────────────────────────────────────────────────────────────
def _planets_in_reach(state, actor, reach, kinds=None):
    """Free (or own) planets other than the start sites within `reach` of a start building; `kinds` None: not Asteroid."""
    from strategy_teacher import distance
    tp = _tp()
    starts = tp._start_sites(state['players'][actor])
    found = []
    for coord, cell in (state.get('board') or {}).get('hexes', {}).items():
        planet = cell.get('planet')
        if not planet or str(coord) in starts or not (tp._free_planet(cell) or planet.get('owner') == actor):
            continue
        kind = planet.get('planet_type')
        if (kind == 'Asteroid') if kinds is None else (kind not in kinds):
            continue
        if any(distance(s, coord) <= reach for s in starts):
            found.append(coord)
    return found


def _plan_reach(player):
    tp = _tp()
    return tp._reach(player) + tp.QIC_RANGE


def council_start_ok(state, actor):
    """D-1 (bot's reading): two Transdim planets near (or one plus one a QIC reaches), both start buildings beside a
    rival, 10 forming tokens and 2 kept."""
    tp = _tp()
    if tp._guide.get('solo_view'):                                  # E689: no rival beside the starts, no council opening
        return False
    player = state['players'][actor]
    near = len(_planets_in_reach(state, actor, NEAR_REACH, ('Transdim',)))
    qic = len(_planets_in_reach(state, actor, NEAR_REACH + tp.QIC_RANGE, ('Transdim',)))
    if not (near >= NEAR_PLANETS or (near >= 1 and qic >= NEAR_PLANETS)):
        return False
    starts = tp._start_sites(player)
    if len(starts) < CHEAP_STARTS or sum(bool(tp._rival_near(state, actor, h)) for h in starts) < CHEAP_STARTS:
        return False
    return tp._bowl_tokens(player) + GAIA2_TOKENS >= FORM_TOKENS + KEEP_TOKENS


def _round_one(state):
    tiles = state.get('round_tiles') or []
    tile = tiles[0] if tiles and isinstance(tiles[0], dict) else {}
    return tile.get('condition')


def openings(snapshot):
    """The round-1 opening order: the council openings first only when their condition holds, else last."""
    tp = _tp()
    state, actor = snapshot['state'], snapshot['player']
    player = state['players'][actor]
    planets = len(_planets_in_reach(state, actor, _plan_reach(player)))
    labs = LAB_OPENINGS_FIVE if planets > FOUR_PLANETS else LAB_OPENINGS_FOUR
    council = COUNCIL_OPENINGS if council_start_ok(state, actor) else ()
    rest = tuple(c for c in COUNCIL_OPENINGS if c not in council)
    condition = _round_one(state)
    if condition == 'BuildMine':
        order = (*labs, *council, *ACADEMY_OPENINGS)
    elif condition == tp.BIG_BUILDING_ROUND:
        order = (*council, *ACADEMY_OPENINGS, *COUNCIL_LAB_OPENINGS, *labs)
    elif planets < GOOD_MAP_PLANETS:
        order = (*council, *ACADEMY_OPENINGS, *labs)
    else:
        order = (*council, *labs, *ACADEMY_OPENINGS)
    return (*order, *rest)


def council_start(player):
    """D-2: a council start - the institute stands by the end of round 1's openings."""
    return _institute(player)


# ── D-4 R2-2, A-1 R2-3: boosters ──────────────────────────────────────────────────────────────────────────────────
def booster_pref(booster, pref):
    return SEED_BOOSTER_PREF if booster == SEED_BOOSTER else pref


def _pass_tier(booster, council):
    if booster == PASS_FRONT:
        return 0
    return 2 if booster == PASS_BACK and council else 1


def pass_scores(snapshot, scores, player):
    import bescods_rules
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    passes = [i for i in _live(scores) if act[i].get('type') == 'Pass']
    if len(passes) < 2:
        return scores
    council = _institute(player)
    best = bescods_rules._best(scores, passes)
    low = min(_pass_tier(act[i].get('booster_id'), council) for i in passes)
    if _pass_tier(act[best].get('booster_id'), council) <= low:
        return scores
    lead = [i for i in passes if _pass_tier(act[i].get('booster_id'), council) == low]
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, lead), best,
                                  'terrans_rules R2-3: pass booster order (credits/Gaia first, instant Gaia last with the council)')


# ── A-3 R3-8, A-5 R5-1, cut_bad: academy and tiles ────────────────────────────────────────────────────────────────
def academy_only(player):
    return ACADEMY


def prune_tiles(good, avoid):
    """A-5: the prune table's good (10, 8, 3) and avoid (9) tiles."""
    good, avoid = set(good) | set(GOOD_TILES), set(avoid) | set(AVOID_TILES)
    return good - set(AVOID_TILES), avoid


def release_gaia_tile(state, player):
    """Q-cutbad-1 (12-13): cut_bad does not cut advanced tile 9 for Terrans."""
    return on(player)


# ── A-7 R6-4: no institute without a former ───────────────────────────────────────────────────────────────────────
def formers_left(player):
    res = player.get('resources') or {}
    return player.get('gaiaformers_total', 0) - res.get('spent_gaia_formers', 0)


def council_scores(snapshot, scores, player):
    tp = _tp()
    state = snapshot['state']
    if not _acting(state) or _institute(player) or (state.get('round') or 0) < COUNCIL_FROM_ROUND \
            or formers_left(player) > 0:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if tp._upgrade_target(act[i]) == 'PlanetaryInstitute'}
    result = tp._block_out(scores, out, 'terrans_rules R6-4: no institute without a Gaia former')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-8 R7-3b: burns only when they open a move ───────────────────────────────────────────────────────────────────
def burn_scores(env, snapshot, scores):
    import nevlas_rules
    tp = _tp()
    if not _acting(snapshot['state']) or env is None:
        return scores
    cands = snapshot['candidates']
    burns = [i for i in _live(scores) if tp._free_kind(cands[i]['action'], 'BurnPower')]
    if not burns:
        return scores
    try:                        # baseline: the same conversions without the burn
        now = nevlas_rules._with_conversions(env, snapshot)
    except Exception:
        now = nevlas_rules._moves(cands)
    out = set()
    for i in burns:
        try:
            reach = nevlas_rules._reachable(env, snapshot, i)
        except Exception:
            continue
        if not [key for key in reach if key not in now]:
            out.add(i)
    result = tp._block_out(scores, out, 'terrans_rules R7-3b: a burn only when it opens a move')
    if result is not scores:
        _hit(snapshot)
    return result


# ── A-9 R9-5: no former on an Asteroid in rounds 1-4 ──────────────────────────────────────────────────────────────
def asteroid_scores(snapshot, scores):
    tp = _tp()
    from current_actions.conservation import blocked
    state = snapshot['state']
    if not _acting(state) or (state.get('round') or 0) > ASTEROID_LAST_ROUND:
        return scores
    if any(blocked(s) and 'fixed opening takes priority' in str(s[1]) for s in scores):
        return scores                                  # as gaia_asteroid_hold: the opening restriction is respected
    hexes = (state.get('board') or {}).get('hexes', {})

    def asteroid_build(action):
        if action.get('type') not in tp.ASTEROID_FORMER_BUILDS:
            return False
        planet = (hexes.get(str(action.get('coord'))) or {}).get('planet')
        return bool(planet) and planet.get('planet_type') == 'Asteroid' and not planet.get('is_gaia_formed')
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if asteroid_build(act[i])}
    result = tp._block_out(scores, out, 'terrans_rules R9-5: formers stay for Transdim planets through round 4')
    if result is not scores:
        _hit(snapshot)
    return result


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = council_scores(snapshot, scores, player)
    scores = burn_scores(env, snapshot, scores)
    scores = asteroid_scores(snapshot, scores)
    return pass_scores(snapshot, scores, player)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_terrans_rules', scores_adjust)
