"""nevlas_rules (E664, switch 'nevlas_rules'): the Nevlas (네블라) rules of
research/strategy/rules/nevlas-code-plan-20261213.md as bans and orders. Every path is gated on
_guide['nevlas_rules'] and a Nevlas actor; teacher_patches calls the small hooks (research order, guide tracks,
first booster, academy kind, charge-4 tile under Gaia) and wraps Policies.rank with `scores_adjust`. install() also
installs nevlas_tracks (research order and the 4th knowledge, R4-7 · R8-5 are B items on it).

D items: R4-1/R4-2/R4-3 Science 3 -> Economy 2 -> Navigation 2 by default; Economy first only with an academy and no
institute, or the 3 VP per research lab tile above Economy · R4-5 guide tracks science · terraforming · economy ·
R5-2a the charge-4 tile under Gaia is allowed in rounds 1-2 when a former can be thrown (free Transdim planet in
reach, 2+ tokens left after the forming; bot's reading).
A items: R2-1 setup booster power 4 + big buildings (4) · R3-3 on the institute opening, round 1 before the
institute: no power action and no free action spending power (the ability is allowed); not on a no-institute
opening (debate 1/1) · R5-5 big-buildings power-4 standard tile only with the first academy · R5-6/R5-7 advanced tile
order · R6-1 knowledge academy only, academy before a new research lab · R8-3/R8-4 a burn only when burn -> free
conversion -> build / research / pass opens one of: the 4th-knowledge step, the last mine of round 1 alone,
a research lab with an advanced tile — new against the same conversions without the burn (debate 1/1). The booster
grab of R8-4 has no burn path (a burn never opens the pass) and is left to the search (debate 1/1)."""
import json

NAME = 'nevlas_rules'
FACTION = 'Nevlas'
TRACKS = ('science', 'terraforming', 'economy')
SETUP_BOOSTER = 4                  # power 4 + big buildings (same id as bescods_rules BIG_BOOSTER)
ACADEMY = 'Science'
LAB_TILE = 7                       # advanced: 3 VP per research lab at pass
CHARGE4_TILE = 10                  # standard: charge-4 action
GAIA_LAST_ROUND = 2
FORM_TOKENS = 6                    # Gaia 1 forming
KEEP_AFTER_FORM = 2
BIG_POWER_TILE = 6                 # standard: big buildings power 4
LEAD_ADVANCED = (7, 11, 4, 6, 8)   # lab pass 3, federation pass 3, mine 3, sector 2, research step 2 next
AVOID_ADVANCED = (3, 20, 21, 22)   # trading-station upgrade 3, action tiles
SPEND_KINDS = frozenset({'BurnPower', 'PowerToCredit', 'PowerToOre', 'PowerToKnowledge', 'PowerToQic',
                         'PowerToOreAndCredit'})
CONVERT_KINDS = ('PowerToCredit', 'PowerToOre', 'PowerToOreAndCredit', 'PowerToKnowledge', 'PowerToQic')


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


def _kinds(player):
    return {_tp()._structure_kind(s) for s in player.get('structures', ())}


def _levels(player):
    return player.get('research_tracks') or {}


# ── hooks read by teacher_patches ─────────────────────────────────────────────────────────────────────────────────
def guide_tracks(player):
    return TRACKS


def first_boosters(player):
    return (SETUP_BOOSTER,)


def academy_only(player):
    return ACADEMY


def science_first(state, player):
    """R4-1/R4-3: Science first unless an academy stands without the institute, or the lab tile is above Economy."""
    tp = _tp()
    kinds = _kinds(player)
    if 'Academy' in kinds and 'PlanetaryInstitute' not in kinds:
        return False
    board = (state.get('research_board') or {}).get('advanced_tech_tiles') or []
    economy = tp.TRACK_ORDER.index('Economy')
    return not (len(board) > economy and board[economy] == LAB_TILE)


def charge4_under_gaia_ok(state, actor):
    """R5-2a (bot's reading): rounds 1-2, Gaia 0, the charge-4 tile under Gaia, a free Transdim planet in reach and
    2+ tokens left in the bowls after a Gaia-1 forming."""
    tp = _tp()
    from strategy_teacher import distance
    player = state['players'][actor]
    if (state.get('round') or 0) > GAIA_LAST_ROUND or _levels(player).get('gaia', 0) > 0:
        return False
    slots = (state.get('research_board') or {}).get('tech_tile_slots') or ()
    if len(slots) <= tp.GAIA_SLOT or slots[tp.GAIA_SLOT] != CHARGE4_TILE:
        return False
    w = player['resources']['power']
    if w['bowl1'] + w['bowl2'] + w['bowl3'] - FORM_TOKENS < KEEP_AFTER_FORM:
        return False
    coords = [s['hex'] for s in player.get('structures', ())]
    reach = tp._reach(player)
    return any(tp._free_planet(cell) and cell['planet'].get('planet_type') == 'Transdim'
               and any(distance(h, c) <= reach for h in coords)
               for c, cell in (state.get('board') or {}).get('hexes', {}).items())


# ── R3-3: no power before the institute on the institute opening ─────────────────────────────────────────────────
def _spends_power(action):
    return action.get('type') == 'PowerAction' or (action.get('type') == 'FreeAction'
                                                   and action.get('kind') in SPEND_KINDS)


def council_wait(snapshot, player):
    state = snapshot['state']
    return (state.get('round') or 0) == 1 and 'PlanetaryInstitute' not in _kinds(player) \
        and _tp()._opening_builds_pi(snapshot, player)


