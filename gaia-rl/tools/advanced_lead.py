"""advanced_lead (E682, switch 'advanced_lead'): the advanced tile preference order (LEAD_ADVANCED) of every faction's
rules table (research/strategy/rules/<faction>-code-plan-20261213.md), applied only to B grade and above.

User 2026-12-13 「고급 기술 선호는 C급 이하는 건들지 말고 B급 이상에 적용해. 그래도 타일 위치별로 다르겠지?」:
- Grades are LF02 (research/strategy/lf01-lf02-value-table.md §4; source priority LF > B): S 11 · 7 · 4, A 8 · 22 · 17 ·
  14 (14 only with the Eclipse ship explored, else C), B 21 · 20 · 3 · 19 · 13 · 10 · 2. Every other tile (1, 5, 6, 9, 12,
  15, 16 = C) is never lifted, never avoided and never chosen as a replacement: those stay with cut_bad and the search.
- Timing (B03 b03-tech-boosters-claims.md:24, debate 1/1): the immediate-VP tiles (2, 10, 13) lead only from round 5.
- Position: the faction conditions that name a column (Ambas 22 on Navigation, Tinkeroids Science / Terraforming first).
  Reachability needs no rule: an advanced tile is only legal at level 4-5 of its track, so every candidate is reachable.
- Order and avoid lists are each table's own; conditions (rounds, opponents, plan) as the tables state them.

Mechanics (bescods_rules._order_variants shape): candidates that take an Advanced tile are grouped by the rest of the
action; in a group with 2+ distinct tiles the best variant of the first preferred tile present is swapped to the top of the
root ranking (the search still compares its usual slots); when the top takes an avoided tile, the best variant with a
non-avoided B+ tile takes its place. With the switch on, the four tables coded earlier (Bescods, Nevlas, Gleens,
HadschHallas) skip their own advanced tile hook so the order is applied once, from here.
Darkanians: the table has no tile order (its R5-2 is a research rule), so nothing."""
import json

NAME = 'advanced_lead'
GRADE = {11: 'S', 7: 'S', 4: 'S', 8: 'A', 22: 'A', 17: 'A', 14: 'A',
         21: 'B', 20: 'B', 3: 'B', 19: 'B', 13: 'B', 10: 'B', 2: 'B'}
IMMEDIATE = frozenset({2, 10, 13})
IMMEDIATE_FROM_ROUND = 5
ECLIPSE_TILE = 14


def _tp():
    import teacher_patches
    return teacher_patches


def b_plus(tile, player):
    """True for a B grade or better tile (14 only with the Eclipse ship explored)."""
    if tile not in GRADE:
        return False
    if tile == ECLIPSE_TILE:
        return _tp().ECLIPSE_SHIP in (player.get('explored_ships') or ())
    return True


def _opponents(state, actor):
    if _tp()._guide.get('solo_view'):                               # E689: no other seat is read
        return set()
    return {p['faction'] for i, p in enumerate(state['players']) if i != actor}


def _column(state, track):
    """Advanced tile id on a track column, or None."""
    tp = _tp()
    board = (state.get('research_board') or {}).get('advanced_tech_tiles') or []
    if track not in tp.TRACK_ORDER or len(board) <= tp.TRACK_ORDER.index(track):
        return None
    return board[tp.TRACK_ORDER.index(track)]


def _kinds(player):
    return [_tp()._structure_kind(s) for s in player.get('structures', ())]


