"""baltaks_rules (E666, switch 'baltaks_rules'): the BalTaks (발타크) rules of
research/strategy/rules/baltaks-code-plan-20261213.md as bans and orders. Every path is gated on
_guide['baltaks_rules'] and a BalTaks actor; teacher_patches calls the small hooks (guide tracks, prune tile class,
cut_bad tile 9, the round-1 academy coach's kind, the asteroid plan target) and wraps Policies.rank with
`scores_adjust`.

D items: D-1 R4-1/R4-2 guide tracks gaia · ai · terraforming (AI cap 4 kept: at 4 the attack pair becomes gaia,
terraforming) · D-2 R5-1/R5-3/R5-4/R5-5 prune good (5, 4, 3, 6, 7, 12), the 3 VP per Gaia mine tile (8) only with
(ㄱ) Gaia 4+ and 6+ Gaia planets planned (owned + free Transdim / Gaia planets in reach; bot's reading) or (ㄴ) 2+
remaining round tiles scoring a mine on Gaia (R10-4); at an academy upgrade the knowledge + credit tile (5) leads
(R5-3), elsewhere tile_prefs keeps 3, 5, 10 · D-3 Q-cutbad-1: cut_bad keeps 2 VP per Gaia planet (advanced 9) when
no opponent is a Gaia faction; 16 (4 VP per QIC action), 6, 1, 5, 12, 15 stay cut · D-4 R6-2 the round-1 academy
coach takes either academy kind (the search picks), the knowledge academy only once the 4-credit tile (3) is held
or taken with the academy.
A items: A-1 R2-2 pass booster: big buildings (4) only on the pass into round 6, 2 power tokens (2) only with 3
formers (Gaia 4) and 3+ free Transdim planets in reach (bot's reading) — order only · A-3 R9-2 no former on an
Asteroid in rounds 1-6 (EclipseAsteroidMine spends no former: not covered).
Not coded: A-2 (R3-2b · R5-6b · R5-7b) the advanced tile preference order (LEAD_ADVANCED) waits for a separate
analysis (owner 12-13); the cut_bad release of tile 9 above is coded.

Engine ids checked in gaia-engine/src/rules/engine.rs (12-13): boosters (apply_round_booster_income 9462,
round_booster_pass_vp 8039) 2 = 1 ore + 2 power tokens, 4 = charge 4 + 4 VP per institute / academy at pass;
standard tiles 3 four credits, 5 knowledge + credit, 6 big buildings power 4, 7 seven VP now (3141), 8 3 VP per Gaia
mine (3405), 12 +1 basic range (engine.rs:64-69); advanced 9 = 2 VP per Gaia planet now (3199), 16 = 4 VP per QIC
action (3401)."""
import json

NAME = 'baltaks_rules'
FACTION = 'BalTaks'
TRACKS = ('gaia', 'ai', 'terraforming')
PRUNE_GOOD = (5, 4, 3, 6, 7, 12)
GAIA_MINE_TILE = 8                 # standard: 3 VP per mine on Gaia
GAIA_MINE_LEVEL, GAIA_MINE_PLANETS, GAIA_MINE_ROUND_TILES = 4, 6, 2
GAIA_PLANET_TILE = 9               # advanced: 2 VP per Gaia planet (cut_bad release)
CREDIT_TILE = 3                    # standard: 4 credits income
ACADEMY_TILE = 5                   # standard: knowledge + credit income, first at the academy
ACADEMY_KINDS = ('Science', 'Qic')
BIG_BOOSTER, BIG_BOOSTER_ROUND = 4, 5
TOKEN_BOOSTER, TOKEN_GAIA_LEVEL, TOKEN_TRANSDIM = 2, 4, 3
ASTEROID_LAST_ROUND = 6
# A-2 LEAD_ADVANCED (advanced tile order 4 · 22 · 21 · 20 · 10 · 8 first, 7 · 3 last) is not coded: it waits for a
# separate analysis (owner 12-13).
COACH_KIND = {}                    # faction -> academy kind the round-1 coach aims at this decision (set_coach_kind)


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