def council_scores(snapshot, scores, player):
    if not _acting(snapshot['state']) or not council_wait(snapshot, player):
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    out = {i for i in _live(scores) if _spends_power(act[i])}
    result = _tp()._block_out(scores, out, 'nevlas_rules R3-3: no power before the institute in round 1')
    if result is not scores:
        _hit(snapshot)
    return result


# ── R6-1: academy before a new research lab; R5-5, R5-6, R5-7: tiles ─────────────────────────────────────────────
def academy_first_scores(snapshot, scores):
    tp = _tp()
    if not _acting(snapshot['state']):
        return scores
    cands = snapshot['candidates']
    target = {i: tp._upgrade_target(cands[i]['action']) for i in _live(scores)}
    big = [i for i, t in target.items() if t in ('ResearchLab', 'Academy')]
    academies = [i for i in big if target[i] == 'Academy']
    if not academies or len(big) < 2:
        return scores
    best = _best(scores, big)
    if best in academies:
        return scores
    _hit(snapshot)
    lifted = list(scores)
    tp._swap(lifted, list(scores), _best(scores, academies), best, 'nevlas_rules R6-1: academy before a new research lab')
    return lifted


def standard_tile_scores(snapshot, scores, player):
    import bescods_rules
    tp = _tp()
    if not _acting(snapshot['state']):
        return scores
    first_academy = 'Academy' not in _kinds(player)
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
        if first_academy and tp._upgrade_target(cands[members[0]]['action']) == 'Academy':
            continue                                    # R5-5: the power-4 tile goes with the first academy
        changed = bescods_rules._order_variants(snapshot, changed, members, tiles, (), (BIG_POWER_TILE,),
                                                'nevlas_rules R5-5: standard tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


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
        if len({tiles[i] for i in members}) >= 2:
            changed = bescods_rules._order_variants(snapshot, changed, members, tiles, LEAD_ADVANCED, AVOID_ADVANCED,
                                                    'nevlas_rules R5-6 R5-7: advanced tile %s')
    if changed is not scores:
        _hit(snapshot)
    return changed


# ── R8-3, R8-4: burns only for their exceptions ──────────────────────────────────────────────────────────────────
def _moves(candidates):
    return {json.dumps(c['action'], sort_keys=True): c['action'] for c in candidates
            if c['action'].get('type') != 'FreeAction'}


def _reachable(env, snapshot, index):
    """Non-free moves legal after the burn, or after the burn and one conversion (largest count of each kind)."""
    after_env = env.fork(snapshot['decision_id'], index)
    return _with_conversions(after_env, json.loads(after_env.snapshot_json()))


def _with_conversions(env, after):
    """Non-free moves legal in `after`, or after one conversion of it (largest count of each kind)."""
    after_env = env
    cands = after.get('candidates') or []
    found = _moves(cands)
    widest = {}
    for j, c in enumerate(cands):
        a = c['action']
        if a.get('type') == 'FreeAction' and a.get('kind') in CONVERT_KINDS:
            if a.get('kind') not in widest or a.get('count', 1) > cands[widest[a['kind']]]['action'].get('count', 1):
                widest[a['kind']] = j
    for j in widest.values():
        try:
            later = json.loads(after_env.fork(after['decision_id'], j).snapshot_json())
        except Exception:
            continue
        found.update(_moves(later.get('candidates') or []))
    return found


def _exception(snapshot, new):
    state, actor = snapshot['state'], snapshot['player']
    tp = _tp()
    for a in new:
        if a.get('type') == 'ResearchAdvance':
            return True                                                     # (ㄱ) a step
        choice = a.get('tech_tile_choice')
        if tp._upgrade_target(a) == 'ResearchLab' and isinstance(choice, dict) and choice.get('kind') == 'Advanced':
            return True                                                     # (ㄷ) lab with an advanced tile
    others = [p for n, p in enumerate(state['players']) if n != actor]
    if (state.get('round') or 0) == 1 and all(p.get('passed') for p in others) \
            and any(a.get('type') == 'Build' and a.get('coord') is not None for a in new):
        return True                                                         # (ㄴ) last mine of round 1
    # (ㄹ) booster grab: a burn never opens the pass and a power action delays it, so no burn path takes a booster
    # first; left to the search (debate 1/1)
    return False


def burn_scores(env, snapshot, scores):
    import nevlas_tracks
    tp = _tp()
    if not _acting(snapshot['state']) or env is None:
        return scores
    cands = snapshot['candidates']
    burns = [i for i in _live(scores) if tp._free_kind(cands[i]['action'], 'BurnPower')]
    if not burns:
        return scores
    four = nevlas_tracks.next_step(snapshot, tp.KEEP_TOKENS)
    try:                        # baseline: the same conversions without the burn (debate 1/1)
        now = _with_conversions(env, snapshot)
    except Exception:
        now = _moves(cands)
    out = set()
    for i in burns:
        if i == four:
            continue                                                        # (ㄱ) the 4th knowledge (nevlas_tracks)
        try:
            reach = _reachable(env, snapshot, i)
        except Exception:
            continue
        if not _exception(snapshot, [a for key, a in reach.items() if key not in now]):
            out.add(i)
    if not out:
        return scores
    result = tp._block_out(scores, out, 'nevlas_rules R8-3: a burn only for its exceptions')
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
    scores = academy_first_scores(snapshot, scores)
    scores = standard_tile_scores(snapshot, scores, player)
    return advanced_tile_scores(snapshot, scores)


def install():
    tp = _tp()
    tp._guide[NAME] = True
    if not tp._guide.get('nevlas_tracks'):
        tp.install_nevlas_tracks()
    tp._wrap_rank('_nevlas_rules', scores_adjust)