def table(state, actor, player):
    """(lead, avoid) tile tuples of the faction's rules table for this state, before the B+ / timing filter."""
    faction, rnd = player['faction'], state.get('round') or 0
    levels = player.get('research_tracks') or {}
    opp = _opponents(state, actor)
    if faction == 'Bescods':        # bescods R5-5..R5-10
        return (11, 8, 10), (7, 4, 3)
    if faction == 'Nevlas':         # nevlas A (LEAD / AVOID 31-32)
        return (7, 11, 4, 8), (3, 20, 21, 22)
    if faction == 'Gleens':         # gleens LEAD 25, AVOID 26 (9 is C: not avoided here)
        return (11, 10, 7, 4), (3,)
    if faction == 'HadschHallas':   # hadschhallas LEAD 25, AVOID 26
        return (21, 20, 4, 22), (3, 7)
    if faction == 'BalTaks':        # baltaks plan D-2 (R3-2b, R5-6b, R5-7b)
        return (4, 22, 21, 20, 10, 8), (7, 3)
    if faction == 'Ambas':          # ambas plan 3 (R5-5..R5-9): 22 only above Navigation, 3 ore last
        lead = (11, 10) + ((22,) if _column(state, 'Navigation') == 22 else ()) + (20, 7, 4, 3, 2)
        return lead, (21,)
    if faction == 'Itars':          # itars plan 5 (R5-4..R5-6): institute plan vs academy plan
        if 'PlanetaryInstitute' in _kinds(player):
            return (22, 20, 4, 10), (7, 3, 19)
        return (4, 10, 22, 20), (7, 3, 19)
    if faction == 'Xenos':          # xenos plan 7 (R5-1): 11 out with an Ivits opponent
        lead = (22, 21, 20, 7) + (() if 'Ivits' in opp else (11,)) + (4,)
        return lead, ()
    if faction == 'Lantids':        # lantids plan 3 (R5-1, R5-2, R5-5)
        return (4, 11, 2, 10, 3, 8, 17, 7, 14), ()
    if faction == 'Taklons':        # taklons plan 3 (R5-4): resource tiles ahead in rounds 1-2, behind from 3; 11 from 3
        if rnd <= 2:
            return (8, 4, 20, 21, 22, 7), (3,)
        return (8, 4, 11, 7), (20, 21, 22, 3)
    if faction == 'Terrans':        # terrans plan 6 (R5-7, R5-8): 8 leaves the avoid list once Science is taken
        avoid = (11, 7) + (() if (levels.get('science') or 0) >= 3 else (8,))
        return (4, 10, 2), avoid
    if faction == 'Geodens':        # geodens plan 3 (R5-4, R5-5): 19 behind with a Taklons seat
        if 'Taklons' in opp:
            return (8, 10, 17), (3, 11, 4, 19)
        return (8, 10, 17, 19), (3, 11, 4)
    if faction == 'Ivits':          # ivits plan 4 (R5-5..R5-8): 2 ahead only from round 5
        return (11, 7, 8, 4) + ((2,) if rnd >= 5 else ()), (10, 3, 19)
    if faction == 'Firaks':         # firaks plan 5: 19 from round 4
        return (8, 3, 4) + ((19,) if rnd >= 4 else ()), (7, 2, 11)
    if faction == 'Moweyds':        # moweyds plan 1 (R5-1, R5-2): action tiles in rounds 1-2 only
        if rnd <= 2:
            return (22, 7, 11, 21, 20, 19), ()
        return (7, 11, 19), ()
    if faction == 'SpaceGiants':    # spacegiants plan 2 (R5-1, R5-2): action tiles up to round 3, behind from 4
        if rnd <= 3:
            return (19, 7, 11, 17, 22, 20, 21, 14), ()
        return (19, 7, 11, 17, 14), (22, 20, 21)
    if faction == 'Tinkeroids':     # tinkeroids plan 4 (R5-1a): these kinds, Science / Terraforming columns first
        kinds = (20, 21, 22, 11, 7, 14, 19)
        first = tuple(t for t in (_column(state, 'Science'), _column(state, 'Terraforming')) if t in kinds)
        return first + tuple(t for t in kinds if t not in first), ()
    return (), ()


def orders(state, actor, player):
    """(lead, avoid) after the B+ filter and the immediate-tile timing rule."""
    lead, avoid = table(state, actor, player)
    late = (state.get('round') or 0) < IMMEDIATE_FROM_ROUND
    lead = tuple(t for t in lead if b_plus(t, player) and not (late and t in IMMEDIATE))
    avoid = tuple(t for t in avoid if b_plus(t, player))
    return lead, avoid


def _live(scores):
    from current_actions.conservation import blocked
    return [i for i, s in enumerate(scores) if not blocked(s)]


def _best(scores, indices):
    return max(indices, key=lambda i: (scores[i][0], -i))


def _swap_to(scores, mine, top, why):
    lifted = list(scores)
    _tp()._swap(lifted, list(scores), mine, top, why)
    return lifted


def order_group(scores, members, tile, lead, avoid, player, held=()):
    """One group of variants: lift the first lead tile present, else move off an avoided top to a B+ tile that is
    not held back (`held`: the immediate-VP tiles before round 5 — never lifted as a replacement either, debate 1/1)."""
    top = _best(scores, members)
    for t in lead:
        wanted = [i for i in members if tile[i] == t]
        if wanted:
            if top in wanted:
                return scores
            pick = _best(scores, wanted)
            return _swap_to(scores, pick, top, f'advanced_lead: advanced tile {t}')
    if tile[top] in avoid:
        allowed = [i for i in members if tile[i] not in avoid and tile[i] not in held and b_plus(tile[i], player)]
        if allowed:
            pick = _best(scores, allowed)
            return _swap_to(scores, pick, top, f'advanced_lead: advanced tile {tile[pick]}, not {tile[top]}')
    return scores


def scores_adjust(env, snapshot, scores):
    """Policies.rank wrapper (installed when the switch is named)."""
    tp = _tp()
    actor, state = snapshot.get('player'), snapshot['state']
    if actor is None or not tp._guide.get(NAME):
        return scores
    phase = state.get('phase')
    if not (isinstance(phase, (dict, str)) and 'ActionPhase' in phase):
        return scores
    player = state['players'][actor]
    lead, avoid = orders(state, actor, player)
    held = IMMEDIATE if (state.get('round') or 0) < IMMEDIATE_FROM_ROUND else frozenset()
    if not lead and not avoid:
        return scores
    cands = snapshot['candidates']
    groups, tiles = {}, {}
    for i in _live(scores):
        action = cands[i]['action']
        choice = action.get('tech_tile_choice')
        if not isinstance(choice, dict) or choice.get('kind') != 'Advanced':
            continue
        tile = _column(state, choice.get('track'))
        if tile is None:
            continue
        tiles[i] = tile
        groups.setdefault(json.dumps({**action, 'tech_tile_choice': None}, sort_keys=True), []).append(i)
    changed = scores
    for members in groups.values():
        if len({tiles[i] for i in members}) < 2:
            continue
        changed = order_group(changed, members, tiles, lead, avoid, player, held)
    if changed is not scores:
        tp.switch_hit(NAME, snapshot)
    return changed


def install():
    _tp()._guide[NAME] = True
    _tp()._wrap_rank('_advanced_lead', scores_adjust)