def _in_reach(state, player, types):
    """Free planets of `types` within the player's basic range (no QIC)."""
    tp = _tp()
    from strategy_teacher import distance
    coords = [s['hex'] for s in player.get('structures', ())]
    reach = tp._reach(player)
    return sum(1 for c, cell in (state.get('board') or {}).get('hexes', {}).items()
               if tp._free_planet(cell) and cell['planet'].get('planet_type') in types
               and any(distance(h, c) <= reach for h in coords))


def _gaia_owned(state, player):
    hexes = (state.get('board') or {}).get('hexes', {})
    count = 0
    for s in player.get('structures', ()):
        planet = (hexes.get(str(s.get('hex'))) or {}).get('planet') or {}
        if planet.get('planet_type') == 'Gaia' or planet.get('is_gaia_formed'):
            count += 1
    return count


# ── hooks read by teacher_patches ─────────────────────────────────────────────────────────────────────────────────
def guide_tracks(player):
    return TRACKS


def gaia_mine_tile_ok(state, player):
    """D-2 (ㄱ) Gaia 4+ and 6+ Gaia planets planned, or (ㄴ) 2+ remaining round tiles scoring a mine on Gaia."""
    rnd = state.get('round') or 0
    tiles = state.get('round_tiles') or []
    later = [t for t in tiles[max(rnd - 1, 0):] if isinstance(t, dict)]
    if sum(t.get('condition') == 'BuildMineOnGaia' for t in later) >= GAIA_MINE_ROUND_TILES:
        return True
    if _levels(player).get('gaia', 0) < GAIA_MINE_LEVEL:
        return False
    return _gaia_owned(state, player) + _in_reach(state, player, ('Transdim', 'Gaia')) >= GAIA_MINE_PLANETS


def prune_good(state, player):
    """D-2: the prune table's good standard tiles."""
    good = PRUNE_GOOD
    if gaia_mine_tile_ok(state, player):
        good = (*good, GAIA_MINE_TILE)
    return good


def gaia_rival(state, player):
    tp = _tp()
    if tp._guide.get('solo_view'):                                  # E689: no other seat is read
        return False
    return any(p.get('faction') in tp.GAIA_FACTIONS for p in state.get('players', ())
               if p.get('faction') != player.get('faction'))


def release_gaia_tile(state, player):
    """D-3 (Q-cutbad-1): cut_bad does not cut advanced tile 9 when no opponent is a Gaia faction."""
    return on(player) and not gaia_rival(state, player)


def asteroid_hold_last(player):
    return ASTEROID_LAST_ROUND


def set_coach_kind(player):
    """D-4 (R6-2): the round-1 coach's academy kind — the built academy's kind, the knowledge academy with the
    4-credit tile, else the parts' default (either kind is then accepted, coach_both). Returns (kind, both)."""
    tp = _tp()
    COACH_KIND.pop(FACTION, None)
    default = tp.academy_target(FACTION)
    built = next((s['kind']['Academy'] for s in player.get('structures', ())
                  if isinstance(s.get('kind'), dict) and 'Academy' in s['kind']), None)
    if built is not None:
        kind, both = built, False
    elif CREDIT_TILE in _tiles(player):
        kind, both = 'Science', False
    else:
        kind, both = default, True
    COACH_KIND[FACTION] = kind
    return kind, both


def coach_kind(faction):
    return COACH_KIND.get(faction)


def coach_both(snapshot, before, after, target):
    """D-4: the coach kept only `target` academies; the other kind's same upgrade (same site and tile choice) gets its
    score from before the coach back, so the search compares both kinds."""
    from current_actions.conservation import blocked
    cands = snapshot['candidates']

    def key(action, kind):
        return json.dumps({**action, 'to': {'Academy': kind}}, sort_keys=True)
    kept = {key(cands[j]['action'], target) for j in range(len(cands)) if not blocked(after[j])
            and isinstance(cands[j]['action'].get('to'), dict) and cands[j]['action']['to'].get('Academy') == target}
    if not kept:
        return after
    result = list(after)
    for i, c in enumerate(cands):
        to = c['action'].get('to') if c['action'].get('type') == 'Upgrade' else None
        if isinstance(to, dict) and to.get('Academy') not in (None, target) and blocked(after[i]) \
                and not blocked(before[i]) and key(c['action'], target) in kept:
            result[i] = before[i]
    if result != list(after):
        _hit(snapshot)
        return result
    return after


# ── D-4 R6-2: knowledge academy with the 4-credit tile; D-2 R5-3: tile 5 at the academy ──────────────────────────────
def _academy_kind(action):
    to = action.get('to') if action.get('type') == 'Upgrade' else None
    return to.get('Academy') if isinstance(to, dict) else None


def _std_tile(action):
    choice = action.get('tech_tile_choice')
    return choice.get('tile') if isinstance(choice, dict) and choice.get('kind') == 'Standard' else None


def academy_scores(snapshot, scores, player):
    if not _acting(snapshot['state']):
        return scores
    held = CREDIT_TILE in _tiles(player)
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if _academy_kind(act[i]) not in (None, 'Science')
           and (held or _std_tile(act[i]) == CREDIT_TILE)}
    result = _tp()._block_out(scores, out, 'baltaks_rules R6-2: knowledge academy with the 4-credit tile')
    if result is not scores:
        _hit(snapshot)
    return result


def academy_tile_scores(snapshot, scores):
    import bescods_rules
    tp = _tp()
    if not _acting(snapshot['state']):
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
            changed = bescods_rules._order_variants(snapshot, changed, members, tiles, (ACADEMY_TILE,), (),
                                                    'baltaks_rules R5-3: academy tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


# ── A-1 R2-2: pass booster ───────────────────────────────────────────────────────────────────────────────────────
def token_booster_ok(state, player):
    return _levels(player).get('gaia', 0) >= TOKEN_GAIA_LEVEL and _in_reach(state, player, ('Transdim',)) >= TOKEN_TRANSDIM


def pass_scores(snapshot, scores, player):
    import bescods_rules
    state = snapshot['state']
    if not _acting(state):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    passes = [i for i in _live(scores) if act[i].get('type') == 'Pass']
    if len(passes) < 2:
        return scores

    def bad(i):
        booster = act[i].get('booster_id')
        if booster == BIG_BOOSTER:
            return (state.get('round') or 0) != BIG_BOOSTER_ROUND
        return booster == TOKEN_BOOSTER and not token_booster_ok(state, player)
    best = bescods_rules._best(scores, passes)
    others = [i for i in passes if not bad(i)]
    if not bad(best) or not others:
        return scores
    _hit(snapshot)
    return bescods_rules._swap_to(scores, bescods_rules._best(scores, others), best,
                                  'baltaks_rules R2-2: big-building booster into round 6, token booster with 3 formers')


# ── A-3 R9-2: no former on an Asteroid in rounds 1-6 ─────────────────────────────────────────────────────────────────
def asteroid_scores(snapshot, scores):
    from current_actions.conservation import blocked
    tp = _tp()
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
    result = tp._block_out(scores, out, 'baltaks_rules R9-2: formers stay for QIC through round 6')
    if result is not scores:
        _hit(snapshot)
    return result


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    player = ours(snapshot)
    if player is None:
        return scores
    scores = academy_scores(snapshot, scores, player)
    scores = academy_tile_scores(snapshot, scores)
    scores = pass_scores(snapshot, scores, player)
    return asteroid_scores(snapshot, scores)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    tp._wrap_rank('_baltaks_rules', scores_adjust)
