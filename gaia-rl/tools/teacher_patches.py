"""Opt-in correctness patches for the shared teacher trees, applied in-process.

Nothing under a teacher tree is edited; the frozen tree stays byte-identical. A teacher
spec selects a patched factory (e.g. `teacher_patches:symmetric_pass`), so results of
patched and unpatched teachers are never mixed silently.

symmetric_pass — `four_factions.value.potential` counted two things a player collects
when passing only in states where the player had *already* passed:

- the next income of the booster taken at the pass (`.7 x` its income value), and
- the held booster's pass VP (e.g. booster 6: 3 VP per unspent Gaiaformer).

An unpassed player will pass this round too and collect both, so every pass looked
2-7 points better than any other action (cycle 017: the Pass score equalled exactly that
term). The patch adds the same two terms to unpassed action-phase states: the held
booster's pass VP at the current board, and the best booster still in the pool. Both
are rule facts; no new coefficient is introduced (the income term reuses potential's own).
"""
import hashlib
import json
import os
import time

from four_factions import value as _value

_original = getattr(_value.potential, '__wrapped__', _value.potential)
RESOURCE_KEYS = ('ore', 'credits', 'knowledge', 'qic')
# Engine `round_booster_pass_vp`: booster id -> (counter, VP per unit).
BOOSTER_PASS = {1: ('labs', 3), 3: ('mines', 1), 4: ('large', 4), 6: ('formers', 3), 7: ('ts', 2),
                10: ('MostPlanetTypes', 1), 11: ('MostGaiaPlanets', 1), 14: ('MostDeepSpaceSectors', 2)}


def booster_pass_vp(state, player):
    """VP the held booster awards when `player` passes now (engine `round_booster_pass_vp`)."""
    booster = player.get('booster')
    if booster not in BOOSTER_PASS:
        return 0
    counter, per_unit = BOOSTER_PASS[booster]
    if counter == 'formers':
        count = max(0, player['gaiaformers_total']-player['resources']['spent_gaia_formers'])
    elif counter.startswith('Most'):
        from research_plans.value import final_metric
        count = final_metric(state, player, counter)
    else:
        from integrated.features import counters
        count = counters(state, player)[counter]
    return per_unit*count


def booster_income_value(booster):
    income = _value.INCOME['boosters'].get(str(booster), [0]*7)
    return .7*(_value.materials(dict(zip(RESOURCE_KEYS, income[:4]))) + .5*income[4] + .4*income[5])


def _action_phase(state):
    phase = state['phase']
    if isinstance(phase, dict) and 'ActionPhase' in phase or phase == 'ActionPhase':
        return True
    # charge_phase (lab 132j, HANDOFF E293; opt-in): a move that offers a neighbour a charge leaves the state in
    # ChargePowerPending until the neighbours answer. The ranking scores a move by the state right after it, so
    # without this the whole pass term (best booster left + the held booster's pass VP; 9.80 in the 132j decision)
    # dropped out of every mine, upgrade and range build next to a neighbour, and of nothing else. The mover is
    # still unpassed in the same action phase, so with the flag the pending state counts as the action phase.
    return bool(_guide['charge_phase'] and isinstance(phase, dict) and 'ChargePowerPending' in phase)


def _game_ended(state):
    phase = state['phase']
    return phase == 'GameEnded' or (isinstance(phase, dict) and 'GameEnded' in phase)


def symmetric_potential(state, actor, **kwargs):
    result = _original(state, actor, **kwargs)
    player = state['players'][actor]
    if state['round'] < 1 or player['passed'] or not _action_phase(state):
        return result
    result += booster_pass_vp(state, player)
    if 6-state['round'] > 0:
        result += max((booster_income_value(b) for b in state['boosters']), default=0)
    return result


symmetric_potential.__wrapped__ = _original


def install_symmetric_pass():
    """Rebind `potential` wherever the tree imported it by name."""
    import sys
    for module in list(sys.modules.values()):
        bound = getattr(module, 'potential', None)
        if bound in (_original, symmetric_potential):
            if getattr(module, '__name__', '').split('.')[0] in ('four_factions', 'faction_teachers'):
                module.potential = symmetric_potential
    _value.potential = symmetric_potential


# Every factory starts here. The wrappers it installs are process-wide, and the live worker calls the factory once per room
# (ai_worker.py): an installer that does not carry the flags of the wrapper below hides them, so the next call installed all of
# them again (5 more layers of Policies.rank per room in the deployed stack, 45 in ..._tsonward; starting places +5 VP a
# call; user 2026-12-03 「문제는 고쳐」, E518). So a call first takes the wrappers of the calls before it off; the first call is as it was.
_tree = {}      # (owner, name) -> the function there before the first factory call of this process


def _is_patch(function, seen=None):
    """Whether a function of this module is in the wrapper chain of `function` (or is it)."""
    import types
    seen = set() if seen is None else seen
    if not isinstance(function, types.FunctionType) or id(function) in seen:
        return False
    seen.add(id(function))
    return function.__module__ == __name__ or any(_is_patch(c.cell_contents, seen) for c in _cells(function))


def _cells(function):
    for cell in function.__closure__ or ():
        try:
            cell.cell_contents
        except ValueError:      # a name its function has not bound yet
            continue
        yield cell


def _fresh_tree():
    """First call: remember the functions of the loaded teacher tree. Later calls: put back those that carry our wrappers (parallel_search
    re-installs its own above them, as its install says; budget_teacher's choose, which may be newer than the first call, stays)."""
    import sys
    import types
    if _tree:
        for (owner, name), original in _tree.items():
            now = vars(owner).get(name)
            if now is original or not _is_patch(now):
                continue
            if name == 'choose':
                while now is not None and _is_patch(now):
                    now = getattr(now, '__wrapped__', None)
                original = now or original
            setattr(owner, name, original)
        return
    import bgg_openings.fixed       # noqa: F401  (these four the installers import themselves, after this point)
    import bgg_openings.planning    # noqa: F401
    import faction_teachers.clock   # noqa: F401
    import faction_teachers.paths   # noqa: F401
    root = os.path.dirname(os.path.dirname(os.path.abspath(sys.modules['four_factions.preparation'].__file__)))
    for module in list(sys.modules.values()):
        if not (getattr(module, '__file__', None) or '').startswith(root+os.sep):
            continue
        for name, value in list(vars(module).items()):
            if isinstance(value, types.FunctionType):
                _tree[module, name] = value
            elif isinstance(value, type) and value.__module__ == module.__name__:
                _tree.update({(value, k): v for k, v in vars(value).items() if isinstance(v, types.FunctionType)})


def symmetric_pass(seed, **kwargs):
    """Teacher factory: frozen A's TimedPreparationTeacher with the symmetric pass patch."""
    import four_factions.preparation   # noqa: F401  (import every user of `potential` first)
    import four_factions.teacher       # noqa: F401
    import four_factions.quick         # noqa: F401
    from four_factions.timed import TimedPreparationTeacher
    _fresh_tree()
    install_symmetric_pass()
    return TimedPreparationTeacher(seed, **kwargs)


# ── geodens_guide ──────────────────────────────────────────────────────────────────────
# Opt-in, on top of symmetric_pass. Uses the uiqoo guides B14 (Geodens) and B19 only to
# ORDER proposals and to lengthen Geodens' own look-ahead; it adds no value term, bonus,
# coefficient or prohibition. At the normal level a decision compares the current choice
# with the first proposal only, so the order decides which plan is examined at all.
#
# 1. Order (B14 §2–3, B19): once the Planetary Institute stands, Terraforming 3 and
#    Navigation 2 come before colonising (B14: "테라포밍을 시작하는 라운드에 테라포밍 3단계"),
#    then new-type colonies cheapest first (terraform steps at the current level plus the
#    QIC needed for range; a Gaia planet counts its QIC). From round 4, the next AI level
#    (B14 §3.3: QIC actions every round from round 4). Before the PI, the tree's existing
#    "PI, then a new type" plans keep their place, now cheapest target first.
# 2. Look-ahead: Geodens pays for terraforming now and is repaid by the PI's 3 knowledge per
#    new type and later incomes, so Geodens decisions compare routes at the second income
#    boundary (the frozen teacher's own horizon) while other seats keep the configured one.

GUIDE = ('B14', 'B19')

# ── faction parts (user 2026-10-19 "종족별로 적용한다", research/strategy/stack-parts.md D) ──────────
# Every faction-specific switch of the stack is read from these two tables, so "which faction has
# what" is one place. BASE_FACTION_PARTS: the parts of the base stack vm_lf_ts_ships that act on one
# faction only (the common parts act on everyone). CANDIDATE_FACTION_PARTS: the opt-in parts measured
# on the base stack (stack-parts.md B) that the ships_byfaction factory turns on for the factions where
# the measurement was positive; a faction absent from a table has none of that table's parts — the
# default for every faction not measured yet. Per-faction data tables (UIQOO_OPENINGS, ECONOMY_COUNTED,
# FACTION_TRACKS) and rule facts (Terrans' Gaia-area tokens come back charged, a Brainstone exists only
# for Taklons) stay where they are: they are not switches.
BASE_FACTION_PARTS = {
    'Geodens': frozenset({'geodens_guide',          # geodens_goals: B14 proposal order (018)
                          'geodens_two_incomes',    # install_geodens_guide: second-income look-ahead (018)
                          'geodens_r1_research'}),  # geodens_r1_goals: Economy/Science first after AC or 2RL (guide_r1 ⑥)
    'Terrans': frozenset({'terrans_gaia_late',      # _early_terrans_gaia: Gaia research last in rounds 1-3 (guide_r1 ②)
                          'track_income'}),         # 'sweet' (074+076+084: 084 charges +31.3 [+8.2, +54.5] 6/6, VP +20.3;
                                                    # user 2026-10-19 "배포 교사는 바꿔야지", E18)
    'Taklons': frozenset({'brainstone_ships',       # taklons_ship_timing_scores + brainstone_committed (053)
                          'taklons_pi_token'}),     # lf_leech_value: the PI's token per leech (046)
}
CANDIDATE_FACTION_PARTS = {
    # Terrans track_income moved to BASE_FACTION_PARTS on 2026-10-19 (084 passed, E18).
    'Geodens': frozenset({'former_use'}),           # 079, 6 pairs: charges +20.7 (4 pairs positive), thin
    'Taklons': frozenset({'opening_budget', 'budget_guard', 'opening_release'}),   # 077, 6 pairs: +23.6 (4 pairs), thin
    # Not on: Taklons track_income (076 charges -26.5 significant, VP +13.7 is not the verdict measure);
    # Xenos track_income (+14.0, CI includes 0); Geodens track_income (-35.5 significant).
    # The ten base factions without a lab measurement (user 2026-10-19 "종족별 규칙 넣고 실험 시작"): the
    # guide's research-track priority as an order rule (track_set_scores, FACTION_TRACKS from
    # research/strategy/faction-tracks-openings.md), nothing else — level caps, "never builds an
    # academy" and the like are left for the replays (HANDOFF 1: order and scope only, no new number).
    **{faction: frozenset({'track_set'}) for faction in
       ('Gleens', 'Ambas', 'Itars', 'Nevlas', 'Firaks', 'BalTaks', 'Ivits', 'Bescods', 'Lantids', 'HadschHallas')},
}


# The rest of the faction guides (user 2026-10-19 "반영 안된거부터 처리해야지"): what
# faction-tracks-openings.md says beyond the track priority — round targets for a track level
# (track_steps), level caps (track_caps) and buildings a faction does not build (building_limits) —
# plus track_set for the four Lost Fleet factions (sheden faction articles MW/SG/TK/DK, claims.csv).
# On only in ..._ships_byfaction_guide, on top of CANDIDATE_FACTION_PARTS, so byfaction (085–087) stays
# reproducible and byfaction vs byfaction_guide measures these parts alone. Order only (swaps).
GUIDE_FACTION_PARTS = {
    'Gleens': frozenset({'track_steps', 'track_caps'}),
    'Ambas': frozenset({'track_caps', 'building_limits', 'tile_prefs'}),
    'Itars': frozenset({'track_caps', 'tile_prefs'}),
    'Nevlas': frozenset({'track_caps'}),
    'Firaks': frozenset({'track_steps', 'track_caps', 'building_limits'}),
    # BalTaks academy start (user 2026-10-19 "발타크는 아카데미 스타트 시켜야지"; 086 R1 academies 0 / 12):
    # only the academy openings are targets, with the Taklons budget tools that keep the academy's ore.
    'BalTaks': frozenset({'track_steps', 'track_caps', 'building_limits', 'opening_only', 'fixed_academy',
                          'opening_budget', 'budget_guard', 'opening_release', 'tile_prefs'}),
    'Ivits': frozenset({'track_steps', 'track_caps', 'tile_prefs'}),
    'Bescods': frozenset({'track_steps', 'track_caps', 'tile_prefs'}),
    'Lantids': frozenset({'track_steps', 'track_caps', 'tile_prefs'}),
    'HadschHallas': frozenset({'track_steps', 'track_caps', 'tile_prefs', 'niche_tracks'}),
    # Geodens and Xenos (user 2026-10-20 "기존 자료에 있는 내용 쓸만하면 반영"): B14-01 tile timing, B15-02 Gaia.
    'Geodens': frozenset({'tile_prefs'}),
    'Xenos': frozenset({'niche_tracks'}),
    'Moweyds': frozenset({'track_set'}),
    'SpaceGiants': frozenset({'track_set'}),
    'Tinkeroids': frozenset({'track_set'}),
    'Darkanians': frozenset({'track_set', 'track_steps'}),
}

# The three factions with the fewest round 1-3 charges in 088 (HadschHallas 123.7, Firaks 133.1, Itars −30
# against its quartet; user 2026-10-20 "제안 순서대로 진행해"): the round-1 openings the sources agree on
# (research/strategy/conflicts/weak-factions.md) and HadschHallas' no-early-institute rule. On only in
# ..._ships_byfaction_guide_weak, on top of GUIDE_FACTION_PARTS, so 091 stays as queued. Scope only.
WEAK_FACTION_PARTS = {
    'HadschHallas': frozenset({'opening_only', 'building_limits'}),
    'Itars': frozenset({'opening_only'}),
    'Firaks': frozenset({'opening_only'}),
}

# Source parts (user 2026-10-20 "아직 테스트 하지 않은 종족들의 부품을 구현하거나, 미구현 부분 해결해"): what
# research/strategy/conflicts/ resolved for the other base factions — the BGG openings the sources agree on
# (opening_only), the PG track orders that the experiment teacher had reversed (track_steps_src: Nevlas
# Science, Lantids Economy 2, Ivits Science first) and an institute due round (building_due: Firaks, Itars).
# On only in ..._ships_byfaction_guide_src, on top of GUIDE_FACTION_PARTS (not weak_factions), so 092 and
# 093 measure separate sets. Order and scope only.
# 093 (cycles/093-guide-vs-src-4r.md): the opening lists fired fully only for Gleens (big-mine / two-building
# forecasts rarely complete in 20 s), track_steps_src fired in all three factions, Nevlas +11.2 (5 of 6 pairs).
# `source_tracks` (..._ships_byfaction_guide_srctracks) turns on track_steps_src alone, so the track order is
# judged without the opening lists (user 2026-10-21 "그렇게 해", E59 (ㄱ)).
SOURCE_TRACK_PARTS = frozenset({'track_steps_src'})
SOURCE_FACTION_PARTS = {
    'Ambas': frozenset({'opening_only'}),
    'Bescods': frozenset({'opening_only'}),
    'Gleens': frozenset({'opening_only'}),
    'Nevlas': frozenset({'opening_only', 'track_steps_src'}),
    'Lantids': frozenset({'opening_only', 'track_steps_src'}),
    'Ivits': frozenset({'track_steps_src'}),
    'Firaks': frozenset({'building_due'}),
    'Itars': frozenset({'building_due'}),
}

# Resolved parts (user 2026-10-20 "블로그, 팟캐스트 위주로 진행하고, LF 자료는 최신 자료라 더 잘 반영해야해", "다카니안은
# 상황을 많이 타지. 테라포밍을 많이 구할수 있냐 없냐", "경제랑 과학도 비슷해 …", "자료 충돌과 부품구현부터"): the conflicts
# re-judged in conflicts/base-factions.md "사용자 원칙으로 재판정" — round-1 opening order for Terrans (T1), Taklons
# (K1) and Darkanians (terraforming supply), and the Economy-or-Science first step for Nevlas and Ivits (I1, N1)
# by condition instead of a fixed order. On only in ..._ships_byfaction_guide_res, on top of SOURCE_FACTION_PARTS
# (science_when replaces track_steps_src there). Order only.
RESOLVED_FACTION_PARTS = {
    'Terrans': frozenset({'opening_res'}),
    'Taklons': frozenset({'opening_res'}),
    'Darkanians': frozenset({'opening_res'}),
    'Nevlas': frozenset({'science_when'}),
    'Ivits': frozenset({'science_when'}),
    # Second batch (user 2026-10-20 "미구현부터 구현해"): Xenos round-1 institute only with a reachable tech
    # federation (X1), Bescods institute by round 3 (M3), Itars' first track by its opening (weak-factions.md 2).
    'Xenos': frozenset({'opening_res'}),
    'Bescods': frozenset({'building_due'}),
    # Itars academy Science only (weak-factions.md 3: PG23-S01, B07-S07, SH04-S45; academy_kind_scores).
    'Itars': frozenset({'track_by_opening', 'academy_kind'}),
    # Third batch (user 2026-10-20 "미구현 항목들 개선해"): BalTaks' fixed academy is the credit (QIC) one (B2:
    # PG16-T26, PG02-S05, PG01-S12), HadschHallas keeps the no-institute rule of rounds 1-2 with the LF
    # exception (weak-factions.md 2: SH04-S23, H06 — the Rebellion in our reach, no rival able to press its 3 QIC).
    'BalTaks': frozenset({'qic_academy'}),
    # HadschHallas federation tokens (weak-factions.md 5; user "넘어가"): first token 6 credits, replay first after
    # the institute (fed_token_scores, replay_first_goal).
    'HadschHallas': frozenset({'building_limits', 'institute_rebellion', 'fed_token_credits', 'replay_first',
                               'track_by_neighbour'}),
}


# Parts that only ..._ships_menu1_all adds (E103 ②b, with the mj01 flag): Taklons' charge-4 tile (tile_prefs, K2), Xenos'
# guide tracks with AI late unless a good advanced tile sits on AI (track_set, X4: E97 (ㄱ)).
ALL_FACTION_PARTS = {
    'Taklons': frozenset({'tile_prefs'}),
    'Xenos': frozenset({'track_set'}),
    'Moweyds': frozenset({'opening_res'}),   # institute opening only with a tech federation (TECH_FEDERATION_OPENINGS)
    'Nevlas': frozenset({'tile_prefs'}),     # B19-S60 charge-4 tile not under Gaia (TILE_PREFS)
    'Geodens': frozenset({'opening_res'}),   # E106 institute start (RESOLVED_OPENINGS, SH04/SH09/MJ01-20)
    # User 2026-10-25 (lab 106 Bescods): lab openings, no academy in round 1 (faction-tracks-openings.md, PG01-S23).
    'Bescods': frozenset({'opening_res', 'building_limits'}),
}

# power_prefs (E103 ④, ships_menu1_all only): the power actions a guide ranks, used when a power action is the best
# move — another power action the guide ranks higher and still legal takes its place. Taklons B19-S46 "가장 중요한
# 파워 액션은 1테라, 그다음 2지식" (ids: 6 one terraform step, 5 two knowledge). Order only.
POWER_PREFS = {'Taklons': (6, 5)}


def power_prefs_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    order = POWER_PREFS.get(player['faction'])
    ambas = _guide.get('ambas_rules') and player['faction'] == 'Ambas'
    if ambas:                                                                 # R8-4 (E667)
        import ambas_rules
        order = ambas_rules.power_order(state)
    if not order or not (ambas or _part(player, 'mj01')):
        return scores
    act = {i: c['action'] for i, c in enumerate(snapshot['candidates']) if not blocked(scores[i])}
    if not act:
        return scores
    top = max(act, key=lambda i: scores[i][0])
    if act[top].get('type') != 'PowerAction' or act[top].get('id') not in order:
        return scores
    rank = order.index(act[top]['id'])
    better = [i for i, a in act.items() if a.get('type') == 'PowerAction' and a.get('id') in order[:rank]]
    if not better:
        return scores
    lifted = list(scores)
    _swap(lifted, list(scores), max(better, key=lambda i: scores[i][0]), top,
          f"{player['faction']} power action order {order} (B19-S46, power_prefs)")
    return lifted


def _faction_parts(faction):
    parts = set(BASE_FACTION_PARTS.get(faction, ()))
    if _guide['byfaction']:
        parts.update(CANDIDATE_FACTION_PARTS.get(faction, ()))
    if _guide['faction_guide']:
        parts.update(GUIDE_FACTION_PARTS.get(faction, ()))
    if _guide['weak_factions']:
        parts.update(WEAK_FACTION_PARTS.get(faction, ()))
    if _guide['source_parts']:
        parts.update(SOURCE_FACTION_PARTS.get(faction, ()))
    elif _guide['source_tracks']:
        parts.update(SOURCE_FACTION_PARTS.get(faction, frozenset()) & SOURCE_TRACK_PARTS)
    if _guide['resolved_parts']:
        parts.update(RESOLVED_FACTION_PARTS.get(faction, ()))
    if _guide['fed']:
        parts.update(FED_PARTS)
    if _guide['tokens']:
        parts.update(TOKEN_PARTS)
    if _guide.get('fed_plan'):
        parts.add('fed_plan')
    if _guide['track_plans']:
        parts.add('track_plans')
    if _guide['round_tile_lead']:
        parts.add('round_tile_lead')
    if _guide['plan_menu']:
        parts.update({'plan_menu', 'track_plans'})
    if _guide['mj01']:
        parts.add('mj01')
        parts.update(ALL_FACTION_PARTS.get(faction, ()))
    return parts


def _part(player, name):
    """Whether part `name` is on for this player's faction."""
    return name in _faction_parts(player['faction'])


def _colony_cost(state, player, coord):
    """(reachable now?, ore-equivalent steps + QIC) for building on `coord`; facts only."""
    from economy.teacher import RING, path_distance
    from four_factions.value import navigation
    planet = state['board']['hexes'][coord]['planet']
    starts = [s['hex'] for s in player['structures']]
    qic = max(0, (path_distance(state, starts, coord)-navigation(player)+1)//2)
    kind = planet['planet_type']
    if kind == 'Gaia':
        steps, qic = 0, qic+1
    elif kind in RING:
        steps = _terraform_steps(state, player, kind)
    elif kind == 'Asteroid':
        # Lost Fleet: Asteroid is paid with a gaiaformer (0 steps); without a free one it is examined last
        steps = 0 if _formers_free(player) else 3
    else:
        # ProtoPlanet (Lost Fleet: fixed 3 steps) / Lost planet target
        steps = 3
    return (qic > player['resources']['qic'], steps+qic)


def _target_coord(goal):
    for step in (goal, *goal.steps):
        if step.family == 'faction-action' and step.target == 'Build' and step.coord:
            return step.coord
    return None


def geodens_goals(snapshot, original):
    from four_factions.preparation import Goal
    state, actor = snapshot['state'], snapshot['player']
    player = state['players'][actor]
    if not _part(player, 'geodens_guide'):
        return original
    tracks = player['research_tracks']
    pi = any(s['kind'] == 'PlanetaryInstitute' for s in player['structures'])
    colonies = [g for g in original if _target_coord(g)]
    others = [g for g in original if not _target_coord(g)]
    colonies.sort(key=lambda g: _colony_cost(state, player, _target_coord(g)))
    research = []
    if pi:
        if tracks['terraforming'] < 3:
            research.append(Goal('Geodens-Terraforming-3', 'research', target='Terraforming', level=3,
                                 sources=GUIDE))
        if tracks['navigation'] < 2:
            research.append(Goal('Geodens-Navigation-2', 'research', target='Navigation', level=2,
                                 sources=GUIDE))
    if state['round'] >= 4 and tracks['ai'] < 5:
        research.append(Goal(f'Geodens-ArtificialIntelligence-{tracks["ai"]+1}', 'research',
                             target='ArtificialIntelligence', level=tracks['ai']+1, sources=GUIDE))
    return research + colonies + others


def install_geodens_guide():
    import four_factions.preparation as preparation
    import faction_teachers.paths as paths
    original_goals = getattr(paths.goals, '__wrapped__', paths.goals)

    def goals(snapshot):
        return geodens_goals(snapshot, original_goals(snapshot))
    goals.__wrapped__ = original_goals
    paths.goals = goals

    original_rollout = getattr(preparation.rollout, '__wrapped__', preparation.rollout)

    def rollout(env, snapshot, *args, **kwargs):
        if not _part(snapshot['state']['players'][snapshot['player']], 'geodens_two_incomes'):
            return rollout.__wrapped__(env, snapshot, *args, **kwargs)
        configured = preparation.reached_horizon   # budget_teacher.set_horizon may wrap it
        preparation.reached_horizon = getattr(configured, '__wrapped__', configured)
        try:
            return rollout.__wrapped__(env, snapshot, *args, **kwargs)
        finally:
            preparation.reached_horizon = configured
    rollout.__wrapped__ = original_rollout
    preparation.rollout = rollout


def geodens_guide(seed, **kwargs):
    """Teacher factory: symmetric_pass plus the Geodens proposal order and look-ahead."""
    teacher = symmetric_pass(seed, **kwargs)
    install_geodens_guide()
    return teacher


# Rejected cycles 019 (calibrated_value), 021 (family/xenos rotation) and 022 (quartet_guide)
# were removed on 2026-10-09; their code is in git history before that date.
# Removed on 2026-10-19 (user: "기각은 없애야"; research/strategy/stack-parts.md C, git history
# before commit 12b1456's successor): booster_lookahead (026), distinct_search (030–033), academy_r1
# (041), sheden_r1 (042), vp1 + leech rule (045), reach parts (048–051), the when / tech_when /
# guide_more families (054–060, about 60 flags), geodens_prior and guide_r1 part 5 (064),
# opening_label / label_value (065, 066, 078), instant_forming and geodens_b14_tech (071–077).


# ── guide_values ───────────────────────────────────────────────────────────────────────
# Opt-in, on top of geodens_guide. User decision (2026-10-05): the uiqoo guides' common
# material is applied with its numbers. `potential` (Terrans, Taklons, Geodens: root
# ranking and rollout leaves) keeps every term it had, but prices resources, power, income,
# boosters, planets and explored ships with tools/guide_value.py (LF01/LF02 charge values,
# 1 VP = 1.5 charges at rounds 4-5). Its old hand prices were: QIC 2.5 VP (guide 4.7),
# knowledge 2.0 (2.7), credits 1.2 (0.8), income x0.7 per round left, a 2-VP structure /
# ship term, and stock resources at 1/3 VP from the first decision of round 6.
# Xenos (the legacy contextual teacher) gets the same resource prices at the 1.5 anchor.


_guide = {'qic_reach': True,            # False: install_guide_r1 (QIC priced once)
          'track_income': True,         # False: install_guide_r1 (research levels priced once)
          'lf_tables': False,           # True: guide_r1_charge3_lf (ships, green tokens, pass tiles)
          'lf_tiles': False,            # True: guide_r1_charge3_lf_tiles (standard tiles 6, 8, 12)
          'charge_vp': False,           # True: guide_r1_charge3_lf_tiles (VP held kept in charge_value)
          'lf_more': False,             # True: guide_r1_charge3_lf_more (see lf_more_value)
          'lf_frozen': False,           # True: guide_r1_charge3_lf_more_vm_lf (see install_lf_frozen)
          'station_gain': None,      # charges: base gain of a cheap trading station (3 credits + 2 ore) after its face cost; building value per TS/lab/PI/academy = gain + 11.6 (3*1.2 + 2*4, guide_value.CHARGE). None = off; a dict {round: gain} sets the gain per round (missing round = 0 value; round >= 6 uses station_gain_r6 when set) (owner 2026-12-19, E834; dict E851)
          'station_gain_r6': None,   # round 6 base gain of a cheap TS at final-scoring prices: building value = gain + 2.5 ((3+2)/3 VP * 1.5). None = same building value as rounds 1-5 (with a dict station_gain it is the only round >= 6 value)
          'ts_chain_direct': False,     # True: guide_r1_charge3_lf_more_vm_lf_ts (see ts_chain_scores)
          'knowledge_spend': False,     # True: guide_r1_charge3_lf_more_vm_lf_ts (see knowledge_spend_scores)
          'fed_progress_fixed': False,  # owner 2026-12-21 (E858): fed_progress3 counts 2 charges per power, no fed_next plan/satellite discount
          'leech_a': None,  # float charges per own building with an opponent building within 2 hexes; replaces leech_value/lf_leech_value (owner 2026-12-21 「리치 이득을 모든 건물에서 전부 빼봐. +a로만 남겨」, E866)
          'income_all': None,           # float: income_term counts every remaining round's income x this factor (owner 2026-12-21 「수입 가중 0.5」, E858); wins over income_next
          'income_next': None,         # float: income_term counts only the next round's income x this factor (owner 2026-12-20, E843)
          'resource_balance': False,   # True: stock credits count only up to 1.8 x (ore + ore income), B1-1 (guide_value.balanced_materials)
          'ship_setup': False,          # True: guide_r1_charge3_lf_more_vm_lf_ts (see ship_setup_scores)
          'value_max': False,           # True: guide_r1_charge3_lf_more_vm (see install_value_max)
          'byfaction': False,           # True: ..._ships_byfaction (CANDIDATE_FACTION_PARTS on)
          'faction_guide': False,       # True: ..._ships_byfaction_guide (GUIDE_FACTION_PARTS on as well)
          'weak_factions': False,       # True: ..._ships_byfaction_guide_weak (WEAK_FACTION_PARTS on as well)
          'source_parts': False,        # True: ..._ships_byfaction_guide_src (SOURCE_FACTION_PARTS on as well)
          'source_tracks': False,       # True: ..._ships_byfaction_guide_srctracks (track_steps_src of SOURCE_FACTION_PARTS only)
          'resolved_parts': False,      # True: ..._ships_byfaction_guide_res (RESOLVED_FACTION_PARTS on as well)
          'fed': False,                 # True: ..._ships_fed (fed_compare + fed_cluster for every faction)
          'tokens': False,              # True: ..._ships_tokens (token_compare + track_race + race_prune)
          'ship_adjacent_mine': False,  # True: ..._ships_shipmine (see ship_adjacent_mine_scores)
          'endgame_prices': False,      # True: ..._ships_endgame (round 6 stock at the final-scoring rates)
          'track_plans': False,         # True: ..._ships_plans (a research step compared as the plan it opens)
          'fed_plan': False,            # True: ..._tier_prune_fedplan (federation planned from adjacent power 3)
          'round_tile_lead': False,     # True: ..._ships_roundtile (the goals this round's tile scores lead)
          'plan_menu': False,           # True: ..._ships_menu (one plan menu: tile, federation, token, track, ability)
          'menu_first': 3,              # plan_menu front slots (MENU_FIRST); ..._ships_menu1 sets 1 (E89 (ㄷ) B')
          'mj01': False,                # True: ..._ships_menu1_all (MJ01 Lost Fleet track corrections, see MJ_TRACK_CAPS)
          'opening_needs': False,       # True: ..._ships_byfaction_guide and above (E488, see OPENING_NEEDS)
          'booster_tier': False,       # True: ..._ships_menu1_all_tier (starting booster by tier, see booster_tier_scores)
          'pass_last': False,           # True: ..._ships_menu1_all_tier_passlast (last seat to pass plays its positive actions first, see pass_last_scores)
          'ship_now': False,            # True: ..._all_tier_passlast_shipnow (a ship entry's share for this round only up to what it opens, see ship_now_scores)
          'charge_phase': False,        # True: ..._passlast_shipnow_chargephase (the pass term also in ChargePowerPending, see _action_phase)
          # Opt-in parts measured and not in the base stack (stack-parts.md B; per-faction candidates):
          'former_use': False,          # True: ..._ships_former (see install_former_use)
          'opening_budget': False,      # True: ..._ships_budget (see opening_budget_scores)
          'budget_guard': False,        # True: with opening_budget (see opening_budget_scores)
          'opening_release': False,     # True: install_opening_release
          'academy_economy': False,     # True: install_academy_economy (see academy_economy_scores)
          'research_when_land': False}  # True: ..._ships_land (see research_when_land_scores)


_POWER_VALUE = {'Mine': 1, 'TradingStation': 2, 'ResearchLab': 2, 'PlanetaryInstitute': 3, 'Academy': 3}


def _structure_power(structure):
    kind = structure['kind']
    kind = next(iter(kind)) if isinstance(kind, dict) else kind
    return _POWER_VALUE.get(kind, 0)


def federation_progress(state, player):
    """User (2026-10-07): progress toward the next federation. The largest group of unfederated
    buildings (chained within 2 hexes, one satellite apart) is worth its share of power value 7
    of a base federation token (LF01, 18 charges). A formed federation moves those buildings out
    and its token reward into VP/stock."""
    import guide_value as gv
    # E849 (owner 2026-12-20): federations can still form in round 6; progress left after our last action is lost.
    if state['round'] >= 6 and (player.get('passed') or _game_ended(state)):
        return 0.0
    federated = set(map(str, player.get('federated_hexes') or []))
    left = [s for s in _fed_buildings(state, player) if str(s['hex']) not in federated and _structure_power(s)]
    if _guide.get('fed_absorb'):
        left += _coming_mines(state, player, federated)
    # fed_plan (user 2026-11-27): a set holds at most FED_PLAN_TWO_POWER two-power buildings, so a third one in
    # a group adds nothing here (the TSx3 + mine exception is a plan fallback only, see fed_plan_goals).
    capped = _part(player, 'fed_plan')
    if _guide.get('fed_progress3'):
        return _federation_progress3(state, player, left, capped, float(_guide['fed_progress3']), federated)
    best, seen = 0, set()
    for i in range(len(left)):
        if i in seen:
            continue
        group, two, todo = 0, 0, [i]
        seen.add(i)
        while todo:
            j = todo.pop()
            p = _structure_power(left[j])
            if capped and p == 2:
                two += 1
                p = p if two <= FED_PLAN_TWO_POWER else 0
            group += p
            for k in range(len(left)):
                if k not in seen and _value.distance(left[j]['hex'], left[k]['hex']) <= 2:
                    seen.add(k)
                    todo.append(k)
        best = max(best, group)
    return gv.to_vp(state, gv.FEDERATION_TOKEN*min(best, gv.FEDERATION_POWER)/gv.FEDERATION_POWER)


FED_PROGRESS_GOAL = 3       # fed_progress3: federations a seat aims for (E406 PPO start gate)
FED_PROGRESS_PER_POWER = 2.0  # fed_progress3: charges per building power of progress (owner E847 「파워 2로 해」), every faction incl. Xenos (threshold 6 -> 12); the token reward itself is valued elsewhere
FED_PROGRESS_CHARGES = 7*FED_PROGRESS_PER_POWER   # one 7-power federation of progress (14)
BIG_POWER_TILE = 6         # standard tech tile: planetary institute and academies have power value 4


def _fed_threshold(player):
    """Rulebook p.14: power value 7; Xenos with their planetary institute need 6 (faction board)."""
    institute = any(_structure_kind(s) == 'PlanetaryInstitute' for s in player['structures'])
    return 6 if player['faction'] == 'Xenos' and institute else 7


def _structure_kind(structure):
    kind = structure['kind']
    return next(iter(kind)) if isinstance(kind, dict) else kind


def _fed_power(player, structure, state=None):
    """_structure_power plus the power-4 tech tile (rulebook p.13/24: every big building — the institute and both
    academies — while the tile is not covered by an advanced tile), plus _gray_bonus when the state is given."""
    active = set(player.get('tech_tiles') or ()) - set(player.get('covered_tech_tiles') or ())
    big = _structure_kind(structure) in ('PlanetaryInstitute', 'Academy')
    return _structure_power(structure) + int(big and BIG_POWER_TILE in active) \
        + (_gray_bonus(state, player, structure['hex']) if state else 0)


# fed_engine_power (E530-E531, off by default): the federation power of the teacher left out two things the engine counts
# (bescods_home_planet_power_bonus, player_has_untracked_lost_planet_mine): +1 for every building of Bescods with their institute
# on a gray (Titanium) planet, and the mine on the Lost Planet, which is not in `structures`.
def _gray_bonus(state, player, coord):
    if not _guide.get('fed_engine_power') or player['faction'] != 'Bescods' \
            or not any(_structure_kind(s) == 'PlanetaryInstitute' for s in player['structures']):
        return 0
    planet = (state['board']['hexes'].get(str(coord)) or {}).get('planet') or {}
    return int(planet.get('planet_type') == 'Titanium' and not planet.get('is_gaia_formed'))


def _lost_mine(state, player):
    """Hex of our mine on the Lost Planet, or None (always None without fed_engine_power)."""
    coord = state['board'].get('lost_planet') if _guide.get('fed_engine_power') else None
    if coord is None or player.get('player_id') is None or any(str(s['hex']) == str(coord) for s in player['structures']):
        return None
    planet = (state['board']['hexes'].get(str(coord)) or {}).get('planet') or {}
    return str(coord) if planet.get('owner') == player['player_id'] else None


def _fed_buildings(state, player):
    """Our structures and the Lost Planet mine: what a federation can be made of."""
    lost = _lost_mine(state, player)
    return player['structures'] if lost is None else [*player['structures'], {'hex': lost, 'kind': 'Mine'}]


def _fed_two_cap(state, player, power):
    """fed_reach's two_cap: the cap is on trading stations and labs (user 2026-11-27), the buildings of power 2 without _gray_bonus.
    With a gray planet among `power` they are named, since a gray mine is worth 2 and a gray trading station 3."""
    if not _part(player, 'fed_plan'):
        return None
    gray = {h: _gray_bonus(state, player, h) for h in power}
    if not any(gray.values()):
        return FED_PLAN_TWO_POWER
    return FED_PLAN_TWO_POWER, frozenset(h for h, p in power.items() if p-gray[h] == 2)


def _federations_formed(player):
    """Federation tokens held minus the ones not won by forming (terraforming level 5; Gleens institute)."""
    tokens = len(player.get('federation_tokens') or ()) + len(player.get('gray_federation_tokens') or ())
    tokens -= int((player.get('research_tracks') or {}).get('terraforming') == 5)
    tokens -= int(player.get('faction') == 'Gleens'
                  and any(_structure_kind(s) == 'PlanetaryInstitute' for s in player['structures']))
    return max(0, tokens)


def _capped_components(state, player, structures, capped, threshold):
    """Sum over directly adjacent components of their power, each counted up to the threshold."""
    hexes = [str(s['hex']) for s in structures]
    total, seen = 0, set()
    for i in range(len(structures)):
        if i in seen:
            continue
        group, two, todo = 0, [], [i]
        seen.add(i)
        while todo:
            j = todo.pop()
            p = _fed_power(player, structures[j], state)
            if capped and _structure_power(structures[j]) == 2:     # trading station or lab, also one worth 3 on a gray planet
                two.append(p)
            else:
                group += p
            near = set(_hex_neighbors(hexes[j]))
            for k in range(len(structures)):
                if k not in seen and hexes[k] in near:
                    seen.add(k)
                    todo.append(k)
        total += min(group+sum(sorted(two)[-FED_PLAN_TWO_POWER:]), threshold)
    return total


def _federation_progress3(state, player, left, capped, weight, federated=frozenset()):
    """fed_progress3 (user 2026-12-01 「그걸 바꾸고 전력 가중치를 조정해보자」 → w 2, debate 1/1): progress toward
    FED_PROGRESS_GOAL federations, not only the next one. Buildings directly adjacent to each other cannot be split
    into two federations and a new federation may not touch an old one (rulebook p.14), so every directly adjacent
    component counts its power only up to the threshold; the sum is capped at the federations still to form.
    The weight is split so forming a federation stays neutral: the first share (weight 1) is the old term and is
    paid out by the token when the federation forms; the extra (weight-1) share counts formed federations as full
    thresholds and so is kept after forming.
    Formed federations keep no progress above the threshold (owner 2026-12-20, E848): power a federation holds above
    it is wasted by the rules, and upgrading a federated or absorbed building adds nothing (E847 debate: 3 · 3 · 2
    used to keep 1)."""
    import guide_value as gv
    threshold = _fed_threshold(player)
    formed = _federations_formed(player)
    remaining = max(0, FED_PROGRESS_GOAL - formed)
    total = _capped_components(state, player, left, capped, threshold)
    near = total
    if _guide.get('fed_next') and not _guide.get('fed_progress_fixed') and remaining and left and player['faction'] not in FED_TS_FIRST_EXCEPT:
        # fed_next (E492): every federation still to form, one after the other, from the buildings outside (_fed_next).
        held, satellites, limit = _fed_next(state, player, {str(s['hex']): _fed_power(player, s, state) for s in left})
        near = held - satellites/(limit+1)
    open_share = min(near, remaining*threshold)
    goal_share = min(formed*threshold + total, FED_PROGRESS_GOAL*threshold)
    charges = FED_PROGRESS_PER_POWER*(open_share + (weight-1)*goal_share)
    return gv.to_vp(state, charges)


FED_TOKEN_OF_POWER = 3      # federation token kind that gives 2 power tokens (rulebook p.14)


def _fed_token_limit(state, player):
    """Satellites we can place and still hold FED_TOKENS_LEFT tokens after the reward, as fed_tokens asks; tokens in the Gaia
    area come back, so they count. Round 6: what is in the bowls now, nothing has to be left."""
    if (state.get('round') or 0) >= FED_TOKENS_LAST_ROUND:
        power = player['resources']['power']
        return sum(power.get(k) or 0 for k in ('bowl1', 'bowl2', 'bowl3'))
    tokens = _power_tokens(player)
    gain = 2*(FED_TOKEN_OF_POWER in ((state.get('research_board') or {}).get('federation_tokens') or ()))
    return max(0, min(tokens, tokens+gain-_fed_tokens_left(player)))


def _fed_sat_caps(player, state=None):
    """The most satellites of each federation still to form, by position (owner 2026-12-13, E691: first 3, later 5;
    E733: first 4 in every round)."""
    import owner_bans
    if _federations_formed(player) == 0:
        first = owner_bans.first_sat_max(state) if state is not None else owner_bans.FED_SAT_FIRST_MAX
        return (first, owner_bans.FED_SAT_MAX)
    return (owner_bans.FED_SAT_MAX,)


def _fed_satellite_limit(state, player):
    """Satellites the next federation may use: what the tokens pay (_fed_token_limit), capped by the owner limit
    (owner_bans: first federation 4 (E733), later 5)."""
    return min(_fed_sat_caps(player, state)[0], _fed_token_limit(state, player))


def _fed_reach(state, player, power):
    """(power, satellites, limit): the most power of the buildings {hex: power} one first federation can hold within the
    satellite limit, up to the threshold, with the fewest satellites."""
    import fed_reach
    board = state['board']
    ships = {str(c) for c in (board.get('spaceship_tiles') or {}).values()}
    space = [h for h, c in board['hexes'].items() if not c.get('planet') and not c.get('structures') and h not in ships]
    points = fed_reach.front(space, power, _fed_two_cap(state, player, power))
    limit = _fed_satellite_limit(state, player)
    return (*fed_reach.reach(points, limit, _fed_threshold(player)), limit)


def _fed_next(state, player, power, limit=None, count=FED_PROGRESS_GOAL):
    """(power, satellites, limit) over all federations still to form (FED_PROGRESS_GOAL; at most `count`) of the buildings outside {hex: power}:
    the next one within the satellites we can pay, then the one after it from what is left (fed_reach.plan). A new federation
    may not touch an old one (rulebook p.14), so the space next to ours is closed. After the first federation the tokens are
    spent and come back until the next one, so before round 6 at least FED_SITE_SATELLITES are planned with."""
    import fed_reach
    board = state['board']
    federated = {str(h) for h in player.get('federated_hexes') or ()}
    closed = federated | {str(n) for h in federated for n in _hex_neighbors(h)}
    closed |= {str(c) for c in (board.get('spaceship_tiles') or {}).values()}
    space = [h for h, c in board['hexes'].items() if not c.get('planet') and not c.get('structures') and h not in closed]
    if limit is None:
        limit = _fed_token_limit(state, player)
        if federated and (state.get('round') or 0) < FED_TOKENS_LAST_ROUND:
            limit = max(limit, FED_SITE_SATELLITES)
    feds = fed_reach.plan(space, power, limit, _fed_threshold(player),
                          min(count, max(0, FED_PROGRESS_GOAL-_federations_formed(player))),
                          _fed_two_cap(state, player, power), _fed_sat_caps(player, state))
    return sum(f[0] for f in feds), sum(f[1] for f in feds), limit


FED_ONLY_FORMED = 1e6       # fed_only: one federation formed is worth more than any power held ...
FED_ONLY_HELD = 1e3         # ... and one power held for the next federations more than any difference of the old value


def fed_only_leaf(state, player, last_round):
    """{'formed', 'held', 'satellites'}: federations formed, and the power our buildings outside already hold for the ones still
    to form (_fed_next, up to the threshold each). Nothing is held for later at the end of the game."""
    formed, held, satellites = _federations_formed(player), 0, 0
    if not last_round and formed < FED_PROGRESS_GOAL:
        federated = {str(h) for h in player.get('federated_hexes') or ()}
        left = [s for s in _fed_buildings(state, player) if str(s['hex']) not in federated and _structure_power(s)]
        left += _coming_mines(state, player, federated)
        if left:
            held, satellites, _ = _fed_next(state, player, {str(s['hex']): _fed_power(player, s, state) for s in left})
    return {'formed': formed, 'held': held, 'satellites': satellites}


def install_fed_only():
    """fed_only (user 2026-12-03 「지금 점수 다 버리고 연방만 하라해도 못하지?」 → 「한번 해봐」, E504; a diagnosis, not a candidate):
    a comparison is worth its federations formed at the horizon, then the power held for the next ones, and the old value only
    breaks ties. Every plan keeps what it was made of under `fed_only` (old value included), so the decision log answers how
    often the federations differed and what the old value would have played. Only the comparison changes: the ranking, which
    moves are compared, how a rollout goes on and the horizon stay."""
    import four_factions.preparation as p
    if getattr(p.rollout, '_fed_only', False):
        return
    inner_rollout, inner_leaf, seen = p.rollout, p.leaf_value, {}

    def leaf_value(snapshot, actor, root_player, *args, **kwargs):      # the value is unchanged, the end state is only read
        state = snapshot['state']
        seen['leaf'] = fed_only_leaf(state, state['players'][actor], seen.get('round', 0) >= 6)
        return inner_leaf(snapshot, actor, root_player, *args, **kwargs)

    def rollout(env, snapshot, *args, **kwargs):
        seen.clear()
        seen['round'] = snapshot['state']['round']                      # round 6 is compared at the end of the game
        result = inner_rollout(env, snapshot, *args, **kwargs)
        if result.get('complete') and 'leaf' in seen:
            leaf = seen['leaf']
            result['fed_only'] = {**leaf, 'old': round(result['value'], 2)}
            result['value'] += FED_ONLY_FORMED*leaf['formed'] + FED_ONLY_HELD*leaf['held']
        return result
    rollout.__dict__.update(inner_rollout.__dict__)
    rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
    rollout._fed_only = True
    leaf_value.__wrapped__ = getattr(inner_leaf, '__wrapped__', inner_leaf)
    p.rollout, p.leaf_value = rollout, leaf_value


def _coming_mines(state, player, federated):
    """fed_absorb (user 2026-11-28 「포밍할 예정인 행성이 강제 편입되는데 그것도 계산 안 되고」, known-bad 37, E383): our
    planets without a building (a Gaia project under way or a formed Gaia planet) as coming mines of power 1. One next
    to our federation joins it when built (engine: 146 step 172 mine -12,5 in federated_hexes at 174), so it is left
    out — the potential then shows the loss of forming a federation beside a planned mine."""
    touching = federated | {n for h in federated for n in _hex_neighbors(h)}
    actor, lost = player.get('player_id'), _lost_mine(state, player)        # the Lost Planet mine stands already (_fed_buildings)
    return [{'hex': coord, 'kind': 'Mine'} for coord, cell in state['board']['hexes'].items()
            if (cell.get('planet') or {}).get('owner') == actor and actor is not None
            and not cell.get('structures') and coord not in touching and coord != lost]


def _leech_a_value(state, player):
    """E866: flat leech_a charges per own building with another player's building within 2 hexes."""
    import guide_value as gv
    others = [b['hex'] for other in state['players'] if other is not player for b in other['structures']]
    count = sum(any(_value.distance(a['hex'], b) <= 2 for b in others) for a in player['structures'])
    return gv.to_vp(state, float(_guide['leech_a'])*count)


def leech_value(state, player):
    """User (2026-10-07): power charges still to come from neighbours — each opponent with a
    building within 2 hexes of ours, LEECH_PER_NEIGHBOR charges for every round left."""
    if _guide.get('leech_a') is not None:
        return _leech_a_value(state, player)
    import guide_value as gv
    mine = [s['hex'] for s in player['structures']]
    neighbors = sum(any(_value.distance(a['hex'], b) <= 2 for a in other['structures'] for b in mine)
                    for other in state['players'] if other is not player)
    rounds = 7-max(state['round'], 1)
    return gv.to_vp(state, gv.LEECH_PER_NEIGHBOR*min(neighbors, gv.LEECH_NEIGHBORS_MAX)*rounds)


def lf_research_options(state, player):
    """four_factions.value.research_options at the LF prices, with advanced tiles valued by
    lf_advanced_option."""
    import copy
    import guide_value as gv
    v = _value
    horizon = max(0, 6-state['round'])
    if not horizon:
        return 0.0
    result = 0.0
    current = v.production(state, player, include_booster=False)
    if player['resources']['knowledge']+current[2] >= 4:
        for track in ('economy', 'science'):
            if player['research_tracks'][track] != 1:
                continue
            after = copy.deepcopy(player)
            after['research_tracks'][track] = 2
            future = v.production(state, after, include_booster=False)
            delta = {k: max(0, future[i]-current[i]) for i, k in enumerate(v.RESOURCE_KEYS)}
            result += .5*horizon*gv.materials(state, delta)
    active = set(player['tech_tiles'])-set(player['covered_tech_tiles'])
    # E849 (owner 2026-12-20): with lf_tables the flip is valued by green_tokens_value (GREEN_TOKEN 10); the token share here would count it twice.
    if player['federation_tokens'] and active and not _guide.get('lf_tables'):
        tracks = ('terraforming', 'navigation', 'ai', 'gaia', 'economy', 'science')
        options = []
        for track, tile in zip(tracks, state['research_board']['advanced_tech_tiles']):
            if tile is not None:
                proximity = (0, 0, .1, .25, .4, .4)[player['research_tracks'][track]]
                options.append(proximity*lf_advanced_option(state, player, tile))
        result += max(options, default=0)
    return result


def standard_tiles_value(state, player, active, horizon):
    """User (2026-10-07): standard tiles 6 (big buildings' power +1) and 12 (+1 range) have no
    standing value; their effect shows in the round-4 rollout. Tile 8 (3 VP per mine built on a
    Gaia planet) pays only for mines built after it: the planets now being Gaia-formed plus the
    one or two more the player will still form (as for pass tiles). Replaces the frozen
    0.5 VP x rounds left for these three tiles."""
    if 8 not in active or not horizon:
        return 0.0
    more = 2 if horizon >= 3 else 1
    return 3*(player.get('gaiaformers_deployed', 0)+more)


def lf_advanced_option(state, player, tile):
    """Pass tiles (user 2026-10-07): VP per pass x (current count + the one or two more the
    player will still build) x passes left, without the frozen 0.6 discount. Other tiles keep
    the frozen advanced_option."""
    import guide_value as gv
    from integrated.features import counters, PASS, EVENT, RESOURCE_ACTIONS
    horizon = max(0, 6-state['round'])
    if _guide['lf_more'] and tile in EVENT:
        # one or two triggers a round (EVENT_USES_PER_ROUND) for this round and those left
        return gv.EVENT_USES_PER_ROUND*(horizon+int(not player['passed']))*EVENT[tile][1]
    if _guide['lf_more'] and tile in RESOURCE_ACTIONS:
        available = tile not in player['advanced_tech_tile_special_actions_used_this_round']
        uses = horizon + int(available and not player['passed'])
        return uses*gv.to_vp(state, gv.SPECIAL_ACTION[tile])
    if tile not in PASS:
        return _value.advanced_option(state, player, tile)
    passes = horizon + int(not player['passed'])
    if not passes:
        return 0.0
    counter, vp = PASS[tile]
    more = 2 if passes >= 3 else 1
    return passes*vp*(counters(state, player)[counter]+more)


def _track_income(state, player):
    """The Economy and Science tracks' share of the income vector (four_factions.value.production)."""
    from four_factions.value import INCOME
    economy = INCOME['economy'][state['research_board']['economy_research_tile_side']][player['research_tracks']['economy']]
    science = INCOME['science'][player['research_tracks']['science']]
    return [a+b for a, b in zip(economy, science)]


# track_income 'sweet' (user 2026-10-18 "track_income 다시 해봐. 단 모든 종족이 다 경제 좋다고 올려버리면
# 안되고"): the Economy and Science levels' income counts again, but only where the faction guides send the
# faction — Economy up to the level the faction's guide names (ECONOMY_COUNTED; the default 2 from B18-03
# "메리트 없으면 경제 2", B17-03 "경제 2 필수", B15-03; Geodens 3 from B14-03 "3경제/3과학"; Terrans 4 from
# PG18-T20 "경제 4에 머물고" and B4-02; HadschHallas and Darkanians 4 from "경제 2·4"), every level when
# Economy is the faction's first guide track (FACTION_TRACKS: Nevlas, Firaks, Ivits, HadschHallas, Darkanians),
# Science only when it is a guide track at all. The rest stays priced once, at 16 charges per level
# (install_guide_r1). Scope only, the levels are the sources' (user 04:25 "경제 왜 2렙까지만이야").
ECONOMY_SWEET = 2
ECONOMY_COUNTED = {'Geodens': 3, 'Terrans': 4, 'HadschHallas': 4, 'Darkanians': 4}


def _track_income_excess(state, player):
    """Track income left uncounted under track_income 'sweet' (see above)."""
    from four_factions.value import INCOME
    faction = player['faction']
    tracks = _faction_tracks(player)
    economy = INCOME['economy'][state['research_board']['economy_research_tile_side']]
    level = player['research_tracks']['economy']
    counted = level if tracks[:1] == ('economy',) else min(level, ECONOMY_COUNTED.get(faction, ECONOMY_SWEET))
    if _part(player, 'mj01'):
        cap = _economy_cap(state)
        if _guide.get('darkanians_rules') and faction == 'Darkanians':           # R4-1 Economy 4 when it pays (E676)
            import darkanians_rules
            cap = darkanians_rules.economy_counted(state, player, cap)
        counted = min(counted, cap)
    excess = [a-b for a, b in zip(economy[level], economy[counted])]
    if 'science' not in tracks:
        excess = [a+b for a, b in zip(excess, INCOME['science'][player['research_tracks']['science']])]
    return excess


FINAL_RESOURCES_PER_VP = 3     # rulebook p.18 / scoring.rs: 1 VP per 3 ore, credits and knowledge
FINAL_RESEARCH_VP = 4          # 4 VP per research level reached among 3, 4 and 5


def endgame_stock_vp(player):
    """What the final scoring pays for the stock held now (fractions kept so the ranking keeps a slope)."""
    res = player['resources']
    # Owner 2026-12-19 house rule (engine scoring.rs): QIC and Area III power (Brainstone there = 3) count too.
    power = res.get('power') or {}
    brainstone_iii = 3 if power.get('brainstone') == 'Area3' else 0
    stock = (res.get('ore', 0) + res.get('credits', 0) + res.get('knowledge', 0) + res.get('qic', 0)
             + power.get('bowl3', 0) + brainstone_iii) / FINAL_RESOURCES_PER_VP
    levels = sum(min(3, max(0, level - 2)) for level in player['research_tracks'].values())
    return stock + FINAL_RESEARCH_VP*levels


def former_qic_value(state, player):
    """former_qic (user 2026-12-02, E462): BalTaks turn a Gaiaformer into 1 QIC every round (PG14-S13, "at most 18 QIC"
    from 3 formers x 6 rounds, so this is an upper bound: formers used for normal forming give less); PG14-S15 convert
    the rest before passing; formers spent on asteroids are gone (PG24-S05). An unused former counts as the QIC it can
    become now, so converting early gains nothing (our inference, no source). No limit on normal Gaia forming (PG14-S07)."""
    import guide_value as gv
    if player['faction'] != 'BalTaks':
        return 0.0
    kept = max(0, player['gaiaformers_total'] - player['resources'].get('spent_gaia_formers', 0))
    result = gv.incomes_value(state, [0, 0, 0, kept, 0, 0, 0])
    if state['round'] >= 1 and not player['passed']:
        ready = max(0, kept - player['gaiaformers_deployed'] - player.get('gaiaformers_in_gaia_area', 0))
        result += gv.materials(state, {'qic': ready})
    return result


def station_value(state):
    """Charges per building at trading-station level or above (E834); 0 when station_gain is None."""
    import guide_value as gv
    gain = _guide.get('station_gain')
    if gain is None:
        return 0.0
    if isinstance(gain, dict):
        if state['round'] >= 6 and _guide.get('station_gain_r6') is not None:
            return _guide['station_gain_r6'] + (3+2)/3*gv.CHARGES_PER_VP[6]
        gain = gain.get(state['round'])
        if gain is None:
            return 0.0
    value = gain + 3*gv.CHARGE['credits'] + 2*gv.CHARGE['ore']
    if state['round'] >= 6 and _guide.get('station_gain_r6') is not None:
        value = _guide['station_gain_r6'] + (3+2)/3*gv.CHARGES_PER_VP[6]
    return value


def income_term(state, player):
    import guide_value as gv
    v = _value
    income = v.production(state, player, include_booster=False)
    track_income = _guide['track_income']
    if track_income is False and _part(player, 'track_income'):
        track_income = 'sweet'
    if track_income == 'sweet':
        income = [a-b for a, b in zip(income, _track_income_excess(state, player))]
    elif not track_income:
        # research_value already prices every level at 16 charges "for the research advance"
        # (LF01 §2.4), so the Economy/Science levels' income is not counted a second time.
        income = [a-b for a, b in zip(income, _track_income(state, player))]
    if _guide.get('income_all') is not None:
        return float(_guide['income_all']) * gv.incomes_value(state, income)
    if _guide.get('income_next'):
        return float(_guide['income_next']) * gv.income_value(state, income) if state['round'] < 6 else 0.0
    return gv.incomes_value(state, income)


def guide_potential(state, actor, *, home=None, guide_tracks=False):
    import guide_value as gv
    v = _value
    phase = state['phase']
    if isinstance(phase, dict) and 'Ended' in phase:
        return float(dict(phase['Ended']['final_scores'])[actor])
    player = state['players'][actor]
    horizon = max(0, 6-state['round'])
    result = player['vp'] + v.standings(state, actor)
    power = player['resources']['power']
    if not horizon and (_guide['endgame_prices'] or _part(player, 'endgame_prices')):
        # endgame_prices (user 2026-10-20, 090 p003 Terrans: 9 QIC held in round 6 while the Twilight
        # token replay — 3 QIC for 8 VP — ranked −1.33 because a QIC was still 7 charges): in the last
        # round the stock is worth what the final scoring pays (scoring.rs): 1 VP per 3 ore + credits +
        # knowledge + QIC + Area III power (house rule 2026-12-19), 4 VP per research level reached among 3-5. Moves that turn
        # the stock into VP within the round show their VP themselves.
        result += endgame_stock_vp(player)
    else:
        result += gv.research_value(state, player)
        if _guide.get('resource_balance'):
            # B1-1 (uiqoo B01 principle 1): credits beyond 1.8 x ore are worth nothing yet.
            income = v.production(state, player, include_booster=False)   # fields: ore, credits, ...
            # E823: with ore_credit ore beyond what the credits pay for is worth nothing yet
            stock = gv.balanced_materials(state, player['resources'], income[0], gv.credit_ratio(player),
                                          credit_income=income[1] if _guide.get('ore_credit') else None)
        else:
            stock = gv.materials(state, player['resources'])
        if _guide['lf_frozen']:
            result += stock + lf_power_value(state, player)
        else:
            result += stock + gv.power_value(state, player)
        if _guide.get('former_qic'):
            result += former_qic_value(state, player)
    if horizon:
        # The frozen teacher's own Brainstone term (kept); its Gaia-area term unless lf_frozen.
        result += {'Area1': .5, 'Area2': 1.5, 'Area3': 4.2, 'Gaia': 0, None: 0}[power['brainstone']]
        if not _guide['lf_frozen']:
            result += (.6 if player['faction'] == 'Terrans' else .2)*power['gaia_forming']
    result += income_term(state, player)
    if horizon and (player['passed'] or state['round'] == 0):
        result += _booster_value(state, player, player['booster'])
    elif horizon and _action_phase(state):
        # Symmetric pass (cycle 017): an unpassed player also passes this round.
        result += max((_booster_value(state, player, b) for b in state['boosters']), default=0)
    if state['round'] >= 1 and not player['passed'] and _action_phase(state):
        result += booster_pass_vp(state, player)
    result += gv.planet_value(state)*len(player['structures'])
    value = station_value(state)
    if value:
        upper = sum(v.kind(s['kind']) in ('TradingStation', 'ResearchLab', 'PlanetaryInstitute', 'Academy') for s in player['structures'])
        result += gv.to_vp(state, value*upper)
    if _guide['lf_tables']:
        result += gv.ships_value(state, player) + gv.green_tokens_value(state, player)
    else:
        result += gv.ship_value(state)*len(player['explored_ships'])
    if (not _guide['lf_frozen'] and player['faction'] == 'Taklons'
            and any(s['kind'] == 'PlanetaryInstitute' for s in player['structures'])):
        owners = {b['owner'] for c, cell in state['board']['hexes'].items()
                  if any(v.distance(c, s['hex']) <= 2 for s in player['structures'])
                  for b in cell['structures'] if b['owner'] != actor}
        result += horizon*min(2, len(owners))
    if _guide['lf_frozen']:
        result += colony_options(state, player, home=home)
        result += lf_research_options(state, player) + federation_progress(state, player)
        result += lf_leech_value(state, player)
        return result + _guide_tiles(state, player, horizon)
    reach = player
    if not _guide['qic_reach']:
        # The guide's QIC price already includes its range use; count planets reachable
        # without spending QIC so a QIC is not paid twice (free_conversions note).
        reach = {**player, 'resources': {**player['resources'], 'qic': 0}}
    if guide_tracks:
        from four_factions.track_guidance import expansion_potential
        result += v.gaia_value(state, reach) + expansion_potential(state, reach)
    else:
        result += v.gaia_value(state, reach) + (v.expansion_value(state, reach, home=home) if horizon else 0)
    if _guide['lf_more']:
        result += lf_research_options(state, player)
        result += federation_progress(state, player) + leech_value(state, player)
    else:
        result += v.research_options(state, player)
    return result + _guide_tiles(state, player, horizon)


def _guide_tiles(state, player, horizon):
    """Advanced and standard tech tiles held (the tail of guide_potential)."""
    import guide_value as gv
    advanced = lf_advanced_option if _guide['lf_tables'] else _value.advanced_option
    result = sum(advanced(state, player, tile) for tile in player['advanced_tech_tiles'])
    active = set(player['tech_tiles'])-set(player['covered_tech_tiles'])
    if _guide['lf_tiles']:
        result += standard_tiles_value(state, player, active, horizon)
    else:
        result += .5*horizon*len(active - {2, 3, 5, 4, 7, 9, 11, 13, gv.CHARGE_TILE})
    result += gv.charge_tile_value(state, player)
    return result


guide_potential.__wrapped__ = _original

_resource_value = {'original': None}


def guide_resource_value(player, resources):
    """integrated.features.resource_value at the guide's prices (1 VP = 1.5 charges)."""
    import guide_value as gv
    return sum(gv.CHARGE[k]*amount for k, amount in resources.items())/gv.CHARGES_PER_VP[4]


def install_guide_values():
    import sys
    import integrated.features as features
    known = (_original, symmetric_potential, guide_potential)
    for module in list(sys.modules.values()):
        if getattr(module, '__name__', '').split('.')[0] in ('four_factions', 'faction_teachers'):
            if getattr(module, 'potential', None) in known:
                module.potential = guide_potential
    _value.potential = guide_potential
    original = _resource_value['original'] or features.resource_value
    _resource_value['original'] = original
    for module in list(sys.modules.values()):
        if getattr(module, 'resource_value', None) is original:
            module.resource_value = guide_resource_value


def guide_values(seed, **kwargs):
    """Teacher factory: geodens_guide with the uiqoo guide prices in the state value."""
    import current_actions.teacher    # noqa: F401  (import every user of resource_value first)
    import research_plans.value       # noqa: F401
    teacher = geodens_guide(seed, **kwargs)
    install_guide_values()
    return teacher


# ── uiqoo_openings ─────────────────────────────────────────────────────────────────────
# Opt-in, on top of guide_values. The faction guides' round-1 openings, as end-of-round-1
# inventories (the BGG catalog's own notation), are compared first and in the guide's order;
# the rollout still decides which is played (order only, no value). Geodens keeps
# geodens_guide (B14). Labels count the starting mines (Terrans/Taklons 2, Xenos 3):
#   B04 Terrans §4: 아카데미+광산 "최고의 오프닝" (1AC+1M), 행성 의회+광산+광산 "무난" (1PI+2M),
#       행성 의회+교역소+광산+광산 (1PI+1TS+2M), 연구소+광산+광산 (1RL+2M).
#   B10 Taklons §4: 아카데미+광산+광산 "기본 오프닝" (1AC+2M), 연구소+교역소+광산+광산 (1RL+1TS+2M),
#       연구소+광산×5 (1RL+5M).
#   B15 Xenos §4: 연구소+광산×5 "가장 무난하고 강력" (1RL+5M), 연구소+광산+광산+4정보 (1RL+2M),
#       아카데미+광산+광산 (1AC+2M).
#   The other ten base factions (user 2026-10-16 "자료대로 해", claims B5-03 … B16-03; the authors' order,
#   labels as the BGG catalog spells them — a label the catalog lacks for the faction is never proposed):
#   B05 Gleens: 교역소+광산×5 "최고" (1TS+5M), 아카데미+광산 (1AC+1M), 연구소+교역소+광산+광산 (1RL+1TS+2M).
#   B06 Ambas: 연구소+교역소+광산+광산, 연구소+광산×4, 아카데미+광산 "기본" (and +광산), 교역소+광산×6.
#   B07 Itars: 행성 의회+교역소+광산+광산 (선의회), 아카데미+광산 "기본" (and +광산).
#   B08 Nevlas: 행성 의회+연구소+광산, 행성 의회+광산+광산 (+4정보), 아카데미+광산 "가장 어려움".
#   B09 Firaks: 행성 의회+연구소 "최고" (the Institute downgrades the lab: BGG's 1PI+1TS), 연구소+교역소+광산+광산,
#       연구소+광산+광산 "기본" and its variants.
#   B11 BalTaks: 아카데미+광산 "가장 좋음", 연구소+광산+광산 (+4정보), 연구소+교역소+광산+광산.
#   B12 Ivits: 행성 의회+연구소+광산 "거의 항상" (the Institute is the starting structure).
#   B13 Bescods: 연구소+교역소+광산+광산 "기본", 연구소+광산+광산, 연구소+연구소 (2기술), 아카데미+광산+광산 "가장 안 좋음".
#   B16 Lantids: 행성 의회+광산+광산 "기본" (+광산 when affordable), 연구소+교역소+광산+광산 (and 연구소+광산+광산).
#   B17 HadschHallas: 연구소+광산×4 "무난", 아카데미+광산 (경제 2 필수).
#   B14 Geodens (user 2026-10-16 "자료랑 다른 부분들 바꿔"): 아카데미+광산+광산 "행성 의회보다 아카데미 스타트가 좋음"
#       (1AC+2M, needs a home planet within range 3), 연구소+교역소+광산+광산 (1RL+1TS+2M, four home planets),
#       행성 의회+교역소+광산+광산 "모행성이 없을 때의 기본" (1PI+1TS+2M). guide_r1 part 5 (BGG-O2 1PI+4M first)
#       is switched off since the same day ("기오덴 빼줘"), so this order stands alone.
#   Lost Fleet factions have no BGG table, so planning.goals proposes nothing for them; LOST_FLEET_OPENINGS
#   (sheden #4 "종족 별 추천 빌드", rank 1 then rank 2 in the article's order, end-of-round-1 buildings) is
#   turned into the same bgg-opening goals by install_uiqoo_openings.
UIQOO_OPENINGS = {
    'Geodens': ('1AC+2M', '1RL+1TS+2M', '1PI+1TS+2M'),
    'Terrans': ('1AC+1M', '1PI+2M', '1PI+1TS+2M', '1RL+2M'),
    'Taklons': ('1AC+2M', '1RL+1TS+2M', '1RL+5M'),
    'Xenos': ('1RL+5M', '1RL+2M', '1AC+2M'),
    'Gleens': ('1TS+5M', '1AC+1M', '1RL+1TS+2M'),
    'Ambas': ('1RL+1TS+2M', '1RL+4M', '1AC+1M', '1AC+2M', '1TS+6M'),
    'Itars': ('1PI+1TS+2M', '1AC+1M', '1AC+2M'),
    'Nevlas': ('1PI+1RL+1M', '1PI+2M', '1AC+1M'),
    'Firaks': ('1PI+1TS', '1RL+1TS+2M', '1RL+2M', '1RL+1TS+1M', '1RL+3M'),
    'BalTaks': ('1AC+1M', '1RL+2M', '1RL+1TS+2M'),
    'Ivits': ('1PI+1RL+1M', '1PI+1RL+2M', '1PI+1RL'),
    'Bescods': ('1RL+1TS+2M', '1RL+2M', '2RL', '1AC+2M'),
    'Lantids': ('1PI+2M', '1PI+3M', '1PI+4M', '1RL+1TS+2M', '1RL+2M'),
    'HadschHallas': ('1RL+4M', '1AC+1M', '1AC+2M'),
}



# opening_res (RESOLVED_FACTION_PARTS, conflicts/base-factions.md "사용자 원칙으로 재판정"): blog and podcast first, LF
# sources weighted up. Terrans T1: institute openings (B4-03, PG18-T01; with a trading station when a round-1
# federation is on, SH04-S18 — the federation condition is not modelled, so the search compares both), then
# lab + 4 mines (PG18-T02, SH04 rank 1), academy last (PG18-T04 "AC 금지"). Taklons K1: academy + 2 mines
# (B10-03, PG21-T10), then lab + 5 / 4 mines (B19-05, SH04-S37), two labs last (PG21-T11).
RESOLVED_OPENINGS = {
    'Terrans': ('1PI+2M', '1PI+1TS+2M', '1RL+4M', '1AC+1M'),
    'Taklons': ('1AC+2M', '1RL+5M', '1RL+4M', '2RL+2M'),
    'Xenos': ('1RL+5M', '1RL+6M', '1AC+2M', '1RL+2M'),
    # Geodens, ships_menu1_all only (E106; ALL_FACTION_PARTS opening_res): the Lost Fleet sources start with the institute —
    # SH04 rank 1 의4광·의교2광, SH09 "의회 빌드가 강제", MJ01-20 — against B14's base-game academy start (UIQOO_OPENINGS,
    # user 2026-10-16 "기오덴 빼줘" removed the BGG institute-first part then). A label the catalog lacks is not proposed.
    'Geodens': ('1PI+1TS+2M', '1PI+4M', '1PI+2M', '1RL+1TS+2M', '1AC+2M'),
    # Bescods, ships_menu1_all only (user 2026-10-25, lab 106 pair-014; faction-tracks-openings.md, PG01-S23): lab openings,
    # the academy first is the worst (UIQOO_OPENINGS ends with '1AC+2M'; BUILDING_LIMITS blocks the round-1 academy).
    'Bescods': ('1RL+1TS+2M', '1RL+2M', '2RL'),
}
# With a round-1 tech federation in reach (LF token 12 "tech tile of choice" on a ship board within
# SHIP_SETUP_RANGE of our buildings: C004, LF3-10, SH02-S07 "the only reason to design a round-1 opening"):
# Terrans the institute + trading station first (SH04-S18), Xenos the institute opening (SH04-S33 rank 2,
# X10 Rebellion) — otherwise Xenos keeps no institute at the front (X1: B19-04, BGGO1-S17 −30 VP); X5 lab with
# 5-6 mines or academy is left to the search's reachability.
TECH_FEDERATION_TOKEN = 12
TECH_FEDERATION_OPENINGS = {
    'Terrans': ('1PI+1TS+2M', '1PI+2M', '1RL+4M', '1AC+1M'),
    'Xenos': ('1PI+1TS+1M', '1RL+5M', '1RL+6M', '1AC+2M'),
    # Moweyds (E103, ships_menu1_all only): the institute first only with a tech federation to make (SH-MW
    # MW-02~04, MJ01-14 "선의회는 특수한 경우 외 비권장"); otherwise LOST_FLEET_OPENINGS' lab openings stay first.
    'Moweyds': ('1PI+1TS', '1PI+1TS+1M', '1PI+1RL', '1PI+2M', '1RL+4M', '1RL+1TS+2M'),
}


def tech_federation_reachable(snapshot):
    """The LF tech-tile federation token sits on a ship whose tile is within SHIP_SETUP_RANGE of our buildings."""
    from strategy_teacher import distance
    state = snapshot['state']
    player = state['players'][snapshot['player']]
    tiles = state['board'].get('spaceship_tiles') or {}
    for board in state.get('spaceship_boards') or ():
        at = tiles.get(board.get('id'))
        if board.get('federation_token') == TECH_FEDERATION_TOKEN and at is not None and any(
                distance(s['hex'], at) <= SHIP_SETUP_RANGE for s in player['structures']):
            return True
    return False
# Darkanians (general-and-lf.md, user "테라포밍을 많이 구할수 있냐 없냐"): with terraforming at hand in round 1 the
# expansion builds (institute for new-sector mines: PG25-S25, SH-DK; lab + 4 mines: SH04-S53), without it the
# academy first (SH-DK "1테라 부스터와 TF마스가 생명줄", academy when the institute cannot reach two mines).
# Supply counted from facts: the 1-terraform round booster (engine ROUND_BOOSTER_TERRAFORM 12) and the TF Mars
# ship within SHIP_SETUP_RANGE of our buildings. Rich at one or more (bot's reading; the user's threshold is open).
DARKANIAN_OPENINGS = {True: ('1PI+1TS+2M', '1RL+4M', '1RL+1TS+2M', '1AC+1M'),
                      False: ('1AC+1M', '1RL+1TS+2M', '1RL+4M', '1PI+1TS+2M')}
TERRAFORM_BOOSTER = 12
DARKANIAN_TERRA_RICH = 1


def darkanian_terraforming(snapshot):
    """Round-1 terraforming sources at hand: the terraform booster held, the TF Mars ship within reach."""
    from strategy_teacher import distance
    state = snapshot['state']
    player = state['players'][snapshot['player']]
    supply = int(player.get('booster') == TERRAFORM_BOOSTER)
    if _guide.get('darkanians_rules') and player['faction'] == 'Darkanians':     # R2-1 the instant Gaia booster counts too (E676)
        import darkanians_rules
        supply = int(player.get('booster') in darkanians_rules.supply_boosters())
    mars = (state['board'].get('spaceship_tiles') or {}).get('TFMars')
    if mars is not None and any(distance(s['hex'], mars) <= SHIP_SETUP_RANGE for s in player['structures']):
        supply += 1
    return supply


# opening_needs (E486; user 2026-12-03 「종족별 오프닝 + 필요한 거 적혀있는데」; on in ..._byfaction_guide since E488): what uiqoo's faction guides call
# required (필수) for each round-1 opening. An opening whose needs are not met goes behind the others of the guide order - never
# removed: the guides are base game, a Lost Fleet ship may supply what is missing. The starting booster reads the same table
# (booster_tier_key). Keys:
#   boosters: one of them held (at the pick: still open); ids engine apply_round_booster_income. 광석(지식) = 13, 광석 = any ore one
#   cheap_ts: so many sites - our buildings, or home / 1-step planets in reach with the QIC - with a rival within 2 (3 credits)
#   near:     (count, distance from our buildings, kinds) free planets; 'home' and 'step1' are the faction's own
#   tiles:    (standard tile, tracks): the tile lies under one of them or in a free slot
# Left out: 이득 (a bonus, not a need), "any one planet" (QIC or booster always gives one), Ivits (one opening), Terrans academy
# ("the tile where we want it" names no track), round 2-3 follow-ups.
QIC_B, RANGE_B, TERRA_B, CHARGE_B, KNOWLEDGE_B, TOKENS_B = 9, 8, 12, 4, 13, 2
ORE_BS = frozenset({2, 3, 6, 7, 10, 13})
_EXPAND_BS = frozenset({QIC_B, RANGE_B, TERRA_B})
_PARASITE = {'near_rival': 1}                                                        # Lantids B16-S20: a rival within range 2
OPENING_NEEDS = {
    'Terrans': {'1PI+2M': {'near': ((1, 1, ('Transdim',)),)},                                                     # B04-S15
                '1PI+1TS+2M': {'boosters': _EXPAND_BS | {CHARGE_B, TOKENS_B}, 'cheap_ts': 2,
                               'near': ((1, 1, ('Transdim',)),)},                                                 # B04-S17
                '1RL+2M': {'near': ((1, 2, ('Transdim',)),), 'tiles': ((10, ('navigation', 'economy', 'science')),)}},  # S18
    'Taklons': {'1RL+1TS+2M': {'cheap_ts': 2, 'tiles': ((10, ('economy', 'science')),)},                          # B10-S15
                '1RL+5M': {'boosters': _EXPAND_BS | {KNOWLEDGE_B}, 'tiles': ((10, ('navigation',)),)}},           # B10-S16
    'Geodens': {'1AC+2M': {'near': ((1, 3, ('home',)),)},                                                         # B14-03
                '1PI+1TS+2M': {'boosters': _EXPAND_BS | {KNOWLEDGE_B}, 'cheap_ts': 2, 'near': ((1, 1, ('step1',)),)},  # S17
                '1RL+1TS+2M': {'boosters': frozenset({QIC_B, RANGE_B}), 'cheap_ts': 2,
                               'near': ((1, 3, ('home',)), (2, 4, ('home',)))}},                                  # B14-S18
    'Xenos': {label: {'boosters': _EXPAND_BS | ORE_BS, 'tiles': (((3, 10), ('navigation',)),)}
              for label in ('1RL+4M', '1RL+5M', '1RL+6M')},                                                       # B15-S17
    'Gleens': {'1TS+5M': {'near': ((4, 2, ('home', 'Gaia')),)},                           # B5-03 "즐비": its 4 new planets
               '1AC+1M': {'boosters': ORE_BS | {QIC_B, CHARGE_B}},
               '1RL+1TS+2M': {'boosters': _EXPAND_BS | ORE_BS, 'cheap_ts': 2, 'near': ((1, 2, ('home', 'Gaia')),),
                              'tiles': ((8, ('navigation', 'gaia')),)}},
    'Ambas': {'1RL+1TS+2M': {'boosters': _EXPAND_BS, 'cheap_ts': 2}, '1RL+4M': {'boosters': _EXPAND_BS},
              '1AC+2M': {'boosters': _EXPAND_BS}, '1TS+6M': {'near': ((1, 2, ('home',)),)}},                      # B6-03
    'Itars': {'1PI+1TS+2M': {'boosters': _EXPAND_BS, 'cheap_ts': 2},                                              # B07-S18
              '1AC+1M': {'boosters': _EXPAND_BS | ORE_BS | {CHARGE_B}}, '1AC+2M': {'boosters': _EXPAND_BS}},      # B07-S19
    'Nevlas': {'1PI+1RL+1M': {'boosters': _EXPAND_BS | {CHARGE_B}, 'cheap_ts': 2},                                # B08-S17
               '1PI+2M': {'boosters': frozenset({QIC_B, RANGE_B, CHARGE_B})},                                     # B08-S18
               '1AC+1M': {'boosters': frozenset({CHARGE_B, KNOWLEDGE_B}),
                          'tiles': ((4, ('economy', 'science')), (10, ('terraforming', 'economy', 'science')))}},  # B08-S19
    'Firaks': {'1PI+1TS': {'cheap_ts': 2},                                                                        # B09-S22
               '1RL+1TS+2M': {'boosters': _EXPAND_BS | {KNOWLEDGE_B}, 'cheap_ts': 2}},                            # B09-S21
    'BalTaks': {'1AC+1M': {'boosters': ORE_BS | {QIC_B, CHARGE_B}}, '1RL+2M': {'near': ((1, 3, ('home',)),)},     # B11-03
                '1RL+1TS+2M': {'boosters': _EXPAND_BS | ORE_BS, 'cheap_ts': 2, 'near': ((1, 3, ('home',)),)}},    # B11-S11
    'Bescods': {'1RL+1TS+2M': {'boosters': _EXPAND_BS, 'cheap_ts': 2},                                            # B13-S22
                '1RL+2M': {'boosters': frozenset({KNOWLEDGE_B}), 'near': ((1, 3, ('home',)),)},                   # B13-S23
                '2RL': {'boosters': ORE_BS | {QIC_B}, 'cheap_ts': 2},                                             # B13-S25
                '1AC+2M': {'boosters': _EXPAND_BS | {CHARGE_B, KNOWLEDGE_B}}},                                    # B13-S24
    'Lantids': {'1PI+2M': _PARASITE, '1PI+3M': _PARASITE, '1PI+4M': _PARASITE,                                    # B16-S20
                '1RL+1TS+2M': {'boosters': ORE_BS | {QIC_B, TERRA_B}}},                                           # B16-S21
    'HadschHallas': {'1RL+4M': {'boosters': _EXPAND_BS}},                                                         # B17-S15
}
# Source review of the base-game labels without an entry (E710, 12-14, claims-new B*/BGGO*): the guides name a 필수 only for
# Taklons 1AC+2M (B10-S12: one planet by QIC or booster) and Firaks 1RL+2M (B09-S19: the same) - "any one planet", always met,
# left out as above - and Terrans 1AC+1M (B04-S19, the tile "where we want it", no track). 자료 없음 (no 필수 in any source):
# Taklons 1RL+4M · 2RL+2M, Xenos 1AC+2M (B15-S19 gives an ore path, booster 1 + power/free 2 + QIC 1, not a need) · 1RL+2M
# (B15-S18) · 1PI+1TS+1M, Terrans 1RL+4M, HadschHallas 1AC+1M · 1AC+2M (B17-S16 benefits only), Ambas 1AC+1M (B06-S07
# benefits only), Firaks 1RL+1TS+1M · 1RL+3M, Geodens 1PI+4M · 1PI+2M (BGGO2-S19 "four mines in R1", a result, not a setup
# need), Lantids 1RL+2M, Ivits (ivits_rules). These stay without an entry = no unmet need.
# User 2026-11-29: academy or institute is PPO's choice - the order stays, the booster pick reads all its openings.
OPENING_NEEDS_KEEP_ORDER = frozenset({'Itars'})
CHEAP_TS_RANGE = 2          # rulebook p.13
_TRACK_SLOTS = ('terraforming', 'navigation', 'ai', 'gaia', 'economy', 'science')    # tech_tile_slots order, then 3 free


def _rival_near(state, actor, coord):
    from strategy_teacher import distance
    return any(distance(s['hex'], coord) <= CHEAP_TS_RANGE for i, p in enumerate(state['players']) if i != actor
               for s in p.get('structures') or ())


def _start_sites(player):
    """Hexes of the starting buildings: the engine appends structures in building order and upgrades them in place."""
    return [str(h) for h in _sites(player)[:3 if player['faction'] == 'Xenos' else 2]]


def _need_planets(state, actor, reach, kinds):
    """Planets of `kinds` within `reach` of the starting buildings, free or taken by the actor since: carrying the opening out
    (a mine, a Gaia formation) must not turn its own need unmet (debate 1/1, E487)."""
    from strategy_teacher import distance
    player = state['players'][actor]
    home, starts = _home_type(player), _start_sites(player)

    def fits(cell):
        kind = cell['planet']['planet_type']
        return kind in kinds or ('home' in kinds and kind == home) \
            or ('step1' in kinds and _terraform_steps(state, player, kind) == 1)
    return [c for c, cell in state['board']['hexes'].items() if cell['planet'] and str(c) not in starts
            and (_free_planet(cell) or cell['planet']['owner'] == actor) and fits(cell)
            and any(distance(s, c) <= reach for s in starts)]


def opening_need_missing(snapshot, label, booster=None):
    """Names of the needs of `label` the actor does not meet now ([]: all met, or the guides name none). With `booster`
    the starting-booster need is read as if that booster were held (Codex 12-14: per candidate, not "any one open")."""
    state, actor = snapshot['state'], snapshot['player']
    player = state['players'][actor]
    needs = OPENING_NEEDS.get(player['faction'], {}).get(label, {})
    if _guide.get('firaks_rules') and player['faction'] == 'Firaks':             # R2-1 boosters of the council opening (E675)
        import firaks_rules
        needs = firaks_rules.needs(label, needs)
    missing = []
    if needs.get('boosters'):
        held = player.get('booster') if booster is None else booster
        have = {held} if held is not None else {c['action'].get('booster_id') for c in snapshot['candidates']
                                                if c['action'].get('type') == 'SelectStartingBooster'}
        if not have & needs['boosters']:
            missing.append('boosters')
    if needs.get('cheap_ts'):
        # the starting QIC's range, spent or not (Gleens start without one)
        reach = _reach(player) + (0 if player['faction'] == 'Gleens' else QIC_RANGE)
        sites = {*map(str, _sites(player)), *_need_planets(state, actor, reach, ('home', 'step1'))}
        if sum(_rival_near(state, actor, c) for c in sites) < needs['cheap_ts']:
            missing.append('cheap_ts')
    if needs.get('near_rival') and not any(_rival_near(state, actor, c) for c in _sites(player)):
        missing.append('near_rival')
    if any(len(_need_planets(state, actor, reach, kinds)) < count for count, reach, kinds in needs.get('near', ())):
        missing.append('near')
    slots = (state.get('research_board') or {}).get('tech_tile_slots') or ()
    for tiles, tracks in needs.get('tiles', ()):
        tiles = tiles if isinstance(tiles, tuple) else (tiles,)
        if slots and not any(t in tiles and (i >= len(_TRACK_SLOTS) or _TRACK_SLOTS[i] in tracks)
                             for i, t in enumerate(slots)):
            missing.append('tiles')
            break
    return missing


def _opening_needs_on(snapshot):
    """From the starting-booster pick to the end of round 1 (before it the buildings are not all placed)."""
    if not _guide.get('opening_needs') or snapshot is None or snapshot.get('player') is None:
        return False
    state = snapshot['state']
    return state['round'] <= 1 and (state['players'][snapshot['player']].get('booster') is not None
                                    or any(c['action'].get('type') == 'SelectStartingBooster' for c in snapshot['candidates']))


def opening_needs_boosters(snapshot):
    """Starting boosters the actor's first opening needs (all openings for OPENING_NEEDS_KEEP_ORDER), empty when none."""
    if not _opening_needs_on(snapshot):
        return frozenset()
    faction = snapshot['state']['players'][snapshot['player']]['faction']
    labels = guide_opening_labels(faction, snapshot)
    if faction not in OPENING_NEEDS_KEEP_ORDER:
        labels = labels[:1]
    if _guide.get('firaks_rules') and faction == 'Firaks':                       # R2-1 boosters of the council opening (E675)
        import firaks_rules
        return frozenset().union(*(firaks_rules.needs(label, OPENING_NEEDS.get(faction, {}).get(label, {})).get('boosters', ())
                                   for label in labels))
    return frozenset().union(*(OPENING_NEEDS.get(faction, {}).get(label, {}).get('boosters', ()) for label in labels))


def guide_opening_labels(faction, snapshot=None, booster=None):
    """The guide's round-1 opening order for a faction, () when no guide order applies; with opening_needs the openings
    whose needs are not met come last (stable). The tech-federation and Darkanian branches have their own condition.
    `booster`: read the booster needs as if that starting booster were held (opening_need_missing)."""
    labels = _guide_opening_labels(faction, snapshot)
    if not _opening_needs_on(snapshot) or faction in OPENING_NEEDS_KEEP_ORDER or faction not in OPENING_NEEDS \
            or labels is TECH_FEDERATION_OPENINGS.get(faction) or (faction == 'Terrans' and _guide.get('terrans_rules')):
        return labels
    return tuple(sorted(labels, key=lambda label: bool(opening_need_missing(snapshot, label, booster))))


def _guide_opening_labels(faction, snapshot=None):
    if snapshot is not None and faction == 'Itars' and _guide.get('itars_rules'):  # R3-4a/R10-6/R10-7 one pair (E668)
        import itars_rules
        return itars_rules.openings(snapshot)
    if snapshot is not None and faction == 'Terrans' and _guide.get('terrans_rules'):   # R3-1/R3-6/R10-2 (E672)
        import terrans_rules
        return terrans_rules.openings(snapshot)
    if snapshot is not None and faction == 'Geodens' and _guide.get('geodens_rules'):   # R3-1/R3-2/R6-3a (E673)
        import geodens_rules
        return geodens_rules.openings(snapshot)
    if snapshot is not None and faction == 'Ivits' and _guide.get('ivits_rules'):   # R3-3 no opening without a mine (E674)
        import ivits_rules
        return ivits_rules.openings(snapshot)
    if snapshot is not None and faction == 'Firaks' and _guide.get('firaks_rules'):   # R3-7 order by the round tiles (E675)
        import firaks_rules
        return firaks_rules.openings(snapshot)
    if snapshot is not None and _part({'faction': faction}, 'opening_res'):
        if faction == 'Darkanians':
            return DARKANIAN_OPENINGS[darkanian_terraforming(snapshot) >= DARKANIAN_TERRA_RICH]
        xenos = faction == 'Xenos' and _guide.get('xenos_rules')          # R6-1/R6-3 no institute branch (E669)
        if faction in TECH_FEDERATION_OPENINGS and not xenos and tech_federation_reachable(snapshot):
            return TECH_FEDERATION_OPENINGS[faction]
        if faction in RESOLVED_OPENINGS:
            return RESOLVED_OPENINGS[faction]
    return UIQOO_OPENINGS.get(faction) or ()


def uiqoo_opening_order(snapshot, goals, remembered=None):
    faction = snapshot['state']['players'][snapshot['player']]['faction']
    order = guide_opening_labels(faction, snapshot)
    if not order:
        return goals
    rank = {label: i for i, label in enumerate(order)}

    def key(item):
        i, goal = item
        return (goal.target != remembered, rank.get(goal.target, len(order)), i)
    return [goal for _, goal in sorted(enumerate(goals), key=key)]


LOST_FLEET_OPENINGS = {   # sheden #4 pp. 16-18: 연=RL 의=PI 아=AC 교=TS N광=N mines
    'Moweyds': ('1RL+4M', '1RL+1TS+2M', '1PI+1TS', '1PI+1TS+1M', '1PI+1RL', '1PI+2M'),
    'SpaceGiants': ('1PI+1TS+2M', '1PI+1RL+1M', '1PI+4M', '1PI+1RL+2M'),
    'Tinkeroids': ('1PI+1TS+2M', '1PI+1RL+2M', '1PI+4M'),
    'Darkanians': ('1RL+4M', '1RL+1TS+2M', '1PI+1TS+2M', '1AC+1M'),
}


def lost_fleet_opening_goals(snapshot, remembered=None):
    """bgg-opening goals for a Lost Fleet faction from LOST_FLEET_OPENINGS, as planning.goals builds
    them from the catalog (round 1 only, reachable inventories only, the remembered label first)."""
    from bgg_openings.catalog import parse_buildings
    from bgg_openings.inventory import building_counts
    from bgg_openings.planning import distance_to
    from four_factions.preparation import Goal
    if snapshot['state']['round'] > 1:
        return []
    player = snapshot['state']['players'][snapshot['player']]
    labels = LOST_FLEET_OPENINGS.get(player['faction'], ())
    current = building_counts(player)
    ordered = sorted(labels, key=lambda label: label != remembered)
    return [Goal(f'BGG-R1-{label}', 'bgg-opening', target=label, sources=('SH4',))
            for label in ordered if distance_to(current, parse_buildings(label), player['faction']) is not None]


def install_uiqoo_openings():
    import bgg_openings.planning as planning
    original = getattr(planning.goals, '__wrapped__', planning.goals)

    def goals(snapshot, remembered=None):
        proposed = original(snapshot, remembered)
        if not proposed:
            proposed = lost_fleet_opening_goals(snapshot, remembered)
        if _guide.get('itars_rules') and snapshot.get('player') is not None \
                and snapshot['state']['players'][snapshot['player']]['faction'] == 'Itars':   # R3-4a (E668)
            import itars_rules
            proposed = itars_rules.filter_goals(snapshot, proposed)
        return uiqoo_opening_order(snapshot, proposed, remembered)
    goals.__wrapped__ = original
    planning.goals = goals



# ── opening_budget (user 2026-10-17 "1번 ㄱㄱ"; labs 064–066) ─────────────────────────────
# Why: with a round-1 target such as Geodens 1AC+2M, planning.select_action takes any move that
# shortens the distance to the target, best base rank first. A new mine (1 ore, 3 more per
# terraform step for Geodens) is cheaper than the academy (6 ore) and ranks earlier, so the ore
# meant for the academy is spent on mines or on a second trading station, and the chain stops at
# the research lab in 4 of 6 games (066, list_decisions). The guides say the opposite:
# B14 §4 "아카데미부터 먼저 올리고, 광산은 맨 마지막에 1돈 1광석이 더 있으면; 광석이 부족하면 아카데미+
# 광산으로 끝내고 광산은 2라운드에"; IR01 "최소 11광석 14돈, 광산까지 12광석 16돈, 3~4광석은 파워 프리액션·
# 테라 1단계·1광석1QIC 타일로"; B11 the same arithmetic for BalTaks.
# Rule (order and scope only, engine costs and rulebook conversion rates, no new number, every
# faction with a round-1 target): while the target still owes upgrades, a move that is not one of
# those upgrades is blocked when, on its native fork, what is left can no longer pay them — ore
# plus QIC (1 QIC → 1 ore) plus bowl-III power (3 → 1 ore, 1 → 1 credit) against the owed ore and
# credits. The chain upgrades themselves, moves that spend none of these (research, charging,
# pass) and moves that keep the budget stay as they are; the frozen funding search (QIC→ore, the
# 2-ore power action, power→ore) then pays what is missing, as in the one finished game (066 p003).
# The first version counted ore and credits only; in the 066 p000 replay the 1AC+2M rollout then
# spent its QIC on a mine (no ore moved) and the academy slipped to round 2.
UPGRADE_COSTS = {'trading_station': (2, 6), 'research_lab': (3, 5),
                 'planetary_institute': (4, 6), 'academy': (6, 6)}   # engine.rs::upgrade_cost
BUDGET_KEYS = ('ore', 'credits', 'qic')


def _budget_pays(resources, owed_ore, owed_credits, extra_qic=0):
    """Can the owed upgrades still be paid from stock plus the rulebook free conversions?
    extra_qic: QIC obtainable as a free action (BalTaks gaiaformer -> 1 QIC)."""
    power = resources['power']['bowl3']
    gap = max(0, owed_ore - resources['ore'] - resources['qic'] - extra_qic)
    power -= 3*gap
    return power >= 0 and resources['credits'] + power >= owed_credits


def _trading_station_credits(snapshot, player):
    """6 credits, or 3 when one of the player's mines has an opponent structure within range 2
    (rulebook p.13; the same test funding_need makes per mine)."""
    from four_factions.preparation import distance
    hexes = snapshot['state']['board']['hexes']
    mines = [s['hex'] for s in player['structures'] if s['kind'] == 'Mine']
    for coord, cell in hexes.items():
        if any(s['owner'] != snapshot['player'] for s in cell['structures']):
            if any(distance(coord, mine) <= 2 for mine in mines):
                return 3
    return 6


def chain_costs(current, target, faction, ts_credits=6):
    """(ore, credits) still owed by the upgrades on a shortest path from `current` to `target`
    in the opening topology; new mines on that path are not counted (they are deferred). None
    when the target is unreachable."""
    from dataclasses import asdict
    import bgg_openings.planning as planning
    from bgg_openings.catalog import Buildings, LIMITS
    distances = planning._distances(target, faction)
    if current not in distances:
        return None
    ore = credits = 0
    state = current
    while distances[state] > 0:
        counts = asdict(state)
        step = None
        for old, new in planning._edges(faction):
            if counts[old] and counts[new] < LIMITS[new]:
                after = Buildings(**{**counts, old: counts[old]-1, new: counts[new]+1})
                if distances.get(after) == distances[state]-1:
                    step = (after, new)
                    break
        if step is None:
            after = Buildings(**{**counts, 'mine': counts['mine']+1})
            if distances.get(after) != distances[state]-1:
                return None
            state = after
            continue
        state, new = step
        o, c = UPGRADE_COSTS[new]
        ore += o
        credits += (ts_credits if new == 'trading_station' else c)
    return ore, credits


def opening_budget_scores(env, snapshot, scores, target, deadline):
    """Block the moves that would leave less than the owed upgrades cost (see above)."""
    from dataclasses import asdict
    import bgg_openings.planning as planning
    from bgg_openings.fixed import _gaiaformer_qic
    from bgg_openings.inventory import building_counts
    from current_actions.conservation import BLOCKED, PREFIX, blocked
    from four_factions.preparation import check_time
    state = snapshot['state']
    if state['round'] != 1 or 'ActionPhase' not in state['phase']:
        return scores
    actor = snapshot['player']
    player = state['players'][actor]
    faction = player['faction']
    current = building_counts(player)
    owed = chain_costs(current, target, faction, _trading_station_credits(snapshot, player))
    if not owed or owed == (0, 0):
        return scores
    owed_ore, owed_credits = owed
    held = player['resources']
    if (_guide['budget_guard'] or _part(player, 'budget_guard')) and not _budget_pays(
            held, owed_ore, owed_credits, extra_qic=_gaiaformer_qic(player)):
        # 068 p001 Taklons (7 ore, 1 QIC, no bowl-III power; TS 2 + RL 3 + AC 6 owed): the chain
        # cannot be paid from what is held, so reserving for it only loses the mine and the round
        # ends at 1RL+1M. Nothing is blocked until a leech or an action makes the chain payable.
        return scores
    distance = planning.distance_to(current, target, faction)
    masked = list(scores)
    for i, candidate in enumerate(snapshot['candidates']):
        action = candidate['action']
        # Exploring a spaceship pays VP and range QIC for actions the chain can use afterwards
        # (Twilight's 2-ore lab, Rebellion's 1-ore trading station and its 2-knowledge → 2 credits
        # + 1 QIC); the search, not the budget, judges those (user 2026-10-17).
        if (blocked(scores[i]) or action['type'] in ('Pass', 'ChargePower', 'ChooseIncomeOrder')
                or action['type'].endswith('ExploreSpaceship')):
            continue
        check_time(deadline)
        after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())
        resources = after['state']['players'][actor]['resources']
        if (all(resources[key] >= held[key] for key in BUDGET_KEYS)
                and resources['power']['bowl3'] >= held['power']['bowl3']):
            continue                                    # spends nothing of the budget
        counts = building_counts(after['state']['players'][actor])
        remaining = planning.distance_to(counts, target, faction)
        # A chain upgrade, whatever action pays it (Upgrade, Twilight lab, Rebellion TS): closer to
        # the target with the same number of buildings. A new mine also comes closer but adds a
        # building. (Until 2026-10-17 this compared mine counts, so the first step of every chain —
        # a mine becoming a trading station — failed the test and was budgeted like a mine: in 067/068
        # p001 the Geodens and Terrans TS were blocked at the first decision and the exempt ship
        # entries were played instead; Terrans built nothing in round 1.)
        if (remaining is not None and remaining < distance
                and sum(asdict(counts).values()) == sum(asdict(current).values())):
            continue
        still_owed = (chain_costs(counts, target, faction, _trading_station_credits(snapshot, player))
                      if remaining is not None else None) or (owed_ore, owed_credits)
        if still_owed == (0, 0):
            continue
        if not _budget_pays(resources, *still_owed,
                            extra_qic=_gaiaformer_qic(after['state']['players'][actor])):
            masked[i] = (BLOCKED, PREFIX+f'opening budget: {still_owed[0]} ore {still_owed[1]} credits '
                         f'still owed by the {target} upgrades')
    # Lab 224 BalTaks: after a burn bgg_openings/fixed.py:247 leaves only the spends it was made
    # for (Pass included is blocked); blocking those too left no legal continuation and the rollout
    # raised "No eligible continuation". The budget only orders the opening, never empties it.
    if (any(not blocked(s) for s in scores) and all(blocked(s) for s in masked)):
        return scores
    return masked


def install_opening_budget(all_factions=True):
    """all_factions=False (ships_byfaction): the budget acts only where CANDIDATE_FACTION_PARTS has
    'opening_budget'; the guard likewise reads 'budget_guard' there."""
    import bgg_openings.planning as planning
    _guide['opening_budget'] = _guide['opening_budget'] or all_factions
    if not getattr(planning.select_action, '_opening_budget', False):
        inner = planning.select_action

        def select_action(env, snapshot, scores, target, policies, deadline):
            player = snapshot['state']['players'][snapshot['player']]
            masked = scores
            if _guide['opening_budget'] or _part(player, 'opening_budget'):
                masked = opening_budget_scores(env, snapshot, scores, target, deadline)
            return inner(env, snapshot, masked, target, policies, deadline)
        select_action._opening_budget = True
        select_action.__wrapped__ = getattr(inner, '__wrapped__', inner)
        planning.select_action = select_action


def guide_values_openings(seed, **kwargs):
    """Teacher factory: guide_values plus the faction guides' round-1 opening order."""
    teacher = guide_values(seed, **kwargs)
    install_uiqoo_openings()
    return teacher


# ── free_conversions ───────────────────────────────────────────────────────────────────
# Opt-in, on top of guide_values. User (2026-10-06): at the guide prices (QIC 7, ore 4,
# knowledge 4, credits 1.2 charges) a losing conversion is already priced as a loss, so the
# frozen teacher's hand-written conversion bans are lifted and the value decides:
#   - OreToCredit / KnowledgeToCredit were always blocked (current_actions.conservation.FORBIDDEN);
#   - QicToOre was blocked unless the very next action completed a PI, Academy or federation
#     with exactly that ore (four_factions.teacher.critical_proofs, conservation.critical_paths).
# Existing proofs are still returned (and still commit the follow-up), so opening funding that
# relied on them is unchanged. The quick timeout fallback keeps its QicToOre block.
_NOT_BLOCKED = ''  # never equals a snapshot identity: "allowed, no required follow-up"


def install_free_conversions():
    import current_actions.conservation as conservation
    import four_factions.teacher as native
    import resource_plans.funding as funding
    conservation.FORBIDDEN.clear()   # the same set object every importer holds
    paths = getattr(conservation.critical_paths, '__wrapped__', conservation.critical_paths)
    proofs = getattr(native.critical_proofs, '__wrapped__', native.critical_proofs)

    def critical_paths(env, snapshot, index):
        return paths(env, snapshot, index) or {_NOT_BLOCKED: set()}

    def critical_proofs(env, snapshot, index, branch, after):
        return proofs(env, snapshot, index, branch, after) or {_NOT_BLOCKED: set()}
    critical_paths.__wrapped__ = paths
    critical_proofs.__wrapped__ = proofs
    conservation.critical_paths = critical_paths
    funding.critical_paths = critical_paths
    native.critical_proofs = critical_proofs


# ── academy_first ──────────────────────────────────────────────────────────────────────
# User (2026-10-06): a round-1 academy opening needs every resource (the 4-power 2-ore action,
# QIC to ore); a new mine before it spends what the academy needs. While a BGG round-1 target
# still lacks its academy, the opening step tries the upgrade chain and its funding first and
# builds a mine only when no academy progress is found (order only, no value).
def _new_mine(action):
    return action['type'] == 'Build' or action['type'].endswith('RangeBuild')



def install_academy_first():
    import bgg_openings.planning as planning
    from bgg_openings.inventory import building_counts
    from current_actions.conservation import BLOCKED, PREFIX
    from research_plans.teacher import best_index
    original = getattr(planning.select_action, '__wrapped__', planning.select_action)

    def select_action(env, snapshot, scores, target, policies, deadline):
        player = snapshot['state']['players'][snapshot['player']]
        if (snapshot['state']['round'] == 1 and 'ActionPhase' in snapshot['state']['phase']
                and target.academy > building_counts(player).academy):
            masked = [(BLOCKED, PREFIX+'academy first: other spending after the academy')
                      if _new_mine(c['action']) else score
                      for c, score in zip(snapshot['candidates'], scores)]
            i = original(env, snapshot, masked, target, policies, deadline)
            if i is not None and (i != best_index(masked, range(len(masked)))
                                  or snapshot['candidates'][i]['action']['type'] == 'Upgrade'):
                return i
        return original(env, snapshot, scores, target, policies, deadline)
    select_action.__wrapped__ = original
    planning.select_action = select_action


# institute_first (known-bad 24, lab 112b pair-002 step 22: Lantids with 9 credits 5 ore built a mine first on the 1PI+3M
# plan, then dropped the institute; B16/L2: the institute first, cohabiting mines after it earn the knowledge).
INSTITUTE_FIRST = frozenset({'Lantids'})


def institute_first_select(original, env, snapshot, scores, target, policies, deadline):
    from bgg_openings.inventory import building_counts
    from current_actions.conservation import BLOCKED, PREFIX
    from research_plans.teacher import best_index
    state = snapshot['state']
    player = state['players'][snapshot['player']]
    if (state['round'] == 1 and 'ActionPhase' in state['phase'] and player['faction'] in INSTITUTE_FIRST
            and target.planetary_institute > building_counts(player).planetary_institute):
        masked = [(BLOCKED, PREFIX+'institute first: mines after the institute')
                  if _new_mine(c['action']) else score
                  for c, score in zip(snapshot['candidates'], scores)]
        i = original(env, snapshot, masked, target, policies, deadline)
        if i is not None and (i != best_index(masked, range(len(masked)))
                              or snapshot['candidates'][i]['action']['type'] == 'Upgrade'):
            return i
    return original(env, snapshot, scores, target, policies, deadline)


def install_institute_first():
    import bgg_openings.planning as planning
    if getattr(planning.select_action, '_institute_first', False):
        return
    inner = planning.select_action

    def select_action(env, snapshot, scores, target, policies, deadline):
        return institute_first_select(inner, env, snapshot, scores, target, policies, deadline)
    select_action._institute_first = True
    select_action.__wrapped__ = getattr(inner, '__wrapped__', inner)
    planning.select_action = select_action


def guide_values_openings_free(seed, **kwargs):
    """Teacher factory: guide_values_openings without the hand-written conversion bans,
    and round-1 academy openings built before new mines."""
    teacher = guide_values_openings(seed, **kwargs)
    install_free_conversions()
    install_academy_first()
    return teacher


# ── guide_r1 ───────────────────────────────────────────────────────────────────────────
# User (2026-10-06), on top of guide_values_openings_free:
# 1. Setup placement next to opponents (LF4-02 "파워를 받는 곳(교역소가 싼 곳)에 자리 잡는 게 함대만큼
#    중요", B10-02 "시작은 남들과 붙는 게 최우선"): a starting structure within distance 2 of an
#    opponent's structure (the engine's cheap trading station range) is preferred: when one
#    exists, isolated starts are not compared (ordering alone lost to setup-comparison noise).
# 2. Terrans Gaia track (B04 §4: 1단계로 두고 3-4라운드까지 상황을 보다가 4-5라운드부터 올려도 된다):
#    in rounds 1-3 a Terrans Gaia research advance ranks below every other move and the Gaia
#    research plans are proposed last. Order only.
# 3. QIC priced once: planets reachable only by spending QIC no longer add to the expansion and
#    Gaia opportunity terms (the guide price of a QIC already includes its range use).
# 4. Research priced once (user 2026-10-06, "다들 경제 트랙만 올린다", 035: Economy+Science 64% of
#    B research in rounds 1-3, Geodens included): every level is already 16 charges in
#    research_value, so the Economy/Science levels' income no longer adds again in incomes_value.
NEXT_TO_OPPONENT = 2
TERRANS_GAIA_FROM_ROUND = 4


def _next_to_opponent(state, actor, coord):
    from strategy_teacher import distance
    return any(distance(c, coord) <= NEXT_TO_OPPONENT and any(s['owner'] != actor for s in cell['structures'])
               for c, cell in state['board']['hexes'].items() if cell['structures'])


def _future_opponent_sites(state, actor):
    """Free home planets of opponents who still place starting structures (rule: a starting
    structure goes on the faction's home planet; counts from gaia-engine/data/factions.toml)."""
    from faction_teachers.profiles import profiles
    homes = set()
    for p in state['players']:
        if p['player_id'] == actor:
            continue
        profile = profiles().get(p['faction'])
        if profile and len(p['structures']) < profile.starting_structures:
            homes.add(profile.home)
    return [c for c, cell in state['board']['hexes'].items()
            if cell['planet'] and cell['planet']['planet_type'] in homes
            and cell['planet']['owner'] is None and not cell['structures']]


def _near_sites(state, actor, coord, sites):
    from strategy_teacher import distance
    return any(c != coord and distance(c, coord) <= NEXT_TO_OPPONENT for c in sites)


def _early_terrans_gaia(state, actor):
    player = state['players'][actor]
    if _guide.get('terrans_rules') and player['faction'] == 'Terrans':        # R3-11 council start: Gaia research at once (E672)
        import terrans_rules
        if terrans_rules.council_start(player):
            return False
    return _part(player, 'terrans_gaia_late') and state['round'] < TERRANS_GAIA_FROM_ROUND


def _near_places(snapshot, scores):
    """Unblocked starting places within NEXT_TO_OPPONENT of an opponent's structure, or (nobody
    placed nearby yet) of a free home planet of an opponent with placements left."""
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot['player']
    places = [i for i, c in enumerate(snapshot['candidates'])
              if c['action']['type'] == 'PlaceStartingStructure' and not blocked(scores[i])]
    near = {i for i in places if _next_to_opponent(state, actor, snapshot['candidates'][i]['action']['coord'])}
    if not near and places:
        sites = _future_opponent_sites(state, actor)
        near = {i for i in places if _near_sites(state, actor, snapshot['candidates'][i]['action']['coord'], sites)}
    return near


# Far-start exception, ships_menu1_all only (user 2026-10-25, lab 106 pair-014 Bescods, known-bad-decisions.md 12): a start
# that is not next to an opponent stays allowed when (a) a free planet within the setup reach of it is a cheap mine (at most
# one terraforming step from the home type) and itself next to an opponent — a cheap trading station without upgrading the
# setup planet — or (b) round booster 5 (instant Gaia, engine actions.rs:166) is in the supply and instant_gaia_spot holds.
FAR_START_TERRAFORM_STEPS = 1
# instant_gaia_spot (user 2026-10-25 "booster 5 first is too eager: only with 2 Transdim planets nearby and hard expansion
# elsewhere", known-bad-decisions.md 12/15): at least this many free Transdim planets and at most EASY_EXPANSION_MAX cheap
# non-Transdim free planets within reach.
INSTANT_GAIA_TRANSDIM = 2
EASY_EXPANSION_MAX = 1


def _free_planet(cell):
    return bool(cell['planet']) and cell['planet']['owner'] is None and not cell['structures']


def _reach(player):
    return _value.navigation(player) if player.get('research_tracks') else 1


def _cheap_planet(home, kind):
    """True when `kind` is on the terraforming ring and at most FAR_START_TERRAFORM_STEPS steps from `home`."""
    from economy.teacher import RING
    if home not in RING or kind not in RING:
        return False
    gap = abs(RING.index(home)-RING.index(kind))
    return min(gap, 7-gap) <= FAR_START_TERRAFORM_STEPS


def instant_gaia_spot(state, actor, coords):
    """Within reach of any of `coords`: at least INSTANT_GAIA_TRANSDIM free Transdim planets and at most EASY_EXPANSION_MAX
    cheap free planets of other types."""
    from faction_teachers.profiles import profiles
    from strategy_teacher import distance
    player = state['players'][actor]
    reach = _reach(player)
    profile = profiles().get(player['faction'])
    home = profile.home if profile else None
    transdim = easy = 0
    for c, cell in state['board']['hexes'].items():
        if c in coords or not _free_planet(cell) or not any(distance(h, c) <= reach for h in coords):
            continue
        kind = cell['planet']['planet_type']
        if kind == 'Transdim':
            transdim += 1
        elif _cheap_planet(home, kind):
            easy += 1
    return transdim >= INSTANT_GAIA_TRANSDIM and easy <= EASY_EXPANSION_MAX


def far_start_allowed(state, actor, start):
    from faction_teachers.profiles import profiles
    from strategy_teacher import distance
    player = state['players'][actor]
    if not _part(player, 'mj01'):
        return False
    hexes = state['board']['hexes']
    if INSTANT_GAIA_BOOSTER in state.get('boosters', ()) and instant_gaia_spot(state, actor, [start]):
        return True
    profile = profiles().get(player['faction'])
    if not profile:
        return False
    reach = _reach(player)
    sites = _future_opponent_sites(state, actor)
    for c, cell in hexes.items():
        if c == start or not _free_planet(cell) or distance(start, c) > reach:
            continue
        if _cheap_planet(profile.home, cell['planet']['planet_type']) and (
                _next_to_opponent(state, actor, c) or _near_sites(state, actor, c, sites)):
            return True
    return False


# Expansion-room exception, ships_menu1_all only (user 2026-10-25, lab 106 pair-022 Ambas, known-bad-decisions.md 16): the
# near-opponent rule left one start and pushed starts into corners. A far start stays allowed when more free planets that
# are cheap for the faction (_cheap_planet, Transdim and Gaia not counted) lie within the base reach of it than of the best
# near start, plus the best single QIC landing (debate 1/1: one QIC pays the range of one mine, rulebook p.11, so it is
# one landing and its follow-ups from there, not every planet within 3-4). The base reach is the Navigation range after
# the planned round-1 steps: Ambas Navigation 2 (ambas_nav2), the others their current reach.
QIC_RANGE = 2
AMBAS_PLANNED_NAVIGATION = 2


def _base_reach(player):
    if player['faction'] == 'Ambas':
        tracks = player.get('research_tracks') or {}
        planned = {**tracks, 'navigation': max(tracks.get('navigation', 0), AMBAS_PLANNED_NAVIGATION)}
        return _value.navigation({**player, 'research_tracks': planned})
    return _reach(player)


def _cheap_planets(state, player, coord):
    """Free planets (not coord) that are cheap for the faction; [] without a profile."""
    from faction_teachers.profiles import profiles
    profile = profiles().get(player['faction'])
    if not profile:
        return []
    # Lost Fleet p.7/p.13, owner 2026-12-14 "확장 종족은 테라포밍 1 행성 기준이 다르다": cheap = the faction's real terraforming
    # steps (_terraform_steps) within max(FAR_START_TERRAFORM_STEPS, its cheapest ring type); SpaceGiants use their cheapest (2).
    from economy.teacher import RING
    lowest = min(_terraform_steps(state, player, k) for k in RING)
    limit = max(FAR_START_TERRAFORM_STEPS, lowest)
    cheap = []
    for c, cell in state['board']['hexes'].items():
        if c == coord or not _free_planet(cell):
            continue
        steps = _terraform_steps(state, player, cell['planet']['planet_type'])
        if steps is not None and steps <= limit:
            cheap.append(c)
    return cheap


def expansion_room(state, actor, coord):
    from faction_teachers.profiles import profiles
    from strategy_teacher import distance
    player = state['players'][actor]
    if not profiles().get(player['faction']):
        return 0
    base = _base_reach(player)
    cheap = _cheap_planets(state, player, coord)
    inside = {c for c in cheap if distance(coord, c) <= base}
    landing = 0
    if (player.get('resources') or {}).get('qic', 0) >= 1:
        for land in cheap:
            if base < distance(coord, land) <= base + QIC_RANGE:
                landing = max(landing, 1 + sum(1 for c in cheap if c != land and c not in inside
                                               and distance(land, c) <= base))
    return len(inside) + landing


def fed_room(state, actor, coord):
    """Cheap free planets reachable from coord as a chain for a first federation (owner 2026-12-16 E763). A hop to a cheap
    planet at distance d costs d - 1 satellites (total <= FED_ROOM_SATELLITES); d <= base is free of conditions, one hop per
    chain may use a QIC (base < d <= base + QIC_RANGE, qic >= 1) and one the range booster (base < d <= base +
    RANGE_BOOSTER_EXTRA, when it is on the board). Returns the number of distinct cheap planets reached by any valid chain."""
    from strategy_teacher import distance
    player = state['players'][actor]
    cheap = _cheap_planets(state, player, coord)
    if not cheap:
        return 0
    base = _base_reach(player)
    has_qic = (player.get('resources') or {}).get('qic', 0) >= 1
    has_booster = RANGE_BOOSTER in (state.get('boosters') or ())
    start = (coord, 0, False, False)
    seen = {start}
    stack = [start]
    reached = set()
    while stack:
        node, sats, qic_used, boost_used = stack.pop()
        for c in cheap:
            d = distance(node, c)
            cost = sats + d - 1
            if d < 1 or cost > FED_ROOM_SATELLITES:     # d 0 = the node itself (cost would fall without end)
                continue
            options = []
            if d <= base:
                options.append((qic_used, boost_used))
            else:
                if has_qic and not qic_used and d <= base + QIC_RANGE:
                    options.append((True, boost_used))
                if has_booster and not boost_used and d <= base + RANGE_BOOSTER_EXTRA:
                    options.append((qic_used, True))
            for q, b in options:
                nxt = (c, cost, q, b)
                if nxt not in seen:
                    seen.add(nxt)
                    reached.add(c)
                    stack.append(nxt)
    return len(reached)


def _one_start_is_enough(state, actor):
    """ships_menu1_all only (user 2026-10-25, lab 106, known-bad-decisions.md 15, 18: "the first placement must keep options
    open; in round 1 you usually upgrade one building all the way, the other one can sit where it expands well"): the
    near-opponent rule covers one of the two starting mines. True for the actor's first placement (nothing placed yet) and
    for a later one once one of the actor's structures is already near an opponent (or a free opponent home planet)."""
    player = state['players'][actor]
    if not _part(player, 'mj01'):
        return False
    mine = [s['hex'] for s in player['structures'] if s.get('hex')]
    if not mine:
        return True
    sites = _future_opponent_sites(state, actor)
    return any(_next_to_opponent(state, actor, c) or _near_sites(state, actor, c, sites) for c in mine)


# start_spread (user 2026-11-27 「상대 건물 근처에 있는건 좋은데 굳이 둘 다 가까운 위치에 둘 필요는 없다」, E377, known-bad 27-28; E517): once one
# of our starting mines is near an opponent (or a home planet an opponent still has to choose), a further place that is near one too
# is dropped when a place away from them ranks at least as high. The rollouts had turned that order round (146 Itars
# -11,3 over -6,0 at equal rank). How far apart our own mines stand is no rule (E451). Lantids live beside opponents (B16-S09).
START_SPREAD_EXCEPT = frozenset({'Lantids'})
START_SPREAD_TIE = 0.01         # VP: 146 Itars' two places differed by 0.0002 (rounding of the soft terms)


def start_spread_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    actor = snapshot.get('player')
    if not _guide.get('start_spread') or actor is None:
        return scores
    state = snapshot['state']
    player = state['players'][actor]
    places = {i: c['action']['coord'] for i, c in enumerate(snapshot['candidates'])
              if c['action'].get('type') == 'PlaceStartingStructure' and not blocked(scores[i])}
    if not places or not player['structures'] or player['faction'] in START_SPREAD_EXCEPT:
        return scores
    sites = _future_opponent_sites(state, actor)
    near = lambda coord: _next_to_opponent(state, actor, coord) or _near_sites(state, actor, coord, sites)
    if not any(near(s['hex']) for s in player['structures']):
        return scores
    crowded = {i for i, coord in places.items() if near(coord)}
    away = max((scores[i][0] for i in places if i not in crowded), default=None)
    if away is None:
        return scores
    return _block_out(scores, {i for i in crowded if scores[i][0] <= away+START_SPREAD_TIE}, 'start_spread: one start near an opponent is enough (E377)')


def guide_r1_scores(snapshot, scores):
    from current_actions.conservation import BLOCKED, PREFIX, blocked
    state, actor = snapshot['state'], snapshot['player']
    finite = [s[0] for s in scores if not blocked(s)]
    if not finite:
        return scores
    bottom = min(finite)
    result = list(scores)
    near = _near_places(snapshot, scores)
    if near and _one_start_is_enough(state, actor):
        near = set()
    near_room = None
    if near and _part(state['players'][actor], 'mj01'):
        near_room = max(expansion_room(state, actor, snapshot['candidates'][j]['action']['coord']) for j in near)
    for i, candidate in enumerate(snapshot['candidates']):
        action = candidate['action']
        if blocked(scores[i]):
            continue
        if action['type'] == 'PlaceStartingStructure' and near and i not in near \
                and not far_start_allowed(state, actor, action['coord']) \
                and not (near_room is not None and expansion_room(state, actor, action['coord']) > near_room):
            # Setup comparisons end at the round-1/2 income and differ by noise (034: 154.3
            # vs 153.5), so ordering alone let an isolated start win; compare only the near ones.
            result[i] = (BLOCKED, PREFIX+'guide: start next to an opponent (LF4-02, B10-02)')
        elif (action['type'] == 'ResearchAdvance' and action.get('track') == 'GaiaProject'
              and _early_terrans_gaia(state, actor)):
            result[i] = (scores[i][0]-abs(bottom)-1000, *scores[i][1:])
    return result


# 6. Geodens research order from the BGG opening articles (user 2026-10-06, "글 내용에 최대한 부합"):
#    Part 1: "지오덴 HS 플레이어 중 19%는 AC 루트… 경제 또는 과학 트랙과 조합". Part 2: AC opening "대부분 경제
#    트랙에서 단계를 밟으며 2/3라운드 PI를 준비", 2RL start "거의 항상 경제 트랙". With a PI the articles name
#    no track ("기술 트랙을 조기에 발전"), so geodens_guide's Terraforming-3 / Navigation-2 plans lose
#    their place at the front and follow the colony plans. Order only; the comparison decides.
GEODENS_LATE_RESEARCH = ('Geodens-Terraforming-3', 'Geodens-Navigation-2')


def geodens_r1_goals(snapshot, goals):
    from four_factions.preparation import Goal
    from strategy_teacher import kind
    state, actor = snapshot['state'], snapshot['player']
    player = state['players'][actor]
    if not _part(player, 'geodens_r1_research'):
        return goals
    kinds = [kind(s['kind']) for s in player['structures']]
    late = [g for g in goals if g.name in GEODENS_LATE_RESEARCH]
    keep = False
    if _guide.get('geodens_rules'):                 # R4-4a the track targets wait for the institute (E673)
        import geodens_rules
        keep = geodens_rules.keep_late(player)
    if _guide.get('plan_menu') and state['round'] >= 2 and not keep:
        late = []    # E96 debate: the BGG round-1 order demoted Terraforming-3 / Navigation-2 in every round
    rest = [g for g in goals if g not in late]
    first = []
    if 'PlanetaryInstitute' not in kinds and ('Academy' in kinds or kinds.count('ResearchLab') >= 2):
        tracks = player['research_tracks']
        sources = ('BGG-O1', 'BGG-O2')
        if tracks['economy'] < 5:
            first.append(Goal(f'Geodens-Economy-{tracks["economy"]+1}', 'research', target='Economy',
                              level=tracks['economy']+1, sources=sources))
        if 'Academy' in kinds and tracks['science'] < 5:
            first.append(Goal(f'Geodens-Science-{tracks["science"]+1}', 'research', target='Science',
                              level=tracks['science']+1, sources=sources))
    if not late and not first:
        return goals
    colonies = [g for g in rest if _target_coord(g)]
    others = [g for g in rest if not _target_coord(g)]
    return first + colonies + late + others


def install_guide_r1():
    import bgg_openings.planning as planning
    import faction_teachers.paths as paths
    import four_factions.preparation as p
    _guide['qic_reach'] = False
    _guide['track_income'] = False
    if not getattr(paths.goals, '_guide_r1', False):
        inner_paths_goals = paths.goals

        def faction_goals(snapshot):
            return geodens_r1_goals(snapshot, inner_paths_goals(snapshot))
        faction_goals.__wrapped__ = getattr(inner_paths_goals, '__wrapped__', inner_paths_goals)
        faction_goals._guide_r1 = True
        paths.goals = faction_goals
    # Part 5 (Geodens 1PI+4M first) was switched off on 2026-10-16 ("기오덴 빼줘. 자료 대로 바꿔줘") and
    # removed on 2026-10-19 with the geodens_prior factory (lab 064 A arm): the Geodens opening order is
    # B14's alone (UIQOO_OPENINGS).
    if not getattr(p.Policies.rank, '_guide_r1', False):
        inner_rank = p.Policies.rank

        def rank(self, env, snapshot):
            return guide_r1_scores(snapshot, inner_rank(self, env, snapshot))
        rank.__wrapped__ = getattr(inner_rank, '__wrapped__', inner_rank)
        rank._guide_r1 = True
        p.Policies.rank = rank
    if not getattr(p.goals_for, '_guide_r1', False):
        inner_goals_for = p.goals_for

        def goals_for(snapshot, **kwargs):
            goals = inner_goals_for(snapshot, **kwargs)
            if not _early_terrans_gaia(snapshot['state'], snapshot['player']):
                return goals
            late = [g for g in goals if g.family == 'research' and g.target == 'GaiaProject']
            return [g for g in goals if g not in late] + late
        goals_for.__wrapped__ = getattr(inner_goals_for, '__wrapped__', inner_goals_for)
        goals_for._guide_r1 = True
        p.goals_for = goals_for


def guide_r1(seed, **kwargs):
    """Teacher factory: guide_values_openings_free plus opponent-adjacent setup, Terrans Gaia
    research after round 3 and QIC priced once."""
    teacher = guide_values_openings_free(seed, **kwargs)
    install_guide_r1()
    return teacher


# ── charge_r3 ──────────────────────────────────────────────────────────────────────────
# Opt-in, on top of guide_r1. User (2026-10-06): "아직 점수 벌 타이밍이 아니다 — 3라운드까지 두고
# 점수 대신 모은 파워로 비교. 건물·자원 전부 파워로 치환, 4파워 충전 기술처럼 3라운드 이후에 얻을
# 파워도 같이 계산." A comparison started in rounds 0-3 rolls out to the start of round 4's
# actions (not the next income) and its leaf is the guide value in charges without VP:
# guide_potential minus VP held, final-scoring standings and the pass VP of the held booster.
# Everything else stays in it at the LF prices: stock resources and power, every remaining income
# (buildings, tracks, tech tiles), research levels, buildings, ships and the 4-charge tile per
# round left. VP spent (e.g. fleet entry) is therefore not a cost here, unless
# _guide['charge_vp'] keeps the VP held (guide_r1_charge3_lf_tiles).
CHARGE_LAST_ROUND = 3
CHARGE_ROLLOUT_LIMIT = 720   # three rounds of four seats; the tree's 192 covers about one
_charge = {'active': False}
# switch own3 (E628, user "내 바로 앞 3수까지만"; E742: all rounds 1-6): a comparison ends after the root seat finished
# OWN_MOVE_LIMIT of its own turns; rounds 1-3 leaf = the same charge leaf at that moment and the round-4 horizon still
# ends it if reached first; rounds 4-6 (install_own3_late) keep the normal leaf and horizon. A turn ends (a) when an
# action phase with another seat (or a later round) comes, or (b) E742, needed when the other seats pass at once
# (solo_rollout) and the root seat's turns are consecutive: at the next action-phase state of any seat after the root
# seat chose a main action (any action type but FreeAction and ChargePower; recorded at its rollout decisions: `first`
# and p.select_goal). The actor's placements/pending choices after its move (e.g. the lost planet at navigation 5) and
# charge phases are resolved before the count. One turn is never counted twice.
# Turn seat = phase ActionPhase.active_player (E630: current_player stays 0 in engine states; 179 never stopped).
OWN_MOVE_LIMIT = 3
_own = {'ctx': None}


def _turn_seat(state):
    """Seat to move: the action phase's active_player (state['current_player'] is not kept up to date)."""
    phase = state.get('phase')
    if isinstance(phase, dict):
        inner = phase.get('ActionPhase')
        if isinstance(inner, dict) and 'active_player' in inner:
            return inner['active_player']
    return state.get('current_player')


def _turn_phase(state):
    """A real action-phase state (own3 turn counting ignores the charge_phase flag: no turn seat in ChargePowerPending)."""
    phase = state.get('phase')
    return isinstance(phase, dict) and 'ActionPhase' in phase or phase == 'ActionPhase'


OWN_NOT_MAIN = ('FreeAction', 'ChargePower')


def _own_note(ctx, snapshot, index):
    """The root seat chose candidate `index` at `snapshot`: a main action in its own action phase ends its turn."""
    try:
        kind = snapshot['candidates'][index]['action'].get('type')
        state = snapshot['state']
    except (KeyError, IndexError, TypeError, AttributeError):
        return
    if kind not in OWN_NOT_MAIN and _turn_phase(state) and _turn_seat(state) == ctx['actor']:
        ctx['pending'] = True


def _new_own_ctx(snapshot, first):
    s, a = snapshot['state'], snapshot['player']
    ctx = {'actor': a, 'in_turn': bool(_turn_phase(s) and _turn_seat(s) == a),
           'turn_round': s.get('round'), 'n': 0, 'root': snapshot, 'hit': False, 'pending': False}
    if isinstance(first, int):
        _own_note(ctx, snapshot, first)
    return ctx


def _own_limit_reached(state):
    """Count the root seat's finished own turns along a rollout; True once OWN_MOVE_LIMIT are done."""
    ctx = _own['ctx']
    if ctx is None:
        return False
    actor, action = ctx['actor'], _turn_phase(state)
    if action and (ctx.get('pending') or (ctx['in_turn'] and (_turn_seat(state) != actor or state.get('round') != ctx['turn_round']))):
        ctx['n'] += 1
        ctx['in_turn'] = ctx['pending'] = False
    if not ctx['in_turn'] and action and _turn_seat(state) == actor:
        ctx['in_turn'], ctx['turn_round'] = True, state.get('round')
    if ctx['n'] >= OWN_MOVE_LIMIT:
        if not ctx['hit']:
            ctx['hit'] = True
            switch_hit('own3', ctx['root'])
        return True
    return False


def charge_value(state, actor, *, with_vp=None):
    """Every faction, Xenos included, is valued by the same charge measure here.

    with_vp (default _guide['charge_vp']): keep the VP held, at 1 VP = 1.5 charges like every
    other value. User (2026-10-07): "모든 VP도 파워로 치환" — VP spent (fleet entry) is then a
    cost and VP gained (federations, artifacts, round scoring) a gain."""
    from faction_teachers.profiles import profiles
    v = _value
    player = state['players'][actor]
    home = None if player['faction'] in v.HOME else profiles()[player['faction']].home
    if with_vp is None:
        with_vp = _guide['charge_vp']
    result = guide_potential(state, actor, home=home) - v.standings(state, actor)
    if not with_vp:
        result -= player['vp']
    if state['round'] >= 1 and not player['passed'] and _action_phase(state):
        result -= booster_pass_vp(state, player)
    return result


def install_charge_r3():
    import four_factions.preparation as p
    if getattr(p.rollout, '_charge_r3', False):
        return
    inner_rollout, inner_leaf = p.rollout, p.leaf_value
    raw_horizon = getattr(p.reached_horizon, '__wrapped__', p.reached_horizon)

    def to_round4(state, target_round):   # no __wrapped__: geodens_guide keeps it as is
        return raw_horizon(state, CHARGE_LAST_ROUND+1) or _own_limit_reached(state)

    def leaf_value(snapshot, actor, *args, **kwargs):
        if _charge['active']:
            return charge_value(snapshot['state'], actor)
        return inner_leaf(snapshot, actor, *args, **kwargs)

    def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
        if snapshot['state']['round'] > CHARGE_LAST_ROUND or _charge['active']:
            return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        if not args:
            kwargs.setdefault('limit', CHARGE_ROLLOUT_LIMIT)
        configured = p.reached_horizon
        p.reached_horizon, _charge['active'] = to_round4, True
        if _guide.get('own3'):
            _own['ctx'] = _new_own_ctx(snapshot, first)
        try:
            return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        finally:
            p.reached_horizon, _charge['active'] = configured, False
            _own['ctx'] = None
    rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
    rollout._charge_r3 = True
    leaf_value.__wrapped__ = getattr(inner_leaf, '__wrapped__', inner_leaf)
    p.rollout, p.leaf_value = rollout, leaf_value


def install_own3_late():
    """E742: own3 also in rounds 4-6 (idempotent). A rollout started after CHARGE_LAST_ROUND stops once the root seat
    finished OWN_MOVE_LIMIT turns (normal leaf); p.select_goal records the root seat's main actions for the count."""
    import four_factions.preparation as p
    inner_goal = p.select_goal
    if not getattr(inner_goal, '_own3', False):
        def select_goal(env, snapshot, scores, goal, policies, deadline):
            index = inner_goal(env, snapshot, scores, goal, policies, deadline)
            ctx = _own['ctx']
            if ctx is not None and index is not None and snapshot['player'] == ctx['actor']:
                _own_note(ctx, snapshot, index)
            return index
        select_goal.__wrapped__ = getattr(inner_goal, '__wrapped__', inner_goal)
        select_goal._own3 = True
        p.select_goal = select_goal
    inner_rollout = p.rollout
    if getattr(inner_rollout, '_own3_late', False):
        return

    def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
        if (not _guide.get('own3') or snapshot['state']['round'] <= CHARGE_LAST_ROUND or _charge['active']
                or _own['ctx'] is not None):
            return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        configured = p.reached_horizon

        def reached_horizon(state, target_round):
            return configured(state, target_round) or _own_limit_reached(state)
        p.reached_horizon = reached_horizon
        _own['ctx'] = _new_own_ctx(snapshot, first)
        try:
            return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        finally:
            p.reached_horizon = configured
            _own['ctx'] = None
    rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
    rollout._own3_late = True
    p.rollout = rollout


# switch solo_rollout (E741, owner 2026-12-15): inside a search rollout the seats other than the rollout's root seat
# (snapshot['player'] of the rollout's first snapshot, the seat whose decision is searched) are not ranked: a Pass
# candidate is taken (the first one), else the decline of a charge offer (ChargePower accept=False), else the normal
# ranking. The deciding seat is the same snapshot['player'] preparation.rollout tests against its actor.
_solo = {'root': None}


def solo_scores(snapshot):
    """Synthetic scores (best_index picks the one live entry) for a non-root seat, or None to rank normally."""
    from current_actions.conservation import BLOCKED, PREFIX
    cands = snapshot['candidates']
    pick = next((i for i, c in enumerate(cands) if c['action'].get('type') == 'Pass'), None)
    if pick is None:
        pick = next((i for i, c in enumerate(cands)
                     if c['action'].get('type') == 'ChargePower' and c['action'].get('accept') is False), None)
    if pick is None:
        return None
    return [(1.0, 'solo_rollout') if i == pick else (BLOCKED, PREFIX+'solo_rollout') for i in range(len(cands))]


def install_solo_rollout():
    """Wrappers on preparation.rollout (records the root seat for the rollout's duration) and Policies.rank
    (idempotent). Off (flag not set) or outside a rollout: calls straight through."""
    import four_factions.preparation as p
    inner_rollout, inner_rank = p.rollout, p.Policies.rank
    if not getattr(inner_rollout, '_solo_rollout', False):
        def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            if not _guide.get('solo_rollout'):
                return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
            saved = _solo['root']
            _solo['root'] = snapshot['player']
            try:
                return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
            finally:
                _solo['root'] = saved
        rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
        rollout._inner = inner_rollout
        rollout._solo_rollout = True
        p.rollout = rollout
    if not getattr(inner_rank, '_solo_rollout', False):
        def rank(self, env, snapshot):
            root = _solo['root']
            if root is not None and _guide.get('solo_rollout') and snapshot['player'] != root:
                scores = solo_scores(snapshot)
                if scores is not None:
                    switch_hit('solo_rollout', snapshot)
                    return scores
            return inner_rank(self, env, snapshot)
        rank.__wrapped__ = inner_rank
        rank._solo_rollout = True
        p.Policies.rank = rank


def guide_r1_charge3(seed, **kwargs):
    """Teacher factory: guide_r1 with rounds 0-3 compared at round 4 in charges, not VP."""
    teacher = guide_r1(seed, **kwargs)
    install_charge_r3()
    return teacher


def guide_r1_charge3_lf(seed, **kwargs):
    """Teacher factory: guide_r1_charge3 with LF01/LF02 table values for explored ships (best
    net action every round), green federation tokens (3 charges) and pass advanced tiles."""
    teacher = guide_r1_charge3(seed, **kwargs)
    _guide['lf_tables'] = True
    return teacher


def guide_r1_charge3_lf_tiles(seed, **kwargs):
    """Teacher factory: guide_r1_charge3_lf with standard tiles 6 and 12 left to the search,
    tile 8 valued by the Gaia mines still to come, and VP held kept in the charge value."""
    teacher = guide_r1_charge3_lf(seed, **kwargs)
    _guide['lf_tiles'] = True
    _guide['charge_vp'] = True
    return teacher


def guide_r1_charge3_lf_more(seed, **kwargs):
    """Teacher factory: guide_r1_charge3_lf_tiles with advanced event/special action tiles and
    the research options at LF values, plus federation progress and neighbour charges."""
    teacher = guide_r1_charge3_lf_tiles(seed, **kwargs)
    _guide['lf_more'] = True
    return teacher


# ── value_max ──────────────────────────────────────────────────────────────────────────
# User (2026-10-08, 042 pair-004/game-0-A01): the comparisons were right and the plan choice
# threw them away. Geodens step 18: 1PI+4M 274.2 vs current-choice 212.5, but the opening plan
# did not finish the PI in round 1, so `select_forecast` found no matching opening and the
# search fell back to the best non-opening plan. Terrans step 47: an academy/Gaia plan 269.3
# lost to the remembered BGG opening 256.1. Geodens step 54: upgrade plan 267.6 lost to a
# pass plan 218.0 the same way. value_max plays the first move of the completed comparison
# with the highest value, whatever its family; nothing is valued differently.
#
# ts_chain (same day): "연구소나 의회까지 바로 올라가는 업그레이드면 좋게 판단해야". At LF prices a
# trading station alone is a loss (034), so the root ranking puts it below pass. When the
# resources left after the trading station already pay the research lab or the planetary
# institute (engine costs, preparation.funding_need), the trading station goes before every
# move that is not an upgrade. Rounds 1-3 only, the span charge3 compares. Order only.
#
# ts_chain_direct (user 2026-10-08, lab 046 p001-g1): the lift also put a second trading station
# ahead of upgrading an existing one straight to the research lab (Terrans step 27: 20.91 vs 20.80,
# Xenos step 30: 82.97 vs 80.94). When a research lab or planetary institute upgrade is already
# legal, the chain it would prepare is available now, so no trading station is lifted. A
# building already in a federation is not lifted either (user, same day): its power is spent.
#
# knowledge_spend (user, same day): "지식은 무조건 쓰는 방향으로". Held knowledge only pays when
# a level-5 advance lacks it, and by then the knowledge income is in place, so while the actor
# holds 4 knowledge and a research advance is legal, passing is blocked. Rule, not a value.

def _value_max(snapshot, result):
    import math
    plans = [(plan['value'], -order, plan) for order, plan in enumerate(result.get('plans') or [])
             if plan.get('complete') and isinstance(plan.get('value'), (int, float))
             and math.isfinite(plan['value'])]
    if not plans:
        return
    best = max(plans, key=lambda item: item[:2])[2]
    if best['first'] == result.get('index'):
        return
    result['value_max'] = {'replaced': result.get('selected'), 'replaced_index': result.get('index')}
    result.update(index=best['first'], selected=f'value-max {best["goal"]}')
    target = (best.get('goal_spec') or {}).get('target')
    if best.get('family') == 'bgg-opening' and target and isinstance(result.get('memory'), dict):
        # Only a label of the faction's BGG table is kept: preparation.search raises on a saved target
        # outside it, and the Lost Fleet labels (LOST_FLEET_OPENINGS) have no table (smoke 2026-10-19:
        # every Lost Fleet game stopped with "Saved BGG target does not belong to the actual faction").
        from bgg_openings.catalog import load_catalog
        faction = snapshot['state']['players'][snapshot['player']]['faction']
        if target in {row.label for row in load_catalog().get(faction, ())}:
            result['memory'].setdefault('_bgg_targets', {})[str(snapshot['player'])] = target


def ts_chain_scores(env, snapshot, scores):
    import json
    from bgg_openings.catalog import LIMITS
    from bgg_openings.inventory import building_counts
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if not 1 <= state['round'] <= 3 or 'ActionPhase' not in state['phase'] or actor is None:
        return scores
    if _guide['ts_chain_direct'] and any(
            candidate['action'].get('type') == 'Upgrade'
            and candidate['action'].get('to') in ('ResearchLab', 'PlanetaryInstitute')
            and not blocked(scores[i]) for i, candidate in enumerate(snapshot['candidates'])):
        return scores
    federated = set(map(str, state['players'][actor].get('federated_hexes') or []))
    counts = building_counts(state['players'][actor])
    nexts = [cost for cost, kind in (((3, 5), 'research_lab'), ((4, 6), 'planetary_institute'))
             if getattr(counts, kind) < LIMITS[kind]]
    chained = []
    for i, candidate in enumerate(snapshot['candidates']):
        action = candidate['action']
        if action.get('type') != 'Upgrade' or action.get('to') != 'TradingStation' or blocked(scores[i]):
            continue
        if _guide['ts_chain_direct'] and str(action.get('coord')) in federated:
            continue
        after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())
        left = after['state']['players'][actor]['resources']
        if any(left['ore'] >= ore and left['credits'] >= credits for ore, credits in nexts):
            chained.append(i)
    if not chained:
        return scores
    others = [s[0] for i, s in enumerate(scores) if not blocked(s)
              and snapshot['candidates'][i]['action'].get('type') != 'Upgrade']
    floor = max(others, default=0.0)
    lifted = list(scores)
    for i in chained:
        if scores[i][0] <= floor:
            lifted[i] = (floor+1.0+scores[i][0]/1000.0, f'{scores[i][1]}; ts_chain: lab/PI paid next',
                         *scores[i][2:])
    return lifted


def knowledge_spend_scores(env, snapshot, scores):
    from current_actions.conservation import BLOCKED, PREFIX, blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if 'ActionPhase' not in state['phase'] or actor is None:
        return scores
    if state['players'][actor]['resources']['knowledge'] < 4:
        return scores
    candidates = snapshot['candidates']
    if not any(c['action'].get('type') == 'ResearchAdvance' and not blocked(scores[i])
               for i, c in enumerate(candidates)):
        return scores
    lifted = list(scores)
    for i, candidate in enumerate(candidates):
        if candidate['action'].get('type') == 'Pass':
            lifted[i] = (BLOCKED, PREFIX+'knowledge spend: research before passing', *scores[i][2:])
    return lifted


def _wrap_rank(flag, adjust):
    """Wrap Policies.rank once with adjust(env, snapshot, scores), keeping the earlier wrappers'
    install flags so a second factory call does not stack them."""
    import four_factions.preparation as p
    inner_rank = p.Policies.rank
    if getattr(inner_rank, flag, False):
        return

    def rank(self, env, snapshot):
        return adjust(env, snapshot, inner_rank(self, env, snapshot))
    for name, value in vars(inner_rank).items():
        if name.startswith('_') and isinstance(value, bool):
            setattr(rank, name, value)
    rank.__wrapped__ = getattr(inner_rank, '__wrapped__', inner_rank)
    setattr(rank, flag, True)
    p.Policies.rank = rank


def install_knowledge_spend():
    _guide['knowledge_spend'] = True
    _wrap_rank('_knowledge_spend', knowledge_spend_scores)


# ship_setup (user 2026-10-08, lab 046 p001-g1: nearest ship 2-5 hexes from the starting mines):
# among the starting places the guide_r1 filter leaves, those within SHIP_SETUP_RANGE of a Lost
# Fleet ship tile go first, and among them the ship that fits the faction (LF03 L3-7: QIC left
# over → Rebellion, credits → Eclipse, power tokens → Twilight, terraforming → TF Mars; average
# strength Rebellion ≥ Twilight > Eclipse ≥ TF Mars breaks ties). The fit is the resource with the
# largest share of the player's income at the guide prices, not a per-faction table. Order only:
# the comparison still decides.
SHIP_SETUP_RANGE = 3
SHIP_STRENGTH = ('Rebellion', 'Twilight', 'Eclipse', 'TFMars')
SHIP_FOR_INCOME = {'qic': 'Rebellion', 'credits': 'Eclipse', 'tokens': 'Twilight', 'ore': 'TFMars'}


def _ship_fit(state, player):
    import guide_value as gv
    income = _value.production(state, player, include_booster=False)
    shares = {'ore': gv.CHARGE['ore']*income[0], 'credits': gv.CHARGE['credits']*income[1],
              'qic': gv.CHARGE['qic']*income[3], 'tokens': income[4] + gv.TOKEN*income[5]}
    best = max(shares, key=lambda k: (shares[k], -SHIP_STRENGTH.index(SHIP_FOR_INCOME[k])))
    fitted = SHIP_FOR_INCOME[best]
    return (fitted,) + tuple(s for s in SHIP_STRENGTH if s != fitted)


def ship_setup_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    from strategy_teacher import distance
    state, actor = snapshot['state'], snapshot.get('player')
    ships = state['board'].get('spaceship_tiles') or {}
    places = [i for i, c in enumerate(snapshot['candidates'])
              if c['action'].get('type') == 'PlaceStartingStructure' and not blocked(scores[i])]
    if actor is None or not ships or not places:
        return scores
    order = _ship_fit(state, state['players'][actor])
    finite = [s[0] for s in scores if not blocked(s)]
    top = max(finite)
    lifted = list(scores)
    for i in places:
        coord = snapshot['candidates'][i]['action']['coord']
        near = [(order.index(ship), distance(coord, at)) for ship, at in ships.items()
                if ship in order and distance(coord, at) <= SHIP_SETUP_RANGE]
        if not near:
            continue
        rank, gap = min(near)
        lifted[i] = (top + 1 + (len(order)-rank) + (SHIP_SETUP_RANGE-gap)/10 + scores[i][0]/1000,
                     f'{scores[i][1]}; ship setup: {order[rank]} at {gap}', *scores[i][2:])
    return lifted


def install_ship_setup():
    _guide['ship_setup'] = True
    _wrap_rank('_ship_setup', ship_setup_scores)


def install_value_max():
    import four_factions.preparation as p
    _guide['value_max'] = True
    if not getattr(p.search, '_value_max', False):
        inner_search = p.search

        def search(env, snapshot, memory, publish, *args, **kwargs):
            def publish_value_max(result):
                _value_max(snapshot, result)
                publish(result)
            result = inner_search(env, snapshot, memory, publish_value_max, *args, **kwargs)
            _value_max(snapshot, result)
            return result
        search._value_max = True
        search._parallel = getattr(inner_search, '_parallel', False)
        p.search = search
    if not getattr(p.Policies.rank, '_ts_chain', False):
        inner_rank = p.Policies.rank

        def rank(self, env, snapshot):
            return ts_chain_scores(env, snapshot, inner_rank(self, env, snapshot))
        rank.__wrapped__ = getattr(inner_rank, '__wrapped__', inner_rank)
        rank._ts_chain = True
        rank._parallel = getattr(inner_rank, '_parallel', False)
        p.Policies.rank = rank


def guide_r1_charge3_lf_more_vm(seed, **kwargs):
    """Teacher factory: guide_r1_charge3_lf_more with the highest completed comparison played
    (value_max) and trading stations whose lab/PI is already paid ranked before non-upgrades."""
    teacher = guide_r1_charge3_lf_more(seed, **kwargs)
    install_value_max()
    return teacher


# ── lf_frozen ──────────────────────────────────────────────────────────────────────────
# User (2026-10-08, after 045 "그렇게 해"): the frozen teacher's remaining hand formulas are
# replaced by calculations at the guide prices, on top of lf_more_vm (no vp1, no leech rule):
# 1. Colony options (frozen expansion_value 4/(cost+QIC+1) top 3, gaia_value 6+2·rounds per
#    colony ×0.65, both capped by hand): every planet in range now is priced as a mine built next
#    round — planet (LF01 6 charges) + the mine's income from the round after — minus its cost
#    at LF prices (1 ore + terraforming ore, 2 credits, range QIC, 1 QIC on a Gaia planet). Transdim
#    planets count when a Gaia former and its tokens are free (rulebook Gaia project); Terrans'
#    returning tokens land in bowl II (one charge each). Positive options only, best first, within
#    the ore/credits/QIC held plus the next income and the 8-mine limit. QIC is paid here, so
#    planets are reached with the QIC really held (qic_reach no longer applies).
# 2. Gaia-area tokens (frozen 0.6 Terrans / 0.2 others): tokens, B02 value up to the need,
#    counted with the bowl tokens since they come back at the next Gaia phase.
# 3. Neighbour charges (frozen Taklons PI term horizon·min(2, owners); lf_more 2 charges per
#    neighbour): each opponent within 2 hexes charges, once a round, the highest power value of
#    our buildings near theirs (rulebook leech amount); with the Taklons PI one more token
#    (rulebook PI ability, B02 token value while needed).
# 4. Setup placement (frozen 3/d home, 1.5/d near colours, 2·owners, −0.25·ship distance): 0.
#    The placed structure's reachable planets and neighbours are now in the state value (1, 3) and
#    guide_r1 still compares only starts next to an opponent.
# 5. Xenos leech (integrated teacher: charge·1.1 − cost·(1.5 or 0.7), −4 without ships): the
#    charge at the guide price minus its VP cost, accepted when positive.
# Kept: standings, Brainstone, the −0.25 free-action term.


def lf_power_value(state, player):
    """guide_value.power_value with the Gaia-area tokens counted as tokens held (item 2)."""
    import guide_value as gv
    power = player['resources']['power']
    charges = power['bowl2'] + 2*power['bowl3']
    if player['faction'] == 'Terrans':
        charges += power['gaia_forming']
    tokens = sum(power[k] for k in ('bowl1', 'bowl2', 'bowl3')) + power['gaia_forming']
    tokens = min(tokens, gv.tokens_needed(player))
    return gv.to_vp(state, charges + gv.TOKEN*tokens)


GAIA_TOKENS = (255, 6, 6, 4, 3, 3)   # rulebook: tokens per Gaia former by Gaia track level
MINE_COST = {'ore': 1, 'credits': 2}
MINE_LIMIT = 8


def _reach_targets(state, player, planet_types):
    """[(coord, planet, qic, nav)]: v.targets with nav = 0 (the reach_plus variant that added the
    planets one Navigation step away, lab 050, was removed on 2026-10-19)."""
    return [(coord, planet, qic, 0) for coord, planet, qic in _value.targets(state, player, planet_types)]


def _colony_costs(state, player, home):
    """(cost, extra charges, Navigation knowledge needed) of each colony option (item 1), before pricing."""
    from economy.teacher import ORE_PER_STEP, RING
    options = []
    if home in RING:
        step_ore = ORE_PER_STEP[player['research_tracks']['terraforming']]
        for _, planet, qic, nav in _reach_targets(state, player, (*RING, 'Gaia')):
            if planet['planet_type'] == 'Gaia':
                options.append(({**MINE_COST, 'qic': qic+1}, 0, nav))
                continue
            gap = abs(RING.index(home)-RING.index(planet['planet_type']))
            ore = MINE_COST['ore'] + min(gap, 7-gap)*step_ore
            options.append(({**MINE_COST, 'ore': ore, 'qic': qic}, 0, nav))
    level = player['research_tracks']['gaia']
    terrans = player['faction'] == 'Terrans'
    reserved = sum(cell['planet'] is not None and cell['planet']['owner'] == player['player_id']
                   and cell['planet']['planet_type'] == 'Transdim' and not cell['structures']
                   for cell in state['board']['hexes'].values())
    options += [(dict(MINE_COST), 0, 0)]*reserved
    room = _gaia_room(player)
    former_use = _guide['former_use'] or _part(player, 'former_use')
    mj01 = _part(player, 'mj01')
    transdim = sorted((qic, nav, coord) for coord, _, qic, nav in _reach_targets(state, player, ('Transdim',)))
    if mj01 and transdim and _tfmars_gaia_ready(state, player):
        # MJ01-06: the T F Mars action gaiaforms a Transdim planet at once for 2 printed power, no tokens locked — only
        # once explored, unused this round, payable and with an idle former (engine.rs validate_tfmars_gaia_formation).
        # The cheapest planet takes this path and leaves the normal Gaia projects (one planet, one path).
        qic, nav, _ = transdim.pop(0)
        options.append(({**MINE_COST, 'qic': qic}, -2*_tfmars_tokens(player), nav))
    if room and not former_use:
        options += [({**MINE_COST, 'qic': qic}, GAIA_TOKENS[level]*terrans, nav) for qic, nav, _ in transdim[:room]]
    # Formers on a planet or in the Gaia area come back, so every former not yet used up counts.
    formers = (max(0, player['gaiaformers_total'] - player['resources']['spent_gaia_formers'])
               if former_use or mj01 else 0)
    if formers:
        # Lost Fleet rulebook: a mine on an Asteroid costs no ore or credits, only the range QIC,
        # and uses up one Gaia former.
        asteroids = sorted((qic, nav) for _, _, qic, nav in _reach_targets(state, player, ('Asteroid',)))[:formers]
        options += [({'qic': qic}, 0, nav) for qic, nav in asteroids]
    return options


ECLIPSE_SHIP = 3                # engine ship id of Eclipse
TFMARS_SHIP = 2                 # engine spaceship_id_to_ship_id(TFMars)
TFMARS_GAIA_ACTION = 6          # engine SPACESHIP_ACTION_TFMARS_GAIA_FORMATION
TFMARS_GAIA_POWER = 2           # printed power cost (each token spent from bowl III is 2 charges in the charge measure)


def _tfmars_tokens(player):
    """Tokens the 2-power action spends: Nevlas with the institute pay half, rounded up (engine power_action_token_cost)."""
    nevlas_pi = player['faction'] == 'Nevlas' and any(
        _structure_kind(s) == 'PlanetaryInstitute' for s in player.get('structures', ()))
    return -(-TFMARS_GAIA_POWER // 2) if nevlas_pi else TFMARS_GAIA_POWER


def _tfmars_gaia_ready(state, player):
    """The T F Mars instant Gaia formation is usable now: ship explored, action space free, payable (bowl III plus a
    Brainstone there counting 3 — engine spendable_power_value), an idle former."""
    power = player['resources']['power']
    spendable = power['bowl3'] + (3 if power.get('brainstone') == 'Area3' else 0)
    return (TFMARS_SHIP in (player.get('explored_ships') or ())
            and TFMARS_GAIA_ACTION not in (state.get('used_spaceship_actions') or ())
            and spendable >= _tfmars_tokens(player)
            and _idle_formers(player) > 0)


def _idle_formers(player):
    """Gaia formers neither on a planet, in the Gaia area nor used up on an Asteroid."""
    return max(0, player['gaiaformers_total'] - player['gaiaformers_deployed']
               - player['gaiaformers_in_gaia_area'] - player['resources']['spent_gaia_formers'])


def _gaia_room(player):
    """Gaia formers that can start now: free formers, each with its tokens in the bowls."""
    level = player['research_tracks']['gaia']
    if not level:
        return 0
    power = player['resources']['power']
    tokens = sum(power[k] for k in ('bowl1', 'bowl2', 'bowl3'))
    formers = max(0, player['gaiaformers_total'] - player['gaiaformers_deployed']
                  - player['gaiaformers_in_gaia_area'] - player['resources']['spent_gaia_formers'])
    return min(formers, tokens//GAIA_TOKENS[level])


def colony_options(state, player, *, home=None):
    import guide_value as gv
    v = _value
    if state['round'] >= 6:
        return 0.0
    home = v.HOME.get(player['faction']) if home is None else home
    current = v.production(state, player, include_booster=False)
    built = {**player, 'structures': [*player['structures'], {'kind': 'Mine', 'hex': None}]}
    delta = [b-a for a, b in zip(current, v.production(state, built, include_booster=False))]
    gain = gv.planet_value(state) + gv.incomes_value(dict(state, round=state['round']+1), delta)
    recurring = v.production(state, player, include_booster=player['passed'])
    resources = player['resources']
    budget = {'ore': resources['ore']+recurring[0], 'credits': resources['credits']+recurring[1],
              'qic': resources['qic']+recurring[3], 'knowledge': resources['knowledge']+recurring[2]}
    room = max(0, MINE_LIMIT - sum(v.kind(s['kind']) == 'Mine' for s in player['structures']))
    if _part(player, 'mj01'):
        return _colony_options_stepwise(state, player, home, budget, room)
    priced = []
    for cost, charges, nav in _colony_costs(state, player, home):
        net = gain + gv.to_vp(state, charges - sum(gv.CHARGE[k]*n for k, n in cost.items()))
        if net > 0:
            priced.append((net, cost, nav))
    total, nav_paid = 0.0, False
    for net, cost, nav in sorted(priced, key=lambda item: -item[0]):
        if not room:
            break
        # reach_plus: the Navigation levels are paid once, in knowledge (rulebook: 4 a level);
        # each level is worth the same 16 charges (LF01), so they add no price here.
        need = {**cost, 'knowledge': nav} if nav and not nav_paid else cost
        if all(budget[k] >= n for k, n in need.items()):
            for k, n in need.items():
                budget[k] -= n
            total += net
            room -= 1
            nav_paid = nav_paid or nav
    return total


def _colony_options_stepwise(state, player, home, budget, room):
    """ships_menu1_all colony_options (user 2026-10-25, codex checks, E117): the mine-track income step is not uniform (the
    3rd mine adds no ore), so the k-th mine is priced with its own income step from the state with k-1 extra mines, and a
    mine that loses alone can still pay as part of more mines. Options go cheapest-first (the step does not depend on which
    planet); the value is the best running total over the affordable prefix, never below 0."""
    import guide_value as gv
    v = _value
    options = sorted(((gv.to_vp(state, charges - sum(gv.CHARGE[k]*n for k, n in cost.items())), cost, nav)
                      for cost, charges, nav in _colony_costs(state, player, home)), key=lambda item: -item[0])
    taken = player['structures']
    previous = v.production(state, player, include_booster=False)
    total = best = 0.0
    nav_paid = False
    for local, cost, nav in options:
        if not room:
            break
        need = {**cost, 'knowledge': nav} if nav and not nav_paid else cost
        if not all(budget[k] >= n for k, n in need.items()):
            continue
        more = [*taken, {'kind': 'Mine', 'hex': None}]
        after = v.production(state, {**player, 'structures': more}, include_booster=False)
        step = gv.planet_value(state) + gv.incomes_value(dict(state, round=state['round']+1),
                                                         [b-a for a, b in zip(previous, after)])
        for k, n in need.items():
            budget[k] -= n
        total += step + local
        best = max(best, total)
        room -= 1
        nav_paid = nav_paid or nav
        taken, previous = more, after
    return best


def lf_leech_value(state, player):
    """Item 3: per opponent, the highest power value among our buildings within 2 hexes of
    theirs, once for every round left; the Taklons PI adds a token per leech."""
    if _guide.get('leech_a') is not None:
        return _leech_a_value(state, player)
    import guide_value as gv
    v = _value
    power = player['resources']['power']
    tokens = sum(power[k] for k in ('bowl1', 'bowl2', 'bowl3'))
    pi_token = (_part(player, 'taklons_pi_token')
                and any(v.kind(s['kind']) == 'PlanetaryInstitute' for s in player['structures'])
                and tokens < gv.tokens_needed(player))
    per_round = []
    for other in state['players']:
        if other is player:
            continue
        near = [_structure_power(s) for s in player['structures']
                if any(v.distance(s['hex'], b['hex']) <= 2 for b in other['structures'])]
        if near:
            per_round.append(max(near) + gv.TOKEN*pi_token)
    rounds = 7-max(state['round'], 1)
    best = sorted(per_round, reverse=True)[:gv.LEECH_NEIGHBORS_MAX]
    return gv.to_vp(state, sum(best)*rounds)


def lf_charge_score(teacher, snapshot, action):
    """Item 5 for the integrated (Xenos) teacher; None when no charge is pending."""
    import guide_value as gv
    state, player, resources = teacher.context(snapshot)
    phase = state['phase']
    queue = phase.get('ChargePowerPending', {}).get('queue', []) if isinstance(phase, dict) else []
    entry = next((q for q in queue if q['player'] == player['player_id']), None)
    if not entry:
        return None
    p = resources['power']
    charge = min(entry['max_power'], 2*p['bowl1']+p['bowl2'], max(0, player['vp'])+1)
    value = gv.to_vp(state, charge) - max(0, charge-1)
    return (value if action['accept'] else 0), f'charge: {charge} at the guide price minus its VP cost'


def _no_placement(state, player, coord, *, home=None):
    return 0.0


def install_lf_frozen():
    import four_factions.quick as quick
    import four_factions.teacher as ff_teacher
    import integrated.teacher as integrated
    _guide['lf_frozen'] = True
    ff_teacher.placement = quick.placement = _no_placement
    cls = integrated.IntegratedTeacher
    if not getattr(cls.score, '_lf_frozen', False):
        inner_score = cls.score

        def score(self, snapshot, action):
            if action['type'] == 'ChargePower':
                result = lf_charge_score(self, snapshot, action)
                if result is not None:
                    return result
            return inner_score(self, snapshot, action)
        score._lf_frozen = True
        cls.score = score


def guide_r1_charge3_lf_more_vm_lf(seed, **kwargs):
    """Teacher factory: guide_r1_charge3_lf_more_vm with the frozen hand formulas (colony
    options, Gaia-area tokens, neighbour charges, setup placement, Xenos leech) computed at the
    guide prices (lf_frozen)."""
    teacher = guide_r1_charge3_lf_more_vm(seed, **kwargs)
    install_lf_frozen()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts(seed, **kwargs):
    """Teacher factory: guide_r1_charge3_lf_more_vm_lf whose ts_chain lifts no trading station
    while a research lab or planetary institute upgrade is legal or on a federated building
    (ts_chain_direct), and which researches before passing while holding 4 knowledge
    (knowledge_spend), and which compares starting places near a fitting ship first (ship_setup)."""
    teacher = guide_r1_charge3_lf_more_vm_lf(seed, **kwargs)
    _guide['ts_chain_direct'] = True
    install_knowledge_spend()
    install_ship_setup()
    return teacher


# Booster 5 (instant Gaia) needs a gaiaformer, so guide_value's flat 8.0 charges hold only for a faction on the Gaia track
# (user 2026-10-25, lab 106 pair-022 Ambas, known-bad-decisions.md 16); otherwise only its 2-power charge income counts.
# ships_menu1_all only. "Rides the Gaia track": Gaia level >= 1, or 'gaia' in _faction_tracks (FACTION_TRACKS + MJ_FACTION_TRACKS).
BOOSTER5_INCOME_ONLY = 2.0


def _booster_value(state, player, booster):
    import guide_value as gv
    if booster == INSTANT_GAIA_BOOSTER and _part(player, 'mj01') \
            and (player.get('research_tracks') or {}).get('gaia', 0) < 1 and 'gaia' not in _faction_tracks(player):
        return gv.to_vp(dict(state, round=min(state['round']+1, 6)), BOOSTER5_INCOME_ONLY)
    return gv.booster_value(state, booster)


# ── former_use (user 2026-10-13, lab 052 pair-006/game-1 Taklons) ──────────────────────
# "1라운드에 가이아 포머를 먹었으면 적어도 즉시 포밍 1회 + 소행성 던지기는 해야지." In 052 the stack
# advanced the Gaia track 19 times with Taklons and formed twice (Geodens 15 and 3). Causes in the
# lf_frozen colony options:
# 1. A free former with its tokens already priced the Transdim planet in reach as a mine built next
#    round, and a formed planet priced the same, so forming itself gained nothing while the Gaia
#    advance that brought the former gained the whole option. Now the option is counted only for a
#    planet actually being formed (the `reserved` ones).
# 2. Asteroids were not colony options at all. With an idle former each Asteroid in reach is one
#    (rulebook cost: range QIC only; the former is used up, at no price of its own — an idle former
#    has no other value after 1).
# 3. Order only: while a former is idle and forming or an Asteroid mine is legal, the best of those
#    goes ahead of a Gaia track advance that outranks it.
def former_first_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    if not (_guide['former_use'] or _part(state['players'][actor], 'former_use')):
        return scores
    if not _idle_formers(state['players'][actor]):
        return scores
    hexes = state['board']['hexes']

    def uses_former(action):
        if action.get('type') == 'GaiaFormation':
            return True
        if action.get('type') != 'Build':
            return False
        planet = (hexes.get(str(action.get('coord'))) or {}).get('planet')
        return bool(planet) and planet['planet_type'] == 'Asteroid' and not planet['is_gaia_formed']

    candidates = snapshot['candidates']
    player = state['players'][actor]
    uses = [i for i, c in enumerate(candidates) if uses_former(c['action']) and not blocked(scores[i])]
    gaia = [i for i, c in enumerate(candidates) if c['action'].get('type') == 'ResearchAdvance'
            and c['action'].get('track') == 'GaiaProject' and not blocked(scores[i])]
    if not uses or not gaia:
        return scores
    best = max(uses, key=lambda i: scores[i][0])
    top = max(scores[i][0] for i in gaia)
    if scores[best][0] > top:
        return scores
    lifted = list(scores)
    lifted[best] = (top+0.001, f'{scores[best][1]}; former_use: idle former before the Gaia track',
                    *scores[best][2:])
    return lifted


# ── brainstone_ships (user 2026-10-13) ─────────────────────────────────────────────────
# Lost Fleet: when Taklons explore a spaceship the Brainstone goes to the Gaia area until the next
# Gaia phase (engine apply_explore_spaceship_impl). The frozen "no Brainstone Gaia commitment"
# policy, written for Gaia projects, therefore blocked every Taklons ship entry: 0 entries in both
# arms of lab 052. User: "1단계 브레인스톤만 턴 마지막에 쓰면 손해가 없는데" — a Brainstone in bowl I
# loses nothing by waiting there. Ship entry is allowed while the Brainstone is in bowl I; the
# policy stands for everything else.
# Timing (user, same day: "더이상 파워를 안 받겠다 싶은 때, 혹은 덜 받더라도 꼭 필요한 게 있을 때"): while an
# opponent who has not passed has a building within 2 hexes of ours (it can still give a charge),
# the entry ranks just above passing, so it comes after every move worth making; a plan whose
# rollout needs the ship earlier can still win the comparison. With no such opponent the entry
# keeps its own score. Order only.
SHIP_ENTRIES = frozenset({'ExploreSpaceship', 'RoundBoosterRangeExploreSpaceship', 'TwilightRangeExploreSpaceship'})
ENTRY_BEFORE_PASS = 0.001


def taklons_ship_timing_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if not _part(player, 'brainstone_ships'):
        return scores
    entries = [i for i, c in enumerate(snapshot['candidates']) if c['action'].get('type') in SHIP_ENTRIES
               and not blocked(scores[i]) and scores[i][0] > ENTRY_BEFORE_PASS]
    if not entries:
        return scores
    charging = any(not other['passed'] and any(_value.distance(s['hex'], b['hex']) <= 2
                                                for s in player['structures'] for b in other['structures'])
                   for other in state['players'] if other is not player)
    if not charging:
        return scores
    lifted = list(scores)
    for i in entries:
        lifted[i] = (ENTRY_BEFORE_PASS, f'{scores[i][1]}; Taklons ship entry after the moves worth making '
                     '(a neighbour can still charge the Brainstone)', *scores[i][2:])
    return lifted


def install_brainstone_ships():
    import four_factions.quick as quick
    import four_factions.teacher as ff_teacher
    _wrap_rank('_taklons_ship_timing', taklons_ship_timing_scores)
    inner = ff_teacher.brainstone_committed
    if getattr(inner, '_ships', False):
        return

    def brainstone_committed(before, after, actor):
        if not inner(before, after, actor):
            return False
        was, now = before['state']['players'][actor], after['state']['players'][actor]
        explored = len(now.get('explored_ships') or []) > len(was.get('explored_ships') or [])
        return not (explored and was['resources']['power']['brainstone'] == 'Area1')
    brainstone_committed._ships = True
    ff_teacher.brainstone_committed = quick.brainstone_committed = brainstone_committed


def guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs):
    """Teacher factory: guide_r1_charge3_lf_more_vm_lf_ts where Taklons may explore a spaceship
    while the Brainstone is in bowl I (brainstone_ships)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts(seed, **kwargs)
    install_brainstone_ships()
    install_task_dedup()            # E90: each plan once in the comparison order (deployed stack and everything on top)
    return teacher


def install_former_use(all_factions=True):
    """all_factions=False (ships_byfaction): former_use acts only where CANDIDATE_FACTION_PARTS has it."""
    _guide['former_use'] = _guide['former_use'] or all_factions
    _wrap_rank('_former_use', former_first_scores)


def guide_r1_charge3_lf_more_vm_lf_ts_ships_budget(seed, **kwargs):
    """Teacher factory: ..._ships where, while the round-1 opening target still owes upgrades, a
    move that would leave less ore or credits than those upgrades cost is blocked unless it is one
    of them (opening_budget; B14 §4 / IR01 academy ore recipe)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    install_opening_budget()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_former(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) plus former_use — a Transdim planet is a colony
    option only once it is being formed, an Asteroid per idle former, and an idle former is used
    before the Gaia track is advanced again. Lab 069 (user 2026-10-17 "그렇게 진행해": 068 p001
    Terrans had five Gaia-forming moves at -2.0 in round 1 because the idle former already priced the
    planet as a mine)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    install_former_use()
    return teacher


# ── ships_fix leftovers (user 2026-10-18 "지금 테스트 멈추고 고칠거 다 고친 후에 돌려야겠는데") ────────
# Of the 068 p001 replay bundle (labs 071, 073, 077) these parts stay as opt-ins, order and scope only:
# - opening_budget with its first-step fix and budget_guard: the academy's ore is kept only while
#   the chain can actually be paid;
# - opening_release: once the round-1 target's upgrades are built, the rest of round 1 goes back to
#   the search (068 p001 Geodens: the label's last mine took the ore of the Rebellion free TS while the
#   search's first choice was the Eclipse entry, 17.1 vs 15.9);
# - academy_economy (below).
# instant_forming and geodens_b14_tech (the Geodens first-tile and no-Gaia-before-round-5 rule, a loss
# in 077) and the ships_fix bundle factories were removed on 2026-10-19.
TRACK_ORDER = ('Terraforming', 'Navigation', 'ArtificialIntelligence', 'GaiaProject', 'Economy', 'Science')


def _tile_track(state, choice):
    """The track a standard tile choice advances: the chosen one, else the track of the slot the
    tile sits in (engine standard_tech_tile_aligned_track; `advance_track: null` means that one)."""
    if not isinstance(choice, dict) or choice.get('kind') != 'Standard':
        return None
    if choice.get('advance_track'):
        return choice['advance_track']
    slots = (state.get('research_board') or {}).get('tech_tile_slots') or []
    for index, slot in enumerate(slots[:len(TRACK_ORDER)]):
        if slot == choice.get('tile'):
            return TRACK_ORDER[index]
    return None


# academy_economy (user 2026-10-18 "선 아카데미를 한 종족은 발타크 빼고 대부분 경제를 2레벨까진 가야하는데
# 안간거"; B17-03 "아카데미+광산(경제 2 필수)", B14-03 1AC+2M "3경제/3과학", B15-03 "아카데미+광산+광산 …
# 경제·과학 2", IT01 "아카데미+경제", B12-02 "1R 경제 2단계"; BalTaks go Gaia 4 first, B11-02): while a
# player with an academy is below Economy 2 in rounds 1-3, the Economy advance leads the research moves
# and, among the tech-tile choices of one upgrade (the academy's own tile included), the Economy variant
# leads its tile. Order only; research against other moves and the tile itself are unchanged.
ACADEMY_ECONOMY_LEVEL = 2
ACADEMY_ECONOMY_ROUNDS = (1, 2, 3)
ACADEMY_ECONOMY_EXCEPT = ('BalTaks',)


def _has_academy(player):
    return any(isinstance(s.get('kind'), dict) and 'Academy' in s['kind'] for s in player['structures'])


def academy_economy_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or state['round'] not in ACADEMY_ECONOMY_ROUNDS:
        return scores
    player = state['players'][actor]
    if (player['faction'] in ACADEMY_ECONOMY_EXCEPT
            or player['research_tracks']['economy'] >= ACADEMY_ECONOMY_LEVEL):
        return scores
    academy = _has_academy(player)
    candidates = snapshot['candidates']
    lifted = list(scores)
    why = 'research when: Economy 2 after the academy (user, B17-03, B14-03)'
    if academy:
        research = [i for i, c in enumerate(candidates)
                    if c['action'].get('type') == 'ResearchAdvance' and not blocked(scores[i])]
        economy = [i for i in research if candidates[i]['action'].get('track') == 'Economy']
        if economy and research:
            best = max(research, key=lambda i: lifted[i][0])
            if candidates[best]['action'].get('track') != 'Economy':
                _swap(lifted, list(lifted), economy[0], best, why)
    groups = {}
    for i, c in enumerate(candidates):
        choice = c['action'].get('tech_tile_choice')
        if blocked(lifted[i]) or not isinstance(choice, dict) or choice.get('kind') != 'Standard':
            continue
        # The academy's own tile counts: the upgrade that builds it is the first chance.
        building = isinstance(c['action'].get('to'), dict) and 'Academy' in c['action']['to']
        if not academy and not building:
            continue
        key = json.dumps({**c['action'], 'tech_tile_choice': {**choice, 'advance_track': None}}, sort_keys=True)
        groups.setdefault(key, []).append(i)
    for members in groups.values():
        if len(members) < 2:
            continue
        top = max(members, key=lambda i: lifted[i][0])
        economy = [i for i in members if _tile_track(state, candidates[i]['action']['tech_tile_choice']) == 'Economy']
        if economy and top not in economy:
            _swap(lifted, list(lifted), max(economy, key=lambda i: lifted[i][0]), top, why)
    return lifted


def install_academy_economy():
    _guide['academy_economy'] = True
    _wrap_rank('_academy_economy', academy_economy_scores)


# research_when_land (user 2026-10-18 "항해술을 나중에 올려도 땅 뺏길 걱정이 없다 싶을 때 올리는 게 경제",
# "알아서 처리해"): which track a round 1-3 research advance takes is decided by the land at hand, measured
# as tools/contested_planets.py does — the empty planets of the home type, the ring types one step away,
# Gaia and Transdim within range plus the QIC held (reach), and those an opponent reaches the same way
# (contested). No reach: the Navigation advance leads the research moves (Terraforming when no Navigation
# advance is offered). Reach and nothing contested: the Economy advance leads until level ECONOMY_SWEET.
# Contested land: untouched, the search picks the mine or the range step. Order only, among research moves;
# the one number is zero. 071/060 counts: round 2-3 reach falls to 0.3-8 planets a seat, lost planets
# stay at 0-0.7 a round, so "no land" is the common case, "contested" the rarer one.
LAND_ROUNDS = (1, 2, 3)


def _cheap_types(home):
    from economy.teacher import RING
    types = {home, 'Gaia', 'Transdim'}
    if home in RING:
        i = RING.index(home)
        types |= {RING[(i-1) % len(RING)], RING[(i+1) % len(RING)]}
    return tuple(types)


def _land_counts(state, player):
    """(reach, contested) planets for the player, as in tools/contested_planets.py."""
    def cheap(p):
        return {coord for coord, _, _ in _value.targets(state, p, _cheap_types(_home_type(p)))}
    mine = cheap(player)
    theirs = set()
    for other in state['players']:
        if other is not player:
            theirs |= cheap(other)
    return len(mine), len(mine & theirs)


def research_when_land_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or state['round'] not in LAND_ROUNDS:
        return scores
    player = state['players'][actor]
    candidates = snapshot['candidates']
    research = [i for i, c in enumerate(candidates)
                if c['action'].get('type') == 'ResearchAdvance' and not blocked(scores[i])]
    if len(research) < 2:
        return scores
    reach, contested = _land_counts(state, player)
    if reach == 0:
        wanted, why = ('Navigation', 'Terraforming'), 'research when: no land in reach, range first (user 2026-10-18)'
    elif contested == 0 and player['research_tracks']['economy'] < ECONOMY_SWEET:
        wanted, why = ('Economy',), 'research when: land safe, Economy first (user 2026-10-18, B18-03)'
    else:
        return scores
    for track in wanted:
        lead = [i for i in research if candidates[i]['action'].get('track') == track]
        if lead:
            break
    else:
        return scores
    best = max(research, key=lambda i: scores[i][0])
    if best in lead:
        return scores
    lifted = list(scores)
    _swap(lifted, list(scores), lead[0], best, why)
    return lifted


def install_research_when_land():
    _guide['research_when_land'] = True
    _wrap_rank('_research_when_land', research_when_land_scores)


def guide_r1_charge3_lf_more_vm_lf_ts_ships_land(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) plus research_when_land (above)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    install_research_when_land()
    return teacher


def install_opening_release(all_factions=True):
    """Once the round-1 target owes no upgrade (only mines, or nothing), planning.select_action
    returns the search's own best move instead of the label's remaining mine. all_factions=False
    (ships_byfaction): only where CANDIDATE_FACTION_PARTS has 'opening_release'."""
    import bgg_openings.planning as planning
    from bgg_openings.inventory import building_counts
    from research_plans.teacher import best_index
    _guide['opening_release'] = _guide['opening_release'] or all_factions
    if getattr(planning.select_action, '_opening_release', False):
        return
    inner = planning.select_action

    def select_action(env, snapshot, scores, target, policies, deadline):
        state = snapshot['state']
        if state['round'] == 1 and 'ActionPhase' in state['phase']:
            player = state['players'][snapshot['player']]
            if ((_guide['opening_release'] or _part(player, 'opening_release'))
                    and chain_costs(building_counts(player), target, player['faction']) == (0, 0)):
                return best_index(scores, range(len(scores)))
        return inner(env, snapshot, scores, target, policies, deadline)
    select_action._opening_release = True
    select_action.__wrapped__ = getattr(inner, '__wrapped__', inner)
    planning.select_action = select_action


def guide_r1_charge3_lf_more_vm_lf_ts_ships_income(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) with track_income 'sweet' — the Economy and Science
    levels' income counts where the faction guides send the faction (see _track_income_excess)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    _guide['track_income'] = 'sweet'
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) plus the per-faction candidates of
    CANDIDATE_FACTION_PARTS — Terrans track_income 'sweet', Geodens former_use, Taklons opening_budget
    with budget_guard and opening_release, and the guide track priority (track_set) for the ten base
    factions not measured in the lab; Xenos plays the base stack unchanged (user 2026-10-19 "종족별로
    적용한다", "종족별 규칙 넣고 실험 시작", stack-parts.md B/D). The wrappers are installed for everyone and
    read the table per actor, so the module flags of those parts stay False here."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    _guide['byfaction'] = True
    install_former_use(all_factions=False)
    install_opening_budget(all_factions=False)
    install_opening_release(all_factions=False)
    _wrap_rank('_track_set', track_set_scores)
    return teacher


# ── track_set (user 2026-10-15 "흩뿌리진 말아야지. 종족마다 좋은 트랙 정해져 있잖아"; re-added 2026-10-19 as a
# per-faction part after the when family was removed): before round 6 a faction advances only the tracks
# its guide names (SH1-10 "중구난방으로 올리지 말 것 … 트랙 두세 개는 아예 포기", B19-07 "올릴 트랙을 초반에 정해
# 거기만"); round 6 is free (B19-07). Order only, and only as the default: when the best research move or
# tile advance is on another track and no situational rule ("research when": academy_economy,
# research_when_land) picked it, it swaps scores with the best one on the faction's tracks; nothing is
# held. The 057–060 bundle that carried this rule lost, so it is on only where CANDIDATE_FACTION_PARTS
# says and is judged per faction.
TRACK_KEYS = {'Terraforming': 'terraforming', 'Navigation': 'navigation', 'ArtificialIntelligence': 'ai',
              'GaiaProject': 'gaia', 'Economy': 'economy', 'Science': 'science'}
TRACK_FREE_ROUND = 6


def track_set_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or state['round'] >= TRACK_FREE_ROUND:
        return scores
    player = state['players'][actor]
    if not _part(player, 'track_set') or player['faction'] not in FACTION_TRACKS:
        return scores
    caps = _track_caps(player, table=_part(player, 'track_caps'), state=state)
    levels = player.get('research_tracks') or {}
    # A guide track at its cap counts as off the faction's tracks (track_caps).
    tracks = tuple(t for t in _faction_tracks(player) if levels.get(t, 0) < caps.get(t, 99))
    if _guide.get('ambas_rules') and player['faction'] == 'Ambas':                    # R4-4/R10-3 (E667)
        import ambas_rules
        tracks = ambas_rules.with_gaia(state, player, tracks)
    if _guide.get('tinkeroids_rules') and player['faction'] == 'Tinkeroids':          # R4-1b AI from round 4 (E679)
        import tinkeroids_rules
        tracks = tinkeroids_rules.with_ai(state, player, tracks, caps)
    if player['faction'] == 'Xenos' and _part(player, 'mj01') and \
            state['research_board']['advanced_tech_tiles'][AI_SLOT] in GOOD_ADVANCED:
        tracks += ('ai',)      # X4 (base-factions.md:65): a good advanced tile on AI makes early AI worth it
    if _guide.get('xenos_rules') and player['faction'] == 'Xenos':                    # R4-2/R4-6 AI, Science (E669)
        import xenos_rules
        tracks += tuple(t for t in xenos_rules.extra_tracks(state, actor) if t not in tracks)
    if 'gaia' not in tracks and _asteroid_gaia(state, player):
        tracks += ('gaia',)
    candidates = snapshot['candidates']
    act = {i: c['action'] for i, c in enumerate(candidates) if not blocked(scores[i])}

    def track_of(i):
        choice = act[i].get('tech_tile_choice')
        return act[i].get('track') if act[i].get('type') == 'ResearchAdvance' else (choice or {}).get('advance_track')
    research = [i for i in act if act[i].get('type') == 'ResearchAdvance']
    groups = {}
    for i in act:
        choice = act[i].get('tech_tile_choice')
        if isinstance(choice, dict) and choice.get('advance_track'):
            key = json.dumps({**act[i], 'tech_tile_choice': {**choice, 'advance_track': None}}, sort_keys=True)
            groups.setdefault(key, []).append(i)
    lifted = list(scores)
    for group in [research, *groups.values()]:
        if len(group) < 2:
            continue
        best = max(group, key=lambda i: lifted[i][0])
        if 'research when' in str(lifted[best][1]):
            continue   # a situational rule chose this track (user: "트랙은 언제나 상황 맞춰가는 거")
        own = [i for i in group if TRACK_KEYS.get(track_of(i)) in tracks]
        if own and TRACK_KEYS.get(track_of(best)) not in tracks:
            _swap(lifted, list(lifted), max(own, key=lambda i: lifted[i][0]), best,
                  f'{player["faction"]} research on its tracks (track_set)')
    return lifted


# ── faction guide rest (GUIDE_FACTION_PARTS; faction-tracks-openings.md, B05–B17, DK-03) ────────
# track_caps: the level the guide stops a track at before round 6 (track_set treats a capped track as
# off the faction's tracks). Ambas Gaia 1 (B06), Itars Navigation 2 (B07), Nevlas / Firaks / Lantids /
# HadschHallas / Bescods Navigation 2, Ivits Navigation 2 and Gaia 1 (B12), Gleens Navigation 4
# ("끝 4", B05), BalTaks AI 4 (B11), Bescods Economy 4, Lantids Science 4, HadschHallas Economy 4
# ("2·4 sweet spot", B17).
TRACK_CAPS = {'Ambas': {'gaia': 1},
              'Itars': {'navigation': 2},
              'Nevlas': {'navigation': 2},
              'Firaks': {'navigation': 2},
              'Ivits': {'navigation': 2, 'gaia': 1},
              'Gleens': {'navigation': 4},
              'BalTaks': {'ai': 4},
              'Bescods': {'navigation': 2, 'economy': 4},
              'Lantids': {'navigation': 2, 'science': 4},
              'HadschHallas': {'navigation': 2, 'economy': 4}}

# track_steps: (from round, track, level) in the guide's order — from that round until round 5, while
# the level is not reached, that track's advance leads the research moves and the track variants of a
# tile choice (the first unmet entry that is offered). Gleens Navigation 2 in round 1 (B05), BalTaks
# Gaia 4 in round 1 ("필수", B11), Ivits Economy 2 in round 1 (B12), Bescods Science 2 in round 1,
# Economy 2 in round 2, Navigation 2 in round 3 (B13), Firaks Economy 4 first, Navigation 2 from round 3
# (B09), Lantids Navigation 2 first (B16), HadschHallas Economy 2 (B17), Darkanians Economy 2 (DK-03).
# Research against other moves is unchanged (order only).
TRACK_STEPS = {'Gleens': ((1, 'navigation', 2),),
               'BalTaks': ((1, 'gaia', 4),),
               'Ivits': ((1, 'economy', 2),),
               'Bescods': ((1, 'science', 2), (2, 'economy', 2), (3, 'navigation', 2)),
               'Firaks': ((1, 'economy', 4), (3, 'navigation', 2)),
               'Lantids': ((1, 'navigation', 2),),
               'HadschHallas': ((1, 'economy', 2),),
               'Darkanians': ((1, 'economy', 2),)}

# mj01 (research/strategy/mj01-lf-changes-factions.md, user 2026-10-24 "일단 반영할거 다 반영해봐", E104; on in
# ..._ships_menu1_all only): the Lost Fleet corrections of the tables above. Economy 3-4 were weakened in the
# expansion and are not raised before the late game, Economy 2 stays good (MJ01-10; Firaks MJ01-21 "초반 경제 3–4
# 비추"): every faction's Economy is capped at 2 before round 6 and track_income counts it at most to 2, and Firaks'
# round-1 Economy 4 target becomes Economy 2. Terrans keep Gaia 1 and go Terraforming or AI (MJ01-23, too many Gaia
# rivals in the expansion; replaces T2 there); Space Giants skip Terraforming for Gaia forming (MJ01-13, the free two
# steps a round are enough); Darkanians skip Terraforming and get Navigation 3 early, then Economy / AI (MJ01-11, the
# TF Mars and Eclipse ships carry the expansion); Geodens may take Gaia 1 (MJ01-20). Order and scope only.
MJ_ECONOMY_CAP = 2
MJ_ECONOMY_CAP_VP_SIDE = 4      # owner 2026-12-16 (E811): SH11-06, the VictoryPoints back side level 4 is slightly better


def _economy_cap(state):
    """mj01 Economy cap by the Lost Fleet economy tile side (E811): Power side 2 (MJ01-10), VictoryPoints side 4 (SH11-06)."""
    side = ((state or {}).get('research_board') or {}).get('economy_research_tile_side')
    return MJ_ECONOMY_CAP_VP_SIDE if side == 'VictoryPoints' else MJ_ECONOMY_CAP


MJ_TRACK_CAPS = {'Terrans': {'gaia': 1}, 'SpaceGiants': {'terraforming': 0},
                 'Darkanians': {'terraforming': 0}, 'Geodens': {'gaia': 1}, 'Taklons': {'gaia': 1}}
MJ_TRACK_STEPS = {'Firaks': ((1, 'economy', 2), (3, 'navigation', 2)),
                  'Darkanians': ((1, 'economy', 2), (1, 'navigation', 3))}
MJ_FACTION_TRACKS = {'Terrans': ('navigation', 'terraforming', 'ai', 'economy'),
                     'SpaceGiants': ('navigation', 'gaia'),
                     'Darkanians': ('navigation', 'economy', 'ai'),
                     'Geodens': ('terraforming', 'navigation', 'economy', 'ai', 'gaia')}


def _asteroid_gaia(state, player):
    """mj01: Gaia 1 joins the faction's tracks while it has no former and an empty Asteroid is in reach now — the
    Lost Fleet former-on-Asteroid mine makes Gaia 1 an early expansion step (SH11 p.17 "테라포밍 1단계보다 나은 경우가
    많다", SH03 p.8 "소행성에 건물을 지을 수 있으면 가이아 트랙"). Capped at 1 by _track_caps for the factions whose
    guide has no Gaia track."""
    if not _part(player, 'mj01') or (player.get('research_tracks') or {}).get('gaia', 0) > 0:
        return False
    if player.get('gaiaformers_total', 0) > 0 or not player.get('structures'):
        return False
    if _reach_targets(state, player, ('Asteroid',)):
        return True
    # User 10-25 "가이아 즉시포밍 > 그 후 닿는 곳에 소행성이면 충분": with an instant formation at hand (the T F Mars action or
    # round booster 5) the former first turns a reachable Transdim planet into a mine, then goes to an Asteroid in range
    # of that new mine (SH02 T F Mars opening: Gaia 1 → instant formation → former removed → Asteroid mine).
    if not _instant_gaia_source(state, player):
        return False
    # Both legs as four_factions.value.targets counts reach (range + 2 hexes a QIC); the second leg from the new mine
    # with the QIC left after the first (debate 1/1).
    from economy.teacher import path_distance
    rng, qic = _value.navigation(player), player['resources']['qic']
    asteroids = [c for c, cell in state['board']['hexes'].items() if cell.get('planet')
                 and cell['planet'].get('planet_type') == 'Asteroid' and cell['planet'].get('owner') is None
                 and not cell.get('structures')]
    for t, _, first, _ in _reach_targets(state, player, ('Transdim',)):
        for a in asteroids:
            if max(0, (path_distance(state, [t], a) - rng + 1)//2) <= qic - first:
                return True
    return False


INSTANT_GAIA_BOOSTER = 5        # engine ROUND_BOOSTER_IMMEDIATE_GAIA
CREDIT_QIC_BOOSTER = 9          # round booster 9: 2 credits + 1 QIC (user 2026-10-25)


def _instant_gaia_source(state, player):
    """An instant Gaia formation this round: round booster 5 held, or T F Mars explored with its action space free."""
    return (player.get('booster') == INSTANT_GAIA_BOOSTER
            or (TFMARS_SHIP in (player.get('explored_ships') or ())
                and TFMARS_GAIA_ACTION not in (state.get('used_spaceship_actions') or ())))


def _faction_tracks(player):
    """The faction's guide tracks (FACTION_TRACKS), with the mj01 corrections when that part is on."""
    if _guide.get('hadschhallas_rules') and player['faction'] == 'HadschHallas':     # R4-2 (E660)
        import hadschhallas_rules
        return hadschhallas_rules.guide_tracks(player)
    if _guide.get('nevlas_rules') and player['faction'] == 'Nevlas':                 # R4-5 (E664)
        import nevlas_rules
        return nevlas_rules.guide_tracks(player)
    if _guide.get('baltaks_rules') and player['faction'] == 'BalTaks':               # R4-1/R4-2 (E666)
        import baltaks_rules
        return baltaks_rules.guide_tracks(player)
    if _guide.get('ambas_rules') and player['faction'] == 'Ambas':                   # R4-1/R4-2/R4-3 (E667)
        import ambas_rules
        return ambas_rules.guide_tracks(player)
    if _guide.get('itars_rules') and player['faction'] == 'Itars':                   # R4-1 by plan (E668)
        import itars_rules
        return itars_rules.guide_tracks(player)
    if _guide.get('lantids_rules') and player['faction'] == 'Lantids':               # R4-3/R4-6 (E670)
        import lantids_rules
        return lantids_rules.guide_tracks(player)
    if _guide.get('taklons_rules') and player['faction'] == 'Taklons':               # R4-1/R5-1 (E671)
        import taklons_rules
        return taklons_rules.guide_tracks(player)
    if _guide.get('ivits_rules') and player['faction'] == 'Ivits':                   # R4-5/R8-3 (E674)
        import ivits_rules
        return ivits_rules.guide_tracks(player)
    if _guide.get('moweyds_rules') and player['faction'] == 'Moweyds':               # R6-1 by the opening (E677)
        import moweyds_rules
        return moweyds_rules.guide_tracks(player)
    if _guide.get('spacegiants_rules') and player['faction'] == 'SpaceGiants' and _part(player, 'mj01'):   # R4-1 (E678)
        import spacegiants_rules
        return spacegiants_rules.guide_tracks()
    if _part(player, 'mj01') and player['faction'] in MJ_FACTION_TRACKS:
        return MJ_FACTION_TRACKS[player['faction']]
    return FACTION_TRACKS.get(player['faction'], ())


def _track_caps(player, table=True, state=None):
    """{track: cap} — TRACK_CAPS (when `table`), with the mj01 Economy cap and corrections on top; ambas_rules (with
    `state`): the Gaia cap by its condition (E667)."""
    caps = _track_caps_table(player, table)
    if state is not None and _part(player, 'mj01') and _economy_cap(state) > MJ_ECONOMY_CAP:   # E811 VictoryPoints side
        caps['economy'] = min(TRACK_CAPS.get(player['faction'], {}).get('economy', 5) if table else 5, _economy_cap(state))
    if state is not None and _guide.get('ambas_rules') and player['faction'] == 'Ambas':   # R4-4/R10-3 (E667)
        import ambas_rules
        caps['gaia'] = ambas_rules.gaia_cap(state, player)
    if state is not None and _guide.get('itars_rules') and player['faction'] == 'Itars':   # R4-8b (E668)
        import itars_rules
        caps = itars_rules.gaia_cap(state, player, caps)
    if _guide.get('xenos_rules') and player['faction'] == 'Xenos':                 # R4-7 Navigation 2 (E669)
        import xenos_rules
        caps = xenos_rules.track_caps(caps)
    if _guide.get('lantids_rules') and player['faction'] == 'Lantids':             # R4-4 Economy 3 (E670)
        import lantids_rules
        caps = lantids_rules.track_caps(state, caps)
    if state is not None and _guide.get('terrans_rules') and player['faction'] == 'Terrans':   # R4-4/R4-1 (E672)
        import terrans_rules
        caps = terrans_rules.track_caps(state, player, caps)
    if _guide.get('ivits_rules') and player['faction'] == 'Ivits':                 # R4-1/R4-3 Navigation 0, R8-4 Gaia (E674)
        import ivits_rules
        caps = ivits_rules.track_caps(state, player, caps)
    if _guide.get('firaks_rules') and player['faction'] == 'Firaks':               # R4-3/R6-1a no Economy cap (E675)
        import firaks_rules
        caps = firaks_rules.track_caps(caps)
    if state is not None and _guide.get('darkanians_rules') and player['faction'] == 'Darkanians':   # R4-1/R4-2/R4-3 (E676)
        import darkanians_rules
        caps = darkanians_rules.track_caps(state, player, caps)
    if _guide.get('spacegiants_rules') and player['faction'] == 'SpaceGiants':      # R4-1 Terraforming cap 0 lifted (E678)
        import spacegiants_rules
        caps = spacegiants_rules.track_caps(caps)
    return caps


def _track_caps_table(player, table):
    caps = dict(TRACK_CAPS.get(player['faction'], {})) if table else {}
    if _part(player, 'mj01'):
        caps['economy'] = min(caps.get('economy', 5), MJ_ECONOMY_CAP)
        caps.update(MJ_TRACK_CAPS.get(player['faction'], {}))
        if 'gaia' not in _faction_tracks(player):
            caps['gaia'] = min(caps.get('gaia', 5), 1)      # _asteroid_gaia: Gaia 1 only for the former
        active =set(player.get('tech_tiles') or ()) - set(player.get('covered_tech_tiles') or ())
        if RANGE_TILE in active:      # MJ01-08: with the +1 range tile Navigation is not raised any more
            caps['navigation'] = min(caps.get('navigation', 5), (player.get('research_tracks') or {}).get('navigation', 0))
            if _guide.get('moweyds_rules') and player['faction'] == 'Moweyds':
                import moweyds_rules      # SH-MW lab start Navigation 2 over MJ01-08 (E817)
                caps['navigation'] = max(caps['navigation'], moweyds_rules.nav_floor(player))
    return caps


# range_tile (MJ01-08; ships_menu1_all only): the Lost Fleet +1 range standard tile (engine id 12, four_factions.value
# .navigation) is taken in round 1 — round 2 at the latest — and not from round 3; with it Navigation stops (_track_caps).
# Among the tile variants of one move: rounds 1-2 the tile-12 variant leads, from round 3 it swaps with the best other.
RANGE_TILE = 12
RANGE_TILE_LAST_ROUND = 2
# SH11 p.40 / SH04 Gleens "첫 타일로 가이아 3점을 먹으면 나중에 자원이 모자람": the VP-per-Gaia tile (8) is not the first
# standard tile, for every faction; among the variants of one move it swaps with the best other (range_tile_scores).
GAIA_VP_TILE = 8


def range_tile_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    if not _part(state['players'][actor], 'mj01'):
        return scores
    groups, tiles = {}, {}
    for i, c in enumerate(snapshot['candidates']):
        found = None if blocked(scores[i]) else _tile_choice(c['action'])
        if found is not None:
            key, tiles[i] = found
            groups.setdefault(key, []).append(i)
    lifted = list(scores)
    early = state['round'] <= RANGE_TILE_LAST_ROUND
    player = state['players'][actor]
    first_tile = not (player.get('tech_tiles') or ())
    # Both avoidances apply together (debate 1/1: one swap must not hand the top to a tile the other avoids).
    avoid = ({GAIA_VP_TILE} if first_tile else set()) | (set() if early else {RANGE_TILE})
    for members in groups.values():
        top = max(members, key=lambda i: lifted[i][0])
        wanted = [i for i in members if tiles[i] == RANGE_TILE] if early else []
        if wanted and top not in wanted:
            _swap(lifted, list(lifted), max(wanted, key=lambda i: lifted[i][0]), top, 'range tile in rounds 1-2 (MJ01-08)')
            continue
        allowed = [i for i in members if tiles[i] not in avoid]
        if tiles[top] in avoid and allowed:
            why = 'no Gaia-VP tile as the first tile (SH11, SH04)' if tiles[top] == GAIA_VP_TILE else \
                'no range tile from round 3 (MJ01-08)'
            _swap(lifted, list(lifted), max(allowed, key=lambda i: lifted[i][0]), top, why)
    return lifted if lifted != scores else scores


def _track_steps_table(player):
    """TRACK_STEPS for the faction, or its mj01 replacement."""
    if _guide.get('firaks_rules') and player['faction'] == 'Firaks':               # R4-3/R6-1a Economy 4, R4-7 Gaia (E675)
        import firaks_rules
        return firaks_rules.track_steps_table()
    if _part(player, 'mj01') and player['faction'] in MJ_TRACK_STEPS:
        return MJ_TRACK_STEPS[player['faction']]
    return TRACK_STEPS.get(player['faction'], ())
# track_steps_src (SOURCE_FACTION_PARTS): the PG order where conflicts/base-factions.md found the B blog
# order in TRACK_STEPS against a "상" podcast source; replaces the faction's TRACK_STEPS entry. Nevlas
# Science 3 in round 1, Economy first is "a trap" (N1: PG10-S18·S19); Lantids Economy 2 first, round-1
# Navigation "completely wrong" (L1: PG06-S04·S12·S25, PG25-S07 LF); Ivits Science first (I1: PG22-S14·S16).
TRACK_STEPS_SRC = {'Nevlas': ((1, 'science', 3),),
                   'Lantids': ((1, 'economy', 2),),
                   'Ivits': ((1, 'science', 2),)}
# science_when (RESOLVED_FACTION_PARTS; user 2026-10-20 "과학쪽 고급 기술이 맛있거나, 5 6라운드에 트랙 상승 점수가 잇거나,
# 좋은 고급기술이 많을때. 과학을 올릴 수 있는 종족은 애초에 경제가 조금은 받혀주니까" — science first still keeps the
# upgrades going): the science entry when the round 5 or 6 tile scores research steps, the Advanced tile above
# Science is S or A tier, or S/A tiles are many on the board (knowledge reaches them); else the economy entry
# (Ivits B12-02, Nevlas B8-02). "Good" = S/A in the LF tier list (user "자료에 나와있는 S급 A급 중에 과학을 올렸을때
# 먹을수 있을만한거"; LF2-11: S federation pass 3 (11), lab pass 3 (7), mine 3 (4); A research step 2 (8),
# 1 QIC 5 credits (22), terraform step 2 (17), asteroid pass 2 (14); ids as integrated.features). "Many" = half
# of the six tracks or more (bot's reading, not the user's number).
SCIENCE_WHEN = {'Nevlas': (((1, 'science', 3),), ((1, 'economy', 2),)),
                'Ivits': (((1, 'science', 2),), ((1, 'economy', 2),))}
# track_by_opening (RESOLVED_FACTION_PARTS, weak-factions.md Itars 2 "첫 트랙을 오프닝에 맞춤": SH04-S44,
# PG23-S16·S19, B07-S16·S18): with the institute Gaia 1 in round 1, with an academy Economy 2.
TRACK_BY_OPENING = {'Itars': (('PlanetaryInstitute', ((1, 'gaia', 1),)), ('Academy', ((1, 'economy', 2),)))}
# track_by_neighbour (RESOLVED_FACTION_PARTS, weak-factions.md HadschHallas: B17, PG19 "인접 종족이 있으면 2R까지 항해 2로
# 모행성 수비, 아니면 경제 2"; user 2026-10-20 "하드쉬 다음으로 이어서 진행해"): (steps with a neighbour, steps without).
# A neighbour = a rival building within NEIGHBOUR_RANGE of one of ours, read in rounds 1-2 (the bot's reading of
# "인접"; the user's distance is open). From round 3 the faction's TRACK_STEPS entry applies.
TRACK_BY_NEIGHBOUR = {'HadschHallas': (((1, 'navigation', 2),), ((1, 'economy', 2),))}
NEIGHBOUR_RANGE = 2
NEIGHBOUR_ROUNDS = 2
GOOD_ADVANCED = frozenset({11, 7, 4, 8, 22, 17, 14})
GOOD_ADVANCED_MANY = 3


def science_first(state, player):
    if any(tile.get('condition') == 'ResearchAdvance' for tile in (state.get('round_tiles') or [])[4:6]):
        return True
    board = state['research_board']['advanced_tech_tiles']
    if board[5] in GOOD_ADVANCED:
        return True
    return sum(tile in GOOD_ADVANCED for tile in board) >= GOOD_ADVANCED_MANY


TRACK_STEPS_LAST_ROUND = 5
TRACK_NAMES = {key: name for name, key in TRACK_KEYS.items()}


def rival_adjacent(state, actor):
    """A rival building within NEIGHBOUR_RANGE of one of ours."""
    from strategy_teacher import distance
    ours = [s['hex'] for s in state['players'][actor].get('structures', ())]
    return any(distance(s['hex'], h) <= NEIGHBOUR_RANGE for i, p in enumerate(state['players']) if i != actor
               for s in p.get('structures', ()) for h in ours)


def track_step_targets(state, actor):
    """The unmet round targets (engine track names, in order) track_steps leads for the actor now: the opening,
    neighbour, science_when or source entry when that part is on, else TRACK_STEPS (mj01 replaced); [] when none."""
    player = state['players'][actor]
    if _guide.get('nevlas_tracks') and player['faction'] == 'Nevlas':       # one target at a time (E561)
        import nevlas_tracks
        if _guide.get('nevlas_rules'):                                         # R4-1/R4-3 Science first (E664)
            import nevlas_rules
            first = nevlas_rules.science_first(state, player)
        else:
            first = science_first(state, player)
        track = nevlas_tracks.next_track(player, first)
        return [TRACK_NAMES[track]] if track else []
    if _guide.get('bescods_rules') and player['faction'] == 'Bescods':      # grey rush or science opening (E653)
        import bescods_rules
        levels = player.get('research_tracks') or {}
        return [TRACK_NAMES[t] for start, t, level in bescods_rules.track_steps(state, actor)
                if start <= state['round'] and levels.get(t, 0) < level]
    if _guide.get('ambas_rules') and player['faction'] == 'Ambas':         # R3-1 Navigation 2 in round 1 (E667)
        import ambas_rules
        return [TRACK_NAMES[t] for t in ambas_rules.track_steps(state, player)]
    if _guide.get('itars_rules') and player['faction'] == 'Itars':         # R4-7/R4-8 Gaia 1 on the academy plan (E668)
        import itars_rules
        steps = itars_rules.opening_steps(player)
        if steps is not None:
            levels = player.get('research_tracks') or {}
            return [TRACK_NAMES[t] for start, t, level in steps if start <= state['round'] and levels.get(t, 0) < level]
    if _guide.get('lantids_rules') and player['faction'] == 'Lantids':     # R4-1/R4-3 targets by neighbour (E670)
        import lantids_rules
        return [TRACK_NAMES[t] for t, level in lantids_rules.track_steps(state, actor)]
    if _guide.get('taklons_rules') and player['faction'] == 'Taklons':     # R3-3/R5-5 Science 3 or Economy 2 first (E671)
        import taklons_rules
        return [TRACK_NAMES[t] for t, level in taklons_rules.track_steps(state, actor)]
    if _guide.get('hadschhallas_rules') and player['faction'] == 'HadschHallas':   # R4-3 Gaia 2 first (E660)
        import hadschhallas_rules
        gaia = hadschhallas_rules.track_targets(state, actor)
        if gaia is not None:
            return gaia
    when = _part(player, 'science_when') and player['faction'] in SCIENCE_WHEN
    src = _part(player, 'track_steps_src') and player['faction'] in TRACK_STEPS_SRC
    built = {_structure_kind(s) for s in player.get('structures', ())}
    opening = next((steps for kind, steps in TRACK_BY_OPENING.get(player['faction'], ()) if kind in built), None) \
        if _part(player, 'track_by_opening') else None
    neighbour = (_part(player, 'track_by_neighbour') and player['faction'] in TRACK_BY_NEIGHBOUR
                 and state['round'] <= NEIGHBOUR_ROUNDS)
    if not (when or src or opening or neighbour or _part(player, 'track_steps')):
        return []
    levels = player.get('research_tracks') or {}
    if opening:
        steps = opening
    elif neighbour:
        steps = TRACK_BY_NEIGHBOUR[player['faction']][0 if rival_adjacent(state, actor) else 1]
    elif when:
        steps = SCIENCE_WHEN[player['faction']][0 if science_first(state, player) else 1]
    else:
        steps = TRACK_STEPS_SRC.get(player['faction'], ()) if src else _track_steps_table(player)
    if _guide.get('ivits_rules') and player['faction'] == 'Ivits':          # R4-6 AI one step a round (E674)
        import ivits_rules
        steps = ivits_rules.target_steps(state, player, steps)
    return [TRACK_NAMES[t] for start, t, level in steps if start <= state['round'] and levels.get(t, 0) < level]


def track_steps_scores(env, snapshot, scores):
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or state['round'] > TRACK_STEPS_LAST_ROUND:
        return scores
    player = state['players'][actor]
    wanted = track_step_targets(state, actor)
    if not wanted:
        return scores
    return _lead_tracks(snapshot, scores, wanted, f'{player["faction"]} %s to its guide level (track_steps)')


# track_first (user 2026-12-02 「해」, after gaia4_first E448 and Codex debate 1/1 on reusing the target choice): in
# rounds 1-TRACK_FIRST_LAST_ROUND, while track_step_targets has an unmet target, hard bans (_block_out): another
# track's research while a target's research is offered, and a tech-tile variant off the targets when the same move
# offers one on a target. BalTaks' gaia4_first bans more; no cost discount here (debate 1/1).
TRACK_FIRST_LAST_ROUND = 2


def track_first_scores(env, snapshot, scores):
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not isinstance(state.get('phase'), (dict, str)) or 'ActionPhase' not in state['phase'] \
            or (state.get('round') or 0) > TRACK_FIRST_LAST_ROUND:
        return scores
    if _guide.get('nevlas_tracks') and state['players'][actor]['faction'] == 'Nevlas':
        return scores           # nevlas_track_scores, which leaves the choice of the tile alone
    wanted = set(track_step_targets(state, actor))
    if not wanted:
        return scores
    act = [c['action'] for c in snapshot['candidates']]
    research = [i for i, a in enumerate(act) if a.get('type') == 'ResearchAdvance']
    out = set()
    if any(act[i].get('track') in wanted for i in research):
        out |= {i for i in research if act[i].get('track') not in wanted}
    groups = {}
    for i, a in enumerate(act):
        if 'tech_tile_choice' in a:
            groups.setdefault(json.dumps({**a, 'tech_tile_choice': None}, sort_keys=True), []).append(i)
    # first_open (E528): at 157 Firaks row22 the pruning tables had blocked exactly the Economy variants, and this ban then blocked
    # every other variant, so all 28 research-lab candidates were gone. With the flag a wanted variant counts only when it is
    # still open (not blocked in scores, not in prune_indices); a group with none left is not banned.
    pruned = None
    for group in groups.values():
        on_target = [i for i in group if _tile_track(state, act[i].get('tech_tile_choice')) in wanted]
        if on_target and _guide.get('first_open'):
            from current_actions.conservation import blocked
            on_target = [i for i in on_target if not blocked(scores[i])]
            if on_target:
                if pruned is None:
                    pruned = prune_indices(snapshot)
                on_target = [i for i in on_target if i not in pruned]
        if on_target:
            out |= {i for i in group if _tile_track(state, act[i].get('tech_tile_choice')) not in wanted}
    player = state['players'][actor]
    faction = player['faction']
    # R5-2 PG20-S24, user 2026-12-16 E754: the 4-credit tile at the first lab/academy beats track_first
    for i in list(out):
        choice = act[i].get('tech_tile_choice')
        if not isinstance(choice, dict) or choice.get('kind') != 'Standard':
            continue
        tile = choice.get('tile')
        if _guide.get('ambas_rules') and faction == 'Ambas':
            import ambas_rules
            if ambas_rules.first_building_credit_tile(player, act[i], tile):
                out.discard(i)
        elif _guide.get('lantids_rules') and faction == 'Lantids':
            import lantids_rules
            if lantids_rules.first_credit_tile(player, tile):
                out.discard(i)
    return _block_out(scores, out, f'{faction} round target {"/".join(sorted(wanted))} first (track_first)')


def _lead_tracks(snapshot, scores, wanted, why):
    """Order only: among the research advances (and among the track variants of one tile choice) the first of `wanted`
    that is offered takes the best score; `why` has one %s for the track."""
    from current_actions.conservation import blocked
    state = snapshot['state']
    candidates = snapshot['candidates']
    act = {i: c['action'] for i, c in enumerate(candidates) if not blocked(scores[i])}

    def track_of(i):
        if act[i].get('type') == 'ResearchAdvance':
            return act[i].get('track')
        return _tile_track(state, act[i].get('tech_tile_choice'))
    research = [i for i in act if act[i].get('type') == 'ResearchAdvance']
    groups = {}
    for i in act:
        choice = act[i].get('tech_tile_choice')
        if isinstance(choice, dict) and choice.get('kind') == 'Standard':
            key = json.dumps({**act[i], 'tech_tile_choice': {**choice, 'advance_track': None}}, sort_keys=True)
            groups.setdefault(key, []).append(i)
    lifted = list(scores)
    for group in [research, *groups.values()]:
        if len(group) < 2:
            continue
        best = max(group, key=lambda i: lifted[i][0])
        for track in wanted:
            lead = [i for i in group if track_of(i) == track]
            if lead:
                break
        else:
            continue
        if best not in lead:
            _swap(lifted, list(lifted), max(lead, key=lambda i: lifted[i][0]), best, why % track)
    return lifted


# gaia4_first (user 2026-12-02 「파워행동으로 지식을 얻는데 쓰는 것 부터 문제. 무조건 광석 챙겨서 테라포밍 1렙 트랙 안먹게끔
# 해야함」 · 「미뤄도 가이아 4가 먼저.」, E445–E447; 153 BalTaks R1 ended at Gaia 2): while BalTaks with track_steps is
# below Gaia 4 in rounds 1-GAIA4_FIRST_LAST_ROUND ("R1, 늦어도 R2", E440), the route is knowledge 4 on Gaia plus the
# lab and academy tiles on Gaia, ore from power. Hard bans (_block_out): Terraforming research, the other tracks'
# research while the Gaia advance is offered, and a tech-tile variant that does not advance Gaia when the same move
# offers one that does. The knowledge power actions are NOT banned (user 2026-12-02 「지식을 받는 파워 행동을 막는게
# 아니지. 광석은 아카데미를 위한거였는데 막혔을 수도 있고 지식 4개 모아서 할 수도 있잖아」, E455: the academy may be
# blocked, 4 knowledge for the Gaia advance is a route too). Ore: short of the next lab / academy (_GAIA4_ORE), the ore
# power action leads; when it is not legal only for want of power, the smallest burn that makes it legal leads
# (153 row32: bowl III 3 → burn 1 → 4 power → 2 ore, E446) — order only, and PowerToOre is blocked only when 2+ ore
# are missing (the power action gives 2 ore for 4 power, the conversion 1 for 3; with 1 missing the conversion suffices).
# No ore lead when the next lab / academy cannot be paid in credits this round (E457).
# The Eclipse ship action (3 power + 2 knowledge → one research step; user 2026-12-02 「3파워 2지식 연구 올리기도 있는데
# 활용 생각 없었지?」, E456/E458) leads when legal on Gaia, the other tracks' boosts are banned, and the plan costs count
# it; only once the ship is entered.
GAIA4_FIRST_LAST_ROUND = 2
ECLIPSE_RESEARCH_ACTION = 8     # id in state['used_spaceship_actions']
GAIA4_FIRST_FACTIONS = ('BalTaks',)
_GAIA4_ORE = (('ResearchLab', 6, 6), ('TradingStation', 3, 5))   # holding this: (building, ore, credits) of the next upgrade


def gaia4_first_on(state, player):
    return (player['faction'] in GAIA4_FIRST_FACTIONS and _part(player, 'track_steps')
            and isinstance(state.get('phase'), (dict, str)) and 'ActionPhase' in state['phase']
            and (state.get('round') or 0) <= GAIA4_FIRST_LAST_ROUND
            and (player.get('research_tracks') or {}).get('gaia', 0) < 4)


def _gaia4_tiles_left(player):
    """Lab and academy tech tiles still to come (two in all: the lab's, the academy's)."""
    kinds = [_structure_kind(s) for s in player.get('structures', ())]
    return max(0, 2 - sum(k in ('ResearchLab', 'Academy') for k in kinds) - sum(k == 'Academy' for k in kinds))


def _gaia4_ore_short(player):
    """Ore missing for the next lab / academy, 0 when it cannot be paid in credits this round. Credits in reach: held
    plus the bowl III power left after the 4-power ore action, 1:1. Future charges and ship actions are not counted."""
    kinds = {_structure_kind(s) for s in player.get('structures', ())}
    if 'Academy' in kinds:
        return 0
    res = player['resources']
    reach = res.get('credits', 0) + max(0, (res.get('power') or {}).get('bowl3', 0) - 4)
    for kind, ore, credits in _GAIA4_ORE:
        if kind in kinds and reach >= credits:
            return max(0, ore - res.get('ore', 0))
    return 0


def gaia4_first_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None:
        return scores
    player = state['players'][actor]
    if not gaia4_first_on(state, player):
        return scores
    candidates = snapshot['candidates']
    act = [c['action'] for c in candidates]
    out = set()
    research = {i for i, a in enumerate(act) if a.get('type') == 'ResearchAdvance'}
    gaia_research = any(act[i].get('track') == 'GaiaProject' for i in research)
    out |= {i for i in research if act[i].get('track') == 'Terraforming'
            or (gaia_research and act[i].get('track') != 'GaiaProject')}
    groups = {}
    for i, a in enumerate(act):
        if 'tech_tile_choice' in a:
            groups.setdefault(json.dumps({**a, 'tech_tile_choice': None}, sort_keys=True), []).append(i)
    for group in groups.values():
        if any(_tile_track(state, act[i].get('tech_tile_choice')) == 'GaiaProject' for i in group):
            out |= {i for i in group if _tile_track(state, act[i].get('tech_tile_choice')) != 'GaiaProject'}
    boosts = {i for i, a in enumerate(act) if a.get('type') == 'EclipseResearchBoost'}
    gaia_boost = any(act[i].get('track') == 'GaiaProject' for i in boosts)
    out |= {i for i in boosts if act[i].get('track') == 'Terraforming'
            or (gaia_boost and act[i].get('track') != 'GaiaProject')}
    lifted = _block_out(scores, out, 'BalTaks Gaia 4 first (gaia4_first)')
    live = [i for i in range(len(act)) if not blocked(lifted[i])]
    boost = [i for i in live if i in boosts and act[i].get('track') == 'GaiaProject']
    short = _gaia4_ore_short(player)
    lead, why = [], 'ore power action'
    if short:
        lead = [i for i in live if act[i].get('type') == 'PowerAction' and act[i].get('id') in POWER_ACTION_ORE]
    if short and not lead and env is not None and not set(POWER_ACTION_ORE) & set(state.get('used_power_actions') or ()):
        burns = sorted((act[i].get('count', 1), i) for i in live if _free_kind(act[i], 'BurnPower'))
        for count, i in burns:
            after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())
            if after.get('player') == actor and any(c['action'].get('type') == 'PowerAction'
                                                    and c['action'].get('id') in POWER_ACTION_ORE
                                                    for c in after['candidates']):
                lead, why = [i], f'burn {count} for the ore power action'
                break
    if not boost and not lead:
        return lifted
    if lead and short > 1:
        lifted = _block_out(lifted, [i for i in live if _free_kind(act[i], 'PowerToOre')],
                            'BalTaks ore from the power action (gaia4_first)')
    ordinary = any(i in research and act[i].get('track') == 'GaiaProject' for i in live)
    bowl3 = (player['resources'].get('power') or {}).get('bowl3', 0)
    if boost and not (lead and ordinary and bowl3 < 7):     # 3 + 4 power: not enough for both
        lead, why = boost, 'Eclipse research action (3 power + 2 knowledge)'
    top = max(s[0] for s in lifted if not blocked(s))
    i = lead[0]
    if lifted[i][0] < top:
        lifted = list(lifted)
        lifted[i] = (top + 0.001, f'{lifted[i][1]}; gaia4_first: {why}', *lifted[i][2:])
    return lifted


def _gaia4_plan_costs(snapshot, goal, cost):
    """gaia4_first: the plan's cost by each route to its Gaia level — direct research first, then 1, 2 lab / academy
    tiles (E444: the tiles advance Gaia too), each tile 4 knowledge less with the upgrades that bring it paid for
    (debate 1/1: the Gaia plan itself has no upgrade step; the chain from the highest building held, a trading station
    first when none). Debate 2/2: the routes are checked apart, so direct research stays when building is short.
    With the Eclipse ship entered and its research action unused, each route also has a variant with one ordinary
    Gaia research replaced by the action (knowledge - 2, power + 3), appended after the others."""
    state = snapshot['state']
    player = state['players'][snapshot['player']]
    if not gaia4_first_on(state, player) or not cost.get('knowledge'):
        return [cost]
    steps = goal.steps if goal.family == 'ordered' else (goal,)
    levels = [s.level for s in steps if getattr(s, 'family', None) == 'research' and s.target == 'GaiaProject'
              and getattr(s, 'level', None)]
    if not levels:
        return [cost]
    pending = max(0, max(levels) - player['research_tracks'].get('gaia', 0))
    kinds = {_structure_kind(s) for s in player.get('structures', ())}
    start = 2 if 'ResearchLab' in kinds else 1 if 'TradingStation' in kinds else 0
    costs = [cost]
    routes = [(cost, 0)]
    for tiles in range(1, min(pending, _gaia4_tiles_left(player)) + 1):
        owed, got = [], 0
        for kind in _GAIA4_CHAIN[start:]:
            if got == tiles:
                break
            owed.append(kind)
            got += kind != 'TradingStation'
        total = {**cost, 'knowledge': max(0, cost['knowledge'] - 4*tiles)}
        for kind in owed:
            for key, n in _GAIA4_UPGRADE_COST[kind].items():
                total[key] = total.get(key, 0) + n
        costs.append(total)
        routes.append((total, tiles))
    if (ECLIPSE_SHIP in (player.get('explored_ships') or ())
            and ECLIPSE_RESEARCH_ACTION not in (state.get('used_spaceship_actions') or ())):
        for total, tiles in routes:
            if pending - tiles >= 1 and total.get('knowledge', 0) >= 4:
                costs.append({**total, 'knowledge': total['knowledge'] - 2, 'power': total.get('power', 0) + 3})
    return costs


# Upgrade costs (rulebook p.11: trading station 2 ore 6 credits — 3 with a neighbour, not counted —, lab 3 ore 5 credits,
# academy 6 ore 6 credits); the lab and the academy bring the two tiles.
_GAIA4_CHAIN = ('TradingStation', 'ResearchLab', 'Academy')
_GAIA4_UPGRADE_COST = {'TradingStation': {'ore': 2, 'credits': 6}, 'ResearchLab': {'ore': 3, 'credits': 5},
                       'Academy': {'ore': 6, 'credits': 6}}


# ambas_nav2(ships_menu1_all only; user 2026-10-25, lab 106 pair-022, known-bad-decisions.md 16; gaia-strategy-claims.csv
# B6-03 "Ambas RL+4M and TS+6M openings are Navigation 2"): while Ambas plays the 1RL+4M or 1TS+6M round-1 plan with
# Navigation below 2, the Navigation advance leads the research moves (order only). The active plan is the `target`
# planning.select_action receives; the academy routes and every other faction are unchanged.
AMBAS_NAV2_PLANS = ('1RL+4M', '1TS+6M')


def ambas_nav2_scores(snapshot, scores, target):
    state, actor = snapshot['state'], snapshot['player']
    player = state['players'][actor]
    if player['faction'] == 'Ambas' and _guide.get('ambas_rules'):
        return scores           # ambas_rules R3-1: track_steps leads Navigation 2 on every round-1 plan (E667)
    if (player['faction'] != 'Ambas' or not _part(player, 'mj01') or state['round'] != 1
            or 'ActionPhase' not in state['phase'] or (player.get('research_tracks') or {}).get('navigation', 0) >= 2):
        return scores
    from bgg_openings.catalog import parse_buildings
    if target not in [parse_buildings(label) for label in AMBAS_NAV2_PLANS]:
        return scores
    return _lead_tracks(snapshot, scores, [TRACK_NAMES['navigation']], 'Ambas %s in the RL+4M / TS+6M opening (B6-03)')


def install_ambas_nav2():
    import bgg_openings.planning as planning
    inner = planning.select_action
    if getattr(inner, '_ambas_nav2', False):
        return

    def select_action(env, snapshot, scores, target, policies, deadline):
        return inner(env, snapshot, ambas_nav2_scores(snapshot, scores, target), target, policies, deadline)
    for name, value in vars(inner).items():
        if name.startswith('_') and isinstance(value, bool):
            setattr(select_action, name, value)
    select_action._ambas_nav2 = True
    select_action.__wrapped__ = getattr(inner, '__wrapped__', inner)
    planning.select_action = select_action


def _block_out(scores, out, why):
    """Hard ban: mark every index in `out` BLOCKED, so the search (root-N, plans, rollouts) cannot pick it — an
    order-only swap only moves the top score and the search still compared and played the banned move (152
    Firaks academies R3 root-74 and R6 Qic@-3,-3, E431). Never empties the menu: when nothing outside `out` is
    live, the scores are returned unchanged. A Pass blocked only by knowledge_spend is released when a later ban
    would otherwise leave only banned research (194 Itars quartet-b-71028 step 50)."""
    from current_actions.conservation import BLOCKED, PREFIX, blocked
    out = {i for i in out if not blocked(scores[i])}
    if not out:
        return scores
    if all(i in out for i, s in enumerate(scores) if not blocked(s)):
        freed = [i for i, s in enumerate(scores)
                 if blocked(s) and 'knowledge spend: research before passing' in str(s[1])]
        if not freed:
            return scores
        low = min(scores[i][0] for i in out) - 1.0
        return [(BLOCKED, PREFIX+why, *s[2:]) if i in out else
                (low, 'knowledge spend released: every research is banned', *s[2:]) if i in freed else s
                for i, s in enumerate(scores)]
    return [(BLOCKED, PREFIX+why, *s[2:]) if i in out else s for i, s in enumerate(scores)]


# building_limits: buildings the guide says a faction does not build, through a round. Firaks no academy in
# rounds 1-3 (weak-factions.md 1 "1–3R 합의(금지)", later conditional: B09-S02, B18-S42, BGGO1-S07·S20; 6 until
# 12-02), BalTaks no planetary institute before round 6 ("의회 안 지음(6R 티어 외)", B11), Ambas the institute in
# rounds 3–4 ("의회 3–4R", B06), so not in rounds 1–2. Hard ban (_block_out) since 12-02 (user "최적화 한번 해");
# order-only swap before.
BUILDING_LIMITS = {'Firaks': (('Academy', 3),),
                   'BalTaks': (('PlanetaryInstitute', 5),),
                   'Ambas': (('PlanetaryInstitute', 2),),
                   # weak_factions: no institute in rounds 1-2 (BGG PI openings 110-127 vs 141 without, BGGO1-S10,
                   # BGGO2-S22; PG19-S27 "2R 의회는 실수", PG19-S33 3-4R). The LF Rebellion 3-QIC exception is the
                   # institute_rebellion part (resolved_parts): the rule is dropped while rebellion_reachable.
                   'HadschHallas': (('PlanetaryInstitute', 2),),
                   # ships_menu1_all only (ALL_FACTION_PARTS): no academy in round 1 (user 2026-10-25, PG01-S23).
                   'Bescods': (('Academy', 1),)}


REBELLION = 1                # ship id in explored_ships (engine spaceship_id_to_ship_id)
REBELLION_TECH_QIC = 3       # engine REBELLION_GAIN_TECH_TILE_QIC_COST (once a round for everyone)


def rebellion_reachable(snapshot):
    """The LF exception's "3 QIC 확정" read from facts (SH04-S23, H06; user 2026-10-20 "일단 그렇게 해"): we have
    explored the Rebellion or its tile is within SHIP_SETUP_RANGE of our buildings, and no rival can press its
    3-QIC action now — explored the Rebellion and holding 3 QIC (engine.rs validate_rebellion_gain_tech_tile).
    Next round's income and the turn order are not predicted."""
    from strategy_teacher import distance
    state, actor = snapshot['state'], snapshot['player']
    player = state['players'][actor]
    at = (state['board'].get('spaceship_tiles') or {}).get('Rebellion')
    if REBELLION not in (player.get('explored_ships') or ()) and (at is None or not any(
            distance(s['hex'], at) <= SHIP_SETUP_RANGE for s in player['structures'])):
        return False
    return not any(REBELLION in (p.get('explored_ships') or ()) and p['resources']['qic'] >= REBELLION_TECH_QIC
                   for i, p in enumerate(state['players']) if i != actor)


def _upgrade_target(action):
    if action.get('type') != 'Upgrade':
        return None
    target = action.get('to')
    return next(iter(target)) if isinstance(target, dict) else target


def building_limits_scores(env, snapshot, scores):
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if not _part(player, 'building_limits'):
        return scores
    limited = {building for building, last in BUILDING_LIMITS.get(player['faction'], ()) if state['round'] <= last}
    if 'PlanetaryInstitute' in limited and _part(player, 'institute_rebellion') and rebellion_reachable(snapshot):
        limited.discard('PlanetaryInstitute')
    if not limited:
        return scores
    out = [i for i, c in enumerate(snapshot['candidates']) if _upgrade_target(c['action']) in limited]
    return _block_out(scores, out, f'{player["faction"]} does not build this (building_limits)')


# academy_kind (RESOLVED_FACTION_PARTS): the only academy kind the guide allows a faction — Itars Science
# ("아카데미는 지식만": PG23-S01, B07-S07, SH04-S45; the QIC academy only to press Rebellion's 3 QIC, which Itars
# values low: LF4-06, C027). The other kind is a hard ban (_block_out) since 12-02; order-only swap before.
ACADEMY_ONLY = {'Itars': 'Science'}


def academy_kind_scores(env, snapshot, scores):
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    allowed = ACADEMY_ONLY.get(player['faction'])
    if _guide.get('hadschhallas_rules') and player['faction'] == 'HadschHallas':   # R6-1 knowledge academy (E660)
        import hadschhallas_rules
        allowed = hadschhallas_rules.academy_only(player)
    elif _guide.get('nevlas_rules') and player['faction'] == 'Nevlas':             # R6-1 knowledge academy (E664)
        import nevlas_rules
        allowed = nevlas_rules.academy_only(player)
    elif _guide.get('ambas_rules') and player['faction'] == 'Ambas':               # R2-4b knowledge academy (E667)
        import ambas_rules
        allowed = ambas_rules.academy_only(player)
    elif _guide.get('lantids_rules') and player['faction'] == 'Lantids':           # R6-4 QIC academy (E670)
        import lantids_rules
        allowed = lantids_rules.academy_only(player)
    elif _guide.get('terrans_rules') and player['faction'] == 'Terrans':           # R3-8 knowledge academy (E672)
        import terrans_rules
        allowed = terrans_rules.academy_only(player)
    elif _guide.get('darkanians_rules') and player['faction'] == 'Darkanians':     # R5-1b Rebellion: QIC, else knowledge (E676)
        import darkanians_rules
        allowed = darkanians_rules.academy_only(player)
    elif allowed is None or not _part(player, 'academy_kind'):
        return scores

    def wrong(action):
        target = action.get('to') if action.get('type') == 'Upgrade' else None
        return isinstance(target, dict) and 'Academy' in target and target['Academy'] != allowed
    out = [i for i, c in enumerate(snapshot['candidates']) if wrong(c['action'])]
    return _block_out(scores, out, f'{player["faction"]} academy is {allowed} only (academy_kind)')


# building_due (SOURCE_FACTION_PARTS): from the due round, while the faction has no such building, an upgrade to
# it leads the other big-building upgrades (research lab, academy) — "2R 시작 때 의회가 없으면 대형건물 후보 중
# 의회를 맨 앞에" (conflicts/weak-factions.md). Firaks institute by round 2 (PG17-S16, BGGO1-S20, B19-S51,
# LF4-06), Itars by round 3 (B19-S62, B07-S21, PG23-S08, MISC1-S34). Mines, research and actions keep their
# place (order among upgrades only).
BUILDING_DUE = {'Firaks': ('PlanetaryInstitute', 2),
                'Itars': ('PlanetaryInstitute', 3),
                # resolved_parts: Bescods institute in round 3 (M3: PG13-S11, LF timings one round earlier).
                'Bescods': ('PlanetaryInstitute', 3)}
BIG_BUILDINGS = frozenset({'PlanetaryInstitute', 'ResearchLab', 'Academy'})


def _structure_kind(structure):
    kind = structure.get('kind')
    return next(iter(kind)) if isinstance(kind, dict) else kind


def building_due_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if _guide.get('bescods_rules') and player['faction'] == 'Bescods':     # R6-6: no fixed institute round (E653)
        return scores
    due = BUILDING_DUE.get(player['faction'])
    ambas = _guide.get('ambas_rules') and player['faction'] == 'Ambas'
    if ambas:                                                              # R6-1/R6-3 institute round 3 or 4 (E667)
        import ambas_rules
        due = ambas_rules.institute_due(player)
    geodens = _guide.get('geodens_rules') and player['faction'] == 'Geodens'
    if geodens:                                                            # R6-3b institute round by the round tiles (E673)
        import geodens_rules
        due = geodens_rules.institute_due(state, player)
    moweyds = _guide.get('moweyds_rules') and player['faction'] == 'Moweyds'
    if moweyds:                                                            # SH-MW lab start: institute by round 3 (E817)
        import moweyds_rules
        due = moweyds_rules.institute_due(player)
    if due is None or not (ambas or geodens or moweyds or _part(player, 'building_due')) or state['round'] < due[1]:
        return scores
    building = due[0]
    if any(_structure_kind(s) == building for s in player['structures']):
        return scores
    candidates = snapshot['candidates']
    big = [i for i in range(len(candidates)) if not blocked(scores[i])
           and _upgrade_target(candidates[i]['action']) in BIG_BUILDINGS]
    lead = [i for i in big if _upgrade_target(candidates[i]['action']) == building]
    if not lead or len(big) < 2:
        return scores
    best = max(big, key=lambda i: scores[i][0])
    if best in lead:
        return scores
    lifted = list(scores)
    _swap(lifted, list(scores), max(lead, key=lambda i: scores[i][0]), best,
          f'{player["faction"]} {building} due by round {due[1]} (building_due)')
    return lifted


# opening_only: the round-1 openings a faction is held to. The BGG catalog rows are the targets the
# search compares and the forecast it keeps (preparation.choose → select_forecast picks the best
# completed forecast among them, so the guide order alone did not hold: 086 BalTaks 1RL, 0 academies).
# With the part on, the faction's catalog is cut to these labels (B11 "아카데미+광산 가장 좋음", BGG
# BalTaks rows 1 and 3). When no academy forecast completes, the teacher falls back to the search as before.
# weak_factions (conflicts/weak-factions.md, BGG part 2 games/average): HadschHallas drops every institute
# opening (110-127) and the lab with 2-3 mines (135) — lab with 4-5 mines (144, 157) or academy (145, 149);
# Itars drop the lab-only openings (116-153, all sources) — academy or institute (153-157, condition left to
# the search); Firaks keep the lab → institute → downgrade opening (1PI+1TS 160) and the lab + trading
# station fallback (147, 146; B09-S10, SH04-S39).
OPENING_ONLY = {'BalTaks': ('1AC+1M', '1AC+2M'),
                'HadschHallas': ('1AC+2M', '1RL+4M', '1AC+1M', '1RL+5M'),
                'Itars': ('1AC+1M', '1AC+2M', '1PI+2M', '1PI+1M'),
                'Firaks': ('1PI+1TS', '1RL+1TS+2M', '1RL+1TS+1M'),
                # source_parts (conflicts/base-factions.md): Ambas lab with 4-6 mines or academy, not lab + trading
                # station (A1: RL+5M 159, RL+6M 169, AC+2M 153 vs RL+TS+2M 142); Bescods lab with 4-5 mines or
                # 2 labs (M1: 145, 150, 145 vs RL+TS+2M 136); Gleens mines only or lab + 4 mines (G1: 6M 151,
                # 7M 158, RL+4M 147); Nevlas institute + lab, or + trading station (N2: 154, 168, PI+TS+2M 148);
                # Lantids institute with 3-6 mines (agreement: PI 142 vs 134, PI+4M 151, PI+5M 162).
                'Ambas': ('1RL+4M', '1AC+2M', '1RL+5M', '1RL+6M'),
                'Bescods': ('1RL+4M', '1RL+5M', '2RL+1M'),
                'Gleens': ('1RL+4M', '6M', '7M'),
                'Nevlas': ('1PI+1RL+1M', '1PI+1RL+2M', '1PI+1TS+2M'),
                'Lantids': ('1PI+3M', '1PI+4M', '1PI+5M', '1PI+6M')}


def install_opening_only():
    import bgg_openings.catalog as catalog
    import bgg_openings.planning as planning
    if getattr(catalog.load_catalog, '_opening_only', False):
        return
    inner = catalog.load_catalog

    def load_catalog(*args, **kwargs):
        rows = dict(inner(*args, **kwargs))
        for faction, labels in OPENING_ONLY.items():
            if faction == 'Gleens' and _guide.get('gleens_rules'):            # R3-2/R3-4 mines only (E662)
                import gleens_rules
                labels = gleens_rules.openings({'faction': faction})
            elif faction == 'Ambas' and _guide.get('ambas_rules'):            # R3-2 trading-station opening (E667)
                import ambas_rules
                labels = ambas_rules.openings()
            elif not _part({'faction': faction}, 'opening_only'):
                continue
            if faction in rows:
                rows[faction] = tuple(r for r in rows[faction] if r.label in labels)
        return rows
    load_catalog._opening_only = True
    load_catalog.__wrapped__ = inner
    catalog.load_catalog = load_catalog
    planning.load_catalog = load_catalog


# fixed_academy: the frozen teacher's fixed-opening coach (bgg_openings.fixed.enforce — round 1 keeps only
# the moves that advance the most advanced site to the academy or fund it, then the second mine) for a
# faction with the part, in round 1 only. The 20 s search completes about one forecast a decision, so the
# academy forecast rarely completes and opening_only alone left BalTaks at the research lab (smoke
# 2026-10-19: forecasts completed 0–1 per decision, "local-baseline" picks, TS → RL → Gaia research).
# Science academy as for the other fixed factions (B11-03 "연구소→4지식"). The module dict is extended at
# run time; the frozen file is not edited, and its own fixed_openings switch stays off.
FIXED_ACADEMY = {'BalTaks': 'Science'}
# B2 (conflicts/base-factions.md; PG16-T26, PG02-S05, PG01-S12 "지식 AC 2개는 크레딧 고갈"; user: blog and podcast
# first): with the qic_academy part the fixed academy is the credit (QIC) one. The frozen coach reads the kind from
# its TARGETS at decision time and maps only 'Science' to the structure kind, so the entry is set before each
# enforce call and target_kind is wrapped; the frozen file is not edited.
QIC_ACADEMY = {'BalTaks': 'qic_academy'}
ACADEMY_KINDS = ('Science', 'Qic')


def academy_target(faction):
    """The fixed coach's target for `faction` now: the QIC academy with the part, else its TARGETS entry."""
    import bgg_openings.fixed as fixed
    if _guide.get('baltaks_rules') and faction == 'BalTaks':                     # R6-2 (E666)
        import baltaks_rules
        if (kind := baltaks_rules.coach_kind(faction)) is not None:
            return kind
    part = QIC_ACADEMY.get(faction)
    if part and part in _faction_parts(faction):
        return 'Qic'
    return FIXED_ACADEMY.get(faction, fixed.TARGETS.get(faction))


def academy_former_index(snapshot, scores):
    """The BalTaks former -> QIC conversion when it is the next payment of the round-1 academy, else None. The coach counts
    formers as ore when it asks whether the academy can be paid, but never lets the conversion through (it adds neither ore
    nor credits), so the route broke off half paid (lab 155 rows 32-35, E491). Last in the order: lab built, credits there,
    QIC spent, ore still missing, and the academy payable this round."""
    import bgg_openings.fixed as fixed
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot['player']
    player = state['players'][actor]
    res = player['resources']
    lab = next((s['hex'] for s in player.get('structures', ()) if _structure_kind(s) == 'ResearchLab'), None)
    if lab is None or res.get('qic', 0) or any(_structure_kind(s) == 'Academy' for s in player['structures']):
        return None
    chain = fixed.chain_need(snapshot, lab, academy_target(player['faction']))
    need = chain['next']
    if (res['ore'] >= need.get('ore', 0) or res['credits'] < need.get('credits', 0)
            or not fixed.r1_reachable(state, player, chain)):
        return None
    return next((i for i, c in enumerate(snapshot['candidates'])
                 if _free_kind(c['action'], 'GaiaformerToQic', 1) and not blocked(scores[i])), None)


BURN_NEEDLESS_REASON = 'E919: no burn while the opening core is payable without it (burn_route_r1)'
BURN_NEEDLESS_STEPS = ('GaiaformerToQic', 'QicToOre', 'PowerToOre', 'PowerToCredit')


def burn_needless_scores(env, snapshot, scores):
    """E919: round 1, block BurnPower when the opening core upgrade is reachable over free conversions without it."""
    import json
    import bgg_openings.fixed as fixed
    import owner_bans
    from current_actions.conservation import blocked
    if not _guide.get('burn_route_r1'):
        return scores
    state, actor = snapshot['state'], snapshot.get('player')
    if (env is None or actor is None or state['round'] != 1 or 'ActionPhase' not in state['phase']):
        return scores
    player = state['players'][actor]
    core = fixed.target_kind(player['faction'])
    if core is None or any(s['kind'] == core for s in player.get('structures') or ()):
        return scores
    candidates = snapshot['candidates']
    burns = {i for i, c in enumerate(candidates) if c['action'].get('type') == 'FreeAction'
             and c['action'].get('kind') == 'BurnPower' and not blocked(scores[i])}
    if not burns:
        return scores
    live_pa = any(c['action'].get('type') == 'PowerAction' and not blocked(scores[i]) for i, c in enumerate(candidates))

    def reaches(e, snap, depth, root_scores=None):
        cands = snap['candidates']
        if any(c['action'].get('type') == 'Upgrade' and c['action'].get('to') == core
               and (root_scores is None or not blocked(root_scores[i])) for i, c in enumerate(cands)):
            return True
        if depth >= 4:
            return False
        for i, c in enumerate(cands):
            a = c['action']
            if (a.get('type') != 'FreeAction' or a.get('kind') not in BURN_NEEDLESS_STEPS
                    or (root_scores is not None and blocked(root_scores[i]))
                    or not owner_bans.pa_first_ok(snap['state'], actor, a, live_pa)):
                continue
            try:
                b = e.fork(snap['decision_id'], i)
                nxt = json.loads(b.snapshot_json())
            except Exception:
                continue
            if nxt.get('player') == actor and reaches(b, nxt, depth + 1):
                return True
        return False

    if not reaches(env, snapshot, 0, scores):
        return scores
    result = _block_out(scores, burns, BURN_NEEDLESS_REASON)
    if result is not scores:
        switch_hit('burn_route_r1', snapshot)
    return result


def install_fixed_academy():
    import bgg_openings.fixed as fixed
    import four_factions.preparation as p
    for faction, kind in FIXED_ACADEMY.items():
        fixed.TARGETS.setdefault(faction, kind)
    if not getattr(fixed.target_kind, '_qic_academy', False):
        def target_kind(faction):
            target = academy_target(faction)
            return {'Academy': target} if target in ACADEMY_KINDS else target
        target_kind._qic_academy = True
        fixed.target_kind = target_kind
    if not getattr(fixed._cover, '_no_knowledge', False):
        inner_cover = fixed._cover

        def cover(player, need, res=None, power=None):
            """The round-1 route may not count knowledge as credits (user 2026-12-03, E491)."""
            return inner_cover(player, need, {**(res or player['resources']), 'knowledge': 0}, power)
        cover._no_knowledge = True
        fixed._cover = cover
    if not getattr(fixed.r1_reachable, '_gaia4', False):
        inner_reachable = fixed.r1_reachable

        def reachable(state, player, chain):
            """No route over Terraforming 0->1 (2 ore) while gaia4_first bans that research (lab 155 row 32, E491)."""
            if gaia4_first_on(state, player):
                tracks = player.get('research_tracks') or {}
                player = {**player, 'research_tracks': {**tracks, 'terraforming': max(1, tracks.get('terraforming', 0))}}
            return inner_reachable(state, player, chain)
        reachable._gaia4 = True
        fixed.r1_reachable = reachable
    inner_rank = p.Policies.rank
    if getattr(inner_rank, '_fixed_academy', False):
        return

    def rank(self, env, snapshot):
        scores = inner_rank(self, env, snapshot)
        actor = snapshot.get('player')
        state = snapshot['state']
        if actor is None or state['round'] != 1 or 'ActionPhase' not in state['phase']:
            return scores
        faction = state['players'][actor]['faction']
        if not _part(state['players'][actor], 'fixed_academy'):
            return scores
        both = False
        if _guide.get('baltaks_rules') and faction == 'BalTaks':                 # R6-2 either academy kind (E666)
            import baltaks_rules
            both = baltaks_rules.set_coach_kind(state['players'][actor])[1]
        fixed.TARGETS[faction] = academy_target(faction)
        # Before the coach: it would otherwise leave only this conversion live, and a later ban cannot empty the menu.
        scores = _no_knowledge_to_credit(snapshot, scores)
        former = academy_former_index(snapshot, scores)
        if former is not None:
            return _block_out(scores, set(range(len(scores)))-{former}, 'former to QIC pays the academy ore (E491)')
        if _guide.get('burn_route_r1'):
            scores = burn_needless_scores(env, snapshot, scores)
        before = scores
        scores, _ = fixed.enforce(env, snapshot, scores, self.memory)
        if both:
            scores = baltaks_rules.coach_both(snapshot, before, scores, fixed.TARGETS[faction])
        return scores
    for name, value in vars(inner_rank).items():
        if name.startswith('_') and isinstance(value, bool):
            setattr(rank, name, value)
    rank.__wrapped__ = getattr(inner_rank, '__wrapped__', inner_rank)
    rank._fixed_academy = True
    p.Policies.rank = rank


# tile_prefs (user 2026-10-20 "기존 자료에 있는 내용 쓸만하면 반영"): the standard tiles a faction guide asks
# for or avoids (engine ids: 2 ore+charge income, 3 four credits income, 4 ore+QIC now, 5 knowledge+credit
# income, 6 big buildings power 4, 7 VP now, 8 VP per Gaia mine, 9 knowledge per planet type, 10 charge-4
# action). Among the tile variants of one move, an avoided tile on top swaps with the best allowed one, and
# a preferred tile (in the guide's order) that is offered leads. Order only.
#   HadschHallas: avoid 3 (B17-01, H01, LF2-01 "4돈보다 1광석1충전"), prefer 2.  Bescods: avoid 3 (IR01-03),
#   prefer 6 (B13-04 "큰 건물 4티어 확보").  Ambas: avoid 2 (B6-01 "1광석 1충전을 제외한 … 모두 좋음").
#   BalTaks: prefer 3, 5, 10 (B11-03 "추천 기술 4돈·1지식1돈·4충전"), avoid 2.  Itars: itars_ability_order
#   (E486).  Ivits: prefer 10, then 4 or 9 (B12-01).  Lantids: prefer 3, avoid 10 (B16-01).
#   Geodens: prefer 10 in rounds 1-3, 9 from round 4 (B14-01).
# Scope (091: Itars −63.4 charges, 6/6 — the income tiles 2 and 5 never taken; HANDOFF E35): a guide names
# the tiles for one way of taking them. Itars' list is "의회로 가져갈 기술" (B7-01) — the institute's Gaia-phase
# tile (ItarsGaiaTechChoice), so 'only': 'ability'; Bescods' big-building tile comes with the institute or
# academy after two labs (B13-04 "연구소 2개 → 행성 의회와 지식 아카데미(4티어 기술)"), so 'only': 'big' (an
# upgrade to the institute or an academy). The lab and academy tiles of those two factions stay the search's.
TILE_PREFS = {
    'HadschHallas': {'prefer': (2,), 'avoid': (3,)},
    'Bescods': {'prefer': (6,), 'avoid': (3,), 'only': 'big'},
    'Ambas': {'prefer': (), 'avoid': (2,)},
    'BalTaks': {'prefer': (3, 5, 10), 'avoid': (2,)},
    'Itars': {'prefer': (), 'avoid': (), 'only': 'ability'},       # order: itars_ability_order (E486)
    'Ivits': {'prefer': (10, 4, 9), 'avoid': ()},
    'Lantids': {'prefer': (3,), 'avoid': (10,)},
    'Geodens': {'prefer': (10,), 'avoid': (), 'late_prefer': (9,), 'late_from': 4},
    # Taklons (E97 (ㄱ), E103 ②b): the charge-4 tile first (paia-timing-rules R3, PG02-S40), but not when it lies
    # under Gaia (B19-S46, K2 base-factions.md:83) — then the knowledge + credit income tile (K2).
    'Taklons': {'prefer': (10, 5), 'avoid': (), 'not_under_gaia': (10,)},
    # Nevlas (E103 ④, B19-S60 "타클론처럼 4충전이 가이아 밑이면 안 집는 게 나음"): only the Gaia-column exception.
    # SH11 p.32-33 / SH04 Nevlas "첫 타일은 4파워 회전": power factions take the charge-4 tile first.
    'Nevlas': {'prefer': (10,), 'avoid': (), 'not_under_gaia': (10,)},
}
AI_SLOT = 2        # advanced_tech_tiles / tech_tile_slots index of the AI column
GAIA_SLOT = 3      # tech_tile_slots: the six track columns in ResearchTrack order (TF, Nav, AI, Gaia, Eco, Sci), then 3


def _tile_choice(action, scope=None):
    """(variant group key, standard tile id) when `action` takes a standard tile inside `scope` — None:
    any lab / academy / institute tile choice; 'big': an upgrade to the institute or an academy;
    'ability': the Itars institute's Gaia-phase tile (ItarsGaiaTechChoice with a Standard choice, in a
    GaiaDecisionPending phase; the group key leaves out the whole choice) — else None."""
    if scope == 'ability':
        choice = action.get('choice')
        if action.get('type') != 'ItarsGaiaTechChoice' or not isinstance(choice, dict) \
                or choice.get('kind') != 'Standard':
            return None
        return json.dumps({k: v for k, v in action.items() if k != 'choice'}, sort_keys=True), choice.get('tile')
    choice = action.get('tech_tile_choice')
    if not isinstance(choice, dict) or choice.get('kind') != 'Standard':
        return None
    if scope == 'big':
        to = action.get('to')
        if action.get('type') != 'Upgrade' or not (to == 'PlanetaryInstitute' or isinstance(to, dict) and 'Academy' in to):
            return None
    return json.dumps({k: v for k, v in action.items() if k != 'tech_tile_choice'}, sort_keys=True), choice.get('tile')


# Itars institute tiles (E486; user 2026-12-03 「어잌후 자료에 있을텐데」). The ability's tile arrives after the income of the
# round that starts, so an income tile pays one round late (B07-S03, B7-05, PG23-S03); weak-factions.md:95/110: income tiles in
# rounds 1-3, the tiles that work at once from round 4.
#   first: the free 2-step mine (tile 11; SH02-S04 "better than a normal tile") only on a planet that uses both free steps
#     (two or more away; a proto planet is 3, the third paid in ore, Lost Fleet p.15) and whose type we do not hold
#     (LF2-05: worth it when the 2 steps are needed, for the planet type). No source compares it with tile 6.
#   rounds 1-3: knowledge + credit (5) on the science path, else 4 credits (3) or ore + charge (2) (weak-factions.md:96): the
#     credits when next round is short of them (_credits_short_next), else the better scored; then the other income tile.
#   round 4 on, and when no income tile is left: big buildings power 4 (6; LF2-07), VP per Gaia mine (8) only under
#     _itars_gaia_tile, ore + QIC (4), charge-4 (10), VP now (7).
FREE_MINE_TILE = 11
FREE_MINE_STEPS = 2
ITARS_INCOME_ROUNDS = 3
ITARS_GAIA_RIVALS = frozenset({'Terrans', 'BalTaks'})      # weak-factions.md:87


def _itars_gaia_tile(state, player):
    """VP per Gaia mine is worth it: the Gaia final scoring, or on the Gaia track without a Gaia rival (general-and-lf.md:56,
    weak-factions.md:92; debate 2/2)."""
    if any(isinstance(t, dict) and t.get('condition') == 'MostGaiaPlanets' for t in state.get('final_scoring_tiles') or ()):
        return True
    return (player.get('research_tracks') or {}).get('gaia', 0) >= 1 \
        and not any(p.get('faction') in ITARS_GAIA_RIVALS for p in state['players'])


def itars_ability_order(state, player):
    """Tile groups (frozensets, best first) for the institute's Gaia-phase tile. state['round'] is still the round that
    ended (engine finish_round_transition), the tile belongs to the next one."""
    if _guide.get('itars_rules') and player['faction'] == 'Itars':      # R3-7/R4-8a/R5-9/R6-4 (E668)
        import itars_rules
        return itars_rules.ability_order(state, player)
    late = [frozenset({t}) for t in ((6, 8, 4, 10, 7) if _itars_gaia_tile(state, player) else (6, 4, 10, 7))]
    if state['round']+1 > ITARS_INCOME_ROUNDS:
        return late
    levels = player.get('research_tracks') or {}
    if levels.get('science', 0) > levels.get('economy', 0):
        income = [{5}, {2, 3}]
    elif _credits_short_next(state, player):
        income = [{3}, {2}, {5}]
    else:
        income = [{2, 3}, {5}]
    return [*map(frozenset, income), *late]


def _needed_free_mine(state, player, action):
    """The choice's free mine goes on a planet FREE_MINE_STEPS or more steps away whose type the player does not hold."""
    choice = action['choice']
    if choice.get('tile') != FREE_MINE_TILE or not choice.get('bonus_build_coord'):
        return False
    hexes = state['board']['hexes']
    kind = lambda coord: ((hexes.get(str(coord)) or {}).get('planet') or {}).get('planet_type')
    target = kind(choice['bonus_build_coord'])
    steps = 3 if target == 'ProtoPlanet' else (_terraform_steps(state, player, target) or 0)
    return steps >= FREE_MINE_STEPS \
        and target not in {kind(s['hex']) for s in player.get('structures') or ()}


def _itars_ability_wanted(state, player, candidates, members, tiles):
    mines = [i for i in members if _needed_free_mine(state, player, candidates[i]['action'])]
    return mines or next((found for group in itars_ability_order(state, player)
                          if (found := [i for i in members if tiles[i] in group])), [])


def _nevlas_gaia_ok(state, actor):
    """nevlas_rules R5-2a (E664): the charge-4 tile under Gaia is allowed when a former can be thrown."""
    if _guide.get('taklons_rules') and state['players'][actor]['faction'] == 'Taklons':   # R5-2a, Taklons too (E671)
        import taklons_rules
        return taklons_rules.charge4_under_gaia_ok(state, actor)
    if not _guide.get('nevlas_rules') or state['players'][actor]['faction'] != 'Nevlas':
        return False
    import nevlas_rules
    return nevlas_rules.charge4_under_gaia_ok(state, actor)


def tile_prefs_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None:
        return scores
    phase = state['phase']
    player = state['players'][actor]
    if _guide.get('bescods_rules') and player['faction'] == 'Bescods':      # bescods_rules orders the tiles (E653)
        return scores
    if _guide.get('ambas_rules') and player['faction'] == 'Ambas':          # ambas_rules orders the tiles (E667)
        return scores
    prefs = TILE_PREFS.get(player['faction'])
    if prefs and _guide.get('geodens_rules') and player['faction'] == 'Geodens':   # R5-2 tile 9 late from round 6 (E673)
        import geodens_rules
        prefs = {**prefs, 'late_from': geodens_rules.TILE_LATE_FROM}
    terrans = _guide.get('terrans_rules') and player['faction'] == 'Terrans'
    if terrans:                                                              # R5-1 tile 10 over 9 (E672)
        import terrans_rules
        prefs = terrans_rules.TILE_PREFS
    if prefs and _guide.get('ivits_rules') and player['faction'] == 'Ivits':        # R2-4/R2-5/R5-10 (E674)
        import ivits_rules
        prefs = ivits_rules.TILE_PREFS
    firaks = _guide.get('firaks_rules') and player['faction'] == 'Firaks'
    if firaks:                                                                       # R5-1 tiles 2, 5, 10, 3 avoided (E675)
        import firaks_rules
        prefs = firaks_rules.TILE_PREFS
    if 'ActionPhase' not in phase and not ('GaiaDecisionPending' in phase and prefs is not None
                                           and prefs.get('only') == 'ability'):
        return scores
    if prefs is None or not (terrans or firaks or _part(player, 'tile_prefs')):
        return scores
    prefer, avoid = prefs['prefer'], prefs['avoid']
    if prefs.get('late_from') and state['round'] >= prefs['late_from']:
        prefer = prefs['late_prefer']
    # A tile the guide wants only off the Gaia column (Taklons K2): there it is avoided and the next preference leads.
    slots = (state.get('research_board') or {}).get('tech_tile_slots') or ()
    on_gaia = slots[GAIA_SLOT] if len(slots) > GAIA_SLOT else None
    if on_gaia is not None and on_gaia in prefs.get('not_under_gaia', ()) and not _nevlas_gaia_ok(state, actor):
        prefer = tuple(t for t in prefer if t != on_gaia)
        avoid = (*avoid, on_gaia)
    if _guide.get('lantids_rules') and player['faction'] == 'Lantids':      # R5-3b charge-4 tile by condition (E670)
        import lantids_rules
        avoid = lantids_rules.tile_avoid(state, player, avoid)
    candidates = snapshot['candidates']
    groups, tiles = {}, {}
    for i, c in enumerate(candidates):
        found = None if blocked(scores[i]) else _tile_choice(c['action'], prefs.get('only'))
        if found is None:
            continue
        key, tiles[i] = found
        groups.setdefault(key, []).append(i)
    lifted = list(scores)
    tile = tiles.get
    for members in groups.values():
        if len({tile(i) for i in members}) < 2:
            continue
        top = max(members, key=lambda i: lifted[i][0])
        if prefs.get('only') == 'ability':
            wanted = _itars_ability_wanted(state, player, candidates, members, tiles)
        else:
            wanted = next(([i for i in members if tile(i) == t] for t in prefer if any(tile(i) == t for i in members)), [])
        if wanted and top not in wanted:
            _swap(lifted, list(lifted), max(wanted, key=lambda i: lifted[i][0]), top,
                  f'{player["faction"]} guide tile {tile(wanted[0])} (tile_prefs)')
            continue
        if tile(top) in avoid:
            allowed = [i for i in members if tile(i) not in avoid]
            if allowed:
                _swap(lifted, list(lifted), max(allowed, key=lambda i: lifted[i][0]), top,
                      f'{player["faction"]} avoids tile {tile(top)} (tile_prefs)')
    return lifted if lifted != scores else scores


def booster_gaia_tile_scores(env, snapshot, scores):
    """known-bad 24 (lab 112b pair-002, Lantids): the instant-Gaia booster (5) was taken on the premise that a good tile
    under the Gaia column gives Gaia 1 in round 1, then the tile rules took another tile and the booster went unused.
    While that booster is held with Gaia 0, the Gaia-column tile leads the standard tile choices (order only)."""
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if not _part(player, 'mj01') or player.get('booster') != INSTANT_GAIA_BOOSTER:
        return scores
    if (player.get('research_tracks') or {}).get('gaia', 0) != 0:
        return scores
    slots = (state.get('research_board') or {}).get('tech_tile_slots') or ()
    if len(slots) <= GAIA_SLOT or slots[GAIA_SLOT] not in _good_gaia_tiles(TILE_PREFS.get(player['faction'], {})):
        return scores
    gaia_tile = slots[GAIA_SLOT]
    groups, tiles = {}, {}
    for i, c in enumerate(snapshot['candidates']):
        found = None if blocked(scores[i]) else _tile_choice(c['action'])
        if found is None:
            continue
        key, tiles[i] = found
        groups.setdefault(key, []).append(i)
    lifted = list(scores)
    for members in groups.values():
        if len({tiles[i] for i in members}) < 2:
            continue
        top = max(members, key=lambda i: lifted[i][0])
        wanted = [i for i in members if tiles[i] == gaia_tile]
        if wanted and tiles[top] != gaia_tile:
            _swap(lifted, list(lifted), max(wanted, key=lambda i: lifted[i][0]), top,
                  f'{player["faction"]} Gaia-column tile {gaia_tile} for the held instant-Gaia booster (booster_gaia_tile)')
    return lifted if lifted != scores else scores


# niche_tracks: a track the others leave alone (user 2026-10-20 "하드쉬나 제노스 자료중에 남들이 안가는 테크 가라는
# 내용"). HadschHallas (B19-03 "남들이 안 가는 테크(가이아·테라포밍·QIC 액션)를 찾음"): once Economy 2 or Navigation 2
# is reached, among the research moves the one on Gaia, Terraforming or AI with the lowest sum of the
# opponents' levels leads. Xenos (B15-02 "가이아 특화 종족이 없으면 가이아 트랙을 가장 추천 … 항해 1+가이아 2"): with
# no Gaia faction among the opponents (Terrans, Itars, BalTaks, Gleens — bot's reading, not in the guide),
# the Gaia advance leads the research moves in rounds 1-3 until Gaia 2. Order only.
NICHE_TRACKS = {'HadschHallas': ('GaiaProject', 'Terraforming', 'ArtificialIntelligence')}
GAIA_FACTIONS = frozenset({'Terrans', 'Itars', 'BalTaks', 'Gleens'})
XENOS_GAIA_LEVEL = 2
XENOS_GAIA_LAST_ROUND = 3


def _xenos_gaia_lead(state, actor, others):
    if _guide.get('xenos_rules'):        # R4-8/R4-9: Ivits not Gleens, no opponent at Gaia 1+, Transdim near (E669)
        import xenos_rules
        return xenos_rules.gaia_lead(state, actor)
    return not any(p['faction'] in GAIA_FACTIONS for p in others)


def niche_tracks_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if not _part(player, 'niche_tracks'):
        return scores
    candidates = snapshot['candidates']
    research = [i for i, c in enumerate(candidates)
                if c['action'].get('type') == 'ResearchAdvance' and not blocked(scores[i])]
    if len(research) < 2:
        return scores
    levels = player['research_tracks']
    others = [p for i, p in enumerate(state['players']) if i != actor]
    lead, why = [], ''
    if player['faction'] == 'HadschHallas' and (levels['economy'] >= 2 or levels['navigation'] >= 2):
        niche_set = NICHE_TRACKS['HadschHallas']
        if _guide.get('hadschhallas_rules'):                       # R4-3: Gaia only under its condition (E660)
            import hadschhallas_rules
            niche_set = hadschhallas_rules.niche_tracks(player)
        niche = [i for i in research if candidates[i]['action'].get('track') in niche_set]
        if niche:
            crowd = lambda i: sum(p['research_tracks'][TRACK_KEYS[candidates[i]['action']['track']]] for p in others)
            least = min(crowd(i) for i in niche)
            lead, why = [i for i in niche if crowd(i) == least], 'HadschHallas track the others leave (niche_tracks)'
    elif (player['faction'] == 'Xenos' and state['round'] <= XENOS_GAIA_LAST_ROUND
          and levels['gaia'] < XENOS_GAIA_LEVEL and _xenos_gaia_lead(state, actor, others)):
        lead = [i for i in research if candidates[i]['action'].get('track') == 'GaiaProject']
        why = 'Xenos Gaia with no Gaia faction in the game (niche_tracks)'
    if not lead:
        return scores
    best = max(research, key=lambda i: scores[i][0])
    if best in lead:
        return scores
    lifted = list(scores)
    _swap(lifted, list(scores), max(lead, key=lambda i: scores[i][0]), best, why)
    return lifted


def guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide(seed, **kwargs):
    """Teacher factory: ..._ships_byfaction plus GUIDE_FACTION_PARTS — track_steps, track_caps and
    building_limits from the faction guides, and track_set for the Lost Fleet factions (user 2026-10-19
    "반영 안된거부터 처리해야지"). track_steps runs after track_set, so a round target wins over the priority.
    form_tokens is on here since 2026-12-03 (user 「켜」, E477), opening_needs too (user 「2번 왜 안켜?」, E488)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction(seed, **kwargs)
    _guide['faction_guide'] = True
    _guide['opening_needs'] = True
    _wrap_rank('_track_steps', track_steps_scores)
    _wrap_rank('_building_limits', building_limits_scores)
    _wrap_rank('_gaia4_first', gaia4_first_scores)
    _wrap_rank('_track_first', track_first_scores)
    _guide['form_tokens'] = True
    _wrap_rank('_form_tokens', form_tokens_scores)
    install_opening_only()
    install_fixed_academy()
    _wrap_rank('_tile_prefs', tile_prefs_scores)
    _wrap_rank('_niche_tracks', niche_tracks_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide_weak(seed, **kwargs):
    """Teacher factory: ..._ships_byfaction_guide plus WEAK_FACTION_PARTS — the round-1 openings of
    HadschHallas, Itars and Firaks and HadschHallas' no institute before round 3 (088's lowest charges)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide(seed, **kwargs)
    _guide['weak_factions'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide_src(seed, **kwargs):
    """Teacher factory: ..._ships_byfaction_guide plus SOURCE_FACTION_PARTS — the openings, PG track orders and
    institute due rounds resolved in research/strategy/conflicts/ for Ambas, Bescods, Gleens, Nevlas, Lantids,
    Ivits, Firaks and Itars."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide(seed, **kwargs)
    _guide['source_parts'] = True
    _wrap_rank('_building_due', building_due_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide_srctracks(seed, **kwargs):
    """Teacher factory: ..._ships_byfaction_guide plus the track_steps_src entries of SOURCE_FACTION_PARTS only
    (Nevlas Science 3, Lantids Economy 2, Ivits Science 2 in round 1) — 093's opening lists and building_due
    left off, so the PG track order is measured alone (E59 (ㄱ))."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide(seed, **kwargs)
    _guide['source_tracks'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide_res(seed, **kwargs):
    """Teacher factory: ..._ships_byfaction_guide_src plus RESOLVED_FACTION_PARTS — the conflicts re-judged by the
    user's source priority: Terrans, Taklons and Darkanians opening order (opening_res), Nevlas and Ivits Economy
    or Science first by condition (science_when)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide_src(seed, **kwargs)
    _guide['resolved_parts'] = True
    # Third batch: Itars academy kind, HadschHallas token parts. fed_remember_scores last so replay_first_goal sees
    # the final ranking.
    _wrap_rank('_academy_kind', academy_kind_scores)
    _wrap_rank('_fed_token', fed_token_scores)
    install_replay_first()
    _wrap_rank('_fed_remember', fed_remember_scores)
    return teacher


# ── federations (user 2026-10-19 "연방을 왜 먹지 않지? … 파워 토큰을 너무 많이 쓰는거 아냐?", "그렇게 해") ──────
# 084 (tools/federation_chances.py): a federation was legal 3-8 times a seat-game but 0.7-2.0 were formed,
# 28 passes with one legal (5 in round 6); in the replay of pair-001/game-0-A23 step 241 every federation
# scored -16 in the one-step ranking against Pass 0 and none reached the 4 compared plans. And the cheapest
# legal federation usually needed 6-11 satellites, formed ones 3.4-5.9 — the buildings are spread. Guides:
# 0-2 satellites with adjacent buildings (B15-01, B13-04, PG15-T12), at least 3 federations (C001).
#
# fed_compare: when a federation is legal, the best-ranked one (fewest satellites on a tie) is compared
# first after the current choice, so the rollout to the horizon — not the one-step preview — judges it.
# Order and scope only. fed_cluster: in rounds 1-5, each legal mine is scored by how it changes the
# satellites needed to link all our buildings outside a federation (_link_costs: 0 = adjacent, 1 = one
# satellite, negative = it bridges two groups, user 2026-10-20 "원래 3칸 돌아가야 했던 건물이 … 더 적은
# 칸으로 줄어드는 경우"); when the best mine changes it more than the best-linking mine (and that one adds at
# most one satellite), the two swap scores. Order only. (084 step 129: the teacher built at distance 3
# while 0,-4 joined with one satellite.)
FED_CLUSTER_LAST_ROUND = 5
FED_CLUSTER_MAX_DELTA = 1   # a mine "links" when it adds at most one satellite to linking our buildings
_fed_scores = {}   # id(snapshot) -> its root ranking, for goals_for (the last one only)


def _hex_distance(a, b):
    (q1, r1), (q2, r2) = (tuple(int(x) for x in str(c).split(',')) for c in (a, b))
    return (abs(q1-q2) + abs(r1-r2) + abs(q1+r1-q2-r2)) // 2


def _hex_neighbors(coord):
    q, r = (int(x) for x in str(coord).split(','))
    return [f'{q+dq},{r+dr}' for dq, dr in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1))]


def fed_remember_scores(env, snapshot, scores):
    _fed_scores.clear()
    _fed_scores[id(snapshot)] = scores
    return scores


def fed_compare_goal(snapshot, part=True):
    """Goal comparing the best legal federation, or None (no federation, part off, no ranking).
    part=False (plan_menu): no part check."""
    from current_actions.conservation import blocked
    from four_factions.preparation import Goal
    actor = snapshot.get('player')
    if actor is None or (part and not _part(snapshot['state']['players'][actor], 'fed_compare')):
        return None
    scores = _fed_scores.get(id(snapshot))
    if scores is None or len(scores) != len(snapshot['candidates']):
        return None
    feds = [i for i, c in enumerate(snapshot['candidates'])
            if c['action'].get('type') == 'FormFederation' and not blocked(scores[i])]
    if not feds:
        return None
    best = max(feds, key=lambda i: (scores[i][0], -len(snapshot['candidates'][i]['action'].get('satellite_hexes', []))))
    # Family 'root': not remembered as a multi-step plan (preparation.search keeps other families).
    return Goal(f'federation-{best}', 'root', first=best)


def install_fed_compare():
    import four_factions.preparation as p
    if getattr(p.goals_for, '_fed_compare', False):
        return
    inner = p.goals_for

    def goals_for(snapshot, **kwargs):
        goals = inner(snapshot, **kwargs)
        goal = fed_compare_goal(snapshot)
        return [goal, *goals] if goal is not None else goals
    goals_for._fed_compare = True
    goals_for.__wrapped__ = inner
    p.goals_for = goals_for


def fed_cluster_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or state['round'] > FED_CLUSTER_LAST_ROUND:
        return scores
    player = state['players'][actor]
    if not _part(player, 'fed_cluster'):
        return scores
    # Federation rules (rulebook p.14; engine validate_federation / apply_build): a mine next to one of
    # our federations joins it, and a new federation may not touch an existing one. So a hex next to a
    # federation (satellites included) is no seed for a new one, neither as a mine nor as a neighbour.
    federated = {str(h) for h in player.get('federated_hexes', [])}
    touching = federated | {n for h in federated for n in _hex_neighbors(h)}
    own = [str(s['hex']) for s in player['structures'] if str(s['hex']) not in touching]
    if not own:
        return scores
    candidates = snapshot['candidates']
    builds = [i for i, c in enumerate(candidates)
              if c['action'].get('type') == 'Build' and c['action'].get('coord') is not None and not blocked(scores[i])]
    if len(builds) < 2:
        return scores
    link = _link_costs(state, own, touching)
    delta = {i: link(str(candidates[i]['action']['coord'])) for i in builds}
    best = max(builds, key=lambda i: scores[i][0])
    lead = min(delta.values())
    # A mine that joins with at most one satellite or shortens the links counts; farther does not.
    if lead > FED_CLUSTER_MAX_DELTA or delta[best] <= lead:
        return scores
    near = [i for i in builds if delta[i] == lead]
    lifted = list(scores)
    _swap(lifted, list(scores), max(near, key=lambda i: scores[i][0]), best,
          f'mine that links our buildings for a federation, satellites {lead:+d} (fed_cluster)')
    return lifted


# fed_plan (user 2026-11-27, funded-goal-plan-design.md 9): the federation is planned before its buildings stand.
# A group of adjacent buildings outside our federations with power FED_PLAN_START..6 gets plans that reach 7 power
# (rulebook p.14; one action adds at most +1): the nearest free planets as mines (distance 1 = no satellite,
# 2 = one), mine -> trading station while the set holds at most FED_PLAN_TWO_POWER two-power buildings, a trading
# station -> institute. Each plan is an 'ordered' goal named federation-plan-* (the plan menu files it under the
# federation family; a won plan is remembered by preparation.search and dropped when a step stops being viable).
# Exception (user): one TSx3 + mine federation per game, offered only when no default plan exists. Upgrade vs mine
# order is left to the search (one plan per shape). Rounds 1-5, action phase.
# Usable land (user 2026-11-27): Gaia planets, home type, 1-step terraform; plus planets where an Eclipse or a former
# is to be thrown (user 2026-11-27 「이클립스 혹은 포머를 던질 예정」): Asteroid with a former left or the Eclipse
# explored/fitted; Transdim (user 2026-11-27 「포머가 이미 있거나 이번 라운드 포머를 얻을 계획이 있는 종족만」) with a
# former left, or when this decision's menu offers a Gaia research to a former level (FORMER_LEVELS) and the knowledge
# held now pays it (FED_PLAN_RESEARCH_KNOWLEDGE, so within this round) — see _fed_plan_gaia_planned.
FED_PLAN_RESEARCH_KNOWLEDGE = 4     # rulebook: a research step costs 4 knowledge
FED_PLAN_START = 3
FED_GROUP2_START = 4                # fed_group2 (user 2026-11-28): distance-2 groups, a plan starts at power 4
FED_PLAN_POWER = 7
FED_PLAN_MAX_BUILDINGS = 5  # owner 2026-12-16, E773: at most 5 buildings in a federation (owner_bans.FED_BUILDINGS_MAX)
FED_PLAN_TWO_POWER = 2
FED_PLAN_LAST_ROUND = 5
FED_PLAN_MAX_STEPS = 1
GOOD_TERRAFORM_ORE = 3              # good_by_cost: one terraform step at the base price (rulebook p.22)


def _fed_plan_gaia_planned(player, goals):
    """A former is planned this round: among `goals` (this decision's menu) a Gaia research to a former level, or an
    ordered plan whose first pending step is one, and the knowledge held now pays one research step."""
    if player.get('resources', {}).get('knowledge', 0) < FED_PLAN_RESEARCH_KNOWLEDGE:
        return False
    level = player.get('research_tracks', {}).get('gaia', 0)
    for goal in goals:
        step = goal.steps[0] if getattr(goal, 'family', None) == 'ordered' and goal.steps else goal
        if (getattr(step, 'family', None) == 'research' and step.target == 'GaiaProject'
                and step.level in FORMER_LEVELS and step.level == level + 1):
            return True
    return False


def _fed_plan_usable(state, player, planet, gaia_planned=False):
    """Usable land (user 2026-11-27): a Gaia planet; Transdim with a former left or a former planned this round
    (`gaia_planned`); Asteroid with a former left or the Eclipse planned; else a ring planet at most
    FED_PLAN_MAX_STEPS terraform steps away."""
    kind = planet['planet_type']
    if kind == 'Gaia':
        return True
    if kind in ('Transdim', 'Asteroid'):
        if _formers_free(player):       # owner 2026-12-16, E749: formers deployed or in the Gaia area do not count
            return True
        if kind == 'Transdim':
            return gaia_planned
        return ECLIPSE_SHIP in (player.get('explored_ships') or ()) or _ship_fit(state, player)[0] == 'Eclipse'
    steps = _terraform_steps(state, player, planet['planet_type'])
    if steps is not None and _guide.get('good_by_cost'):
        # good_by_cost (user 2026-11-28 「2부터 풀어도 되는데, 많아야 테라포밍 1개? 그냥 하나로 할까? … 3레벨 올리는 종족이
        # 있을 수도」): the limit is the terraform ore, at most one base step (3 ore) — levels 0-2 keep one step,
        # level 3+ (1 ore a step, rulebook p.22) opens up to three.
        from economy.teacher import ORE_PER_STEP
        return steps*ORE_PER_STEP[player['research_tracks'].get('terraforming', 0)] <= GOOD_TERRAFORM_ORE
    return steps is not None and steps <= FED_PLAN_MAX_STEPS


def _fed_plan_groups(state, player, touching):
    """Groups (lists of structures) of adjacent buildings outside our federations and their neighbourhood."""
    free = [s for s in _fed_buildings(state, player) if str(s['hex']) not in touching and _structure_power(s)]
    link = 2 if _guide.get('fed_group2') else 1     # fed_group2: buildings within distance 2 share a group
    groups, seen = [], set()
    for i in range(len(free)):
        if i in seen:
            continue
        group, todo = [], [i]
        seen.add(i)
        while todo:
            j = todo.pop()
            group.append(free[j])
            for k in range(len(free)):
                if k not in seen and _hex_distance(free[j]['hex'], free[k]['hex']) <= link:
                    seen.add(k)
                    todo.append(k)
        groups.append(group)
    return groups


def _fed_group_gaps(group):
    """Satellites needed to join a group inside itself: its distance-1 connected components minus 1 (each distance-2
    gap takes one satellite; fed_group2)."""
    seen, parts = set(), 0
    for i in range(len(group)):
        if i in seen:
            continue
        parts += 1
        seen.add(i)
        todo = [i]
        while todo:
            j = todo.pop()
            for k in range(len(group)):
                if k not in seen and _hex_distance(group[j]['hex'], group[k]['hex']) == 1:
                    seen.add(k)
                    todo.append(k)
    return max(0, parts - 1)


def fed_plan_goals(snapshot, menu=()):
    """federation-plan-* goals for the strongest group with power FED_PLAN_START..6 (empty when none). `menu`: this
    decision's other goals, read only for a Gaia research that brings a former this round (_fed_plan_gaia_planned)."""
    from itertools import product
    from four_factions.preparation import Goal
    from strategy_teacher import kind
    state, actor = snapshot['state'], snapshot.get('player')
    if (actor is None or not isinstance(state.get('phase'), dict) or 'ActionPhase' not in state['phase']
            or state['round'] > FED_PLAN_LAST_ROUND):
        return []
    player = state['players'][actor]
    if not _part(player, 'fed_plan'):
        return []
    federated = {str(h) for h in player.get('federated_hexes', [])}
    touching = federated | {n for h in federated for n in _hex_neighbors(h)}
    gray = lambda coord: _gray_bonus(state, player, coord)      # fed_engine_power: +1 on it; 0 for everyone but Bescods
    groups = [(sum(_structure_power(s)+gray(s['hex']) for s in g), g) for g in _fed_plan_groups(state, player, touching)]
    group2 = bool(_guide.get('fed_group2'))
    start = FED_GROUP2_START if group2 else FED_PLAN_START
    if _guide.get('fed_by_r3') and state['round'] <= 3 and _federations_formed(player) == 0:
        # fed_by_r3 (owner 2026-12-14 「첫 연방 무조건 3라운드 이전」, E722): before the first federation in rounds 1-3 a
        # group of power FED_PLAN_START already gets plans, so the ban has a plan to hold building moves to (lab 187
        # Ambas: groups of power 3 only until R3, no plan, academy off any group, first federation R4).
        start = min(start, FED_PLAN_START)
    groups = [(p, g) for p, g in groups if start <= p < FED_PLAN_POWER]
    if not groups:
        return []
    power, group = max(groups, key=lambda pg: pg[0])
    group_gaps = _fed_group_gaps(group) if group2 else 0
    hexes = [str(s['hex']) for s in group]
    need = FED_PLAN_POWER - power
    kinds = {str(s['hex']): kind(s['kind']) for s in group}
    two = sum(_structure_power(s) == 2 for s in group)
    gaia_planned = _fed_plan_gaia_planned(player, menu)
    lost = _lost_mine(state, player)
    planets = []
    for coord, cell in state['board']['hexes'].items():
        planet = cell.get('planet')
        if (not planet or not _fed_plan_usable(state, player, planet, gaia_planned) or planet['owner'] not in (None, actor)
                or cell['structures'] or coord in touching or coord == lost):
            continue
        d = min(_hex_distance(coord, h) for h in hexes)
        if d <= 2:
            cost = _mine_cost(state, player, coord)
            planets.append((d, cost.get('ore', 0) + cost.get('qic', 0), coord))
    planets.sort()
    colonies = [Goal(f'colony@{c}', 'colony', c) for _, _, c in planets]
    mines_for = [0]     # mines_for[p]: how many of the nearest planets bring power p (a gray one brings 2)
    for n, (_, _, c) in enumerate(planets, 1):
        mines_for += [n]*(1+gray(c))
    has_institute = any(kind(s['kind']) == 'PlanetaryInstitute' for s in player['structures'])
    # Upgrade shapes of the group (one action = +1 power): mine -> station (+1), station -> institute (+1),
    # mine -> institute (+2, two actions); one institute per player. User 2026-11-27: with enough good planets
    # nearby mines alone are ideal; with only one or two the missing power comes from upgrades.
    choices = []
    for h in hexes:
        k = kinds[h]
        options_h = [(k, 0)]
        if k == 'Mine' and h != lost:       # the Lost Planet mine cannot be upgraded
            options_h.append(('TradingStation', 1))
        if k in ('Mine', 'TradingStation') and not has_institute and h != lost:
            options_h.append(('PlanetaryInstitute', 2 if k == 'Mine' else 1))
        choices.append(options_h)
    upgrades = {}   # (gain, limit) -> best upgrade tuple
    for combo in product(*choices):
        if sum(final == 'PlanetaryInstitute' for final, _ in combo) > 1:
            continue
        gain = sum(g for _, g in combo)
        if gain > need or need - gain >= len(mines_for):
            continue
        final_two = two + sum((final in ('TradingStation', 'ResearchLab')) - (_structure_power({'kind': kinds[h]}) == 2)
                              for h, (final, g) in zip(hexes, combo) if g)
        ups = tuple(Goal(f'{final}@{h}', 'upgrade', h, final) for h, (final, g) in zip(hexes, combo) if g)
        for limit in (FED_PLAN_TWO_POWER, FED_PLAN_TWO_POWER + 1):
            if final_two <= limit and (gain, limit) not in upgrades:
                upgrades[(gain, limit)] = ups

    def plans(limit, shape):
        out = []
        for (gain, lim), ups in sorted(upgrades.items()):
            if lim != limit:
                continue
            rest = mines_for[need - gain]
            if len(hexes) + len(colonies[:rest]) > FED_PLAN_MAX_BUILDINGS:
                continue
            steps = tuple(colonies[:rest]) + ups
            satellites = sum(d - 1 for d, _, _ in planets[:rest]) + group_gaps
            name = shape if shape else ('mines' if gain == 0 else f'up{gain}')
            out.append((gain, satellites, Goal(f'federation-plan-{name}', 'ordered', steps=steps,
                                               sources=('user-2026-11-27',))))
            # 'ordered' plays only the first pending step, so the upgrade-first order is its own plan (debate 1/1).
            if ups and rest:
                out.append((gain, satellites, Goal(f'federation-plan-{name}-upfirst', 'ordered',
                                                   steps=ups + tuple(colonies[:rest]), sources=('user-2026-11-27',))))
        return out

    options = plans(FED_PLAN_TWO_POWER, None)
    if not options and not _fed_plan_exception_used(player):
        options = plans(FED_PLAN_TWO_POWER + 1, 'ts3')[:1]
    # Fewest upgrades first (mines ideal), then fewest satellites.
    return [g for _, _, g in sorted(options, key=lambda o: o[:2])]


def _fed_plan_exception_used(player):
    """Proxy: three trading stations already inside our federations = the TSx3 + mine federation was made."""
    from strategy_teacher import kind
    federated = {str(h) for h in player.get('federated_hexes', [])}
    return sum(kind(s['kind']) == 'TradingStation' and str(s['hex']) in federated
               for s in player['structures']) >= 3


def _link_costs(state, own, touching):
    """Function coord -> change in the satellites needed to link all our free buildings if a mine
    stands on coord (negative: it bridges two groups; 9: it cannot be linked or touches a federation).

    Facts only (rulebook p.14, engine validate_satellite_hex): our free buildings are 0-cost nodes,
    adjacent ones form one group; an empty space (no planet, building or spaceship tile, not next to
    one of our federations) takes a satellite (cost 1); anything else blocks. The cost of linking the
    groups is a minimum spanning tree over group-to-group shortest paths (0-1 BFS)."""
    hexes = state['board']['hexes']
    ship_tiles = {str(c) for c in (state['board'].get('spaceship_tiles') or {}).values()}
    seeds = set(own)

    def satellite_room(coord):
        cell = hexes.get(coord)
        return (cell is not None and not cell.get('planet') and not cell.get('structures')
                and coord not in ship_tiles and coord not in touching)

    groups = []
    for h in own:
        if any(h in g for g in groups):
            continue
        group, stack = {h}, [h]
        while stack:
            for n in _hex_neighbors(stack.pop()):
                if n in seeds and n not in group:
                    group.add(n)
                    stack.append(n)
        groups.append(group)

    def bfs(sources):
        from collections import deque
        dist = {h: 0 for h in sources}
        queue = deque(sources)
        while queue:
            h = queue.popleft()
            for n in _hex_neighbors(h):
                step = 0 if n in seeds else 1 if satellite_room(n) else None
                if step is None or dist.get(n, 99) <= dist[h] + step:
                    continue
                dist[n] = dist[h] + step
                (queue.appendleft if step == 0 else queue.append)(n)
        return dist
    reach = [bfs(g) for g in groups]
    pair = {(a, b): min((reach[a].get(h, 99) for h in groups[b]), default=99)
            for a in range(len(groups)) for b in range(len(groups)) if a < b}

    def tree(nodes, cost):
        """Minimum spanning forest weight over `nodes` with edge costs `cost(a, b)` (99 = no link)."""
        parent = {n: n for n in nodes}

        def root(n):
            while parent[n] != n:
                parent[n] = parent[parent[n]]
                n = parent[n]
            return n
        total = 0
        edges = [(cost(a, b), a, b) for a in nodes for b in nodes if str(a) < str(b)]
        for c, a, b in sorted(edges, key=lambda e: (e[0], str(e[1]), str(e[2]))):
            if c >= 99:
                break
            ra, rb = root(a), root(b)
            if ra != rb:
                parent[ra] = rb
                total += c
        return total
    base = tree(range(len(groups)), lambda a, b: pair[(min(a, b), max(a, b))])

    def change(coord):
        if coord in touching:
            return 9
        # The mine is a 0-cost node; its link to a group is the cheapest neighbour of it.
        to_group = [min(((reach[k].get(n, 99) if n in seeds or satellite_room(n) else 99)
                         for n in _hex_neighbors(coord)), default=99) for k in range(len(groups))]
        if min(to_group, default=99) >= 99:
            return 9
        nodes = [*range(len(groups)), 'mine']

        def cost(a, b):
            if 'mine' in (a, b):
                return to_group[b if a == 'mine' else a]
            return pair[(min(a, b), max(a, b))]
        return tree(nodes, cost) - base
    return change


FED_PARTS = frozenset({'fed_compare', 'fed_cluster'})


# ── green tokens and track races (user 2026-10-20 "잘 풀리면 다 쓰는거고 누가 5단계를 뺏었고 … 못 돌린거지",
# "트랙 경쟁과 관련된 부품이 존재하나?", "내가 상대방에게 밀리는 것을 미리 인지하면 그걸 먹기 위해 하는 수들을 다른 곳에
# 투자할 수 잇지 않았을까?", "그렇게 해") ────────────────────────────────────────────────────────────
# 060–084: 0.45 green tokens a seat stayed unflipped, 0.40 of them while a free level 5 or an Advanced tile
# above a level-4+ track remained (endgame_tech_counts 'missed'). No part looked at the race.
# token_compare: with a green token, the best legal move that flips it (a level-5 advance, an upgrade
#   taking an Advanced tile) is compared first, judged by the rollout. Scope only.
# track_race: when an opponent is also at level 4 on a track with a green token, our level-5 advance there
#   leads the research moves, and among one upgrade's tile choices the Advanced tile above that track leads.
#   Order only.
# race_prune: a research goal to level 5 or an Advanced-tile goal on a track already lost — level 5 taken,
#   or an opponent at 4 with a green token while we are at 3 or below — leaves the compared goals, so the
#   comparisons go elsewhere. Scope only.
TOKEN_PARTS = frozenset({'token_compare', 'track_race', 'race_prune'})


def _green(player):
    return bool(player.get('federation_tokens'))


LEVEL5_KNOWLEDGE = 4                       # rulebook research cost
SCIENCE_INCOME = (0, 1, 2, 3, 4, 0)        # knowledge a round by Science level (rulebook p.22)
UPGRADE_TO_TECH = (('TradingStation', 3, 5), ('ResearchLab', 6, 6))   # -> lab / academy (ore, credits)
TWILIGHT = 0                 # ship id in explored_ships (engine spaceship_id_to_ship_id)
TWILIGHT_LAB_ORE = 2         # engine TWILIGHT_RESEARCH_LAB_ORE_COST
ITARS_TILE_TOKENS = 4        # Itars institute: 4 Gaia-area tokens for a tech tile


def _rival_ready(player, path):
    """Whether a rival can pay the step soon (user 2026-10-20 "상대방의 자원도 카운팅해야하지 않을까? 아니면
    앞으로 자원을 먹을 수 있는지"): 'level5' — 4 knowledge now or after the next Science income;
    'advanced' — a lab or academy upgrade it can pay now (a tile comes with the upgrade)."""
    res = player.get('resources') or {}
    if path == 'level5':
        knowledge = res.get('knowledge', 0)
        return knowledge + SCIENCE_INCOME[player['research_tracks'].get('science', 0)] >= LEVEL5_KNOWLEDGE
    # Every way an Advanced tile comes (engine valid_tech_tile_choices callers; user 2026-10-20 "고급 기술의 경로는
    # 건물 건설만 있는 것이 아니야"): a lab or academy upgrade, Twilight's free lab (2 ore, a trading station,
    # Twilight explored), the Itars' Gaia-phase tile (institute + 4 tokens in the Gaia area), the Space Giants'
    # institute tile (once). Rebellion's tile action and the federation tile token give Standard tiles only.
    kinds = {s['kind'] for s in player.get('structures', []) if isinstance(s.get('kind'), str)}
    ore, credits = res.get('ore', 0), res.get('credits', 0)
    if any(kind in kinds and ore >= o and credits >= c for kind, o, c in UPGRADE_TO_TECH):
        return True
    if 'TradingStation' in kinds and TWILIGHT in player.get('explored_ships', []) and ore >= TWILIGHT_LAB_ORE:
        return True
    faction = player.get('faction')
    gaia_area = (res.get('power') or {}).get('gaia_forming', 0)
    if faction == 'Itars' and 'PlanetaryInstitute' in kinds and gaia_area >= ITARS_TILE_TOKENS:
        return True
    if faction == 'SpaceGiants' and not player.get('pi_ability_used'):
        return 'PlanetaryInstitute' in kinds or ('TradingStation' in kinds and ore >= 4 and credits >= 6)
    return False


def _race(state, actor, track, path='level5'):
    """'lost', 'contested' or None for our level 5 (path 'level5') or the Advanced tile (path 'advanced')
    on `track` (TRACK_KEYS name). A rival counts when it is at level 4+, holds a green token and can pay
    the step soon; level 5 already taken is lost for both paths' level-5 goals."""
    key = TRACK_KEYS[track]
    me = state['players'][actor]
    others = [p for i, p in enumerate(state['players']) if i != actor]
    if path == 'level5' and any(p['research_tracks'][key] >= 5 for p in others):
        return 'lost'
    rivals = [p for p in others if p['research_tracks'][key] >= 4 and _green(p) and _rival_ready(p, path)]
    if not rivals:
        return None
    return 'lost' if me['research_tracks'][key] <= 3 else 'contested'


# Economy and Science level 5 replace the level-4 income with a one-time gain (rulebook p.22): Economy
# 3 ore 6 credits charge 6 against 2 ore 4 credits charge 4 a round (1.5 rounds), Science 9 knowledge
# against 4 a round (2.25 rounds). The step pays only when no more income phases are left than that:
# Economy from round 5, Science from round 4 (user 2026-10-20 "경제나 과학 5단계 올라가면 기존 수입을 못받는데").
LEVEL5_INCOME_ROUNDS = {'Economy': 1.5, 'Science': 2.25}
LAST_ROUND = 6


def _level5_pays(state, track):
    rounds = LEVEL5_INCOME_ROUNDS.get(track)
    return rounds is None or LAST_ROUND - state['round'] <= rounds


def _flips_token(state, actor, action):
    if action.get('type') == 'ResearchAdvance':
        key = TRACK_KEYS.get(action.get('track'))
        return (key is not None and state['players'][actor]['research_tracks'][key] == 4
                and _level5_pays(state, action['track']))
    choice = action.get('tech_tile_choice') or {}
    return choice.get('kind') in ('Advanced', 'LostFleetAdvanced')


def token_compare_goal(snapshot, part=True):
    """Goal comparing the best legal token flip, or None. part=False (plan_menu): no part check."""
    from current_actions.conservation import blocked
    from four_factions.preparation import Goal
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or (part and not _part(state['players'][actor], 'token_compare')) or not _green(state['players'][actor]):
        return None
    scores = _fed_scores.get(id(snapshot))
    if scores is None or len(scores) != len(snapshot['candidates']):
        return None
    flips = [i for i, c in enumerate(snapshot['candidates'])
             if not blocked(scores[i]) and _flips_token(state, actor, c['action'])]
    if not flips:
        return None
    best = max(flips, key=lambda i: scores[i][0])
    return Goal(f'flip-{best}', 'root', first=best)


def race_prune_goals(snapshot, goals):
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not _part(state['players'][actor], 'race_prune'):
        return goals
    kept = []
    for goal in goals:
        family, target = getattr(goal, 'family', None), getattr(goal, 'target', None)
        lost = target in TRACK_KEYS and (
            (family == 'research' and goal.level >= 5 and _race(state, actor, target, 'level5') == 'lost')
            or (family == 'advanced' and _race(state, actor, target, 'advanced') == 'lost'))
        if not lost:
            kept.append(goal)
    return kept


def install_token_goals():
    import four_factions.preparation as p
    if getattr(p.goals_for, '_token_goals', False):
        return
    inner = p.goals_for

    def goals_for(snapshot, **kwargs):
        goals = race_prune_goals(snapshot, inner(snapshot, **kwargs))
        goal = token_compare_goal(snapshot)
        return [goal, *goals] if goal is not None else goals
    goals_for._token_goals = True
    for name, value in vars(inner).items():
        if name.startswith('_') and isinstance(value, bool):
            setattr(goals_for, name, value)
    goals_for.__wrapped__ = getattr(inner, '__wrapped__', inner)
    p.goals_for = goals_for


# HadschHallas federation tokens (weak-factions.md 5: PG19-S28·S29·S42, B17-S03, H04, PG01-S18; user 2026-10-20
# "넘어가"): the first federation takes the 6-credit token (engine id 5, Vp7PlusCredits6 — the institute turns
# credits into resources), and once the institute stands, replaying a token (Lost Fleet: Twilight's 3-QIC "score a
# federation token again", the base game's QIC action the sources mean) is compared first whenever it is legal —
# the rollout decides, as fed_compare does. The "ore token without an institute plan" branch (PG19-S42) is not
# modelled: the guide plans the institute for rounds 3-4. Order and scope only.
HH_FIRST_TOKEN = 5
TWILIGHT_REPLAY = 'TwilightReplayFederationToken'


def _has_federation(player):
    return bool(player.get('federation_tokens') or player.get('gray_federation_tokens'))


def fed_token_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if not _part(player, 'fed_token_credits') or _has_federation(player):
        return scores
    candidates = snapshot['candidates']
    groups = {}
    for i, c in enumerate(candidates):
        action = c['action']
        if action.get('type') == 'FormFederation' and not blocked(scores[i]):
            groups.setdefault(json.dumps([action.get('hexes'), action.get('satellite_hexes')]), []).append(i)
    lifted = list(scores)
    for members in groups.values():
        credits = [i for i in members if (candidates[i]['action'].get('token') or {}).get('kind') == HH_FIRST_TOKEN]
        if not credits or len(members) < 2:
            continue
        top = max(members, key=lambda i: scores[i][0])
        if top not in credits:
            _swap(lifted, list(scores), max(credits, key=lambda i: scores[i][0]), top,
                  f'{player["faction"]} first federation takes the 6-credit token (fed_token_credits)')
    return lifted


def replay_first_goal(snapshot):
    """Goal comparing the best legal token replay once the institute stands, or None."""
    from current_actions.conservation import blocked
    from four_factions.preparation import Goal
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None:
        return None
    player = state['players'][actor]
    lantids = _guide.get('lantids_rules') and player['faction'] == 'Lantids'
    if lantids:                                                                    # R7-8 replay whenever legal (E670)
        import lantids_rules
        lantids = lantids_rules.replay_first(player)
    if not lantids and (not _part(player, 'replay_first')
                        or not any(s['kind'] == 'PlanetaryInstitute' for s in player['structures'])):
        return None
    if _guide.get('hadschhallas_rules') and player['faction'] == 'HadschHallas':   # R7-2/R7-3 late only (E660)
        import hadschhallas_rules
        if not hadschhallas_rules.replay_allowed(state):
            return None
    scores = _fed_scores.get(id(snapshot))
    if scores is None or len(scores) != len(snapshot['candidates']):
        return None
    replays = [i for i, c in enumerate(snapshot['candidates'])
               if c['action'].get('type') == TWILIGHT_REPLAY and not blocked(scores[i])]
    if not replays:
        return None
    best = max(replays, key=lambda i: scores[i][0])
    return Goal(f'replay-{best}', 'root', first=best)


def install_replay_first():
    import four_factions.preparation as p
    if getattr(p.goals_for, '_replay_first', False):
        return
    inner = p.goals_for

    def goals_for(snapshot, **kwargs):
        goals = inner(snapshot, **kwargs)
        goal = replay_first_goal(snapshot)
        return [goal, *goals] if goal is not None else goals
    goals_for._replay_first = True
    for name, value in vars(inner).items():
        if name.startswith('_') and isinstance(value, bool):
            setattr(goals_for, name, value)
    goals_for.__wrapped__ = getattr(inner, '__wrapped__', inner)
    p.goals_for = goals_for


def track_race_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if not _part(player, 'track_race') or not _green(player):
        return scores
    candidates = snapshot['candidates']
    act = {i: c['action'] for i, c in enumerate(candidates) if not blocked(scores[i])}
    lifted = list(scores)
    research = [i for i in act if act[i].get('type') == 'ResearchAdvance']
    race5 = [i for i in research if act[i].get('track') in TRACK_KEYS
             and player['research_tracks'][TRACK_KEYS[act[i]['track']]] == 4
             and _level5_pays(state, act[i]['track'])
             and _race(state, actor, act[i]['track']) == 'contested']
    if race5 and research:
        best = max(research, key=lambda i: lifted[i][0])
        if best not in race5:
            _swap(lifted, list(lifted), max(race5, key=lambda i: lifted[i][0]), best,
                  'level 5 before a rival with a green token (track_race)')
    groups = {}
    for i in act:
        choice = act[i].get('tech_tile_choice')
        if act[i].get('type') == 'Upgrade' and isinstance(choice, dict):
            groups.setdefault(json.dumps({k: v for k, v in act[i].items() if k != 'tech_tile_choice'},
                                         sort_keys=True), []).append(i)
    for members in groups.values():
        contested = [i for i in members if act[i]['tech_tile_choice'].get('kind') == 'Advanced'
                     and act[i]['tech_tile_choice'].get('track') in TRACK_KEYS
                     and _race(state, actor, act[i]['tech_tile_choice']['track'], 'advanced') == 'contested']
        if not contested or len(members) < 2:
            continue
        top = max(members, key=lambda i: lifted[i][0])
        if top not in contested:
            _swap(lifted, list(lifted), max(contested, key=lambda i: lifted[i][0]), top,
                  'Advanced tile before a rival with a green token (track_race)')
    return lifted


def guide_r1_charge3_lf_more_vm_lf_ts_ships_tokens(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) plus token_compare, track_race and race_prune for every
    faction (above). The root ranking is kept for goals_for by fed_remember_scores, installed last."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    _guide['tokens'] = True
    _wrap_rank('_track_race', track_race_scores)
    install_token_goals()
    _wrap_rank('_fed_remember', fed_remember_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_fed(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) plus fed_compare and fed_cluster for every faction
    (above). fed_remember_scores is installed last so it keeps the final root ranking."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    _guide['fed'] = True
    _wrap_rank('_fed_cluster', fed_cluster_scores)
    install_fed_compare()
    _wrap_rank('_fed_remember', fed_remember_scores)
    return teacher


# ── ship_adjacent_mine ─────────────────────────────────────────────────────────────────
# User (2026-10-20 "함선에 들어가기 위해 qic를 썼는데 함선 바로 인접한 곳에 모행성/1테라포밍 행성이 있는 경우
# 그냥 함선 들어가나?" → "진행해"): a spaceship is explored, not colonized — later range is measured
# from the nearest colonized planet, never from the ship (expansion rulebook p.9) — so the QIC spent to
# reach a ship leaves no footprint. When a plain entry would pay range QIC and a mine on a home or
# one-step planet next to the ship tile is legal for no more QIC, the best such mine is ranked above the
# entry: from that mine the ship is in base range next turn and the QIC (or the footprint) stays.
# Order only; the comparison decides. Gaia (1 QIC), Asteroid (a former) and Transdim planets do not count.
def _ring_steps(home, planet):
    """Terraforming steps from `home` to `planet` for ring planets, None otherwise."""
    from economy.teacher import RING
    if home not in RING or planet.get('planet_type') not in RING:
        return None
    gap = abs(RING.index(home) - RING.index(planet['planet_type']))
    return min(gap, 7 - gap)


def ship_adjacent_mine_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    from economy.teacher import range_qic
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if not (_guide['ship_adjacent_mine'] or _part(player, 'ship_adjacent_mine')):
        return scores
    candidates = snapshot['candidates']
    tiles = state['board']['spaceship_tiles']
    entries = [(range_qic(state, player, tiles[c['action']['ship']]), i) for i, c in enumerate(candidates)
               if c['action'].get('type') == 'ExploreSpaceship' and c['action'].get('ship') in tiles
               and not blocked(scores[i])]
    entries = [(qic, i) for qic, i in entries if qic > 0]
    if not entries:
        return scores
    entry_qic, entry = max(entries, key=lambda pair: scores[pair[1]][0])
    ship = candidates[entry]['action']['ship']
    ship_coord = tiles[ship]
    home = _home_type(player)
    mines = []
    for i, c in enumerate(candidates):
        action = c['action']
        coord = action.get('coord')
        if action.get('type') != 'Build' or coord is None or blocked(scores[i]):
            continue
        if _value.distance(coord, ship_coord) != 1:
            continue
        planet = (state['board']['hexes'].get(coord) or {}).get('planet')
        if not planet or planet.get('is_gaia_formed'):
            continue
        steps = _ring_steps(home, planet)
        if steps is None or steps > 1 or range_qic(state, player, coord) > entry_qic:
            continue
        mines.append(i)
    if not mines:
        return scores
    best = max(mines, key=lambda i: scores[i][0])
    if scores[best][0] >= scores[entry][0]:
        return scores
    lifted = list(scores)
    if _part(player, 'mj01'):
        # E61 (ㄱ), ships_menu1_all: 095's swap handed the entry the mine's low score and pushed it out of the four
        # comparisons (explain: excluded, not reordered). Here the entry keeps its score and the mine is lifted right
        # under it, so both are compared and the rollout decides.
        lifted[best] = (scores[entry][0] - SHIP_MINE_EPSILON,
                        f'{scores[best][1]}; mine next to the {ship} tile compared with the entry (ship_adjacent_mine)',
                        *scores[best][2:])
        return lifted
    _swap(lifted, list(scores), best, entry,
          f'mine next to the {ship} tile before the entry that pays {entry_qic} QIC for range; '
          f'the ship is in base range from the mine (ship_adjacent_mine)')
    return lifted


SHIP_MINE_EPSILON = 1e-6


def guide_r1_charge3_lf_more_vm_lf_ts_ships_shipmine(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) plus ship_adjacent_mine for every faction (above)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    _guide['ship_adjacent_mine'] = True
    _wrap_rank('_ship_adjacent_mine', ship_adjacent_mine_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_endgame(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) plus endgame_prices for every faction: in round 6 the
    state value prices the stock at the final-scoring rates (see guide_potential)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    _guide['endgame_prices'] = True
    return teacher


# ── track_plans (user 2026-10-20 "트랙을 가치로 보는게 맞는데 그것 보단 현재 상황/종족/계획에 따라 고르는 모습을 보여줬으면",
# "종족별 추천 부품이랑 연계 되게끔 할래?", "구현해"; HANDOFF E36–E37) ──────────────────────────────────────────
# Why: a research level is 16 charges whatever the track (guide_value.RESEARCH_STEP), so the one-step ranking
# keeps only the step's immediate reward — AI's QIC (7 charges) beats Navigation's range, Gaia's former and
# Science's knowledge, which pay only when a later move uses them (091 p006 step 140: AI 9.33, Navigation 4.67,
# three compared plans tied at 311.88). The deployment factions have no track order at all (E36).
# What: a research step is compared as the plan it opens — Navigation: the cheapest planet the new range
# reaches; Terraforming: a planet whose ore cost drops; Gaia: a reachable transdim planet for the former;
# AI: a planet the new QIC reach; Economy / Science: the level itself (income). The faction tables are the
# input: FACTION_TRACKS orders the plans (a track off the faction's list gets a plan only when it opens a
# colony), TRACK_CAPS stops a track, an unmet TRACK_STEPS round target leads, and the conflicts' conditions
# pick the track (T2: Terrans Gaia after Navigation only with a Gaia rival at the table, else Science;
# X3 / B15-02: Xenos Gaia only without one). The first TRACK_PLANS_FIRST plans are compared right after the
# current choice (ahead of the family interleave), the rest keep their place; a plan that wins is remembered
# like any multi-step goal. The horizon stays the configured one for every plan (rounds 1–3 run to round 4
# under charge_r3): a longer horizon for the track plans alone made their values incomparable with the
# one-income plans (090 p002 step 166: 276.88 against 314.06), so a two-income horizon is a later, whole-seat
# experiment. Order and scope only — the rollout judges, no new number; the plan's moves are legal moves.
TRACK_PLANS_FIRST = 2
TRACK_PLANS_LAST_ROUND = 5
TRACK_PLAN_COLONIES = 2                  # colonies tried per track, cheapest first
QIC_BY_AI_LEVEL = (0, 1, 1, 2, 2, 4)     # QIC gained entering each AI level (rulebook p.22)
FORMER_LEVELS = (1, 3, 4)                # Gaia levels that add a Gaiaformer (rulebook p.22)


def _plan_level(track, level):
    """The level a track plan aims at: the frozen goals_for milestones (range at Navigation 2 / 4,
    income steps at Economy / Science 2 / 4 / 5, Terraforming 3 from 1-2)."""
    if track in ('navigation', 'economy', 'science'):
        return 2 if level < 2 else 4 if level < 4 else 5
    if track == 'terraforming' and level in (1, 2):
        return 3
    return level+1


def _plan_tracks(state, actor):
    """[(track key, target level)] in the order the faction's guide names them, after the conditions
    (T2, X3), the caps (TRACK_CAPS) and the round targets (TRACK_STEPS: an unmet one leads)."""
    player = state['players'][actor]
    faction = player['faction']
    levels = player['research_tracks']
    others = [p for i, p in enumerate(state['players']) if i != actor]
    gaia_rival = any(p.get('faction') in GAIA_FACTIONS for p in others)
    tracks = list(_faction_tracks(player))
    if faction == 'Terrans' and not _part(player, 'mj01'):    # T2 (conflicts/base-factions.md); mj01: MJ01-23
        tracks = ['navigation', 'gaia' if gaia_rival else 'science', 'economy']
    elif faction == 'Xenos' and _guide.get('xenos_rules'):     # R4-9 the Xenos Gaia set (E669)
        import xenos_rules
        if xenos_rules.gaia_rival(state, actor):
            tracks = [t for t in tracks if t != 'gaia']
    elif faction == 'Xenos' and gaia_rival:                    # X3 / B15-02 (niche_tracks' reading)
        tracks = [t for t in tracks if t != 'gaia']
    if _guide.get('terrans_rules') and faction == 'Terrans':                          # R4-1/R4-2/R4-6/R4-7 (E672)
        import terrans_rules
        tracks = list(terrans_rules.guide_tracks(state, player))
    if _guide.get('ivits_rules') and faction == 'Ivits':                              # R4-5/R8-3/R8-7 (E674)
        import ivits_rules
        tracks = list(ivits_rules.guide_tracks(player, state))
    if _guide.get('firaks_rules') and faction == 'Firaks':                            # R4-5 AI from round 4 (E675)
        import firaks_rules
        tracks = list(firaks_rules.guide_tracks(player, state))
    if faction == 'Taklons' and _part(player, 'mj01') and TFMARS_SHIP in (player.get('explored_ships') or ()):
        tracks.append('gaia')      # user 10-24: T F Mars forms at once, no tokens locked — Gaia 1 for the former only
    if 'gaia' not in tracks and _asteroid_gaia(state, player):
        tracks.append('gaia')
    if _guide.get('ambas_rules') and faction == 'Ambas':                              # R4-4/R10-3 (E667)
        import ambas_rules
        tracks = ambas_rules.with_gaia(state, player, tracks)
    caps = _track_caps(player, state=state)
    steps = [(t, level) for start, t, level in _track_steps_table(player)
             if start <= state['round'] and levels.get(t, 0) < level]
    if _guide.get('lantids_rules') and faction == 'Lantids':                         # R4-1/R4-3 (E670)
        import lantids_rules
        steps = lantids_rules.track_steps(state, actor)
    if _guide.get('taklons_rules') and faction == 'Taklons':                         # R3-3/R5-5 (E671)
        import taklons_rules
        steps = taklons_rules.track_steps(state, actor)
    if _guide.get('geodens_rules') and faction == 'Geodens':                         # R4-4b/R6-2b (E673)
        import geodens_rules
        steps = geodens_rules.track_steps(state, player, steps)
    if _guide.get('plan_menu'):
        steps = _menu_track_steps(state, actor, steps)
    if _guide.get('ivits_rules') and faction == 'Ivits':                             # R4-6 AI one step a round (E674)
        import ivits_rules
        steps = ivits_rules.track_steps(state, player, steps)
    plan = list(steps)
    for t in tracks:
        if levels.get(t, 0) < min(caps.get(t, 5), 5) and all(t != s for s, _ in plan):
            plan.append((t, _plan_level(t, levels.get(t, 0))))
    return plan


# Round targets that only the plan_menu track plans read (E97, user 2026-10-24 "자료 기반으로 종족별 좋은 테크트리를
# 최대한 올릴 수 있게" → "plan_menu 보충"): Geodens Terraforming 3 and Navigation 2 first after the round-1 Economy /
# Science start (faction-tracks-openings.md Geodens row, B14; "the round terraforming starts" read as round 2, the bot's
# reading). 105 rounds 1-3: Geodens Terraforming 3 / 0 steps, AI 67 / 53 (research_counts). Generation order only.
MENU_TRACK_STEPS = {'Geodens': ((2, 'terraforming', 3), (2, 'navigation', 2))}


def _menu_track_steps(state, actor, steps):
    """E86 (ㄴ): the resource conditions of two swap rules become the track plans' generation order under
    plan_menu (the swap rules themselves are untouched). science_when (Nevlas, Ivits; science_first): the
    faction's round target is the Science or the Economy entry by the tiles on the board. research_when_land
    (LAND_ROUNDS, only when no faction round target is pending): no cheap land in reach → the Navigation plan
    leads (Terraforming at Navigation 5); land in reach and none contested → the Economy plan to ECONOMY_SWEET.
    Contested land: the guide order stands. Order of generation only; the rollout judges."""
    player = state['players'][actor]
    faction, levels = player['faction'], player['research_tracks']
    if _part(player, 'science_when') and faction in SCIENCE_WHEN:
        entry = SCIENCE_WHEN[faction][0 if science_first(state, player) else 1]
        steps = [(t, level) for start, t, level in entry if start <= state['round'] and levels.get(t, 0) < level]
    if not steps and faction in MENU_TRACK_STEPS:
        steps = [(t, level) for start, t, level in MENU_TRACK_STEPS[faction]
                 if start <= state['round'] and levels.get(t, 0) < level]
        if _guide.get('geodens_rules') and faction == 'Geodens':           # R4-4a only from the institute (E673)
            import geodens_rules
            steps = geodens_rules.menu_steps(player, steps)
    if steps or state['round'] not in LAND_ROUNDS:
        return steps
    reach, contested = _land_counts(state, player)
    if reach == 0:
        lead = 'navigation' if levels.get('navigation', 0) < 5 else 'terraforming'
    elif contested == 0 and levels.get('economy', 0) < ECONOMY_SWEET:
        lead = 'economy'
    else:
        return steps
    if levels.get(lead, 0) >= 5:
        return steps
    return [(lead, _plan_level(lead, levels.get(lead, 0)))]


def _at_level(player, track, level):
    after = dict(player, research_tracks={**player['research_tracks'], track: level})
    if track == 'ai':
        gained = sum(QIC_BY_AI_LEVEL[player['research_tracks'].get('ai', 0)+1:level+1])
        after['resources'] = {**player['resources'], 'qic': player['resources'].get('qic', 0)+gained}
    return after


def _formers_free(player):
    res = player.get('resources') or {}
    return (player.get('gaiaformers_total', 0) - player.get('gaiaformers_deployed', 0)
            - player.get('gaiaformers_in_gaia_area', 0) - res.get('spent_gaia_formers', 0)) > 0


def _opened_colonies(state, player, track, level):
    """Planets the step to `level` on `track` opens, cheapest first: newly in reach (Navigation; AI's QIC),
    cheaper to terraform (Terraforming), a reachable transdim planet for a former (Gaia). Facts only."""
    from economy.teacher import RING, ORE_PER_STEP
    after = _at_level(player, track, level)
    reach = lambda p, types: {coord for coord, _, _ in _value.targets(state, p, types)}
    if track in ('navigation', 'ai'):
        opened = reach(after, RING+('Gaia',)) - reach(player, RING+('Gaia',))
        if track == 'navigation' and _guide.get('nav_good'):
            # nav_good (user 2026-11-28 「딱 사거리가 맞는 좋은 행성 + 함선만 계산해」, known-bad 34, E383): only good
            # planets the new range reaches (_fed_plan_usable: Gaia, home type, one terraform step); ships: _opened_ships.
            # Range, not held QIC (debate 1/1): needs QIC now, none after the step (as _opened_ships).
            from economy.teacher import range_qic
            rich = dict(after, resources={**after['resources'], 'qic': 99})
            opened = {c for c in reach(rich, RING+('Gaia',))
                      if range_qic(state, player, c) > 0 and range_qic(state, after, c) == 0
                      and _fed_plan_usable(state, player, state['board']['hexes'][c]['planet'])}
    elif track == 'terraforming':
        home = _home_type(player)
        now = player['research_tracks'].get('terraforming', 0)
        opened = set()
        if home in RING and ORE_PER_STEP[level] < ORE_PER_STEP[now]:
            for coord, planet, _ in _value.targets(state, player, RING):
                gap = abs(RING.index(home)-RING.index(planet['planet_type']))
                if min(gap, 7-gap):
                    opened.add(coord)
    elif track == 'gaia':
        former = level in FORMER_LEVELS or _formers_free(player)
        # mj01: the former also opens an Asteroid mine (Lost Fleet; _asteroid_gaia's reason for Gaia 1, debate 1/1).
        types = ('Transdim', 'Asteroid') if _part(player, 'mj01') else ('Transdim',)
        last = GAIA_ASTEROID_HOLD_LAST_ROUND
        if _guide.get('baltaks_rules') and player['faction'] == 'BalTaks':           # R9-2 (E666)
            import baltaks_rules
            last = baltaks_rules.asteroid_hold_last(player)
        if player['faction'] in GAIA_RIDERS and state['round'] <= last:
            types = ('Transdim',)       # gaia_asteroid_hold: a Gaia-track faction does not spend its former on an Asteroid
        opened = reach(after, types) if former else set()
    else:
        return []
    return sorted(opened, key=lambda c: (_colony_cost(state, after, c)[1], c))[:TRACK_PLAN_COLONIES]


def _opened_ships(state, player, level):
    """nav_good: Lost Fleet ships not explored yet that the Navigation step to `level` brings into range (QIC needed
    now, none after); empty without an exploration shuttle. Facts only (economy.teacher.range_qic)."""
    from economy.teacher import range_qic, SHIP_IDS
    if player.get('exploration_shuttles_available', 0) <= 0:
        return []
    after = _at_level(player, 'navigation', level)
    explored = set(player.get('explored_ships') or ())
    tiles = state['board'].get('spaceship_tiles') or {}
    return sorted(ship for ship, at in tiles.items()
                  if SHIP_IDS.get(ship) not in explored and range_qic(state, player, at) > 0
                  and range_qic(state, after, at) == 0)


def track_plan_goals(snapshot):
    """The track plans for this decision (empty: part off, not the action phase, round 6)."""
    from four_factions.preparation import Goal, viable, achieved
    state, actor = snapshot['state'], snapshot.get('player')
    phase = state.get('phase')
    if (actor is None or not isinstance(phase, dict) or 'ActionPhase' not in phase
            or state['round'] > TRACK_PLANS_LAST_ROUND):
        return []
    player = state['players'][actor]
    if not _part(player, 'track_plans'):
        return []
    levels = player['research_tracks']
    plans = []

    def add(track, level, colonies, bare):
        name = TRACK_NAMES[track]
        research = Goal(f'{name}-{level}', 'research', target=name, level=level)
        for coord in colonies:
            plans.append(Goal(f'track-plan-{name}-{level}>colony@{coord}', 'ordered',
                              steps=(research, Goal(f'colony@{coord}', 'colony', coord)), sources=('track_plans',)))
        ships = _opened_ships(state, player, level) if track == 'navigation' and _guide.get('nav_good') else []
        for ship in ships:
            plans.append(Goal(f'track-plan-{name}-{level}>explore@{ship}', 'ordered',
                              steps=(research, Goal(f'explore@{ship}', 'explore', target=ship)), sources=('track_plans',)))
        colonies = list(colonies) + ships
        if bare and not colonies:
            plans.append(Goal(f'track-plan-{name}-{level}', 'ordered', steps=(research,), sources=('track_plans',)))
    guide = _plan_tracks(state, actor)
    for track, level in guide:
        add(track, level, _opened_colonies(state, player, track, level), bare=True)
    for track in TRACK_KEYS.values():
        if levels.get(track, 0) < 5 and all(track != t for t, _ in guide):
            level = _plan_level(track, levels.get(track, 0))
            add(track, level, _opened_colonies(state, player, track, level), bare=False)
    return [p for p in plans if viable(snapshot, actor, p) and not achieved(snapshot, actor, p)]


def _is_track_plan(goal):
    return str(getattr(goal, 'name', '')).startswith('track-plan')


def _plan_track(goal):
    """The track a track plan researches, or None."""
    if not _is_track_plan(goal):
        return None
    return next((step.target for step in goal.steps if step.family == 'research'), None)


def install_track_plans():
    """goals_for: the track plans first, the bare research goals they cover dropped; interleave_families:
    the first TRACK_PLANS_FIRST plans (one per track) stay ahead of the family round-robin."""
    import four_factions.preparation as p
    inner = p.goals_for
    if not getattr(inner, '_track_plans', False):
        def goals_for(snapshot, **kwargs):
            goals = inner(snapshot, **kwargs)
            plans = track_plan_goals(snapshot)
            if not plans:
                return goals
            covered = {step.name for plan in plans for step in plan.steps if step.family == 'research'}
            return [*plans, *[g for g in goals
                              if not (getattr(g, 'family', None) == 'research' and g.name in covered)]]
        for name, value in vars(inner).items():
            if name.startswith('_') and isinstance(value, bool):
                setattr(goals_for, name, value)
        goals_for._track_plans = True
        goals_for.__wrapped__ = getattr(inner, '__wrapped__', inner)
        p.goals_for = goals_for
    inner_interleave = p.interleave_families
    if not getattr(inner_interleave, '_track_plans', False):
        def interleave_families(items, family):
            first, tracks = [], set()
            for g in items:                      # one plan per track ahead, the guide's order
                track = _plan_track(g)
                if track is not None and track not in tracks and len(first) < TRACK_PLANS_FIRST:
                    first.append(g)
                    tracks.add(track)
            return first + inner_interleave([g for g in items if g not in first], family)
        interleave_families._track_plans = True
        interleave_families.__wrapped__ = inner_interleave
        p.interleave_families = interleave_families
    install_task_dedup()


def guide_r1_charge3_lf_more_vm_lf_ts_ships_plans(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) plus track_plans for every faction (above)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    _guide['track_plans'] = True
    install_track_plans()
    return teacher


# ── round_tile_lead (user 2026-10-20 "테스트 오래 걸리는데 미리 만드는거 어때"; HANDOFF E38 round_tile_plans) ──────
# The round scoring tile pays its VP inside the rollout already (engine VP), but with four comparisons the goal
# that scores it is often never compared (091 step 140: four plans, none a colony while the tile paid mines).
# round_tile_lead moves the first ROUND_TILE_LEAD goals whose next step is what this round's tile scores
# (RoundCondition: BuildMine, BuildMineOnGaia, BuildMineOnNewPlanetType, BuildMineInNewSector,
# TerraformingStep, UpgradeTradingStation, UpgradeResearchLab, UpgradeLargeBuilding, ResearchAdvance,
# FormFederation) to the front of the goal list, so their family leads the round-robin. Facts only
# (the tile's condition against the goal's planet / building / track), order only; the rollout judges.
ROUND_TILE_LEAD = 2


def _round_condition(state):
    tiles = state.get('round_tiles') or []
    rnd = state.get('round') or 0
    if not 1 <= rnd <= len(tiles) or not isinstance(tiles[rnd-1], dict):
        return None
    return tiles[rnd-1].get('condition')


def _planet_kind(planet):
    return 'Gaia' if planet.get('is_gaia_formed') else planet.get('planet_type')


def _scores_round_tile(state, actor, goal, condition):
    """Whether `goal`'s next step is what this round's tile scores."""
    from economy.teacher import RING
    from four_factions.preparation import owned
    player = state['players'][actor]
    if getattr(goal, 'family', None) == 'ordered' and goal.steps:
        goal = goal.steps[0]
    family = getattr(goal, 'family', None)
    if condition == 'ResearchAdvance':
        return family == 'research'
    if condition == 'FormFederation':
        return family in ('federations', 'federation-race') or (
            family == 'root' and str(getattr(goal, 'name', '')).startswith('federation'))
    if condition in ('UpgradeTradingStation', 'UpgradeResearchLab', 'UpgradeLargeBuilding'):
        if family != 'upgrade':
            return False
        old = owned(player, goal.coord)
        bescods = player['faction'] == 'Bescods'
        if condition == 'UpgradeTradingStation':
            return old == 'Mine'
        if condition == 'UpgradeResearchLab':
            return old == 'TradingStation' and goal.target != 'PlanetaryInstitute' and not bescods
        return ((old == 'TradingStation' and (goal.target == 'PlanetaryInstitute' or bescods))
                or (old == 'ResearchLab' and goal.target != 'PlanetaryInstitute'))
    if family == 'expansion':
        return condition == 'BuildMine'
    if family != 'colony':
        return False
    cell = state['board']['hexes'].get(goal.coord)
    planet = cell.get('planet') if cell else None
    if not planet:
        return False
    kind = _planet_kind(planet)
    if condition == 'BuildMine':
        return True
    if condition == 'BuildMineOnGaia':
        return kind == 'Gaia'
    if condition == 'BuildMineOnNewPlanetType':
        hexes = state['board']['hexes']
        own = {_planet_kind(hexes[s['hex']]['planet']) for s in player['structures']
               if hexes.get(s['hex']) and hexes[s['hex']].get('planet')}
        return kind not in own
    if condition == 'BuildMineInNewSector':
        from integrated.features import sector_at
        return sector_at(state, goal.coord) not in {sector_at(state, s['hex']) for s in player['structures']}
    if condition == 'TerraformingStep':
        home = _home_type(player)
        if kind not in RING or home not in RING:
            return False
        gap = abs(RING.index(home)-RING.index(kind))
        return min(gap, 7-gap) > 0
    return False


def round_tile_lead_goals(snapshot, goals):
    """`goals` with the first ROUND_TILE_LEAD goals this round's tile scores moved to the front."""
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not isinstance(state.get('phase'), dict) or 'ActionPhase' not in state['phase']:
        return goals
    if not _part(state['players'][actor], 'round_tile_lead'):
        return goals
    condition = _round_condition(state)
    if condition is None:
        return goals
    lead = [g for g in goals if _scores_round_tile(state, actor, g, condition)][:ROUND_TILE_LEAD]
    if not lead:
        return goals
    return lead + [g for g in goals if g not in lead]


def install_round_tile_lead():
    import four_factions.preparation as p
    inner = p.goals_for
    if getattr(inner, '_round_tile_lead', False):
        return

    def goals_for(snapshot, **kwargs):
        return round_tile_lead_goals(snapshot, inner(snapshot, **kwargs))
    for name, value in vars(inner).items():
        if name.startswith('_') and isinstance(value, bool):
            setattr(goals_for, name, value)
    goals_for._round_tile_lead = True
    goals_for.__wrapped__ = getattr(inner, '__wrapped__', inner)
    p.goals_for = goals_for


def guide_r1_charge3_lf_more_vm_lf_ts_ships_roundtile(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) plus round_tile_lead for every faction (above)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    _guide['round_tile_lead'] = True
    install_round_tile_lead()
    return teacher


# ── plan_menu (user 2026-10-20 "plan_menu 만들어 보고"; HANDOFF E41, E45–E48) ────────────────────────────────
# One mechanism for "what the rollout compares": the plans the situation offers are gathered, the first
# MENU_FIRST of them go ahead of the family round-robin in the order the faction's row names, and the rollout
# judges (rule proposes, rollout decides — E45). Menu families:
#   'tile'       a goal whose next step is what this round's scoring tile pays (round_tile_lead's test)
#   'federation' the best legal federation now (fed_compare's root goal, no part check)
#   'token'      the best legal move flipping a green token now (token_compare's root goal)
#   'track'      the guide-track plans (track_plans: FACTION_TRACKS, TRACK_CAPS, TRACK_STEPS, T2 / X3)
#   'ability'    the faction's own multi-step plans (frozen faction_teachers/paths.py: Itars Gaia tile, Ivits
#                station, Bescods lowest-track advance, Ambas institute swap, Firaks lab cycle, Nevlas
#                knowledge, BalTaks former QIC, Gleens natural Gaia, Geodens new type, Lantids cohabit)
#   'colony' / 'upgrade' / … the frozen goals of that family (not named in a row: they keep the round-robin)
# FACTION_MENU: the order a faction's sources give the families; MENU_DEFAULT for the rest. Data rows only —
# a new source adds or edits a row (E47). The base ranking is untouched; no horizon change (E37).
MENU_FIRST = 3
MENU_DEFAULT = ('tile', 'federation', 'token', 'track', 'ability')
FACTION_MENU = {
    'Itars': ('tile', 'ability', 'federation', 'token', 'track'),     # B7-01: the institute ability "게임 최고의 능력"
    'Bescods': ('tile', 'ability', 'federation', 'token', 'track'),   # BGGO2-S14, B13-S02: the ability before the lab
    'Ivits': ('ability', 'tile', 'federation', 'token', 'track'),     # B12: station, then federation or expansion
    'Xenos': ('federation', 'tile', 'token', 'track', 'ability'),     # B15-01: federations early (2.2 a game, 084)
    'Ambas': ('tile', 'federation', 'ability', 'token', 'track'),     # B06: institute swap feeds the federation
    'Geodens': ('tile', 'ability', 'federation', 'token', 'track'),   # B14 §4: the institute's new planet types are the engine
    'Gleens': ('tile', 'ability', 'federation', 'token', 'track'),    # B05, G4: natural Gaia colonies, then 3 federations
    'Nevlas': ('tile', 'ability', 'federation', 'token', 'track'),    # B08: power → knowledge funds the research
    'Firaks': ('tile', 'ability', 'federation', 'token', 'track'),    # weak-factions.md: lab → institute → downgrade cycle
    'Lantids': ('tile', 'ability', 'federation', 'token', 'track'),   # B16, L2: cohabit colonies, 3 federations
    'BalTaks': ('tile', 'track', 'ability', 'federation', 'token'),   # B11-02, B3: Gaia 4 in round 1 before the former QIC
    'HadschHallas': ('tile', 'track', 'federation', 'token', 'ability'),  # B17-03 Economy 2 first, federation about 3R
    # Terrans, Taklons and the Lost Fleet factions: MENU_DEFAULT (T5, K3/K4: 3 federations, no ability plan).
}
_menu_front = set()      # id() of the goals plan_menu put in front, read by the interleave wrapper
_menu_slots = []         # the same goals in row order; install_plan_menu hands them to the three task lists
_menu_pool = []          # every federation / token / track / ability goal generated this decision (front or not)
_menu_dropped = []       # generated but dropped by plan_affordable (E107 funnel: generated → budget → compared → chosen)


def _menu_family(snapshot, goal):
    name = str(getattr(goal, 'name', ''))
    faction = snapshot['state']['players'][snapshot['player']]['faction']
    if name.startswith('federation-'):
        return 'federation'
    if name.startswith('flip-'):
        return 'token'
    if _is_track_plan(goal):
        return 'track'
    if name.startswith(f'{faction}-'):
        return 'ability'
    return getattr(goal, 'family', None)


# E86 (ㄱ) affordability (user 2026-10-22 "기본기를 올려서 자원 량을 늘리고 불필요한 자원 소모를 줄이면"): a multi-step
# track / ability plan whose pending steps together cost more than the resources held plus the next income is not
# generated and, when remembered from an earlier decision, is forgotten. Plans the next income can pay stay (E75:
# the Geodens institute plan is not forced into the same round). Costs are facts: funding_need for upgrades and
# research, the mine at rulebook prices (1 ore + terraforming ore, 2 credits, range QIC, 1 QIC on a Gaia planet),
# power-paid or free faction actions cost nothing here (the Ivits station's range QIC is not budgeted either).
def _mine_cost(state, player, coord):
    from economy.teacher import RING, ORE_PER_STEP, path_distance
    from four_factions.value import navigation
    planet = state['board']['hexes'][coord]['planet']
    if planet is None:
        return {}
    starts = [s['hex'] for s in player['structures']]
    qic = max(0, (path_distance(state, starts, coord)-navigation(player)+1)//2)
    kind = planet['planet_type']
    if kind == 'Asteroid':
        return {'qic': qic}
    cost = {**MINE_COST, 'qic': qic}
    if kind == 'Gaia':
        cost['qic'] += 1
    elif kind in RING:
        cost['ore'] += _terraform_steps(state, player, kind)*ORE_PER_STEP[player['research_tracks'].get('terraforming', 0)]
    elif kind == 'ProtoPlanet':     # Lost Fleet: always 3 steps for every faction
        cost['ore'] += 3*ORE_PER_STEP[player['research_tracks'].get('terraforming', 0)]
    return cost


def _plan_cost(snapshot, goal):
    """{resource: n} the pending steps of `goal` still cost together."""
    from four_factions.preparation import achieved, funding_need
    state, actor = snapshot['state'], snapshot['player']
    player = state['players'][actor]
    total = {}
    mj01 = _part(player, 'mj01')
    for step in goal.steps if goal.family == 'ordered' else (goal,):
        # mj01: an upgrade is judged on the simulated buildings (_upgrade_chain_cost: 0 when already there), not on the
        # real board — a Firaks rebuild after its downgrade is not "achieved" by the lab standing now (debate 1/1).
        if not (mj01 and step.family == 'upgrade' and step.coord) and achieved(snapshot, actor, step):
            continue
        qic_gain = 0
        if step.family == 'colony' and step.coord:
            cost = _mine_cost(state, player, step.coord)
            # The planned mine stands for the later steps (debate 1/1 11-27): the next planet's range is measured from
            # it too, and an upgrade step on it finds the mine (codex: range QIC was counted again for chained mines).
            player = {**player, 'structures': [*player['structures'], {'kind': 'Mine', 'hex': step.coord}]}
        elif step.family == 'faction-action' and mj01 and step.target == 'FiraksDowngradeResearchLab' and step.coord:
            cost = {}       # the lab goes back to a trading station (rulebook p.21 Firaks institute), so the rebuild pays again
            player = {**player, 'structures': [{**s, 'kind': 'TradingStation'} if s['hex'] == step.coord else s
                                               for s in player['structures']]}
        elif step.family == 'faction-action':
            cost = _mine_cost(state, player, step.coord) if step.target == 'Build' and step.coord else {}
        elif step.family == 'research' and step.target in TRACK_KEYS:
            track = TRACK_KEYS[step.target]
            cost = {'knowledge': 4*max(0, step.level-player['research_tracks'].get(track, 0))}
            after = _at_level(player, track, step.level)
            qic_gain = after['resources'].get('qic', 0)-player['resources'].get('qic', 0)
            player = after
        elif step.family == 'upgrade' and step.coord and _part(player, 'mj01'):
            cost, player = _upgrade_chain_cost(snapshot, player, step)
        else:
            cost = funding_need(snapshot, step)
        for key, n in cost.items():
            total[key] = total.get(key, 0) + n
        if qic_gain:
            total['qic'] = total.get('qic', 0) - qic_gain
    return total


def _upgrade_chain_cost(snapshot, player, step):
    """mj01 (codex review 10-25 ②): funding_need prices only the next upgrade (Mine → Trading Station of a 'Mine → Institute'
    plan), so the plan looked cheap. Every upgrade up to the target is summed, the building replaced step by step
    (preparation.next_upgrade, engine prices as funding_need). Returns (cost, player after)."""
    from four_factions.preparation import next_upgrade, owned, funding_need

    def reached(kind):
        if step.target in ('Science', 'Qic'):
            return isinstance(kind, dict) and 'Academy' in kind
        return kind == step.target
    total, current = {}, player
    for _ in range(3):                                   # Mine → TS → lab / institute → academy at most
        old = owned(current, step.coord)
        if old is None or reached(old) or old == 'PlanetaryInstitute' or isinstance(old, dict):
            break
        players = [current if i == snapshot['player'] else p for i, p in enumerate(snapshot['state']['players'])]
        for key, n in funding_need(dict(snapshot, state=dict(snapshot['state'], players=players)), step).items():
            total[key] = total.get(key, 0) + n
        new = next_upgrade(current, step)
        current = {**current, 'structures': [{**s, 'kind': new} if s['hex'] == step.coord else s
                                             for s in current['structures']]}
    return total, current


def _plan_budget(state, player):
    """Resources held plus the next income (the booster's only once the seat has passed, as colony_options)."""
    income = _value.production(state, player, include_booster=bool(player.get('passed')))
    return {key: player['resources'].get(key, 0) + income[i] for i, key in enumerate(RESOURCE_KEYS)}


def _menu_multi_step(snapshot, goal):
    """A track / ability / federation plan (federation-plan-*, user 2026-11-27 「광산 만들기 할때 썻던거 그대로」) with two
    or more pending steps — the plans the affordability rule covers."""
    if goal.family != 'ordered' or _menu_family(snapshot, goal) not in ('track', 'ability', 'federation'):
        return False
    from four_factions.preparation import achieved
    player = snapshot['state']['players'][snapshot['player']]
    if not _part(player, 'mj01'):
        return sum(not achieved(snapshot, snapshot['player'], step) for step in goal.steps) >= 2
    return _pending_steps(snapshot, goal) >= 2


def _pending_steps(snapshot, goal):
    """mj01: steps still to play, in plan order — an upgrade is pending when the simulated building (after the plan's
    own earlier upgrades and Firaks downgrades) is not the target yet, as _plan_cost counts (debate 1/1: a Firaks
    'downgrade → lab' with the lab standing now is two steps, not one)."""
    from four_factions.preparation import achieved, owned
    player = snapshot['state']['players'][snapshot['player']]
    pending = 0
    for step in goal.steps:
        if step.family == 'upgrade' and step.coord:
            cost, player = _upgrade_chain_cost(snapshot, player, step)
            pending += bool(cost) or owned(player, step.coord) is None
        elif step.family == 'faction-action' and step.target == 'FiraksDowngradeResearchLab' and step.coord:
            pending += 1
            player = {**player, 'structures': [{**s, 'kind': 'TradingStation'} if s['hex'] == step.coord else s
                                               for s in player['structures']]}
        else:
            pending += not achieved(snapshot, snapshot['player'], step)
    return pending


def plan_affordable(snapshot, goal):
    """False only for a multi-step track / ability plan whose pending steps cost more than held + next income."""
    if not _menu_multi_step(snapshot, goal):
        return True
    state = snapshot['state']
    player = state['players'][snapshot['player']]
    budget = _plan_budget(state, player)
    # gaia4_first: direct research and each tile route checked apart, any one affordable keeps the plan (debate 2/2)
    return any(_cost_affordable(player, budget, cost)
               for cost in _gaia4_plan_costs(snapshot, goal, _plan_cost(snapshot, goal)))


def _cost_affordable(player, budget, cost):
    reserved = cost.get('power', 0)
    if reserved:    # gaia4_first Eclipse research action: power paid from bowl III + half of bowl II (+ Brainstone) first
        cost = {key: n for key, n in cost.items() if key != 'power'}
        res_power = player['resources']['power']
        have = res_power['bowl3'] + res_power['bowl2']//2
        if res_power.get('brainstone') == 'Area3':
            have += 3
        if have < reserved:
            return False
    if not _part(player, 'mj01'):
        return all(budget.get(key, 0) >= n for key, n in cost.items())
    # mj01 (codex review 10-25 ①): a shortfall the free power conversions cover is affordable — rulebook free actions
    # 1 power → 1 credit, 3 → 1 ore, 4 → 1 knowledge or 1 QIC; Nevlas move one bowl-III token to the Gaia area for 1
    # knowledge (their plan 'knowledge-then-<track>'). Power counted: bowl III (a Brainstone there 3) plus what a burn
    # of bowl II brings (half of it). Coverage only — the plan's own conversions are what the rollout plays.
    power = player['resources']['power']
    tokens = power['bowl3'] + power['bowl2']//2
    brainstone = 3 if power.get('brainstone') == 'Area3' else 0
    used = min(reserved, tokens)
    tokens, brainstone = tokens - used, brainstone - (reserved - used)
    short = {key: n - budget.get(key, 0) for key, n in cost.items() if n > budget.get(key, 0)}
    if any(key not in POWER_CONVERSION for key in short):
        return False
    if player['faction'] == 'Nevlas':
        # Knowledge: one token to the Gaia area each; the rest is spent as power, two per token with the institute
        # (rulebook p.21) — the two uses counted apart (debate 1/1).
        # Each free conversion is paid on its own and an odd remainder is lost (engine power_action_token_cost rounds
        # up per payment, debate 1/1): tokens per unit = ceil(rate / 2) with the institute.
        pi = any(_structure_kind(s) == 'PlanetaryInstitute' for s in player['structures'])
        per_unit = {key: -(-POWER_CONVERSION[key] // (2 if pi else 1)) for key in POWER_CONVERSION}
        return short.get('knowledge', 0) + sum(per_unit[key]*n for key, n in short.items() if key != 'knowledge') <= tokens
    return sum(POWER_CONVERSION[key]*n for key, n in short.items()) <= tokens + brainstone


POWER_CONVERSION = {'credits': 1, 'ore': 3, 'knowledge': 4, 'qic': 4}      # rulebook free actions, power per resource


def forget_unaffordable_plan(snapshot, memory):
    """The memory with the remembered plan dropped when plan_affordable says no; (memory, dropped name or None)."""
    from four_factions.preparation import goal_from_dict
    key = str(snapshot.get('player'))
    plans = memory.get('_plans') if isinstance(memory, dict) else None
    saved = plans.get(key) if isinstance(plans, dict) else None
    if not saved:
        return memory, None
    try:
        goal = goal_from_dict(saved)
    except TypeError:
        return memory, None
    if plan_affordable(snapshot, goal):
        return memory, None
    return {**memory, '_plans': {k: v for k, v in plans.items() if k != key}}, goal.name


def _fed_prep_order(snapshot, fed_now, prep):
    """fed_prep (user 2026-11-28, known-bad 35 · 36, E383): with a legal federation now, the federation plans of a
    smaller adjacent set (fed_plan_goals: upgrades or near mines to 7 power, fewer buildings and satellites) are
    compared too, so forming later with a leaner set can beat forming now. The menu gives a family one slot: when the
    current choice (top of the root ranking) already is a federation it is compared as current-choice, so the best
    plan takes the slot; otherwise the legal federation keeps it. Order only; the rollout judges."""
    scores = _fed_scores.get(id(snapshot))
    if not prep or scores is None or len(scores) != len(snapshot['candidates']):
        return [fed_now]
    top = max(range(len(scores)), key=lambda i: scores[i][0])
    if snapshot['candidates'][top]['action'].get('type') == 'FormFederation':
        return [*prep, fed_now]
    return [fed_now, *prep]


def plan_menu_goals(snapshot, goals):
    """The goal list with the menu's first MENU_FIRST plans in front (faction row order); `_menu_slots` keeps them
    for the interleave / scoring_pairs wrappers that place them in the comparison order (install_plan_menu)."""
    state, actor = snapshot['state'], snapshot.get('player')
    _menu_front.clear()
    _menu_slots.clear()
    _menu_pool.clear()
    _menu_dropped.clear()
    if actor is None or not isinstance(state.get('phase'), dict) or 'ActionPhase' not in state['phase']:
        return goals
    player = state['players'][actor]
    if not _part(player, 'plan_menu'):
        return goals
    from four_factions.preparation import achieved
    all_plans = track_plan_goals(snapshot)
    plans = [g for g in all_plans if plan_affordable(snapshot, g)]      # E86 (ㄱ)
    covered = {step.name for plan in plans for step in plan.steps if step.family == 'research'}
    fed_now = fed_compare_goal(snapshot, part=False)
    # fed_plan: with no legal federation now, the planned set takes the federation slot (federation-plan-*).
    fed_plans = [] if fed_now is not None else fed_plan_goals(snapshot, menu=plans + list(goals))
    feds = [fed_now, *fed_plans]
    if fed_now is not None and _guide.get('fed_prep'):
        feds = _fed_prep_order(snapshot, fed_now, fed_plan_goals(snapshot, menu=plans + list(goals)))
    pool = [g for g in (*feds, token_compare_goal(snapshot, part=False)) if g]
    pool += plans + [g for g in goals if not (getattr(g, 'family', None) == 'research' and g.name in covered)]
    # A dropped plan's research stays a bare goal (the goals_for wrapper may already have removed it from `goals`).
    for plan in all_plans:
        if plan in plans:
            continue
        for step in plan.steps:
            if (step.family == 'research' and not achieved(snapshot, actor, step) and step.name not in covered
                    and all(g.name != step.name for g in pool)):
                pool.append(step)
    _menu_dropped.extend(g for g in all_plans if g not in plans)
    _menu_dropped.extend(g for g in pool if not plan_affordable(snapshot, g))
    pool = [g for g in pool if g not in _menu_dropped]
    condition = _round_condition(state)
    front = []
    for family in FACTION_MENU.get(player['faction'], MENU_DEFAULT):
        if len(front) >= _guide.get('menu_first', MENU_FIRST):
            break
        if family == 'tile':
            pick = next((g for g in pool if g not in front and condition
                         and _scores_round_tile(state, actor, g, condition)), None)
        else:
            pick = next((g for g in pool if g not in front and _menu_family(snapshot, g) == family), None)
        if pick is not None:
            front.append(pick)
    # fed_first_slot (user 2026-12-01 「첫 연방은 3R 전이 좋겠는데」, 151d: a legal first federation was not compared in
    # 11/17 turns): before our first federation the legal one takes slot 1. Order only; the rollout judges.
    if _guide.get('fed_first_slot') and not player.get('federated_hexes') and fed_now is not None and fed_now in pool:
        front = [fed_now] + [g for g in front if g is not fed_now][:max(0, _guide.get('menu_first', MENU_FIRST) - 1)]
    _menu_front.update(id(g) for g in front)
    _menu_slots.extend(front)
    # Debate 2026-10-22 (Codex): the front alone cannot tell "never generated" from "generated, behind the third
    # slot" (Geodens' token is fourth in its row); the worker records both lists.
    _menu_pool.extend(g for g in pool if _menu_family(snapshot, g) in ('federation', 'token', 'track', 'ability'))
    return front + [g for g in pool if g not in front]


def _plain_plan(plan):
    """current-choice and the root-N alternatives preparation.search builds from the ranking. The menu's
    federation-N / flip-N goals also carry family 'root' (single moves, never remembered) but they are
    proposals and take an exact tie like any other plan (review-code-d60b9b0)."""
    name = str(plan.get('goal', ''))
    return name == 'current-choice' or name.startswith('root-') or plan.get('family') == 'current'


def menu_tie_break(snapshot, result):
    """An exact value tie between the current choice (or a root move) and a proposed plan goes to the plan.

    User 2026-10-22 ("계측 만들고, plan_menu 대부분 완성하고 실험 돌리면서 고쳐", E74): 101 pair-002/game-0-A03 step
    114 — the menu's Geodens new-type plan tied the current choice at 265.89 and lost the tie to comparison
    order, so nothing was remembered and the ability plan's second half (the colony after the institute)
    never guided the next decisions. "규칙이 제안, 롤아웃이 결정": when the rollout is indifferent the proposal
    stands — its first move is played and the plan is remembered like a winner. Exact ties only, no value
    changes; the decision log keeps the replaced choice of the final selection under `menu_tie`."""
    import math
    if not str(result.get('selected', '')).startswith('menu-tie '):
        result.pop('menu_tie', None)
    plans = [p for p in result.get('plans') or [] if p.get('complete')
             and isinstance(p.get('value'), (int, float)) and math.isfinite(p['value'])]
    if not plans:
        return
    best = max(p['value'] for p in plans)
    winner_plain = any(p['value'] == best and p.get('first') == result.get('index') and _plain_plan(p) for p in plans)
    tied = [p for p in plans if p['value'] == best and not _plain_plan(p) and p.get('family') != 'bgg-opening'
            and isinstance(p.get('first'), int)]
    if not winner_plain or not tied or str(result.get('selected', '')).startswith('menu-tie '):
        return
    pick = tied[0]
    # publish_current() rewrites index/selected after every comparison, so this runs again on each
    # publish and at the end (like _value_max); publish_current() resets index/selected to the normal choice
    # before each publish, so the record is rewritten for the latest replacement and dropped when the current
    # selection is not a tie; the final call keeps the record of the published tie (it returns early on an
    # already-replaced selection).
    result['menu_tie'] = {'replaced': result.get('selected'), 'replaced_index': result.get('index')}
    result.update(index=pick['first'], selected=f'menu-tie {pick["goal"]}')
    memory, spec, actor = result.get('memory'), pick.get('goal_spec'), snapshot.get('player')
    # Family 'root' (federation-N / flip-N) is a single move: played, not remembered (as in preparation.search).
    if isinstance(memory, dict) and isinstance(spec, dict) and actor is not None and pick.get('family') != 'root':
        memory.setdefault('_plans', {})[str(actor)] = {**spec, 'first': None}


def install_plan_menu():
    """goals_for: plan_menu_goals over the frozen goals; interleave_families / scoring_pairs: the menu's front
    opens the comparison order (below); fed_remember_scores keeps the root ranking for the federation / token
    goals; search: menu_tie_break after value_max (E74).

    Comparison order (E82 (ㄱ), 102 `--positions`): preparation.search and parallel_search._planned_tasks build the
    tasks as control, goals[0], roots[0], paired[0], goals[1], roots[1], ... — a front of three kept together in the
    goals list landed at positions 1, 4 and 7, and cap60 compares four plans, so the second slot was compared only
    when no scoring pair existed (102: federation at p3 ×2–23 per faction, token ×0–5) and the third never. The
    three slots are spread over the three lists instead: goals keep slot 1 (and any slot beyond the third), the
    roots list opens with slot 2, the scoring pairs with slot 3 — positions 1, 2, 3 after control. A remembered
    plan (search inserts it at goals[0]) still takes position 1 and pushes slot 1 to 4, as before."""
    import four_factions.preparation as p
    if not getattr(p.search, '_menu_tie', False):
        inner_search = p.search

        def search(env, snapshot, memory, publish, *args, **kwargs):
            def publish_tie(result):
                if _guide.get('plan_menu'):
                    menu_tie_break(snapshot, result)
                publish(result)
            forgot = None
            if _guide.get('plan_menu'):
                memory, forgot = forget_unaffordable_plan(snapshot, memory)      # E86 (ㄱ): the memory it gets is a copy
            result = inner_search(env, snapshot, memory, publish_tie, *args, **kwargs)
            if _guide.get('plan_menu'):
                menu_tie_break(snapshot, result)
                if forgot:
                    result['menu_forgot'] = forgot
            return result
        search._menu_tie = True
        search._value_max = getattr(inner_search, '_value_max', False)
        search._parallel = getattr(inner_search, '_parallel', False)
        p.search = search
    inner = p.goals_for
    if not getattr(inner, '_plan_menu', False):
        def goals_for(snapshot, **kwargs):
            return plan_menu_goals(snapshot, inner(snapshot, **kwargs))
        for name, value in vars(inner).items():
            if name.startswith('_') and isinstance(value, bool):
                setattr(goals_for, name, value)
        goals_for._plan_menu = True
        goals_for.__wrapped__ = getattr(inner, '__wrapped__', inner)
        p.goals_for = goals_for
    inner_interleave = p.interleave_families
    if not getattr(inner_interleave, '_plan_menu', False):
        def interleave_families(items, family):
            # Only search's two calls are touched: the proposals (they carry the front) and the root-N list.
            # quick.py (candidate indices) and source_paths.py (cores) import this name too and pass through.
            if any(id(g) in _menu_front for g in items):
                return _menu_slots[0:1] + _menu_slots[3:] + inner_interleave(
                    [g for g in items if id(g) not in _menu_front], family)
            if items and all(str(getattr(g, 'name', '')).startswith('root-') for g in items):
                return _menu_slots[1:2] + inner_interleave(items, family)
            return inner_interleave(items, family)
        interleave_families._plan_menu = True
        interleave_families.__wrapped__ = inner_interleave
        p.interleave_families = interleave_families
    inner_pairs = p.scoring_pairs
    if not getattr(inner_pairs, '_plan_menu', False):
        def scoring_pairs(snapshot, scores, goals):
            # Slots 2 and 3 are not in `goals` any more; the pairs are still built over them.
            return _menu_slots[2:3] + inner_pairs(snapshot, scores, [*goals, *_menu_slots[1:3]])
        scoring_pairs._plan_menu = True
        scoring_pairs.__wrapped__ = inner_pairs
        p.scoring_pairs = scoring_pairs
    _wrap_rank('_fed_remember', fed_remember_scores)
    install_task_dedup()


SETUP_FIRST_FAMILIES = ('ordered', 'faction-action')     # the only plan families whose first move select_goal may choose in Setup


def setup_places(snapshot, scores):
    """ships_menu1_all only (user 2026-10-25, lab 106, known-bad-decisions.md 15, 18): the number of unblocked places of a
    PlaceStartingStructure decision, or 0 for any other decision / when the gate is off. In Setup preparation.select_goal
    returns the ranking's best index for every plan outside SETUP_FIRST_FAMILIES, so those plans all start on the control's
    place and only repeat its first move."""
    from current_actions.conservation import blocked
    if not scores:
        return 0
    return sum(1 for i in _setup_placement(snapshot) if not blocked(scores[i]))


SETUP_CHOICE_TYPES = ('PlaceStartingStructure', 'SelectStartingBooster')


def _setup_placement(snapshot):
    """Candidate indices of a setup choice — a start place, or (user 2026-10-25, lab 108b, known-bad 11/22: the
    2 credits + 1 QIC and 4-power boosters never reached the four comparisons) the starting booster — of an mj01
    (ships_menu1_all) player, else []. Every such candidate gets its own comparison with the same default follow-up."""
    try:
        player = snapshot['state']['players'][snapshot['player']]
        if not _part(player, 'mj01'):
            return []
        return [i for i, c in enumerate(snapshot['candidates']) if c['action']['type'] in SETUP_CHOICE_TYPES]
    except (KeyError, TypeError, IndexError):
        return []


def _setup_booster(snapshot):
    """True at the starting-booster pick of an mj01 player."""
    return any(snapshot['candidates'][i]['action']['type'] == 'SelectStartingBooster' for i in _setup_placement(snapshot))


_bgg_setup = [False]    # the last bgg_openings.planning.goals call was for a setup placement


def install_setup_no_bgg():
    """User 2026-10-25, lab 106, known-bad 15/18 and "debate 1/1: BGG opening path still filled setup slots": the BGG
    opening goals (preparation.search / parallel_search._planned_tasks) go first in the task list and take budget slots,
    and select_forecast may override the chosen place and store _bgg_targets. At a setup placement of the all factory
    goals returns [] and select_forecast None, so every start place keeps its comparison slot. preparation calls goals
    before publish_current (same process), so goals sets the flag select_forecast reads; every goals call resets it."""
    import bgg_openings.planning as planning
    inner_goals = planning.goals
    if not getattr(inner_goals, '_setup_no_bgg', False):
        def goals(snapshot, remembered=None):
            _bgg_setup[0] = bool(_setup_placement(snapshot))
            if _bgg_setup[0]:
                return []
            return inner_goals(snapshot, remembered)
        goals._setup_no_bgg = True
        goals.__wrapped__ = inner_goals
        planning.goals = goals
    inner_forecast = planning.select_forecast
    if not getattr(inner_forecast, '_setup_no_bgg', False):
        def select_forecast(*args, **kwargs):
            if _bgg_setup[0]:
                return None
            return inner_forecast(*args, **kwargs)
        select_forecast._setup_no_bgg = True
        select_forecast.__wrapped__ = inner_forecast
        planning.select_forecast = select_forecast


def setup_places_budget(snapshot, scores, budget):
    """budget_teacher hook: every unblocked start place / starting booster is rolled out once (control + one root per
    other choice); at the booster pick one more slot, so an ordered plan kept in SETUP_FIRST_FAMILIES cannot push the
    last booster out."""
    places = setup_places(snapshot, scores)
    return max(budget, places + (1 if places and _setup_booster(snapshot) else 0))


SETUP_BOOSTER_CAP_FACTOR = 2


def setup_booster_seconds(snapshot, seconds):
    """budget_teacher max_seconds hook: lab 108c, 7 booster rollouts need about 40-60 s at cap60-p2 and one pick was cut
    at 5/6, so the safety cap is doubled at the starting-booster pick of an mj01 player."""
    if seconds is not None and _setup_booster(snapshot):
        return seconds * SETUP_BOOSTER_CAP_FACTOR
    return seconds


def install_setup_places():
    import budget_teacher
    if setup_places_budget not in budget_teacher.budget_hooks:
        budget_teacher.budget_hooks.append(setup_places_budget)
    if setup_booster_seconds not in budget_teacher.max_seconds_hooks:
        budget_teacher.max_seconds_hooks.append(setup_booster_seconds)


def install_setup_no_converge():
    """User 2026-10-25, lab 108c: the adaptive early stop (faction_teachers.clock.converged: the same pick won 3 times
    with a 3% margin) cut booster picks after 3-4 comparisons with time left. At a setup choice of an mj01 player
    converged is False, so every open start place / booster is compared; elsewhere it is the inner function."""
    import faction_teachers.clock as clock
    inner = clock.converged
    if getattr(inner, '_setup_no_converge', False):
        return
    def converged(snapshot, *args, **kwargs):
        if _setup_placement(snapshot):
            return False
        return inner(snapshot, *args, **kwargs)
    converged._setup_no_converge = True
    converged.__wrapped__ = inner
    clock.converged = converged


_task_seen = []     # the goals and scoring pairs of the search being built; the roots list that follows drops them
_task_exec_key = [False]    # ..._ships_menu1_all: dedup by execution key (set by goals_for, which starts each search)


def _exec_key(goal):
    """The Goal with its label-only fields cleared: name; sources down to the one flag the rollout reads
    ('B19' in preparation.viable / funding_need); steps recursively. family, coord, target, level, tile, first, payoff
    all steer moves and stay."""
    from dataclasses import replace
    return replace(goal, name='', sources=('B19',) if 'B19' in goal.sources else (),
                   steps=tuple(_exec_key(step) for step in goal.steps))


def _task_in(goal, goals):
    if not _task_exec_key[0]:
        return goal in goals
    key = _exec_key(goal)
    return any(goal == other or key == _exec_key(other) for other in goals)


def _wrapper_flags(wrapper, inner, flag):
    """Keep the inner wrappers' install flags visible on the outermost function (installers test the outermost)."""
    for name, value in vars(inner).items():
        if name.startswith('_') and isinstance(value, bool):
            setattr(wrapper, name, value)
    setattr(wrapper, flag, True)
    wrapper.__wrapped__ = inner


# ── kind_slots (user 2026-12-11 E617–E619, design research/strategy/fed-round-plan-design-20261211.md §7–9) ─────────────
# All comparison slots by action kind: the whole task order (control, goals, roots, pairs as search merges them) is
# reordered by faction_teachers.kind_slots.fill_slots — one best-scored task per kind first, a task covering every kind
# it belongs to, then the kinds in turn. A task's kinds are those of its first move (root goals carry it); a plan
# without a first move takes the kinds of its next pending step and, as its score, the best open root of those kinds
# (an approximation: the plan stands for its kind, the rollout judges). Federation plans (federation-*, fed-seed@,
# fed-queue, fed-refill, federation-race) are one kind 'federation' besides their move's kinds. search's own lists are
# rewritten in place (goals = the new order, pairs and roots empty) so tasks = control + that order.
_kind_refs = []     # (snapshot, scores, goals, paired) of the search being built; the roots interleave consumes it
FED_KIND_PREFIXES = ('federation-', 'fed-seed@', 'fed-queue', 'fed-refill')
_FAMILY_KINDS = {'colony': 'mine', 'expansion': 'mine', 'upgrade': 'upgrade', 'research': 'research',
                 'technology': 'research', 'federation-race': 'federation'}


def _kind_slots_module():
    """experiments/faction_teachers/kind_slots.py by path: the teacher runs on a frozen tree whose faction_teachers
    package has no kind_slots, and putting experiments/ on sys.path would shadow that frozen package."""
    import sys
    module = sys.modules.get('gaia_kind_slots')
    if module is None:
        import importlib.util
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            'experiments', 'faction_teachers', 'kind_slots.py')
        spec = importlib.util.spec_from_file_location('gaia_kind_slots', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        sys.modules['gaia_kind_slots'] = module
    return module


def _goal_kinds(snapshot, goal, depth=0):
    action_kinds = _kind_slots_module().action_kinds
    candidates = snapshot['candidates']
    first = getattr(goal, 'first', None)
    if isinstance(first, int) and 0 <= first < len(candidates):
        kinds = set(action_kinds(candidates[first]['action']))
    elif goal.family in _FAMILY_KINDS:
        kinds = {_FAMILY_KINDS[goal.family]}
    elif goal.family in ('ordered', 'sequence') and depth < 4:
        from four_factions.preparation import achieved
        pending = [s for s in goal.steps if not achieved(snapshot, snapshot['player'], s)]
        kinds = set(_goal_kinds(snapshot, pending[0], depth+1)) if pending else {'other:done'}
    elif goal.family == 'faction-action' and goal.target:
        kinds = set(action_kinds({'type': goal.target.partition(':')[0], 'coord': goal.coord}))
    elif goal.family == 'bgg-opening':
        kinds = {'opening'}
    elif goal.family == 'ship':
        kinds = set(action_kinds({'type': goal.payoff})) if goal.payoff else {'explore'}
    else:
        kinds = {f'other:{goal.family}'}
    if str(goal.name).startswith(FED_KIND_PREFIXES):
        kinds.add('federation')
    return frozenset(kinds)


def _goal_score(snapshot, scores, goal, kinds):
    """The root ranking value of the goal's first move; without one, the best open root sharing a kind (-inf if none)."""
    action_kinds = _kind_slots_module().action_kinds
    from four_factions.preparation import blocked
    first = getattr(goal, 'first', None)
    if isinstance(first, int) and 0 <= first < len(scores):
        return scores[first][0]
    if goal.family == 'bgg-opening':    # a round-1 opening route stands next to the best root (one goes second)
        return max((s[0] for s in scores if not blocked(s)), default=float('-inf'))
    values = [scores[i][0] for i, c in enumerate(snapshot['candidates'])
              if i < len(scores) and not blocked(scores[i]) and kinds & action_kinds(c['action'])]
    return max(values) if values else float('-inf')


def kind_slot_order(snapshot, scores, tasks):
    """`tasks` (control first, then search's merged order) reordered by kind; the control stays first."""
    fill_slots = _kind_slots_module().fill_slots
    items = []
    for i, goal in enumerate(tasks):
        kinds = _goal_kinds(snapshot, goal)
        items.append((i, kinds, _goal_score(snapshot, scores, goal, kinds)))
    order = fill_slots(items, limit=len(items)) if items else []
    if order and order[0] != 0:         # the control is the ranking's best; keep search's first place for it
        order = [0] + [i for i in order if i != 0]
    return [tasks[i] for i in order]


def kind_slot_lists(snapshot, scores, goals, roots, paired):
    """search's goals / roots / pairs rewritten so that its merge yields control + kind_slot_order (in place for goals and
    pairs; the roots list is returned). Outside the action phase the lists pass through."""
    from four_factions.preparation import Goal, best_index
    phase = snapshot['state'].get('phase')
    if not isinstance(phase, dict) or 'ActionPhase' not in phase:
        return roots
    control_first = best_index(scores, range(len(scores)))
    # Round-1 BGG openings: search merges them first and between the others; the list it holds (captured by
    # install_kind_slots) is emptied in place and its routes join the kind order (kind 'opening', E620 debate 1/1).
    key, captured = _kind_openings[0] if _kind_openings else (None, None)
    openings = captured if captured is not None and key == _kind_key(snapshot) else []
    merged = []
    for i in range(max(len(openings), len(goals), len(roots), len(paired))):
        merged += [lst[i] for lst in (openings, goals, roots, paired) if i < len(lst)]
    ordered = kind_slot_order(snapshot, scores, [Goal('current-choice', first=control_first), *merged])[1:]
    if ordered != merged or openings:
        switch_hit('kind_slots', snapshot)
    goals[:] = ordered
    paired[:] = []
    if openings:
        openings[:] = []        # search: tasks = [control] + goals once opening_goals is empty
    return []


_kind_openings = []     # [(snapshot key, the list bgg_openings.planning.goals returned)] of the latest call


def _kind_key(snapshot):
    return (snapshot.get('decision_id'), snapshot.get('steps'))


def install_kind_slots():
    """Outermost wrapper on bgg_openings.planning.goals that remembers the returned list for kind_slot_lists (search and
    parallel_search._planned_tasks hold that same object). teacher_current calls it after the base factory, so no later
    installer replaces it."""
    import bgg_openings.planning as planning
    inner = planning.goals
    if getattr(inner, '_kind_slots', False):
        return

    def goals(snapshot, remembered=None):
        result = inner(snapshot, remembered)
        if isinstance(result, list):
            _kind_openings[:] = [(_kind_key(snapshot), result)]
        return result
    goals._kind_slots = True
    goals.__wrapped__ = inner
    planning.goals = goals


# ── reuse_dup (lab 175 -> 178): the same ordered plan compared twice in one decision ─────────────────────────────────
# A comparison is identified by (goal, first move, capture_r1) inside one search (the Policies object) and one position;
# the goal is the whole frozen Goal, the same key parallel_search uses for its tasks. The second occurrence keeps its place
# in the comparison order and its slot; only the rollout is skipped and the earlier result is copied. In the timing record
# it appears as status 'reused' (no started/ended). parallel_search does not submit the duplicate to the pool when the
# switch is on and records the entry itself for prefetched duplicates (`_state['dups']`).
_reuse_memo = {'policies': None, 'position': None, 'results': {}}


def _reuse_position(snapshot):
    return (snapshot.get('decision_id'), snapshot.get('steps'))


def install_reuse_dup():
    """Wrapper on preparation.rollout (idempotent). Off (flag not set): calls straight through."""
    import copy
    import sys
    import four_factions.preparation as p
    inner = p.rollout
    if getattr(inner, '_reuse_dup', False):
        return

    def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
        if not _guide.get('reuse_dup'):
            return inner(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        position = _reuse_position(snapshot)
        if _reuse_memo['policies'] is not policies or _reuse_memo['position'] != position:
            _reuse_memo.update(policies=policies, position=position, results={})
        key = (goal, first, bool(kwargs.get('capture_r1')), args)
        try:
            known = _reuse_memo['results'].get(key)
        except TypeError:           # unhashable goal: no reuse
            return inner(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        if known is not None:
            switch_hit('reuse_dup', snapshot)
            parallel = sys.modules.get('parallel_search')
            if not (parallel is not None and goal in (parallel._state.get('dups') or ())):
                try:
                    import budget_teacher
                    budget_teacher.comparisons.append(
                        {'goal': getattr(goal, 'name', str(goal)), 'family': getattr(goal, 'family', None),
                         'submitted': None, 'started': None, 'ended': None, 'status': 'reused'})
                except Exception:
                    pass
            return copy.deepcopy(known)
        result = inner(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        _reuse_memo['results'][key] = copy.deepcopy(result)
        return result
    rollout.__wrapped__ = getattr(inner, '__wrapped__', inner)
    rollout._inner = inner
    rollout._reuse_dup = True
    p.rollout = rollout


def install_task_dedup():
    """Each plan once in the comparison order (lab 103, E90). search builds control, goals[0], roots[0], paired[0],
    goals[1], … and a remembered plan inserted at goals[0] can be proposed again — by goals_for itself (A arm, 15% of
    103's decisions) or by plan_menu's slots 2 and 3 at the head of the roots / scoring-pair lists (B, 31%) — so it
    rolled out twice and took one of the four comparisons. The frozen tree cannot change (teacher_ab refuses a
    changed FROZEN.json), so the three names search calls are wrapped, outermost: goals_for starts a new list,
    scoring_pairs (called right after the remembered plan is inserted) drops later duplicates from search's own
    goals list in place and from its pairs, and the roots interleave that search calls next drops what goals and
    pairs already hold. parallel_search._planned_tasks makes the same calls, so its prediction stays exact.
    Equality is the whole Goal (name, steps, first …), not the name. Installers that wrap these names call this
    again at their end so it stays outermost. Each wrapper acts only while it is the outermost function (otherwise it
    passes straight through), so two layers left by repeated installs do not let the inner one consume _task_seen."""
    import four_factions.preparation as p
    inner_goals = p.goals_for
    if not getattr(inner_goals, '_task_dedup_outer', False):
        def goals_for(snapshot, **kwargs):
            if p.goals_for is not goals_for:    # an inner layer left by an earlier install must not consume _task_seen
                return inner_goals(snapshot, **kwargs)
            _task_seen.clear()
            _kind_refs.clear()
            try:
                player = snapshot['state']['players'][snapshot['player']]
                _task_exec_key[0] = bool(_part(player, 'mj01'))
            except (KeyError, TypeError, IndexError):
                _task_exec_key[0] = False
            return inner_goals(snapshot, **kwargs)
        _wrapper_flags(goals_for, inner_goals, '_task_dedup')
        goals_for.__wrapped__ = getattr(inner_goals, '__wrapped__', inner_goals)
        goals_for._task_dedup_outer = True
        p.goals_for = goals_for
    inner_pairs = p.scoring_pairs
    if not getattr(inner_pairs, '_task_dedup_outer', False):
        def scoring_pairs(snapshot, scores, goals):
            if p.scoring_pairs is not scoring_pairs:
                return inner_pairs(snapshot, scores, goals)
            if _guide.get('target_mine'):       # before the dedup, so the same mine as a root-N is dropped below
                target_mine_slot(snapshot, scores, goals)
            if _guide.get('fed_seed'):
                fed_seed_slot(snapshot, scores, goals)
            _credit_root[0] = None
            if _guide.get('credit_paths'):
                credit_paths_slot(snapshot, scores, goals)
            if _guide.get('fed_next'):
                fed_refill_slot(snapshot, scores, goals)
            if _guide.get('nevlas_tracks'):
                knowledge_four_slot(snapshot, scores, goals)
            if _guide.get('firaks_twilight'):   # last, so that it ends in front
                firaks_twilight_slot(snapshot, scores, goals)
            if _guide.get('fed_queue'):
                fed_queue_slot(snapshot, scores, goals)
            _big_root[0] = big_first_slot(snapshot, scores, goals) if _guide.get('big_first') else None
            power_first = queue_order_root(snapshot, scores) if _guide.get('queue_order') else None
            fill = fill_short_goal(snapshot, scores) if _guide.get('fill_short') else None
            if fill is not None:
                if fill.first in (_credit_root[0], _big_root[0] and _big_root[0].first, goals[0].first if goals else None):
                    fill = None         # it has a comparison already
                elif power_first == fill.first:
                    power_first = None
            fill_twin = [] if fill is None else [p.Goal(f'root-{fill.first}', 'root', first=fill.first)]
            if fill is not None:
                switch_hit('fill_short', snapshot)
            if fill is not None and snapshot['state']['round'] <= 1 and _credit_root[0] is None and _big_root[0] is None:
                _big_root[0], fill = fill, None     # the opening plan pushes the pairs' place out of the four in round 1
            if power_first is not None and _credit_root[0] is None and _big_root[0] is None:
                _credit_root[0], power_first = power_first, None
            if _guide.get('qic_ore') and _credit_root[0] is None and _big_root[0] is None:      # only when that place is free
                _big_root[0] = qic_ore_slot(snapshot, scores)
            kept = []
            for goal in goals:
                if not _task_in(goal, kept):
                    kept.append(goal)
            setup = setup_places(snapshot, scores) > 0
            if setup:
                # One entry per place: the plans that would repeat the control's first move are dropped, the root-N
                # alternatives (one per other place) fill the budget setup_places_budget widens to the place count.
                kept = [g for g in kept if g.family in SETUP_FIRST_FAMILIES]
                if _setup_booster(snapshot):
                    # lab 108c: Geodens PI faction-action plans took two booster slots and only repeated a booster;
                    # the control plus one root per other booster already cover every booster, so no plans here.
                    kept = []
            goals[:] = kept
            # queue_order: the first root's place is taken, so the power action gets the next one (the fifth in round 1, after the opening)
            paired = [p.Goal('power-first', 'root', first=power_first)] if power_first is not None and not setup else []
            if fill is not None:        # from round 2 the fourth comparison
                paired.insert(0, fill)
            for goal in ([] if setup else inner_pairs(snapshot, scores, goals)):
                if not _task_in(goal, kept) and not _task_in(goal, paired):
                    paired.append(goal)
            _task_seen[:] = kept + paired + fill_twin       # the same move is not compared again as a root
            _pass_alt[0] = (snapshot, scores, kept, paired) if _guide.get('pass_alt') and not setup else None
            _kind_refs[:] = [(snapshot, scores, goals, paired)] if _guide.get('kind_slots') and not setup else []
            return paired
        _wrapper_flags(scoring_pairs, inner_pairs, '_task_dedup')
        scoring_pairs._task_dedup_outer = True
        p.scoring_pairs = scoring_pairs
    inner_interleave = p.interleave_families
    if not getattr(inner_interleave, '_task_dedup_outer', False):
        def interleave_families(items, family):
            if p.interleave_families is not interleave_families:
                return inner_interleave(items, family)
            result = inner_interleave(items, family)
            # Only search's roots call (all root-N); quick.py / source_paths.py pass other items through.
            roots = items and all(str(getattr(g, 'name', '')).startswith('root-') for g in items)
            if roots and _credit_root[0] is not None:       # credit_paths / fed_refill: this root is compared first
                result = sorted(result, key=lambda g: g.first != _credit_root[0])
                _credit_root[0] = None
            if _task_seen and roots:
                seen = list(_task_seen)
                _task_seen.clear()
                kept = []
                for goal in result:
                    if not _task_in(goal, seen) and not _task_in(goal, kept):
                        kept.append(goal)
                result = kept
            if roots and _pass_alt[0] is not None:
                search, _pass_alt[0] = _pass_alt[0], None
                result = pass_alt_roots(result, *search)
            if roots and _big_root[0] is not None:          # big_first: the second building takes the first root's comparison
                result, _big_root[0] = [_big_root[0], *result], None
            if roots and _kind_refs:                        # kind_slots (E617–E619): last, over the whole order
                snapshot, scores, goals, paired = _kind_refs.pop()
                result = kind_slot_lists(snapshot, scores, goals, result, paired)
            return result
        _wrapper_flags(interleave_families, inner_interleave, '_task_dedup')
        interleave_families._task_dedup_outer = True
        p.interleave_families = interleave_families


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu(seed, **kwargs):
    """Teacher factory: ..._ships (the base stack) plus plan_menu for every faction (above); track_plans'
    generator is on as the menu's 'track' family (its own installer is not used)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships(seed, **kwargs)
    _guide['plan_menu'] = True
    install_plan_menu()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1(seed, **kwargs):
    """Teacher factory: ..._ships_menu with one menu front slot instead of three (E89 (ㄷ) B': 103's menu took three
    of the four comparisons and pushed the root / upgrade plans out)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu(seed, **kwargs)
    _guide['menu_first'] = 1
    return teacher


# artifact_tokens (E103 ②b-2, MJ01-09 / MJ01-17; ships_menu1_all only): an Artifact discards 6 power tokens, so it is taken
# only when 4 or more tokens are left afterwards ("토큰이 없으면 거의 진행 불가"), and Itars do not take one (their 6 tokens
# are worth more as tech tiles). Such an ExamineArtifact on top swaps with the best other move. Order only.
ARTIFACT_TOKENS_DISCARDED = 6
ARTIFACT_TOKEN_FLOOR = 4


def artifact_tokens_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if not _part(player, 'mj01'):
        return scores
    power = player['resources']['power']
    left = sum(power.get(k, 0) for k in ('bowl1', 'bowl2', 'bowl3')) - ARTIFACT_TOKENS_DISCARDED
    floor_met = left >= ARTIFACT_TOKEN_FLOOR
    if _guide.get('moweyds_rules') and player['faction'] == 'Moweyds':               # R9-3a/R9-4 floor 2 with income (E677)
        import moweyds_rules
        floor_met = moweyds_rules.artifact_ok(player, left)
    if floor_met and player['faction'] != 'Itars':
        return scores
    live = [i for i in range(len(scores)) if not blocked(scores[i])]
    if not live:
        return scores
    top = max(live, key=lambda i: scores[i][0])
    if snapshot['candidates'][top]['action'].get('type') != 'ExamineArtifact':
        return scores
    others = [i for i in live if snapshot['candidates'][i]['action'].get('type') != 'ExamineArtifact']
    if not others:
        return scores
    lifted = list(scores)
    why = 'Itars skip artifacts (MJ01-17)' if player['faction'] == 'Itars' else \
        f'artifact leaves {left} tokens < {ARTIFACT_TOKEN_FLOOR} (MJ01-09)'
    _swap(lifted, list(scores), max(others, key=lambda i: scores[i][0]), top, why)
    return lifted


def start_booster5_scores(env, snapshot, scores):
    """ships_menu1_all only (user 2026-10-25, known-bad-decisions.md 12/15): at the setup booster pick, when instant_gaia_spot
    holds around our structures (two Transdim planets in reach, at most one easy expansion), round booster 5 (instant Gaia)
    goes first and booster 9 (2 credits + 1 QIC), if it is an unblocked candidate, second, so the comparison sees both.
    Order only: the picks' scores are permuted (5, 9, then the rest in their old order)."""
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None:
        return scores
    player = state['players'][actor]
    if not _part(player, 'mj01'):
        return scores
    picks = {i: c['action'] for i, c in enumerate(snapshot['candidates'])
             if c['action'].get('type') == 'SelectStartingBooster' and not blocked(scores[i])}
    five = [i for i, a in picks.items() if a.get('booster_id') == INSTANT_GAIA_BOOSTER]
    if not five or not instant_gaia_spot(state, actor, [s['hex'] for s in player['structures']]):
        return scores
    nine = [i for i, a in picks.items() if a.get('booster_id') == CREDIT_QIC_BOOSTER]
    order = five[:1] + nine[:1]
    order += sorted((i for i in picks if i not in order), key=lambda i: -scores[i][0])
    slots = sorted(picks, key=lambda i: -scores[i][0])
    if order == slots:
        return scores
    lifted = list(scores)
    for i, j in zip(order, slots):
        why = '; booster 5 with two Transdim planets in reach and little easy expansion (instant Gaia)' if i == five[0] \
            else '; kept second against booster 5 (2 credits + 1 QIC)' if nine and i == nine[0] else ''
        lifted[i] = (scores[j][0], f'{scores[i][1]}{why}', *scores[i][2:])
    return lifted


KNOWLEDGE_TO_CREDIT_ROUND = 6       # first round knowledge may become credits


def _no_knowledge_to_credit(snapshot, scores):
    """User 2026-12-03 「지식을 돈으로 왜바꾸는데? 6라운드 아니면 하지마」 (E491, lab 155 BalTaks rows 34 and 102): hard ban before
    round 6."""
    if snapshot['state']['round'] >= KNOWLEDGE_TO_CREDIT_ROUND:
        return scores
    return _block_out(scores, [i for i, c in enumerate(snapshot['candidates']) if _free_kind(c['action'], 'KnowledgeToCredit')],
                      'no knowledge to credits before round 6 (user 2026-12-03)')


def knowledge_to_credit_scores(env, snapshot, scores):
    """ships_menu1_all only (user 2026-10-25, lab 106 pair-005 Geodens "지식 > 돈은 최악의 수"): knowledge to credits is blocked
    before round 6 (_no_knowledge_to_credit), and in round 6 while a research advance, or an ore or power to credit conversion
    of the same count, is open."""
    from current_actions.conservation import BLOCKED, PREFIX, blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or not _part(state['players'][actor], 'mj01'):
        return scores
    if state['round'] < KNOWLEDGE_TO_CREDIT_ROUND:
        return _no_knowledge_to_credit(snapshot, scores)
    live = [(i, c['action']) for i, c in enumerate(snapshot['candidates']) if not blocked(scores[i])]
    research = any(a.get('type') == 'ResearchAdvance' for _, a in live)
    result = list(scores)
    for i, a in live:
        if a.get('type') != 'FreeAction' or a.get('kind') != 'KnowledgeToCredit':
            continue
        cheaper = any(b.get('type') == 'FreeAction' and b.get('kind') in ('OreToCredit', 'PowerToCredit')
                      and b.get('count', 1) == a.get('count', 1) for _, b in live)
        if research or cheaper:
            result[i] = (BLOCKED, PREFIX+'knowledge to credits is the worst conversion (research or ore/power to credits open)')
    return result


# gaia_asteroid_hold (ships_menu1_all only; user 2026-10-25 "어느 종족이던 가이아 테크를 타고 싶은 종족이면 엥간하면 초반에
# 소행성에 던지지 말라는거지"): in Lost Fleet a former used for an Asteroid mine is gone, while a former kept for Transdim
# planets forms again every round. A Gaia-track faction therefore does not build on an Asteroid with a former in rounds 1-3
# while a Transdim planet is in reach ("엥간하면": with none in reach the former has no other use).
# Flexible (user 10-26 "유동적으로", debate 1/1): few usable rounds lower the hold to a penalty, not an automatic allow;
# a fixed opening that left the asteroid build allowed is respected; never every candidate blocked (lab 111 pair-004 crash).
# Range builds (TwilightRangeBuild, RoundBoosterRangeBuild) also spend a former on an Asteroid: added 2026-12-03, E464,
# lab 154 row75 (BalTaks, round 2, TwilightRangeBuild slipped through). EclipseAsteroidMine spends no former: not covered.
ASTEROID_FORMER_BUILDS = frozenset({'Build', 'TwilightRangeBuild', 'RoundBoosterRangeBuild'})


def gaia_asteroid_hold_scores(env, snapshot, scores):
    from current_actions.conservation import BLOCKED, PREFIX, blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if (not _part(player, 'mj01') or player['faction'] not in GAIA_RIDERS
            or state['round'] > GAIA_ASTEROID_HOLD_LAST_ROUND):
        return scores
    hexes = state['board']['hexes']

    def asteroid_build(action):
        if action.get('type') not in ASTEROID_FORMER_BUILDS:
            return False
        planet = (hexes.get(str(action.get('coord'))) or {}).get('planet')
        return bool(planet) and planet['planet_type'] == 'Asteroid' and not planet['is_gaia_formed']

    held = [i for i, c in enumerate(snapshot['candidates']) if asteroid_build(c['action']) and not blocked(scores[i])]
    if not held or not _reach_targets(state, player, ('Transdim',)):
        return scores
    if any(blocked(s) and 'fixed opening takes priority' in str(s[1]) for s in scores):
        return scores                                  # (ㄱ) the opening restriction left the asteroid build allowed
    level = (player.get('research_tracks') or {}).get('gaia', 0) or 0
    power = (player.get('resources') or {}).get('power') or {}
    tokens = sum(power.get(b, 0) or 0 for b in ('bowl1', 'bowl2', 'bowl3'))
    usable = ((level >= 1 and tokens >= GAIA_TOKENS[min(level, len(GAIA_TOKENS) - 1)])
              or TFMARS_SHIP in (player.get('explored_ships') or ()))
    rounds_left = GAIA_ASTEROID_HOLD_LAST_ROUND - state['round'] + 1
    others = [s[0] for i, s in enumerate(scores) if not blocked(s) and i not in held]
    result = list(scores)
    if usable and rounds_left >= 2 and others:         # (ㄴ') hard block; (ㄹ) never block every candidate
        for i in held:
            result[i] = (BLOCKED, PREFIX+'gaia_asteroid_hold: a Gaia-track faction keeps its former for Transdim planets '
                         'in rounds 1-3', *scores[i][2:])
        return result
    if not others:
        return scores                                  # only held builds remain: nothing to rank below
    floor = min(others)
    top = max(scores[i][0] for i in held)
    for i in held:                                     # strictly below every other candidate, relative order kept
        result[i] = (floor-1000-(top-scores[i][0]), *scores[i][1:])
    return result


# dead_tile (ships_menu1_all only; lab 107 pair-005 game-0-A12 step 24): a standard tile on a column slot carries that
# column's track step, which is lost when the track cannot advance (BalTaks Navigation before the Planetary Institute,
# engine.rs:4359). A maxed column is not dead: the tile itself is still wanted late (debate 1/1). tile_prefs (inner) may have put such a tile first, and in 107 the dead tile won
# the rollout comparison by 2.2: blocked while a live variant of the same move exists.
def dead_tile_scores(env, snapshot, scores):
    from current_actions.conservation import BLOCKED, PREFIX, blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase']:
        return scores
    player = state['players'][actor]
    if not _part(player, 'mj01'):
        return scores
    slots = list((state.get('research_board') or {}).get('tech_tile_slots') or ())
    columns = list(TRACK_KEYS.values())
    institute = any(s.get('kind') == 'PlanetaryInstitute' for s in player.get('structures') or ())

    def dead(tile):
        if tile not in slots[:6]:
            return False
        track = columns[slots.index(tile)]
        return player['faction'] == 'BalTaks' and track == 'navigation' and not institute

    groups, tiles = {}, {}
    for i, c in enumerate(snapshot['candidates']):
        found = None if blocked(scores[i]) else _tile_choice(c['action'])
        if found is None:
            continue
        key, tiles[i] = found
        groups.setdefault(key, []).append(i)
    lifted = list(scores)
    for members in groups.values():
        if all(dead(tiles[i]) for i in members):
            continue
        for i in members:
            if dead(tiles[i]):
                lifted[i] = (BLOCKED, PREFIX+f'{player["faction"]} tile {tiles[i]}: its column step is impossible '
                             '(dead_tile)', *scores[i][2:])
    return lifted if lifted != scores else scores


# rebellion_ts (ships_menu1_all only; lab 106 pair-006 game-0-A02 step 46, user 2026-10-25 "파워 3개 만들 수 있었고 리벨리온
# 들어가 있었잖아"): the paid trading station root score carries soft terms (ts_chain) while a burn's funded follow-up is
# read with bare potential, so a burn that opens Rebellion's free trading station was never compared with the paid one.
def rebellion_ts_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or not _part(state['players'][actor], 'mj01'):
        return scores
    candidates = snapshot['candidates']
    paid = {}
    for i, c in enumerate(candidates):
        a = c['action']
        if a['type'] == 'Upgrade' and a.get('to') == 'TradingStation' and not blocked(scores[i]):
            paid[a.get('coord')] = max(paid.get(a.get('coord'), scores[i][0]), scores[i][0])
    if not paid:
        return scores
    lifted = list(scores)

    def lift(i, coord, why):
        top = paid[coord] + 0.001
        if scores[i][0] < top:
            lifted[i] = (top, f'{scores[i][1]}; rebellion_ts: {why}', *scores[i][2:])

    direct = [i for i, c in enumerate(candidates) if c['action']['type'] == 'RebellionFreeTradingStation'
              and not blocked(scores[i]) and c['action'].get('coord') in paid]
    for i in direct:
        lift(i, candidates[i]['action']['coord'], 'free trading station instead of paying')
    if direct:
        return lifted if lifted != scores else scores
    burns = sorted((c['action'].get('count'), i) for i, c in enumerate(candidates)
                   if c['action']['type'] == 'FreeAction' and c['action'].get('kind') == 'BurnPower'
                   and c['action'].get('count') in (1, 2) and not blocked(scores[i]))
    for count, i in burns:
        after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())
        if after.get('player') != actor:
            continue
        coords = [c['action'].get('coord') for c in after['candidates']
                  if c['action']['type'] == 'RebellionFreeTradingStation' and c['action'].get('coord') in paid]
        if coords:
            lift(i, coords[0], f'burn {count} then Rebellion free trading station at {coords[0]}')
            break
    return lifted if lifted != scores else scores


# burn_follow_up (known-bad 24, lab 112b pair-002 step 54: Firaks burned 1 power right before passing, the burn scored
# +2 over passing inside the value noise). A BurnPower free action stays only when the position after it offers a
# candidate that was not there before, other than passing, another burn or a power-to-credit conversion.
# A burn whose power-to-credit conversion then opens a build or upgrade (1 credit short) is kept (Codex debate 10-29).
BURN_IDLE_KINDS = frozenset({'BurnPower', 'PowerToCredit'})


def burn_follow_up_scores(env, snapshot, scores):
    from current_actions.conservation import BLOCKED, PREFIX, blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or not _part(state['players'][actor], 'mj01'):
        return scores
    candidates = snapshot['candidates']
    before = {json.dumps(c['action'], sort_keys=True) for c in candidates}
    lifted = list(scores)
    for i, c in enumerate(candidates):
        a = c['action']
        if a['type'] != 'FreeAction' or a.get('kind') != 'BurnPower' or blocked(scores[i]):
            continue
        branch = env.fork(snapshot['decision_id'], i)
        after = json.loads(branch.snapshot_json())
        if after.get('player') != actor:
            continue
        new = [d for d in after['candidates']
               if json.dumps(d['action'], sort_keys=True) not in before and d['action']['type'] != 'Pass'
               and not (d['action']['type'] == 'FreeAction' and d['action'].get('kind') in BURN_IDLE_KINDS)]
        funded = False
        if not new:
            for j, d in enumerate(after['candidates']):
                if (d['action']['type'] != 'FreeAction' or d['action'].get('kind') != 'PowerToCredit'
                        or json.dumps(d['action'], sort_keys=True) in before):
                    continue
                last = json.loads(branch.fork(after['decision_id'], j).snapshot_json())
                if last.get('player') == actor and any(
                        json.dumps(e['action'], sort_keys=True) not in before
                        and e['action']['type'] not in ('Pass', 'FreeAction') for e in last['candidates']):
                    funded = True
                    break
        if not new and not funded:
            lifted[i] = (BLOCKED, PREFIX+f'burn {a.get("count")}: nothing unlocked before passing (burn_follow_up)',
                         *scores[i][2:])
    return lifted if lifted != scores else scores


# ── booster_tier (user 2026-10-25 night, HANDOFF E117) ──────────────────────────────────────────────────────────────
# "부스터 티어리스트로, 내 순서에 기반해 먹을 법한 걸 계산하다가 더 좋은 게 남으면 그냥 가져가고 그 뒤에 고민": at the
# starting-booster pick the best open booster by the LF02 tier (lf01-lf02-value-table.md §5) is taken without rollouts
# (budget 1 = the ranking's top, as current-choice), the conditional boosters scored by their conditions:
#   range +3 (8): a valuable target only +3 reaches — a cheap or Gaia planet (mine, or the defence of planets next to
#     home), a Transdim planet when instant Gaia works, a ship (engine RoundBoosterRange Build/GaiaFormation/
#     ExploreSpaceship, actions.rs:172-178; user "가이아 행성을 먹을 수도, 모행성 수비할 수도").
#   instant Gaia (5): Gaia >= 1, a Gaia-track faction, or Gaia 1 in round 1 (a good tech tile under the Gaia track, or
#     4 knowledge), and a Transdim planet in reach; an Asteroid in reach adds (the former goes there after; user).
#   4 power + big building (4): top with the round-1 big-building round tile; else 4 charges + the pass VP of the big
#     buildings in the faction's first round-1 opening (user "어차피 1R 의회나 아카데미 가는 종족이라면"; debate 1/1:
#     priced by the planned opening's pass points, not ranked first because a big building is possible).
# Faction preferences (faction-claims-status.md booster claims) add FACTION_BOOSTER_PREFS[faction][booster].
# User 2026-10-25 night, second pass: "맨 윗 순서는 다 비슷비슷 할 거라 종족에 맞춰서 … 어잌후 자료 중에 충전 관련된 자료":
# the value is in charges — LF02's charge value of each booster (lf01-lf02-value-table.md §5), plus for a pass-VP booster
# the VP the faction's first round-1 opening earns at pass (VP_CHARGES charges each), plus situation terms:
#   2 credits + QIC (9): the Rebellion ship within setup reach (its 3-QIC tech action, L3-8), or ore to spare.
#   1 terraform (12): cheap planets in reach that all need a step (no home-type planet in reach).
#   2 power tokens + ore (2): with ore + knowledge (L4-18 below), more with round-1 instant Gaia forming (tokens managed early) or the Twilight
#     ship in reach (3 power + 2 tokens toward its artifact; user).
#   range +3 (8) without a +3-only target and instant Gaia (5) that does not work keep a fallback ("3·2는 너무 작다").
#   User (same night): "사거리 3이 안 맞는 경우가 있나? 더 적은 칸에서 쓰거나 QIC까지 써서 더 멀리" — LF04 L4-18 (lf03-lf04-
#     goals-round1.md:49) puts QIC, range, 1 terraform and instant Gaia in the round-1 top group and 4 power, 2 tokens,
#     ore + knowledge next: range +3 keeps its full value always (a +3-only target adds RANGE_TARGET), 2 tokens sit
#     with ore + knowledge.
BOOSTER_CHARGES = {9: 9.4, 12: 8.4, 8: 9.0, 5: 8.0, 13: 8.0, 2: 8.0, 4: 4.0, 3: 4.0, 7: 4.0, 1: 4.0, 6: 4.0, 10: 4.0,
                   11: 4.8, 14: 3.6}
RANGE_TARGET = 1.0
BOOSTER_PASS_COUNTS = {3: ('M', 1), 7: ('TS', 2), 1: ('RL', 3), 4: ('big', 4)}   # pass VP per counted building
# Debate 1/1: LF02's 1.5 charges a VP is the round 4-5 rate and "1–4R은 충전이 점수보다 좋다" (lf01-lf02-value-table.md
# :20-26), so a round-1 pass VP is discounted. 1.0 is the bot's reading (the source gives no round-1 number).
VP_CHARGES = 1.0
# bigbooster_value (owner 2026-12-14, E715): "큰건물 안지을거면 광산 1점으로, 근데 다른게 좋은게 없으면 4파워를 보고서라도 가".
# Planned big building: full pass points. None planned: just below the mine 1-VP booster (when open) and above a plain
# 4-charge booster; the 0.01 is an ordinal tie-break for its 4 power (power-action denial), not a measured value.
BIG_POWER_DENIAL = 0.01
PLANET_TYPES_BOOSTER = 10
PLANET_TYPES_R1 = 2                # planet types held after a round-1 opening (home + one expansion type)
FORMER_BOOSTER = 6
RANGE_BOOSTER = 8
BIG_BUILDING_BOOSTER = 4
POWER_TOKEN_BOOSTER = 2
RANGE_BOOSTER_EXTRA = 3
INSTANT_GAIA_FALLBACK = 5.0        # instant Gaia that does not work in round 1
INSTANT_GAIA_ASTEROID = 1.0
QIC_REBELLION = 2.0
QIC_ORE = 1.0
QIC_ORE_FROM = 5                   # ore held at the pick
TERRAFORM_NEEDED = 2.0
TOKENS_EARLY_GAIA = 2.0
TOKENS_TWILIGHT = 2.0
BIG_BUILDING_ROUND = 'UpgradeLargeBuilding'
GOOD_GAIA_TILES = frozenset({10})  # the charge-4 tile; faction TILE_PREFS 'prefer' add theirs
try:
    from booster_prefs import FACTION_BOOSTER_PREFS
except ImportError:
    FACTION_BOOSTER_PREFS = {}


def _sites(player):
    return [s['hex'] for s in player['structures'] if s.get('hex')]


def _good_gaia_tiles(prefs):
    # known-bad 24 (lab 112b pair-002): a tile the faction avoids is no round-1 Gaia premise.
    return (GOOD_GAIA_TILES - set(prefs.get('not_under_gaia', ())) - set(prefs.get('avoid', ()))) | set(prefs.get('prefer', ()))


def _gaia_one_in_round_one(state, player):
    """Gaia >= 1 now, a Gaia-track faction, or a good tech tile under the Gaia track / 4 knowledge for a step in round 1."""
    tracks = player.get('research_tracks') or {}
    if tracks.get('gaia', 0) >= 1 or 'gaia' in _faction_tracks(player):
        return True
    slots = (state.get('research_board') or {}).get('tech_tile_slots') or []
    good = _good_gaia_tiles(TILE_PREFS.get(player['faction'], {}))
    if len(slots) > GAIA_SLOT and slots[GAIA_SLOT] in good:
        return True
    return player['resources'].get('knowledge', 0) >= 4


def _in_reach(state, player, reach, kinds):
    from strategy_teacher import distance
    sites = _sites(player)
    return [c for c, cell in state['board']['hexes'].items()
            if _free_planet(cell) and cell['planet']['planet_type'] in kinds
            and any(distance(s, c) <= reach for s in sites)]


def _range_booster_target(state, player, gaia_ok):
    """A valuable target that only the range +3 booster reaches."""
    from strategy_teacher import distance
    sites = _sites(player)
    if not sites:
        return False
    base = _reach(player)
    home = _home_type(player)

    def only_plus3(c):
        d = min(distance(s, c) for s in sites)
        return base < d <= base + RANGE_BOOSTER_EXTRA
    for c, cell in state['board']['hexes'].items():
        if not _free_planet(cell) or not only_plus3(c):
            continue
        kind = cell['planet']['planet_type']
        if kind == 'Gaia' or _cheap_planet(home, kind) or (kind == 'Transdim' and gaia_ok):
            return True
    return any(only_plus3(c) for c in (state['board'].get('spaceship_tiles') or {}).values())


def _needs_booster(booster):
    """Switch needs_per_booster (Codex 12-14, E710): a starting booster's value reads the opening plan that booster itself
    allows (its booster needs as if held), not the plan of "any open booster" - an ore-booster opening must not lend its
    pass points to the big-building booster. None (the old reading) while the switch is off."""
    return booster if _guide.get('needs_per_booster') else None


def booster_tier_key(snapshot, booster):
    """Sort key of `booster` at the starting-booster pick (higher first), debate 1/1: the required orders first —
    (the big-building booster with the round-1 big-building tile, a faction's guide-fixed first booster), then the tier
    with the faction preference inside."""
    state = snapshot['state']
    player = state['players'][snapshot['player']]
    tiles = state.get('round_tiles') or []
    required = int(booster == BIG_BUILDING_BOOSTER and bool(tiles) and tiles[0].get('condition') == BIG_BUILDING_ROUND)
    if required and _guide.get('bigbooster_value'):      # E707: round-tile priority only with a planned big building
        required = int(_opening_counts(snapshot, player, _needs_booster(booster)).get('big', 0) >= 1)
    first = int(booster in _faction_first_boosters(snapshot, player))
    needed = int(booster in opening_needs_boosters(snapshot))          # opening_needs (E486), 0 while it is off
    return (required, first, needed, booster_tier_value(snapshot, booster))


def _faction_first_boosters(snapshot, player):
    """Boosters a faction source names as the best at this start (PG08-T05: Geodens opening the institute in round 1
    take the step booster)."""
    if player['faction'] == 'Geodens' and _opening_builds_pi(snapshot, player):
        return (TERRAFORM_BOOSTER,)
    if _guide.get('bescods_rules') and player['faction'] == 'Bescods':      # R2-1: ore + knowledge booster (E653)
        import bescods_rules
        return bescods_rules.first_boosters(player)
    if _guide.get('hadschhallas_rules') and player['faction'] == 'HadschHallas':   # R2-1: ore + knowledge (E660)
        import hadschhallas_rules
        return hadschhallas_rules.first_boosters(player)
    if _guide.get('gleens_rules') and player['faction'] == 'Gleens':          # R2-1: range +3 booster (E662)
        import gleens_rules
        return gleens_rules.first_boosters(player)
    if _guide.get('nevlas_rules') and player['faction'] == 'Nevlas':          # R2-1: power 4 + big buildings (E664)
        import nevlas_rules
        return nevlas_rules.first_boosters(player)
    if _guide.get('xenos_rules') and player['faction'] == 'Xenos':            # R2-1: QIC, 4th seat step/range (E669)
        import xenos_rules
        return xenos_rules.first_boosters(snapshot, player)
    if _guide.get('taklons_rules') and player['faction'] == 'Taklons':        # R2-1: power 4 + big buildings, 1 knowledge + lab (E671)
        import taklons_rules
        return taklons_rules.first_boosters(player)
    if _guide.get('darkanians_rules') and player['faction'] == 'Darkanians':   # R2-1: 1-terraforming booster, instant Gaia (E676)
        import darkanians_rules
        return darkanians_rules.first_boosters(snapshot, player)
    if _guide.get('tinkeroids_rules') and player['faction'] == 'Tinkeroids':   # R2-1: 1-terraforming booster, instant Gaia (E679)
        import tinkeroids_rules
        return tinkeroids_rules.first_boosters(snapshot, player)
    return ()


def _first_opening_labels(snapshot, player, booster=None):
    """The opening order the teacher's own opening goals use (debate 1/1): guide_opening_labels (Darkanian supply,
    the tech-federation branch of Terrans / Xenos / Moweyds, RESOLVED_OPENINGS), else the Lost Fleet table."""
    faction = player['faction']
    return guide_opening_labels(faction, snapshot, booster) or LOST_FLEET_OPENINGS.get(faction, ())


def _opening_builds_pi(snapshot, player):
    labels = _first_opening_labels(snapshot, player)
    return bool(labels) and 'PI' in labels[0]


def _opening_counts(snapshot, player, booster=None):
    """Buildings at the end of round 1 by the faction's first opening label ('1PI+1TS+2M' -> {'PI': 1, 'TS': 1, 'M': 2,
    'big': 1}); {} without a label. `booster`: the first label as if that starting booster were taken."""
    labels = _first_opening_labels(snapshot, player, booster)
    counts = {}
    for part in (labels[0].split('+') if labels else ()):
        digits = ''.join(ch for ch in part if ch.isdigit())
        kind = part[len(digits):]
        counts[kind] = counts.get(kind, 0) + int(digits or 1)
    if counts:
        counts['big'] = counts.get('PI', 0) + counts.get('AC', 0)
    return counts


def _formers_at_pass(state, player):
    """Gaiaformers expected at the round-1 pass (debate 1/1: not from 4 knowledge alone): held now, or Gaia 1 planned —
    a Gaia-track faction or a good tech tile under the Gaia track — with a Transdim planet in reach to form."""
    held = max(0, player.get('gaiaformers_total', 0) - player['resources'].get('spent_gaia_formers', 0))
    if held:
        return held
    tracks = player.get('research_tracks') or {}
    slots = (state.get('research_board') or {}).get('tech_tile_slots') or []
    good = _good_gaia_tiles(TILE_PREFS.get(player['faction'], {}))
    planned = tracks.get('gaia', 0) >= 1 or 'gaia' in _faction_tracks(player) \
        or (len(slots) > GAIA_SLOT and slots[GAIA_SLOT] in good)
    return int(planned and bool(_in_reach(state, player, _gaia_reach(player), ('Transdim',))))


def _gaia_reach(player):
    """Reach for a round-1 Gaia forming: navigation plus one QIC's range when a QIC is held (user: "제노스가 즉시 포밍을
    가져가는 경우" — 108d p002 g1 Xenos had two Transdim planets at 3 with navigation 1)."""
    return _reach(player) + (QIC_RANGE if player['resources'].get('qic', 0) >= 1 else 0)


def _asteroid_after_forming(state, player):
    """Debate 1/1: the former goes to an Asteroid only after the Gaia mine (Lost Fleet p.14), so the Asteroid must be in
    reach from our sites or the formed Transdim planet with the QIC left after the forming's own range QIC. The mine's
    ore and credits are not checked here (the opening's resources)."""
    from strategy_teacher import distance
    reach = _reach(player)
    qic = player['resources'].get('qic', 0)
    sites = _sites(player)
    near = _in_reach(state, player, reach, ('Transdim',))
    targets = near or _in_reach(state, player, _gaia_reach(player), ('Transdim',))
    left = qic - (0 if near else 1)
    far = reach + (QIC_RANGE if left >= 1 else 0)
    for formed in targets:
        bases = [*sites, formed]
        if any(_free_planet(cell) and cell['planet']['planet_type'] == 'Asteroid'
               and any(distance(b, c) <= far for b in bases) for c, cell in state['board']['hexes'].items()):
            return True
    return False


def _ship_in_reach(state, player, ship):
    from strategy_teacher import distance
    at = (state['board'].get('spaceship_tiles') or {}).get(ship)
    return at is not None and any(distance(s, at) <= SHIP_SETUP_RANGE for s in _sites(player))


def booster_tier_value(snapshot, booster):
    """Value of `booster` in charges for the seat to move at the starting-booster pick (higher first)."""
    state = snapshot['state']
    player = state['players'][snapshot['player']]
    gaia_ok = _gaia_one_in_round_one(state, player)
    reach = _reach(player)
    value = BOOSTER_CHARGES.get(booster, 0.0)
    counts = _opening_counts(snapshot, player, _needs_booster(booster))
    if _guide.get('bigbooster_value') and booster == BIG_BUILDING_BOOSTER:
        if counts.get('big', 0) >= 1:
            value += VP_CHARGES * BOOSTER_PASS_COUNTS[booster][1] * counts['big']
        else:
            value += BIG_POWER_DENIAL
            if any(c['action'].get('type') == 'SelectStartingBooster' and c['action'].get('booster_id') == 3
                   for c in snapshot['candidates']):
                value = min(value, booster_tier_value(snapshot, 3) - BIG_POWER_DENIAL)
    elif booster in BOOSTER_PASS_COUNTS:
        kind, vp = BOOSTER_PASS_COUNTS[booster]
        value += VP_CHARGES * vp * counts.get(kind, 0)
    elif booster == PLANET_TYPES_BOOSTER:
        value += VP_CHARGES * PLANET_TYPES_R1
    elif booster == FORMER_BOOSTER:
        value += VP_CHARGES * 3 * _formers_at_pass(state, player)
    elif booster == RANGE_BOOSTER:
        value += RANGE_TARGET * _range_booster_target(state, player, gaia_ok)
    elif booster == INSTANT_GAIA_BOOSTER:
        if gaia_ok and _in_reach(state, player, _gaia_reach(player), ('Transdim',)):
            value += INSTANT_GAIA_ASTEROID * _asteroid_after_forming(state, player)
        else:
            value = INSTANT_GAIA_FALLBACK
    elif booster == CREDIT_QIC_BOOSTER:
        value += QIC_REBELLION * _ship_in_reach(state, player, 'Rebellion')
        value += QIC_ORE * (player['resources'].get('ore', 0) >= QIC_ORE_FROM)
    elif booster == TERRAFORM_BOOSTER:
        from economy.teacher import RING
        home = _home_type(player)
        free = [state['board']['hexes'][c]['planet']['planet_type'] for c in _in_reach(state, player, reach, tuple(RING))]
        if home not in free and any(_cheap_planet(home, k) for k in free):
            value += TERRAFORM_NEEDED
    elif booster == POWER_TOKEN_BOOSTER:
        if gaia_ok and _in_reach(state, player, _gaia_reach(player), ('Transdim',)):
            value += TOKENS_EARLY_GAIA
        if _ship_in_reach(state, player, 'Twilight'):
            value += TOKENS_TWILIGHT
    pref = FACTION_BOOSTER_PREFS.get(player['faction'], {}).get(booster, 0.0)
    if _guide.get('lantids_rules') and player['faction'] == 'Lantids':          # R2-2 big-building booster (E670)
        import lantids_rules
        pref = lantids_rules.booster_pref(booster, pref)
    if _guide.get('taklons_rules') and player['faction'] == 'Taklons':          # R2-1 range booster second (E671)
        import taklons_rules
        pref = taklons_rules.booster_pref(snapshot, player, booster, pref)
    if _guide.get('terrans_rules') and player['faction'] == 'Terrans':          # R2-2 ore + 2 tokens booster no longer avoided (E672)
        import terrans_rules
        pref = terrans_rules.booster_pref(booster, pref)
    if _guide.get('geodens_rules') and player['faction'] == 'Geodens':          # R2-1/R2-3 range booster, not terraforming (E673)
        import geodens_rules
        pref = geodens_rules.booster_pref(booster, pref)
    if _guide.get('darkanians_rules') and player['faction'] == 'Darkanians':    # R2-1 12 before 5 among the first boosters (E676)
        import darkanians_rules
        pref = darkanians_rules.booster_pref(snapshot, player, booster, pref)
    if _guide.get('tinkeroids_rules') and player['faction'] == 'Tinkeroids':    # R2-1 12 before 5 among the first boosters (E679)
        import tinkeroids_rules
        pref = tinkeroids_rules.booster_pref(snapshot, player, booster, pref)
    return value + pref


def booster_tier_scores(env, snapshot, scores):
    """ships_menu1_all_tier: order the open starting boosters by booster_tier_value (scores permuted, as
    start_booster5_scores); booster_tier_budget then stops after the first comparison, so the top is taken."""
    from current_actions.conservation import blocked
    if not _guide['booster_tier'] or snapshot.get('player') is None or not _setup_booster(snapshot):
        return scores
    picks = {i: c['action']['booster_id'] for i, c in enumerate(snapshot['candidates'])
             if c['action'].get('type') == 'SelectStartingBooster' and not blocked(scores[i])}
    if not picks:
        return scores
    key = {i: booster_tier_key(snapshot, b) for i, b in picks.items()}
    order = sorted(picks, key=lambda i: (key[i], scores[i][0]), reverse=True)
    slots = sorted(picks, key=lambda i: -scores[i][0])
    lifted = list(scores)
    for i, j in zip(order, slots):
        lifted[i] = (scores[j][0], f'{scores[i][1]}; booster tier {key[i]}', *scores[i][2:])
    return lifted


def booster_tier_pick(snapshot):
    """Candidate index of the starting booster booster_tier takes, None when this is not an mj01 booster pick."""
    if not _guide['booster_tier'] or snapshot.get('player') is None or not _setup_booster(snapshot):
        return None
    picks = {i: c['action']['booster_id'] for i, c in enumerate(snapshot['candidates'])
             if c['action'].get('type') == 'SelectStartingBooster'}
    player = snapshot['state']['players'][snapshot['player']]
    if _guide.get('xenos_rules') and player['faction'] == 'Xenos':            # R2-1: no trading-station booster (E669)
        import xenos_rules
        kept = {i: b for i, b in picks.items() if b not in xenos_rules.banned_boosters(player)}
        picks = kept or picks
    return max(picks, key=lambda i: (booster_tier_key(snapshot, picks[i]), -i)) if picks else None


def install_booster_tier_choose():
    """Debate 1/1: budget 1 still played the first rollout (budget_teacher publish stops after it). At the pick the
    teacher returns the tier choice at once — no search, no rollout; elsewhere the installed choose."""
    from four_factions.timed import TimedPreparationTeacher
    inner = TimedPreparationTeacher.choose
    if getattr(inner, '_booster_tier', False):
        return

    def choose(self, snapshot):
        index = booster_tier_pick(snapshot)
        if index is None:
            return inner(self, snapshot)
        started = time.monotonic()
        booster = snapshot['candidates'][index]['action']['booster_id']
        self.last_scores = [(0.0, 'booster tier pick' if i == index else 'booster tier')
                            for i in range(len(snapshot['candidates']))]
        elapsed = time.monotonic() - started
        self.times[str(snapshot['player'])].append(elapsed)
        self.last_audit = {'decision_id': snapshot['decision_id'], 'index': index, 'selected_index': index,
                           'selected': f'booster-tier-{booster}', 'plans': [], 'ranking_mode': 'booster_tier',
                           'value_model': 'control', 'comparison_budget': 0, 'completed_comparisons': 0,
                           'budget_stopped': False, 'time_capped': False,
                           'timing': {'seconds': elapsed, 'quick_fallback_used': False}}
        return snapshot['decision_id'], index
    choose._booster_tier = True
    choose.__wrapped__ = inner
    TimedPreparationTeacher.choose = choose


# ── place_rules (user 2026-12-12 「규칙표 만들고 그거 대로만 배치해 부스터까지」, E634–E635) ─────────────────────────────────────────
# Starting structures by the rules table research/strategy/placement-rules-20261212.md, no search and no rollout (as booster_tier
# at the booster pick, which already runs without rollouts in the base). Key, compared in order (larger first):
#   1 near: next to an opponent's structure or a home planet an opponent still places on (P1: B16-S09 · B08-S09 · LF4-02), or
#     an allowed far start (far_start_allowed); once one of ours is near, it no longer counts (P3, start_spread E377), Lantids
#     excepted (B16-S09 · PG03-S44).
# The key is applied to every legal place; no earlier filter removes any (debate 1/1).
#   2 fed_room (owner 2026-12-16 E763): the start next to an opponent has room for a first federation, fed_room >= FED_ROOM_MIN
#     cheap planets chained from it (QIC and range booster jump once each, satellites <= FED_ROOM_SATELLITES); 0 for every
#     candidate once one of ours is near.
#   3 not boxed in (room_ok, P4): expansion_room >= PLACE_ROOM_MIN; ships are not counted (owner 2026-12-14).
#   4 faction condition (the former required step, PLACE_REQUIRED: Firaks gray in QIC reach, Bescods gray count up to 6,
#     HadschHallas a red in QIC reach, Itars two white within 2; others none), now a preference below near (owner 2026-12-14).
#   5 faction preference (section 3 of the table; bot's countable reading of each claim, see PLACE_PREFS).
#   6 expansion room + ship score (sum): cheap planets within base reach + the best single QIC landing (P2, expansion_room), plus
#     the ship score (2 direct in base reach, 1 with one QIC, 1 via a cheap planet within base reach of the ship; owner 2026-12-13).
#   7 ship tie-break: score, fitting ship, closer (place_ship_score).
# Ties: lower candidate index.
PLACE_ROOM_MIN = 1   # not boxed in (P4): at least one cheap free planet in expansion_room (base reach or one QIC landing); breadth is compared in step 5; ships do not count (owner 2026-12-14, E711: "퍼질 수만 있으면 길이 하나만 있어도 상관 없다")
FED_ROOM_MIN = 4          # owner 2026-12-16 E763 「좀 넓은 범위로 4개」: cheap planets chained from the near start
FED_ROOM_SATELLITES = 4   # first-federation satellite cap (E732)
ITARS_COUNCIL_TRANSDIM = 2     # PG23-S20: a council opening wants at least 2 transdim within 2 (yes/no, owner 2026-12-14 E713)
PLACE_BESCODS_GOAL = 6         # PG13-S13: 6 gray is the goal (below 4 fails, 5 good)
PLACE_REQUIRED = frozenset({'Firaks', 'Bescods', 'HadschHallas', 'Itars'})   # factions with a required condition (place_required)
PLACE_NEIGHBOUR_FACTIONS = frozenset({'Lantids', 'Nevlas', 'Taklons'})   # PG03-S44 · B08-S09/PG03-S47 · PG03-S19
PLACE_GAIA_FACTIONS = frozenset({'Ambas', 'Ivits'})     # sector 7 = two Gaia planets within 2 (PG20-S05 · PG22-S03); HadschHallas has its own branch


def _planets_near(state, coord, kinds, reach):
    from strategy_teacher import distance
    return sum(1 for c, cell in state['board']['hexes'].items()
               if c != coord and _free_planet(cell) and cell['planet']['planet_type'] in kinds and distance(coord, c) <= reach)


def _opponents_near(state, actor, coord):
    from strategy_teacher import distance
    return len({s['owner'] for c, cell in state['board']['hexes'].items() if distance(c, coord) <= NEXT_TO_OPPONENT
                for s in cell['structures'] if s['owner'] != actor})


def place_pref(state, actor, coord, home):
    """Section 3 of the placement rules table as one count per faction (0 for factions without a countable claim)."""
    faction = state['players'][actor]['faction']
    if faction in PLACE_NEIGHBOUR_FACTIONS:
        sites = _future_opponent_sites(state, actor)
        return _opponents_near(state, actor, coord) + sum(1 for c in sites if c != coord and _near_sites(state, actor, coord, [c]))
    if faction in PLACE_GAIA_FACTIONS:
        return _planets_near(state, coord, {'Gaia'}, 2)
    if faction == 'HadschHallas':                               # PG19-S05 red pair within 3 · PG19-S09 sector 7 (two Gaia within 2)
        return min(_planets_near(state, coord, {home}, 3), 2) + _planets_near(state, coord, {'Gaia'}, 2)
    if faction in ('BalTaks', 'Terrans'):                       # PG03-S30 transdim beside the start · PG03-S41
        return 2*_planets_near(state, coord, {'Transdim'}, 1) + _planets_near(state, coord, {'Transdim'}, 2)
    if faction == 'Gleens':                                     # PG04-S09 yellow and Gaia within 2
        return _planets_near(state, coord, {home, 'Gaia'}, 2)
    if faction == 'Itars':                                      # PG23-S10 white within 1-2 · PG23-S20 transdim beside, +1 if council-capable (>=2 transdim within 2, yes/no)
        return (_planets_near(state, coord, {home}, 2) + _planets_near(state, coord, {'Transdim'}, 1)
                + (1 if _planets_near(state, coord, {'Transdim'}, 2) >= ITARS_COUNCIL_TRANSDIM else 0))
    if faction == 'Geodens':                                    # PG03-S32 terraforming targets right beside
        from economy.teacher import RING
        return _planets_near(state, coord, set(RING) - {home}, 1)
    if faction == 'Xenos':                                      # PG03-S27 many yellow within QIC distance
        count = _planets_near(state, coord, {home}, _base_reach(state['players'][actor]) + QIC_RANGE)
        if _guide.get('xenos_rules'):                           # R1-1 third mine beside an orange / brown rival (E669)
            import xenos_rules
            count = xenos_rules.third_mine_pref(state, actor, coord, count)
        return count
    return 0


def place_ship_score(state, actor, coord):
    """(score, fit rank, -distance) of the best ship for a start place (owner 2026-12-13): score 2 when the start mine reaches
    the ship within base reach, 1 with one QIC (LF04 L4-4), 1 when a cheap planet within base reach of the ship can be taken
    in round 1 (base reach, or one QIC) and entered in round 2; (0, 0, 0) with no fitting ship."""
    from faction_teachers.profiles import profiles
    from strategy_teacher import distance
    player = state['players'][actor]
    ships = state['board'].get('spaceship_tiles') or {}
    if not ships:
        return (0, 0, 0)
    order = _ship_fit(state, player)
    base = _base_reach(player)
    has_qic = (player.get('resources') or {}).get('qic', 0) >= 1
    profile = profiles().get(player['faction'])
    cheap = []
    if profile:
        for c, cell in state['board']['hexes'].items():
            if c != coord and _free_planet(cell) and _cheap_planet(profile.home, cell['planet']['planet_type']):
                d = distance(coord, c)
                if d <= base or (has_qic and d <= base + QIC_RANGE):
                    cheap.append(c)
    best = (0, 0, 0)
    for ship, at in ships.items():
        if ship not in order:
            continue
        d = distance(coord, at)
        if d <= base:
            score = 2
        elif has_qic and d <= base + QIC_RANGE:
            score = 1
        else:
            score = int(any(distance(c, at) <= base for c in cheap))
        best = max(best, (score, len(order)-order.index(ship), -d))
    return best


def place_required(state, actor, coord, home):
    """Step 3 of the place key: the faction's one required minimum (PLACE_REQUIRED), 1 for every other faction."""
    from strategy_teacher import distance
    player = state['players'][actor]
    faction = player['faction']
    jump = _base_reach(player) + QIC_RANGE
    if faction == 'Firaks':                                     # PG03-S06 gray within base reach + one QIC jump
        return int(_planets_near(state, coord, {home}, jump) >= 1)
    if faction == 'Bescods':
        mine = [s['hex'] for s in player['structures'] if s.get('hex')]
        seen = {c for c, cell in state['board']['hexes'].items() if c != coord and _free_planet(cell)
                and cell['planet']['planet_type'] == home and any(distance(h, c) <= jump for h in [coord, *mine])}
        # debate 1/1: PG13-S13 is a faction-choice threshold, so here a preference count (more is better up to the
        # goal of 6), not a ban; when every place is below 4 the next keys decide.
        return min(len(seen) + len(mine) + 1, PLACE_BESCODS_GOAL)
    if faction == 'HadschHallas':                               # PG03-S34 one red within QIC distance is enough
        return int(_planets_near(state, coord, {home}, jump) >= 1)
    if faction == 'Itars':                                      # PG23-S10 two white within 1-2 is enough
        return int(_planets_near(state, coord, {home}, 2) >= 2)
    return 1                                                    # no required condition in the sources


PLACE_STEPS = ('near', 'fed_room', 'room_ok', 'required', 'pref', 'room_ship', 'ship_tie')   # the seven place_rules_key elements in order


def place_rules_split(keys, index):
    """Name of the first step where the pick's key differs from the best other candidate's key ('index' when equal,
    None without another candidate). keys: {candidate index: key tuple}."""
    others = [i for i in keys if i != index]
    if not others:
        return None
    best = keys[max(others, key=lambda i: (keys[i], -i))]
    for name, mine, other in zip(PLACE_STEPS, keys[index], best):
        if mine != other:
            return name
    return 'index'


def place_rules_key(state, actor, coord):
    from faction_teachers.profiles import profiles
    from strategy_teacher import distance
    player = state['players'][actor]
    profile = profiles().get(player['faction'])
    home = profile.home if profile else None
    mine = [s['hex'] for s in player['structures'] if s.get('hex')]
    required = place_required(state, actor, coord, home)
    sites = _future_opponent_sites(state, actor)
    near_now = lambda c: _next_to_opponent(state, actor, c) or _near_sites(state, actor, c, sites)
    near = 0
    fed_ok = 0
    if player['faction'] in START_SPREAD_EXCEPT or not any(near_now(h) for h in mine):
        near = int(near_now(coord) or far_start_allowed(state, actor, coord))
        fed_ok = int(fed_room(state, actor, coord) >= FED_ROOM_MIN)
    ship = place_ship_score(state, actor, coord)
    room = expansion_room(state, actor, coord)
    room_ok = int(room >= PLACE_ROOM_MIN)
    return (near, fed_ok, room_ok, required, place_pref(state, actor, coord, home), room + ship[0], ship)


def place_rules_pick(snapshot):
    """Candidate index of the starting structure place_rules takes, None when the switch is off or this is no placement."""
    if not _guide.get('place_rules') or snapshot.get('player') is None:
        return None
    places = {i: c['action']['coord'] for i, c in enumerate(snapshot['candidates'])
              if c['action'].get('type') == 'PlaceStartingStructure'}
    if not places:
        return None
    state, actor = snapshot['state'], snapshot['player']
    return max(places, key=lambda i: (place_rules_key(state, actor, places[i]), -i))


def install_place_rules_choose():
    """At a starting-structure placement the teacher returns the rules pick at once (no search, no rollout)."""
    from four_factions.timed import TimedPreparationTeacher
    inner = TimedPreparationTeacher.choose
    if getattr(inner, '_place_rules', False):
        return

    def choose(self, snapshot):
        index = place_rules_pick(snapshot)
        if index is None:
            return inner(self, snapshot)
        started = time.monotonic()
        switch_hit('place_rules', snapshot)
        coord = snapshot['candidates'][index]['action']['coord']
        keys = {i: place_rules_key(snapshot['state'], snapshot['player'], c['action']['coord'])
                for i, c in enumerate(snapshot['candidates']) if c['action'].get('type') == 'PlaceStartingStructure'}
        key = keys[index]
        self.last_scores = [(0.0, f'place rules pick {key}' if i == index else
                             f'place rules {keys[i]}' if i in keys else 'place rules')
                            for i in range(len(snapshot['candidates']))]
        elapsed = time.monotonic() - started
        self.times[str(snapshot['player'])].append(elapsed)
        self.last_audit = {'decision_id': snapshot['decision_id'], 'index': index, 'selected_index': index,
                           'selected': f'place-rules-{coord}', 'plans': [], 'ranking_mode': 'place_rules',
                           'value_model': 'control', 'comparison_budget': 0, 'completed_comparisons': 0,
                           'budget_stopped': False, 'time_capped': False, 'place_rules_key': list(key),
                           'place_rules_steps': list(PLACE_STEPS),
                           'place_rules_keys': {str(snapshot['candidates'][i]['action']['coord']): [list(e) if isinstance(e, tuple) else e for e in k]
                                                for i, k in keys.items()},
                           'place_rules_split': place_rules_split(keys, index),
                           'timing': {'seconds': elapsed, 'quick_fallback_used': False}}
        return snapshot['decision_id'], index
    choose._place_rules = True
    choose.__wrapped__ = inner
    TimedPreparationTeacher.choose = choose


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier(seed, **kwargs):
    """Teacher factory: ships_menu1_all + booster_tier (user 2026-10-25 night, E117; lab 110 all four seats)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all(seed, **kwargs)
    _guide['booster_tier'] = True
    _wrap_rank('_booster_tier', booster_tier_scores)     # explain_decision's ranking shows the same order
    install_booster_tier_choose()
    return teacher


def pass_last_scores(env, snapshot, scores):
    """pass_last (lab 132e, HANDOFF E281; opt-in): in the action phase, when every other seat has passed, the
    highest unblocked score is a Pass and an unblocked non-Pass candidate scores above 0, the unblocked Pass
    candidates drop below the lowest of those positive candidates (still above 0, their own order kept). The last
    pass gets its pass points and the next income whenever it is played, so it must not outrank what still pays.
    While any other seat has not passed the scores are returned as given (debate 1/1: only the diagnosed case).
    The lifted reason carries the pre-flag score as `(from <score>)`."""
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if not _guide['pass_last'] or actor is None or 'ActionPhase' not in state['phase']:
        return scores
    if not all(seat.get('passed') for n, seat in enumerate(state['players']) if n != actor):
        return scores
    candidates = snapshot['candidates']
    free = [i for i in range(len(candidates)) if not blocked(scores[i])]
    passes = [i for i in free if candidates[i]['action'].get('type') == 'Pass']
    others = [i for i in free if candidates[i]['action'].get('type') != 'Pass']
    positive = [i for i in others if scores[i][0] > 0]
    if not passes or not positive:
        return scores
    if max(scores[i][0] for i in passes) < max(scores[i][0] for i in others):
        return scores
    floor = min(scores[i][0] for i in positive)
    lifted = list(scores)
    for k, i in enumerate(sorted(passes, key=lambda i: (-scores[i][0], i))):
        lifted[i] = (floor/(k+2), f'{scores[i][1]}; pass_last: {len(positive)} positive first (from {scores[i][0]!r})',
                     *scores[i][2:])
    return lifted


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_passlast(seed, **kwargs):
    """Teacher factory: ships_menu1_all_tier + pass_last (lab 132e, E281; opt-in, not in the deployment stack)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier(seed, **kwargs)
    _guide['pass_last'] = True
    _wrap_rank('_pass_last', pass_last_scores)
    return teacher


# ship_now (lab 132g, HANDOFF E286; opt-in). guide_value.ships_value prices an explored ship at its best table action
# once for every round left *including this one*, whether or not anything can be played on it this round: the round-5
# Rebellion entry is 2 x 5.2 / 1.5 - 5 VP = +1.93 and is worth -1.53 once round 6 starts (132f flip-229: the only ship
# action left that round was credits + QIC, 0.93). When the explorer moves again right after the entry (the fork's next
# decision is its own, same round: every other seat has passed), this round's share of the table value counts only up
# to the best base-ranking score among the candidates the entry opened (not legal before it, Pass excluded):
# share -> min(share, max(0, best opened)). The shares of the later rounds stay. With another seat to move next the
# score is returned as given (their moves come first; like pass_last, only the diagnosed case).
# Widened after lab 132h (E288): counting only the new candidates missed the conversion that was already legal and
# leads to the ship action (power -> QIC 12.46, then the Rebellion tech tile 17.33; two rollouts fell 143.40 -> 138.60).
# A candidate that was legal before the entry now counts by what the entry added to it:
# min(score after, score after - score before), both from the base ranking; blocked before = counted like a new one.
def ship_now_scores(env, snapshot, scores, rank_after, rank_before=None):
    """rank_after(branch, after) -> the base ranking of the position after the entry (no side effects on the caller).
    rank_before() -> the base ranking of this position, the same scale as rank_after (default: `scores`); asked at
    most once, and only when an entry leaves the move with the explorer."""
    import guide_value as gv
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if not _guide['ship_now'] or actor is None or 'ActionPhase' not in state['phase']:
        return scores
    candidates = snapshot['candidates']
    entries = [i for i, c in enumerate(candidates) if str(c['action'].get('type')).endswith('ExploreSpaceship')
               and not blocked(scores[i]) and scores[i][0] > 0]
    if not entries:
        return scores
    before = {json.dumps(c['action'], sort_keys=True): k for k, c in enumerate(candidates)}
    held = set(state['players'][actor].get('explored_ships') or ())
    lifted = list(scores)
    base = None
    for i in entries:
        branch = env.fork(snapshot['decision_id'], i)
        after = json.loads(branch.snapshot_json())
        if (after.get('player') != actor or 'ActionPhase' not in after['state']['phase']
                or after['state']['round'] != state['round']):
            continue
        new = set(after['state']['players'][actor].get('explored_ships') or ()) - held
        if not new:
            continue
        if _guide['lf_tables']:
            share = gv.to_vp(state, sum(gv.SHIP_ACTION_NET.get(ship, gv.SHIP_ACTION_GAIN) for ship in new))
        else:
            share = gv.to_vp(state, gv.SHIP_ACTION_GAIN*len(new))
        ranked = rank_after(branch, after)
        if base is None:
            base = scores if rank_before is None else rank_before()
        opened, raised = [], []
        for j, d in enumerate(after['candidates']):
            if d['action'].get('type') == 'Pass' or blocked(ranked[j]):
                continue
            k = before.get(json.dumps(d['action'], sort_keys=True))
            if k is None or blocked(base[k]):
                opened.append(ranked[j][0])
            elif ranked[j][0] > base[k][0]:
                raised.append(min(ranked[j][0], ranked[j][0]-base[k][0]))
        used = min(share, max(0.0, max(opened+raised, default=0.0)))
        if used >= share:
            continue
        lifted[i] = (scores[i][0]-share+used, f"{scores[i][1]}; ship_now: this round's share {share:.2f} -> {used:.2f} "
                     f'({len(opened)} opened, {len(raised)} raised)', *scores[i][2:])
    return lifted if lifted != scores else scores


def install_ship_now():
    """Wrap Policies.rank with ship_now_scores (like _wrap_rank, plus the base ranking of the fork on a clone of the
    policies, so the proof memory and the wrappers' own state of the decision being ranked are untouched)."""
    import four_factions.preparation as p
    inner_rank = p.Policies.rank
    if getattr(inner_rank, '_ship_now', False):
        return
    base_rank = getattr(inner_rank, '__wrapped__', inner_rank)

    def rank(self, env, snapshot):
        return ship_now_scores(env, snapshot, inner_rank(self, env, snapshot),
                               lambda branch, after: base_rank(self.clone(), branch, after),
                               lambda: base_rank(self.clone(), env, snapshot))
    for name, value in vars(inner_rank).items():
        if name.startswith('_') and isinstance(value, bool):
            setattr(rank, name, value)
    rank.__wrapped__ = base_rank
    rank._ship_now = True
    p.Policies.rank = rank


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_passlast_shipnow(seed, **kwargs):
    """Teacher factory: ships_menu1_all_tier + ship_now + pass_last (lab 132h, E286; opt-in, not in the deployment
    stack). ship_now is wrapped first so pass_last sees the lowered entry."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier(seed, **kwargs)
    _guide['ship_now'] = True
    install_ship_now()
    _guide['pass_last'] = True
    _wrap_rank('_pass_last', pass_last_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_passlast_shipnow_chargephase(seed, **kwargs):
    """Teacher factory: ..._all_tier_passlast_shipnow + charge_phase (lab 132k, E293/E294; opt-in, not in the
    deployment stack): the state value keeps its pass term while a charge offer is pending (see _action_phase)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_passlast_shipnow(seed, **kwargs)
    _guide['charge_phase'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all(seed, **kwargs):
    """Teacher factory: every faction part the sources gave so far on top of ships_menu1 (user 2026-10-24 "일단
    반영할거 다 반영해봐", E103; integrate first, fix by replays): ..._byfaction_guide_res (CANDIDATE, GUIDE, SOURCE
    and RESOLVED parts) plus WEAK_FACTION_PARTS, then plan_menu with one front slot as in ships_menu1."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide_res(seed, **kwargs)
    _guide['weak_factions'] = True
    _guide['mj01'] = True      # E104: the MJ01 Lost Fleet track corrections (MJ_TRACK_CAPS)
    install_setup_places()     # lab 106: every open start place is rolled out once
    install_setup_no_bgg()     # ... and the BGG opening path no longer fills setup slots
    install_setup_no_converge()    # lab 108c: no adaptive early stop at a setup choice
    install_ambas_nav2()
    install_institute_first()
    _wrap_rank('_artifact_tokens', artifact_tokens_scores)
    _wrap_rank('_range_tile', range_tile_scores)
    _wrap_rank('_power_prefs', power_prefs_scores)
    _wrap_rank('_start_booster5', start_booster5_scores)
    _wrap_rank('_knowledge_to_credit', knowledge_to_credit_scores)
    # User 10-25 "넣을거 다 넣어봐 일단": the measured families not in the stack yet — ship_adjacent_mine in its E61 (ㄱ)
    # form (095), endgame_prices (096; watch round-5 ore→power, Taklons 7→41), federations (089: fed_compare +
    # fed_cluster) and green tokens (090: token_compare + track_race + race_prune); fed_remember stays last.
    _guide['ship_adjacent_mine'] = True
    _wrap_rank('_ship_adjacent_mine', ship_adjacent_mine_scores)
    _guide['endgame_prices'] = True
    _guide['fed'] = True
    _wrap_rank('_fed_cluster', fed_cluster_scores)
    install_fed_compare()
    _guide['tokens'] = True
    _wrap_rank('_track_race', track_race_scores)
    install_token_goals()
    _guide['plan_menu'] = True
    install_plan_menu()
    _guide['menu_first'] = 1
    # byfaction_guide_res already installed '_fed_remember' inside these wrappers and _wrap_rank does not move it, so
    # the federation / token comparisons would read the ranking before track_race, fed_cluster and the rest (debate
    # 1/1). A second recorder as the outermost wrapper stores the final ranking.
    _wrap_rank('_gaia_asteroid_hold', gaia_asteroid_hold_scores)    # user 10-25
    _wrap_rank('_dead_tile', dead_tile_scores)                      # lab 107 pair-005 step 24
    _wrap_rank('_booster_gaia_tile', booster_gaia_tile_scores)   # known-bad 24
    _wrap_rank('_rebellion_ts', rebellion_ts_scores)                # lab 106 pair-006 step 46
    _wrap_rank('_burn_follow_up', burn_follow_up_scores)   # known-bad 24
    _wrap_rank('_fed_remember_outer', fed_remember_scores)
    return teacher


# ── helpers kept from the removed families ─────────────────────────────────────────────
def _home_type(player):
    from faction_teachers.profiles import profiles
    return _value.HOME.get(player['faction']) or profiles()[player['faction']].home


def _terraform_steps(state, player, kind):
    """Terraforming steps from the player's home to the ring planet `kind`, None off the ring. Lost Fleet p.7:
    Darkanians 1, SpaceGiants 2, Tinkeroids/Moweyds 3 on the expensive colours (engine field; else the colours
    another seat calls home) and 1 elsewhere; base factions the ring distance."""
    from economy.teacher import RING
    if kind not in RING:
        return None
    faction = player['faction']
    if faction == 'Darkanians':
        return 1
    if faction == 'SpaceGiants':
        return 2
    if faction in ('Tinkeroids', 'Moweyds'):
        expensive = player.get('expensive_terraforming_planet_types')
        if not expensive:
            expensive = {_home_type(other) for other in state['players'] if other is not player}
        return 3 if kind in expensive else 1
    gap = abs(RING.index(_home_type(player))-RING.index(kind))
    return min(gap, 7-gap)


def _swap(lifted, scores, mine, top, why):
    """Hand `top`'s score to `mine` and `mine`'s to `top` (order only; the reason is appended)."""
    lifted[mine] = (scores[top][0], f'{scores[mine][1]}; {why}', *scores[mine][2:])
    lifted[top] = (scores[mine][0], *scores[top][1:])


# The tracks each faction's guide names (research/strategy/faction-tracks-openings.md; the four fixed
# factions from B14/B15/B10/B04 and B19, the other ten base factions from B5-02 … B17-02, Lost Fleet
# from the sheden faction articles). Read by track_income 'sweet' (_track_income_excess): Economy is
# counted at every level when it is the faction's first track, Science only when it is a guide track.
# The track_set ordering rule that also read it (when_all_tech, lab 057–060) was removed on 2026-10-19.
FACTION_TRACKS = {'Geodens': ('terraforming', 'navigation', 'economy', 'ai'),
                  'Moweyds': ('science', 'ai'),
                  'SpaceGiants': ('navigation', 'terraforming'),
                  'Tinkeroids': ('science', 'terraforming'),
                  'Darkanians': ('economy', 'navigation'),
                  'Xenos': ('gaia', 'navigation', 'economy'),
                  'Taklons': ('navigation', 'economy', 'science'),
                  'Terrans': ('navigation', 'gaia', 'economy'),
                  'Gleens': ('navigation', 'gaia'),
                  'Ambas': ('terraforming', 'economy', 'science'),
                  'Itars': ('gaia', 'economy', 'terraforming'),
                  'Nevlas': ('economy', 'science', 'navigation'),
                  'Firaks': ('economy', 'navigation', 'gaia'),
                  'BalTaks': ('gaia', 'economy', 'terraforming', 'ai'),
                  'Ivits': ('economy', 'science', 'ai'),
                  'Bescods': ('science', 'economy', 'navigation'),
                  'Lantids': ('navigation', 'science', 'ai'),
                  'HadschHallas': ('economy', 'navigation', 'science')}
# Factions whose guide tracks include Gaia (Xenos, Terrans, Gleens, Itars, Firaks, BalTaks): they keep a former early.
GAIA_RIDERS = frozenset(f for f, tracks in FACTION_TRACKS.items() if 'gaia' in tracks)
GAIA_ASTEROID_HOLD_LAST_ROUND = 3


# ── prune (user 2026-11-26, E356–E362; research/strategy/candidate-pruning-tables.md) ─────────────
# Candidates the user's tables say not to calculate at all are blocked in every ranking (root and
# rollouts). Each family falls back to its original list when the filter would leave none of it.
# Implemented: standard tiles by the E369 tier (1.2 per-faction tile class × 1.1 track on plan: 2 attack
# tracks + navigation below 2; Lost Fleet ship tiles too), only the best tier offered stays; P1, P2 (Gaia
# exception only), P4, P5 (Gleens), F1, F2, F5 (rounds 1-5). Not implemented yet: E369 exception for a
# track step that opens expansion / income / a level-5 race now (navigation below 2 is on plan already),
# 1.2 opening conditions (both sides kept), P2 sector/federation-link exceptions, P5 Lantids, F3, F4.
TRACK_KEYS = {'Terraforming': 'terraforming', 'Navigation': 'navigation', 'ArtificialIntelligence': 'ai',
              'GaiaProject': 'gaia', 'Economy': 'economy', 'Science': 'science'}


def prune_tracks(player, state=None, actor=None):
    """Tracks an off-track standard tile may advance: the first two attack tracks below their cap,
    plus Navigation while below 2 (table 1.1)."""
    levels, caps = player['research_tracks'], TRACK_CAPS.get(player['faction'], {})
    tracks = FACTION_TRACKS.get(player['faction'], ())
    if _guide.get('hadschhallas_rules') and player['faction'] == 'HadschHallas':     # R4-2 (E660)
        import hadschhallas_rules
        tracks = hadschhallas_rules.guide_tracks(player)
    if _guide.get('nevlas_rules') and player['faction'] == 'Nevlas':                 # R4-5 (E664)
        import nevlas_rules
        tracks = nevlas_rules.guide_tracks(player)
    if _guide.get('baltaks_rules') and player['faction'] == 'BalTaks':               # R4-1/R4-2 (E666)
        import baltaks_rules
        tracks = baltaks_rules.guide_tracks(player)
    ambas = _guide.get('ambas_rules') and player['faction'] == 'Ambas'
    if ambas:                                                                         # R4-1/R4-2/R4-3 (E667)
        import ambas_rules
        tracks = ambas_rules.guide_tracks(player)
    if _guide.get('itars_rules') and player['faction'] == 'Itars':                   # R4-1 / R4-8b (E668)
        import itars_rules
        tracks = itars_rules.guide_tracks(player)
        if state is not None:
            caps = itars_rules.gaia_cap(state, player, caps)
    xenos = _guide.get('xenos_rules') and player['faction'] == 'Xenos'
    if xenos:                                                                         # R4-7 Navigation 2 (E669)
        import xenos_rules
        caps = xenos_rules.track_caps(caps)
    if _guide.get('lantids_rules') and player['faction'] == 'Lantids':               # R4-3/R4-4/R4-6 (E670)
        import lantids_rules
        tracks = lantids_rules.guide_tracks(player)
        caps = lantids_rules.prune_caps(state, caps)
    if _guide.get('taklons_rules') and player['faction'] == 'Taklons':               # R4-1/R5-1 (E671)
        import taklons_rules
        tracks = taklons_rules.guide_tracks(player)
    if _guide.get('terrans_rules') and player['faction'] == 'Terrans':               # R4-1/R4-2/R4-4 (E672)
        import terrans_rules
        tracks = terrans_rules.guide_tracks(state, player)
        if state is not None:
            caps = terrans_rules.track_caps(state, player, caps)
    ivits = _guide.get('ivits_rules') and player['faction'] == 'Ivits'
    if ivits:                                                                         # R4-1/R4-3/R4-5/R8-4 (E674)
        import ivits_rules
        tracks = ivits_rules.guide_tracks(player, state)
        caps = ivits_rules.track_caps(state, player, caps)
    if _guide.get('firaks_rules') and player['faction'] == 'Firaks':                  # R4-5 AI from round 4 (E675)
        import firaks_rules
        tracks = firaks_rules.guide_tracks(player, state)
    if state is not None and _guide.get('darkanians_rules') and player['faction'] == 'Darkanians':   # R4-3b caps (E676)
        import darkanians_rules
        caps = darkanians_rules.track_caps(state, player, caps)
    if _guide.get('moweyds_rules') and player['faction'] == 'Moweyds':                # R6-1 by the opening (E677)
        import moweyds_rules
        tracks = moweyds_rules.guide_tracks(player)
    if _guide.get('tinkeroids_rules') and player['faction'] == 'Tinkeroids':          # R4-1b AI from round 4 (E679)
        import tinkeroids_rules
        tracks = tinkeroids_rules.with_ai(state, player, tracks)
    attack =[t for t in tracks
              if levels.get(t, 0) < caps.get(t, 5)][:2]
    if _guide.get('tinkeroids_rules') and player['faction'] == 'Tinkeroids' and 'ai' in tracks \
            and levels.get('ai', 0) < caps.get('ai', 5) and 'ai' not in attack:       # AI past the two-track cut (E679 debate 1/1)
        attack.append('ai')
    if _guide.get('firaks_rules') and player['faction'] == 'Firaks' and 'ai' in tracks \
            and levels.get('ai', 0) < caps.get('ai', 5) and 'ai' not in attack:       # AI past the two-track cut (E675, same cut)
        attack.append('ai')
    if levels.get('navigation', 0) < 2 and not ivits:                                 # Ivits: no Navigation (E674)
        attack.append('navigation')
    if xenos and state is not None:                                                   # R4-2/R4-6 AI, Science (E669)
        seat = actor if actor is not None else next((n for n, p in enumerate(state['players']) if p is player), None)
        if seat is not None:
            attack += [t for t in xenos_rules.extra_tracks(state, seat) if t not in attack]
    if ambas and state is not None:                                                   # R4-4/R10-3 (E667)
        attack = ambas_rules.with_gaia(state, player, attack)
    if state is not None and actor is not None and _nevlas_gaia_ok(state, actor):
        attack.append('gaia')                                                         # R5-2a (E664)
    return set(attack)


# Table 1.2 per-faction standard tiles (user E369, candidate-pruning-tables.md 1.2 · 1.4). Engine ids: 2 ore +
# charge income, 3 four credits income, 4 ore + QIC now, 5 knowledge + credit income, 6 big buildings power 4,
# 7 seven VP now, 8 VP per Gaia mine, 9 knowledge per planet type now, 10 charge-4 action, 11 free mine
# (2 terraforming), 12 navigation +1, 13 ore + 3 knowledge now. 'good' keeps both sides of a ⚔ conflict
# (BalTaks' charge-4 tile is neither good nor avoided, ⚔B4); 'avoid' is the table's 피할 것 column.
PRUNE_TILE_TABLE = {
    'Terrans': {'good': (10, 8)},
    'Taklons': {'good': (10, 2, 5, 3, 9), 'avoid': (8,), 'not_under_gaia': (10,)},
    'Geodens': {'good': (10, 3, 2), 'avoid': (8,), 'late': {9: 4}},
    'Xenos': {'good': (3, 5, 10, 2), 'avoid': (8,)},
    'Gleens': {'good': (3, 8)},
    'Ambas': {'good': (3, 6), 'avoid': (2,)},
    'Itars': {'good': (10, 8)},
    'Nevlas': {'good': (10, 2, 5, 3), 'not_under_gaia': (10,)},
    'Firaks': {'good': (2, 10, 4, 6), 'avoid': (8,)},
    'BalTaks': {'good': (4, 3, 6)},
    'Ivits': {'good': (10, 4, 6)},
    'Bescods': {'good': (5, 4, 6), 'avoid': (3,)},
    'Lantids': {'good': (3, 6), 'avoid': (10, 8)},
    'HadschHallas': {'good': (4, 2, 5), 'avoid': (3,)},
    'SpaceGiants': {'good': (11, 2, 5, 3), 'avoid': (8,)},
    'Darkanians': {'good': (2, 11)},
    'Moweyds': {'good': (2, 3, 5, 4, 8)},
    'Tinkeroids': {'good': (6, 11)},
}
PRUNE_TILE_COMMON = (13, 4, 11, 10)    # 1.2 공통: ore + 3 knowledge, this round's mine tiles, charge 4
# E369 tiers by (tile class, track on plan): lower is kept, the rest of the tile family is blocked.
# E817: a good tile off the track plan beats an ok tile on it (owner E812/E369).
PRUNE_TILE_TIERS = {('good', True): 0, ('good', False): 1, ('ok', True): 2, ('ok', False): 3,
                    ('avoid', True): 3, ('later', True): 4, ('avoid', False): 5, ('later', False): 5}


def _tile13_good(state):
    """Tile 13 (1 ore + 3 knowledge now, advance on any track) is good for every faction in every round (owner 2026-12-17, E820)."""
    return {13}


def _tile_class(state, player, tile):
    """'good' / 'ok' / 'avoid' / 'later' for one standard tile (table 1.2 with its conditions, 1.3 ship tiles)."""
    row = PRUNE_TILE_TABLE.get(player['faction'])
    good = set(row['good'] if row else PRUNE_TILE_COMMON) | _tile13_good(state)
    if _guide.get('gleens_rules') and player['faction'] == 'Gleens':          # R5-1/R5-6 (E662)
        import gleens_rules
        good = set(gleens_rules.prune_good(player)) | _tile13_good(state)
    baltaks = _guide.get('baltaks_rules') and player['faction'] == 'BalTaks'
    if baltaks:                                                               # R5-1/R5-3/R5-4/R5-5 (E666)
        import baltaks_rules
        good = set(baltaks_rules.prune_good(state, player)) | _tile13_good(state)
    avoid = set((row or {}).get('avoid', ()))
    if _guide.get('ambas_rules') and player['faction'] == 'Ambas':          # R5-2/R5-3/R5-4 (E667)
        import ambas_rules
        good = set(ambas_rules.prune_good(state)) | _tile13_good(state)
        avoid = set(ambas_rules.PRUNE_AVOID)
    if _guide.get('xenos_rules') and player['faction'] == 'Xenos':          # R4-8 tile 8, R5-3 tile 6 (E669)
        import xenos_rules
        good, avoid = xenos_rules.prune_tiles(state, player, good, avoid)
    if _guide.get('lantids_rules') and player['faction'] == 'Lantids':      # R5-3b charge-4 tile by condition (E670)
        import lantids_rules
        good, avoid = lantids_rules.prune_tiles(state, player, good, avoid)
    if _guide.get('terrans_rules') and player['faction'] == 'Terrans':      # R5-1 tiles 10, 8, 3 good, 9 avoided (E672)
        import terrans_rules
        good, avoid = terrans_rules.prune_tiles(good, avoid)
    if _guide.get('ivits_rules') and player['faction'] == 'Ivits':          # R2-4/R2-5/R5-10 good tiles (E674)
        import ivits_rules
        good, avoid = ivits_rules.prune_tiles(good, avoid)
    if _guide.get('firaks_rules') and player['faction'] == 'Firaks':        # R5-1 good tiles 2, 5, 10, 4, 6 (E675)
        import firaks_rules
        good, avoid = firaks_rules.prune_tiles(good, avoid)
    if _guide.get('tinkeroids_rules') and player['faction'] == 'Tinkeroids':  # R6-1b good tiles 2, 3, 5, 11 in rounds 2-3 (E679)
        import tinkeroids_rules
        good = tinkeroids_rules.prune_good(state, good)
    kinds =[_kind_of(s) for s in player['structures']]
    labs, rnd = kinds.count('ResearchLab'), state['round']
    slots = (state.get('research_board') or {}).get('tech_tile_slots') or ()
    seat = next((n for n, p in enumerate(state['players']) if p is player), None) if player['faction'] in ('Nevlas', 'Taklons') else None
    nevlas_gaia = seat is not None and _nevlas_gaia_ok(state, seat)
    if row and len(slots) > GAIA_SLOT and slots[GAIA_SLOT] == tile and tile in row.get('not_under_gaia', ()) \
            and not nevlas_gaia:
        good.discard(tile)
        avoid.add(tile)                          # Taklons / Nevlas: charge 4 under Gaia (B19-S46, B19-S60)
    if player['faction'] == 'Bescods':
        if labs == 1:
            avoid.discard(3)                     # four credits fine with a single lab
        if labs >= 2:
            good.add(2)
    if tile == 12 and not baltaks:               # navigation +1: rounds 1-2 below navigation 2 (1.3); BalTaks R5-5 always
        (good if rnd <= 2 and player['research_tracks'].get('navigation', 0) < 2 else avoid).add(12)
    if tile == 11 and kinds.count('Mine') >= 8:
        avoid.add(11)
    late = (row or {}).get('late', {})
    if _guide.get('geodens_rules') and player['faction'] == 'Geodens':      # R5-2 tile 9 late from round 6 (E673)
        import geodens_rules
        late = geodens_rules.PRUNE_LATE
    if tile in late and rnd < late[tile]:
        return 'later'
    if tile in late:
        good.add(tile)
    elif tile == 9 and 9 not in good:
        return 'later'                           # one-shot tile loses future reward; round switch only where the table says
    return 'avoid' if tile in avoid else 'good' if tile in good else 'ok'


TOP_LEVEL_TILE_ACTIONS = ('RebellionGainTechTile', 'ItarsGaiaTechTile')


def _prune_tile_base(action):
    """Group key of tile candidates: the action minus the tile choice (E821: minus tile/track/bonus_build_coord
    for the top-level tile actions)."""
    drop = {'tech_tile_choice'}
    if action.get('type') in TOP_LEVEL_TILE_ACTIONS:
        drop |= {'tile', 'track', 'bonus_build_coord'}
    return {k: v for k, v in action.items() if k not in drop}


def _prune_tile(state, player, action):
    """E369 tier of a standard-tile choice (None when the action takes none): tile class from table 1.2,
    track on plan = prune_tracks (on-track tiles advance their own column)."""
    choice = action.get('tech_tile_choice') if isinstance(action, dict) else None
    if (isinstance(action, dict) and action.get('type') in TOP_LEVEL_TILE_ACTIONS and isinstance(action.get('tile'), int)
            and not isinstance(action.get('tile'), bool)):
        # E821: these two carry the tile at the top level, no tech_tile_choice (203: 3 of 5 off-good tiles)
        choice = {'kind': 'Standard', 'tile': action['tile'], 'advance_track': action.get('track')}
    if not isinstance(choice, dict) or choice.get('kind') != 'Standard':
        return None
    slots = (state.get('research_board') or {}).get('tech_tile_slots') or []
    tile = choice.get('tile')
    if _guide.get('ambas_rules') and player['faction'] == 'Ambas':
        import ambas_rules
        # A-2 R5-2: 4 credits first at the first lab/academy beats the prune (E667 debate 1/1)
        if ambas_rules.first_building_credit_tile(player, action, tile):
            return 0
    if _guide.get('lantids_rules') and player['faction'] == 'Lantids':
        import lantids_rules
        # R5-3a: the first standard tile 4 credits (TILE_PREFS prefer) beats the prune (E670, the E667 lesson)
        if lantids_rules.first_credit_tile(player, tile):
            return 0
    on_track = list(slots[:len(TRACK_ORDER)])
    track = TRACK_KEYS.get(TRACK_ORDER[on_track.index(tile)] if tile in on_track else choice.get('advance_track'))
    actor = next((n for n, p in enumerate(state['players']) if p is player), None)
    return PRUNE_TILE_TIERS[(_tile_class(state, player, tile), track in prune_tracks(player, state, actor))]


def _prune_mine(state, player, action):
    """P1/P2/P4/P5 for a plain mine build; None when the action is not one (power-action and
    two-step terraforming builds are the P1 exception, so only BUILD_TYPES are looked at)."""
    from economy.teacher import BUILD_TYPES, RING
    if action.get('type') not in BUILD_TYPES or not action.get('coord'):
        return None
    coord = action['coord']
    hexes = state['board']['hexes']
    if coord not in hexes or not hexes[coord].get('planet'):
        return None
    kind = hexes[coord]['planet']['planet_type']
    from economy.teacher import path_distance
    from four_factions.value import navigation
    starts = [s['hex'] for s in player['structures']]
    qic = max(0, (path_distance(state, starts, coord)-navigation(player)+1)//2) if starts else 0
    if kind == 'Gaia':
        # P4 is for natural Gaia planets only: a planet we formed (our Gaiaformer on it) pays no QIC (rulebook p.11)
        owner = hexes[coord]['planet'].get('owner')
        if owner is not None and owner == player.get('player_id'):
            return False
        if _guide.get('xenos_rules') and player['faction'] == 'Xenos':      # R8-4a no 2 QIC on a Gaia planet (E669)
            import xenos_rules
            if xenos_rules.natural_gaia_ban(hexes[coord]['planet'], qic):
                return True
        # P4: no QIC to pay the Gaia QIC (Gleens pay ore)
        return player['resources']['qic'] < qic+1 and player['faction'] != 'Gleens'
    if qic >= 2:
        return True    # P2
    if kind in RING:
        steps = _terraform_steps(state, player, kind) or 0
        if player['faction'] == 'Gleens' and steps >= 1:
            return True    # P5
        if steps >= 2 and player['research_tracks'].get('terraforming', 0) < 3:
            return True    # P1
    return False


def _prune_power_tf(state, player, action):
    """E368 (user 2026-11-27): keep only terraforming power actions within 1 range QIC whose free spades
    exactly match the steps; buying extra spades is kept only with terraforming research 3+; deliberately
    wasting a spade (e.g. the 2-spade action for a 1-step planet, or any target off the ring) is left to PPO.
    None when not one."""
    free = {2: 2, 6: 1}.get(action.get('id')) if action.get('type') == 'PowerAction' else None
    coord = action.get('coord')
    if free is None or not coord:
        return None
    hexes = state['board']['hexes']
    if coord not in hexes or not hexes[coord].get('planet'):
        return None
    from economy.teacher import RING
    kind = hexes[coord]['planet']['planet_type']
    if kind not in RING:
        return True    # off the ring (Gaia, ProtoPlanet, Transdim) every free spade is wasted: blocked
    from economy.teacher import path_distance
    from four_factions.value import navigation
    starts = [s['hex'] for s in player['structures']]
    qic = max(0, (path_distance(state, starts, coord)-navigation(player)+1)//2) if starts else 0
    if qic >= 2:
        return True
    steps = _terraform_steps(state, player, kind) or 0
    if steps == 0 or free > steps:
        return True
    if steps-free >= 1:
        return player['faction'] == 'Gleens' or player['research_tracks'].get('terraforming', 0) < 3
    return False


def _fed_minimum(player):
    pi = any((next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']) == 'PlanetaryInstitute'
             for s in player['structures'])
    return 6 if player['faction'] == 'Xenos' and pi else 7


def _prune_feds(state, player, candidates):
    """Indices of FormFederation candidates blocked by F1 (one satellite layout per building set:
    fewest satellites, first listed), F2 (a building can be dropped and 7 power remain) and F5
    (4+ satellites in rounds 1-5)."""
    power = {str(s['hex']): _structure_power(s)+_gray_bonus(state, player, s['hex']) for s in _fed_buildings(state, player)}
    need = _fed_minimum(player)
    best, blocked = {}, set()
    for i, c in enumerate(candidates):
        a = c['action']
        if a.get('type') != 'FormFederation':
            continue
        hexes = [str(h) for h in a.get('hexes') or []]
        sats = len(a.get('satellite_hexes') or [])
        token = a.get('token')
        token = token.get('kind') if isinstance(token, dict) else token
        if state['round'] < 6 and sats >= 4:
            blocked.add(i)
            continue
        built = [power.get(h, 0) for h in hexes if power.get(h, 0)]
        if built and sum(built)-min(built) >= need:
            blocked.add(i)
            continue
        key = (tuple(sorted(hexes)), str(token))
        if key in best:
            j = best[key]
            if sats < len(candidates[j]['action'].get('satellite_hexes') or []):
                blocked.add(j)
                best[key] = i
            else:
                blocked.add(i)
        else:
            best[key] = i
    return blocked


# Conversions as payment only (user 2026-11-26, E368): burning power and power→credit stay ordinary
# candidates; the other base conversions (rulebook p.15) stay only while they pay toward an action that
# is not legal yet and becomes affordable with conversions. Faction conversions are never filtered (user
# 2026-11-26: 「저건 막지마. 최대한 활용해야해」). The engine lists each conversion with count 1, so a
# multi-unit payment is taken one unit per decision; each step re-checks the same shortage and stops once
# the action is legal.
CONV_KEEP = frozenset({'BurnPower', 'PowerToCredit'})
CONV_PAY = frozenset({'KnowledgeToCredit', 'OreToCredit', 'PowerToOre', 'QicToOre',
                      'PowerToKnowledge', 'PowerToQic', 'OreToPower', 'PowerToOreAndCredit'})
# Base costs (rulebook p.12-13): mine 1 ore 2 credits (+ terraforming ore, + range QIC; a Gaia planet
# 1 QIC); trading station 2 ore + 3 credits next to another player / 6 alone (both checked); lab 3 ore 5
# credits; PI 4 ore 6 credits; academy 6 ore 6 credits; research 4 knowledge.
UPGRADE_COST = {'TradingStation': ('Mine', 4, 2, 3), 'ResearchLab': ('TradingStation', 3, 3, 5),
                'PlanetaryInstitute': ('TradingStation', 1, 4, 6), 'Academy': ('ResearchLab', 2, 6, 6)}
BIG = frozenset({'ResearchLab', 'PlanetaryInstitute', 'Academy'})


def _kind_of(structure):
    kind = structure['kind']
    return next(iter(kind)) if isinstance(kind, dict) else kind


def _tf_ore(player):
    level = player['research_tracks'].get('terraforming', 0)
    return 3 if level < 2 else 2 if level == 2 else 1


def _pay_targets(state, player, candidates):
    """(name, cost, big) for every destination cost the player could still pay: cost is
    {'ore','credits','knowledge','qic'}. An affordable cost adds no conversion (_pay_kinds), so one
    legal instance never hides a dearer one (codex debate 1/1: a 3-credit trading station does not
    cover a 6-credit one, a 1-step mine does not cover a 3-step one). Places are not checked, so a
    cost with no reachable place still keeps its conversions (over-inclusive on purpose)."""
    counts = {}
    for s in player['structures']:
        counts[_kind_of(s)] = counts.get(_kind_of(s), 0)+1
    targets = []    # (name, cost, big, built): built = (structure replaced or None, structure added)
    if counts.get('Mine', 0) < 8:
        for steps in range(4):    # terraforming 0-3 steps, each with 0 or 1 range QIC
            for qic in (0, 1):
                targets.append((f'mine {steps} step +{qic} QIC',
                                {'ore': 1+steps*_tf_ore(player), 'credits': 2, 'qic': qic}, False,
                                (None, 'Mine')))
        targets.append(('gaia mine +1 QIC', {'ore': 1, 'credits': 2, 'qic': 2}, False, (None, 'Mine')))
    for to, (source, cap, ore, credits) in UPGRADE_COST.items():
        if counts.get(source, 0) and counts.get(to, 0) < cap:
            targets.append((to, {'ore': ore, 'credits': credits}, to in BIG, (source, to)))
            if to == 'TradingStation':
                targets.append(('TradingStation alone', {'ore': ore, 'credits': 6}, False, (source, to)))
    targets.append(('research', {'knowledge': 4}, False, None))
    return targets


# Power actions that give a resource (engine.rs apply_power_effect): id 3 = 2 ore, id 1 = 3 knowledge,
# id 5 = 2 knowledge. Only legal ones are candidates (slot taken / not enough power are not listed).
POWER_ACTION_ORE = {3: 2}
POWER_ACTION_KNOWLEDGE = {1: 3, 5: 2}


def _power_action_covers(candidates, rewards, shortfall):
    """User 2026-11-26: power action first, conversion only when the power action is unavailable or not
    enough: True when a legal candidate PowerAction of `rewards` (id -> amount) covers `shortfall`."""
    return any(c['action'].get('type') == 'PowerAction' and rewards.get(c['action'].get('id'), 0) >= shortfall
               for c in candidates)


def _pay_kinds(state, player, cost, big, candidates=()):
    """Conversion kinds in a payment that makes `cost` affordable, or an empty set when even every
    conversion cannot (power counted with burning; QIC→ore only for a lab/PI/academy, memory 11-23).
    PowerToOre / PowerToKnowledge are left out when a legal power action covers the shortfall."""
    r = player['resources']
    p = r['power']
    power = p.get('bowl3', 0)*(2 if player['faction'] == 'Nevlas' and any(
        _kind_of(s) == 'PlanetaryInstitute' for s in player['structures']) else 1)
    power += p.get('bowl2', 0)//2 + (3 if p.get('brainstone') == 'Area3' else 0)
    have = {k: r.get(k, 0) for k in ('ore', 'credits', 'knowledge', 'qic')}
    need = {k: max(0, cost.get(k, 0)-have[k]) for k in have}
    if not any(need.values()):
        return set()
    kinds, qic_spare = set(), have['qic']-cost.get('qic', 0)
    ore_short = need['ore']
    if ore_short and big and qic_spare > 0:
        used = min(ore_short, qic_spare)
        ore_short, qic_spare = ore_short-used, qic_spare-used
        kinds.add('QicToOre')
    if ore_short and not _power_action_covers(candidates, POWER_ACTION_ORE, ore_short):
        kinds.add('PowerToOre')
    power -= 3*ore_short + 4*need['knowledge'] + 4*need['qic']
    if need['knowledge'] and not _power_action_covers(candidates, POWER_ACTION_KNOWLEDGE, need['knowledge']):
        kinds.add('PowerToKnowledge')
    if need['qic']:
        kinds.add('PowerToQic')
    if need['credits']:
        ore_spare = max(0, have['ore']-cost.get('ore', 0))
        knowledge = max(0, have['knowledge']-cost.get('knowledge', 0))
        left = need['credits']-max(0, power)-ore_spare    # still short after power and ore
        if state['round'] < KNOWLEDGE_TO_CREDIT_ROUND:
            knowledge = 0       # user 2026-12-03 (E491); the one-credit exception of 2026-11-26 is gone
        else:
            # User 2026-11-26: 4+ knowledge→credit in round 6 is worse than one research step.
            knowledge = min(knowledge, 3)
        if left > knowledge:
            return set()
        if ore_spare:
            kinds.add('OreToCredit')
        if left > 0:
            kinds.add('KnowledgeToCredit')
        by_power = max(0, need['credits']-ore_spare-max(0, left))
        power -= by_power
        # Nevlas' institute (E555): 1 ore + 1 credit for 2 tokens; it saves one only when both are short by an odd number.
        if 'PowerToOre' in kinds and ore_short % 2 and by_power % 2:
            kinds.add('PowerToOreAndCredit')
    return kinds if power >= 0 else set()


def _prune_convs(state, player, candidates):
    """Indices of base conversions (CONV_PAY) that pay toward no affordable missing action (E368)."""
    convs = {i: c['action']['kind'] for i, c in enumerate(candidates)
             if c['action'].get('type') == 'FreeAction' and c['action'].get('kind') in CONV_PAY}
    if not convs:
        return set()
    allowed = set()
    for _, cost, big, _built in _pay_targets(state, player, candidates):
        allowed |= _pay_kinds(state, player, cost, big, candidates)
    if _guide.get('qic_ore') and _qic_last_ore(state, player, candidates):
        allowed.add('QicToOre')
    return {i for i, kind in convs.items() if kind not in allowed}


def _qic_last_ore(state, player, candidates):
    """qic_ore (E563): one QIC is the last ore of a mine or a trading station and no legal power action gives it."""
    import qic_ore
    return not _power_action_covers(candidates, POWER_ACTION_ORE, 1) \
        and any(not big and built and qic_ore.last_ore(player, cost)
                for _, cost, big, built in _pay_targets(state, player, candidates))


# fed_tokens (user 2026-12-01 「광석 그리 많이 쓰지는 말고, 3파워 2토큰 추가나 부스터를 활용해야지. 소각을 최대한 하지
# 말고」 · 「2개로 하자」; cycle 151d: extra tokens made a federation legal in 48/48 blocked turns, ore→token did in 23 but
# E368 always pruned OreToPower). Before our first federation, building power at the threshold: a FormFederation must
# leave FED_TOKENS_LEFT power tokens (bowls 1-3 + gaia area) once it and its reward are applied (engine preview; no
# floor in the last round). While no such federation exists, BurnPower is blocked and OreToPower (count 1, one per
# decision) stays when at most FED_TOKENS_ORE single conversions (engine forks) make one exist. Power action 7
# (3 power → 2 tokens) and booster 2 (ore + 2 tokens) are ordinary candidates already.
FED_TOKENS_LEFT = 2
FED_TOKENS_LEFT_MORE = 3    # user 2026-12-03 「3개로 해」 (E494): while more federations are to come; 2 tokens lock the 3-power action


def _fed_tokens_left(player):
    """Tokens to hold after forming the next federation."""
    return FED_TOKENS_LEFT_MORE if _federations_formed(player)+1 < FED_PROGRESS_GOAL else FED_TOKENS_LEFT


FED_TOKENS_ORE = 2
FED_TOKENS_LAST_ROUND = 6
_fed_tokens_cache = {}


def _power_tokens(player):
    power = player['resources']['power']
    return sum(power.get(k) or 0 for k in ('bowl1', 'bowl2', 'bowl3', 'gaia_bowl', 'gaia_forming'))


def _free_kind(action, kind, count=None):
    return isinstance(action, dict) and action.get('type') == 'FreeAction' and action.get('kind') == kind \
        and (count is None or action.get('count', 1) == count)


def _menu_fed_out(state, player, candidates):
    """FormFederation indices the menu filters drop anyway: _prune_feds (F1/F2/F5) and, with cut_bad, the bad supply token."""
    # Mirrors prune_indices: a family whose members would all be dropped is restored, so no drop then.
    feds = {i for i, c in enumerate(candidates)
            if isinstance(c['action'], dict) and c['action'].get('type') == 'FormFederation'}
    pruned = set(_prune_feds(state, player, candidates))
    out = pruned if feds - pruned else set()
    if _guide.get('cut_bad'):
        rest = feds - pruned
        bad = {i for i in rest if isinstance(candidates[i]['action'].get('token'), dict)
               and candidates[i]['action']['token'].get('source') == 'Supply'
               and candidates[i]['action']['token'].get('kind') == BAD_FED_TOKEN}
        if rest - bad:
            out |= bad
    return out


def _passing_feds(env, actor, last, state, one=False):
    """(snapshot, indices of FormFederation candidates that leave _fed_tokens_left tokens after the engine applies them
    and survive the menu filters; Codex debate 2026-12-01: a pruned federation is no way out of the block)."""
    snap = json.loads(env.snapshot_json())
    drop = _menu_fed_out(state, state['players'][actor], snap['candidates'])
    left = _fed_tokens_left(state['players'][actor])
    ok = []
    for i, c in enumerate(snap['candidates']):
        if i in drop:
            continue
        if isinstance(c['action'], dict) and c['action'].get('type') == 'FormFederation':
            if last or _power_tokens(json.loads(env.preview_state_json(snap['decision_id'], i))['players'][actor]) \
                    >= left:
                ok.append(i)
                if one:     # only whether there is any
                    break
    return snap, ok


def _other_rewards(snap, feds):
    """The federations among `feds` that take something else than the 2-token reward of the supply."""
    tokens = (snap['candidates'][i]['action'].get('token') for i in feds)
    return [i for i, t in zip(feds, tokens)
            if not (isinstance(t, dict) and t.get('source') == 'Supply' and t.get('kind') == FED_TOKEN_OF_POWER)]


def _fed_tokens_out(state, actor, candidates):
    """fed_tokens: (indices to block, OreToPower indices kept from the E368 conversion prune). With fed_next also for the later
    federations (E494), once the buildings outside make one with the tokens held plus FED_TOKENS_ORE.  While only the 2-token
    reward leaves enough, OreToPower stays too when it lets another reward do so (user 2026-12-03 「토큰 순서 2 3 1」, E499).  A burn after which none of the federations that pass now is left is
    blocked (E500, 155 Xenos round 5: 8 tokens, 7 satellites, burning 2 ranked first)."""
    player = state['players'][actor]
    federated = {str(h) for h in player.get('federated_hexes') or ()}
    if not _guide.get('fed_tokens') or (federated and not _guide.get('fed_next')):
        return set(), set()
    outside = {str(s['hex']): _fed_power(player, s, state) for s in _fed_buildings(state, player) if str(s.get('hex')) not in federated}
    if sum(outside.values()) < _fed_threshold(player):
        return set(), set()
    if federated and _fed_next(state, player, outside, _power_tokens(player)+FED_TOKENS_ORE)[0] < _fed_threshold(player):
        return set(), set()
    key = json.dumps(state, sort_keys=True, default=str)
    if key in _fed_tokens_cache:
        return _fed_tokens_cache[key]
    if len(_fed_tokens_cache) > 64:
        _fed_tokens_cache.clear()
    result = (set(), set())
    try:
        from gaia_rl import Environment
        last = (state.get('round') or 0) >= FED_TOKENS_LAST_ROUND
        env = Environment.from_state_json(json.dumps(state), 2000)
        snap, ok = _passing_feds(env, actor, last, state)
        if [c['action'] for c in snap['candidates']] == [c['action'] for c in candidates]:
            block = {i for i, c in enumerate(candidates)
                     if isinstance(c['action'], dict) and c['action'].get('type') == 'FormFederation'} - set(ok)
            keep = set()
            if not ok:
                block |= {i for i, c in enumerate(candidates) if _free_kind(c['action'], 'BurnPower')}
            else:
                burns = sorted((c['action'].get('count', 1), i) for i, c in enumerate(candidates)
                               if _free_kind(c['action'], 'BurnPower'))
                for k, (_, i) in enumerate(burns):
                    if not _passing_feds(env.fork(snap['decision_id'], i), actor, last, state, one=True)[1]:
                        block |= {j for _, j in burns[k:]}      # a larger burn leaves fewer tokens still
                        break
            if not _other_rewards(snap, ok):
                ore1 = {i for i, c in enumerate(candidates) if _free_kind(c['action'], 'OreToPower', 1)}
                fork = env
                for _ in range(FED_TOKENS_ORE if ore1 else 0):
                    s = json.loads(fork.snapshot_json())
                    js = [j for j, c in enumerate(s['candidates']) if _free_kind(c['action'], 'OreToPower', 1)]
                    if not js:
                        break
                    fork = fork.fork(s['decision_id'], js[0])
                    # the original state is right for the fork: OreToPower changes neither structures nor round,
                    # which is all the menu filters read (Codex debate 2026-12-01)
                    after, passing = _passing_feds(fork, actor, last, state)
                    if _other_rewards(after, passing) if ok else passing:
                        keep = ore1
                        break
            result = (block, keep)
    except Exception:  # noqa: BLE001 — a failed engine check leaves the menu as E368 had it
        result = (set(), set())
    _fed_tokens_cache[key] = result
    return result


# cut_bad (user 2026-11-30 「그대로 빼자」, research/strategy/lf01-lf02-value-table.md §2, §4): LF02 C-grade
# advanced tiles and the unlimited-range mine federation token. Tile 14 (2 VP per asteroid at pass) stays
# with the Eclipse ship explored. The Lost Fleet 7th advanced tile (LostFleetAdvanced choice) is checked too.
# Spaceship-sourced tokens are not looked at (kind not read from state).
BAD_ADVANCED = frozenset({1, 5, 6, 9, 12, 15, 16})
BAD_ADVANCED_ECLIPSE = 14
BAD_FED_TOKEN = 15


def _bad_advanced(state, player, action):
    """True when the action takes a bad advanced tile (tile id read from research_board.advanced_tech_tiles
    at the track's column), False for another advanced tile, None when it takes no Advanced choice."""
    choice = action.get('tech_tile_choice') if isinstance(action, dict) else None
    kind = choice.get('kind') if isinstance(choice, dict) else None
    if kind not in ('Advanced', 'LostFleetAdvanced'):
        return None
    research = state.get('research_board') or {}
    if kind == 'LostFleetAdvanced':
        tile = research.get('lost_fleet_advanced_tech_tile')
        if isinstance(tile, dict) and len(tile) == 1:
            tile = next(iter(tile.values()))
        if tile is None:
            return False
    else:
        track = choice.get('track')
        board = research.get('advanced_tech_tiles') or []
        if track not in TRACK_ORDER or len(board) <= TRACK_ORDER.index(track):
            return False
        tile = board[TRACK_ORDER.index(track)]
    if tile == BAD_ADVANCED_ECLIPSE:
        return ECLIPSE_SHIP not in (player.get('explored_ships') or ())
    if tile == 9 and _guide.get('baltaks_rules') and player['faction'] == 'BalTaks':   # Q-cutbad-1 (E666)
        import baltaks_rules
        if baltaks_rules.release_gaia_tile(state, player):
            return False
    if tile == 9 and _guide.get('terrans_rules') and player['faction'] == 'Terrans':   # Q-cutbad-1 (E672)
        import terrans_rules
        if terrans_rules.release_gaia_tile(state, player):
            return False
    if tile == 9 and _guide.get('itars_rules') and player['faction'] == 'Itars':       # Q-cutbad-1 (E668)
        import itars_rules
        if itars_rules.release_gaia_tile(state, player):
            return False
    if tile == 1 and _guide.get('firaks_rules') and player['faction'] == 'Firaks':     # Q-cutbad-1 (E675)
        import firaks_rules
        if firaks_rules.release_trading_tile(state, player):
            return False
    return tile in BAD_ADVANCED


def _fed_spread_out(state, player, candidates, pre=frozenset()):
    """fed_spread (user 2026-11-30 「한번 연방 지으면 최대한 바로 인접한 건물 짓지 말고」; rulebook p.14): a mine next to
    one of our federations (satellites included) joins it. Returns index sets (mine_members, mine_out). The upgrade half
    (power-adding upgrades of federated buildings) was removed in E613: fedup2's _fed_up_out blocks them."""
    federated = {str(h) for h in player.get('federated_hexes') or []}
    if not federated:
        return set(), set()
    touching = {n for h in federated for n in _hex_neighbors(h)} - federated
    from economy.teacher import BUILD_TYPES
    scores_fed = any(isinstance(t, dict) and t.get('condition') == 'StructuresInFederation'
                     for t in state.get('final_scoring_tiles') or [])
    mine_members, mine_out = set(), set()
    for i, c in enumerate(candidates):
        a = c['action']
        if not isinstance(a, dict) or not a.get('coord'):
            continue
        if a.get('type') in BUILD_TYPES or a.get('type') == 'PowerAction':
            mine_members.add(i)
            if not scores_fed and str(a['coord']) in touching:
                mine_out.add(i)
    if mine_out and not any(i not in mine_out and i not in pre and str(candidates[i]['action']['coord']) not in touching
                            for i in mine_members):
        mine_out = set()    # no mine outside the federation's reach survives the other filters
    return mine_members, mine_out


_fed_up_used = {}    # str(seat) -> federated TradingStation→ResearchLab upgrades so far (fed_up_cap; from the memory)


def _fed_up_target(action):
    """(coord, target kind) of an upgrade-like action, or None (fed_up_cap; not the building_limits _upgrade_target)."""
    if not isinstance(action, dict) or not action.get('coord'):
        return None
    kind = action.get('type')
    if kind == 'Upgrade':
        to = action.get('to')
        return str(action['coord']), (next(iter(to)) if isinstance(to, dict) else to)
    if kind == 'RebellionFreeTradingStation':
        return str(action['coord']), 'TradingStation'
    if kind == 'TwilightFreeResearchLab':
        return str(action['coord']), 'ResearchLab'
    return None


def _structure_kinds(player):
    return {str(s['hex']): (next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind'])
            for s in player.get('structures') or []}


def _fed_inside_lab(player, action):
    """True when the action upgrades a federated TradingStation to a ResearchLab."""
    target = _fed_up_target(action)
    federated = {str(h) for h in player.get('federated_hexes') or []}
    return (target is not None and target[0] in federated and target[1] == 'ResearchLab'
            and _structure_kinds(player).get(target[0]) == 'TradingStation')


def _fed_up_out(state, actor, candidates):
    """fed_up_cap (user 2026-12-01 「연방 업그레이드는 교역소 > 연구소만 허용. 너무 많이도 안돼 … 전체 2번. 2번까지 하라는게
    아닌거 알지?」): once we have a federation, a federated building may only be upgraded TradingStation→ResearchLab, and
    only while fewer than _guide['fed_up_cap'] such upgrades were played this game (a ceiling, not a target; counted by
    the observe hook, install_fed_up_cap). Not restored as a family: only the whole-menu guard in prune_indices.
    Owner 2026-12-14 (E728) 「이미 연방 올렸으면 그쪽 건물은 의회뿐만 아니라 연구소도 최대한 안지으려고 해야지. 다른
    연방할곳은 교역소를 못올리는 상황이었을리가」: while an upgrade-like candidate on a non-federated hex exists, the
    TradingStation→ResearchLab exception does not apply and every federated upgrade goes out."""
    cap = _guide.get('fed_up_cap')
    if cap is None:
        return set()
    player = state['players'][actor]
    federated = {str(h) for h in player.get('federated_hexes') or []}
    if not federated:
        return set()
    outside = any(t is not None and t[0] not in federated for t in (_fed_up_target(c['action']) for c in candidates))
    room = _fed_up_used.get(str(actor), 0) < cap and not outside
    out = set()
    for i, c in enumerate(candidates):
        target = _fed_up_target(c['action'])
        if target is not None and target[0] in federated and not (room and _fed_inside_lab(player, c['action'])):
            out.add(i)
    return out


def install_fed_up_cap():
    """Count federated TradingStation→ResearchLab upgrades actually played (TimedPreparationTeacher.observe → memory
    '_fed_up') and load the count for prune_indices when each decision's choose starts."""
    from four_factions.timed import TimedPreparationTeacher
    inner_observe = TimedPreparationTeacher.observe
    if not getattr(inner_observe, '_fed_up', False):
        def observe(self, before, index, after):
            actor = before.get('player')
            if actor is not None and 0 <= index < len(before.get('candidates') or ()):
                player = before['state']['players'][actor]
                if _fed_inside_lab(player, before['candidates'][index]['action']):
                    counts = self.memory.setdefault('_fed_up', {})
                    counts[str(actor)] = counts.get(str(actor), 0) + 1
            return inner_observe(self, before, index, after)
        observe._fed_up = True
        observe.__wrapped__ = inner_observe
        TimedPreparationTeacher.observe = observe
    # Loaded at choose, outside everything that ranks the root: parallel_search (installed after the factory) ranks
    # and caches the root in _prefetch before the search proper (debate 1/1). Forked comparison workers keep the
    # count from the pool's fork, so only rollouts may see a stale (lower) count; the root menu does not.
    inner_choose = TimedPreparationTeacher.choose
    if not getattr(inner_choose, '_fed_up', False):
        def choose(self, snapshot):
            _fed_up_used.clear()
            _fed_up_used.update((getattr(self, 'memory', None) or {}).get('_fed_up') or {})
            return inner_choose(self, snapshot)
        for name, value in vars(inner_choose).items():
            if name.startswith('_') and isinstance(value, bool):
                setattr(choose, name, value)
        choose._fed_up = True
        choose.__wrapped__ = inner_choose
        TimedPreparationTeacher.choose = choose
    install_fed_up_follow_up()


def _fed_up_banned(state, actor, actions):
    """Indices of `actions` (a decision menu) that _fed_up_out blocks; empty when fed_up_cap is off."""
    return _fed_up_out(state, actor, [{'action': a} for a in actions])


def _fed_up_paths(snapshot, paths):
    """A follow-up proof (state identity -> required action identities) without fed_up-banned upgrades (E925). A state
    whose required actions are all banned is dropped; other keys stay as they are (free_conversions' "allowed, no
    follow-up" key holds an empty set and is kept), like owner_bans.capped_paths."""
    if not paths or _guide.get('fed_up_cap') is None:
        return paths
    actor, state = snapshot['player'], snapshot['state']
    menu_rest = [c['action'] for c in snapshot.get('candidates') or ()]
    out = {}
    for key, required in paths.items():
        ordered, actions = [], []
        for r in sorted(required):
            try:
                action = json.loads(r)
            except (TypeError, ValueError):
                action = None
            if isinstance(action, dict):
                ordered.append(r)
                actions.append(action)
        # Targets first; the decision's own menu follows so _fed_up_out's outside-upgrade test sees it.
        banned = {ordered[i] for i in _fed_up_banned(state, actor, actions + menu_rest) if i < len(ordered)}
        kept = set(required) - banned
        if required and not kept:
            continue
        out[key] = kept
    return out


def _fed_up_capped(fn):
    """Wrap a QIC follow-up proof function with _fed_up_paths; when that empties a real proof and fn is
    free_conversions' wrapper (it has __wrapped__), return its "allowed, no follow-up" answer instead of an empty
    (= blocked) one — the same convention as owner_bans._capped."""
    inner = getattr(fn, '__wrapped__', None)
    def wrapped(env, snapshot, *rest):
        result = _fed_up_paths(snapshot, fn(env, snapshot, *rest))
        if not result and inner is not None:
            return {_NOT_BLOCKED: set()}
        return result
    wrapped.__wrapped__ = inner if inner is not None else fn
    wrapped._fed_up = True
    return wrapped


def install_fed_up_follow_up():
    """E925 (lab 208 HadschHallas steps 93-94): a free conversion's purpose must not be a fed_up-banned upgrade.
    The QicToOre proof (current_actions.conservation.critical_paths) promised a federated Academy, the next decision's
    「complete the verified QIC conversion follow-up」 blocked everything else, so the prune table (fed_up included) would
    have emptied the menu and _block_out lifted it whole. Same leak in the purpose score (PurposeTeacher.route_value:
    「native-legal follow-up」). Both now skip follow-ups _fed_up_out blocks; with no other follow-up the conversion gets
    no purpose (QicToOre: blocked as 'no minimum-cost ... completion', as before the leak). Owner 12-17 (fed_up kept in
    every round) and 12-13 (a ban ships with its planning-side fix)."""
    from current_actions import conservation
    from action_purpose import teacher as purpose
    import resource_plans.funding as funding
    import four_factions.teacher as native
    # The same holders and wrapping convention as owner_bans.install_follow_up_cap (_capped): installed after
    # install_free_conversions, so __wrapped__ keeps pointing at the frozen baseline proof.
    if not getattr(conservation.critical_paths, '_fed_up', False):
        paths = _fed_up_capped(conservation.critical_paths)
        conservation.critical_paths = paths
        funding.critical_paths = paths
    if not getattr(native.critical_proofs, '_fed_up', False):
        native.critical_proofs = _fed_up_capped(native.critical_proofs)
    inner_route = purpose.PurposeTeacher.route_value
    if not getattr(inner_route, '_fed_up', False):
        def route_value(self, before, after, already_legal, actions):
            if _guide.get('fed_up_cap') is None:
                return inner_route(self, before, after, already_legal, actions)
            out = _fed_up_banned(after['state'], after['player'], [c['action'] for c in after['candidates']])
            if not out:
                return inner_route(self, before, after, already_legal, actions)
            # Same body as PurposeTeacher.route_value, minus the fed_up-banned follow-ups.
            values = self.base_rank(after)
            options = [(value, c['action']) for i, (c, (value, _)) in enumerate(zip(after['candidates'], values))
                       if i not in out and purpose.productive(c['action']) and purpose.key(c['action']) not in already_legal]
            if not options:
                return -12.0, None
            value, action = max(options, key=lambda item: item[0])
            p = before['player']
            penalty = purpose.conversion_loss(before['state']['players'][p], after['state']['players'][p], actions,
                                              before['state']['round'])
            score = .9*value-penalty
            return (score, action) if score > 0 else (-12.0, None)
        route_value._fed_up = True
        route_value.__wrapped__ = inner_route
        purpose.PurposeTeacher.route_value = route_value


def prune_indices(snapshot):
    """Candidate indices the pruning tables block in this snapshot (pure; also used by teacher_ab's
    decision log). A family left empty by the filter is restored whole; blocked conversions are not
    restored (the turn's other actions remain), unless nothing else would be left."""
    state, actor = snapshot['state'], snapshot.get('player')
    candidates = snapshot['candidates']
    if actor is None:
        return set()
    if 'ActionPhase' not in str(state.get('phase')):
        # E821: ItarsGaiaTechTile is chosen in the Gaia phase; only the tile family applies there
        if not any(isinstance(c['action'], dict) and c['action'].get('type') == 'ItarsGaiaTechTile' for c in candidates):
            return set()
    player = state['players'][actor]
    families = {'mine': (set(), set()), 'power_tf': (set(), set())}
    tiers = {i: t for i, c in enumerate(candidates) if (t := _prune_tile(state, player, c['action'])) is not None}
    groups = {}
    for i in tiers:
        base = _prune_tile_base(candidates[i]['action'])
        groups.setdefault(json.dumps(base, sort_keys=True, default=str), []).append(i)
    tile_out = set()
    for idxs in groups.values():
        best = min(tiers[i] for i in idxs)
        tile_out |= {i for i in idxs if tiers[i] > best}
    families['tile'] = (set(tiers), tile_out)
    for i, c in enumerate(candidates):
        for name, test in (('mine', _prune_mine), ('power_tf', _prune_power_tf)):
            verdict = test(state, player, c['action'])
            if verdict is not None:
                families[name][0].add(i)
                if verdict:
                    families[name][1].add(i)
    feds = {i for i, c in enumerate(candidates) if c['action'].get('type') == 'FormFederation'}
    families['fed'] = (feds, _prune_feds(state, player, candidates))
    if _guide.get('cut_bad'):
        adv, by_base = {}, {}
        for i, c in enumerate(candidates):
            if isinstance(c['action'], dict) and c['action'].get('tech_tile_choice') is not None:
                base = {k: v for k, v in c['action'].items() if k != 'tech_tile_choice'}
                by_base.setdefault(json.dumps(base, sort_keys=True, default=str), []).append(i)
                if (v := _bad_advanced(state, player, c['action'])) is not None:
                    adv[i] = v
        adv_out = set()
        for idxs in by_base.values():
            if any(not adv.get(i) for i in idxs):    # a standard tile or a good advanced one remains
                adv_out |= {i for i in idxs if adv.get(i)}
        families['cut_adv'] = ({i for idxs in by_base.values() for i in idxs}, adv_out)
        token_out = {i for i in feds if isinstance(candidates[i]['action'].get('token'), dict)
                     and candidates[i]['action']['token'].get('source') == 'Supply'
                     and candidates[i]['action']['token'].get('kind') == BAD_FED_TOKEN}
        families['cut_fed_token'] = (feds - families['fed'][1], token_out)    # others that F1/F2/F5 leave
    if _guide.get('fed_spread'):
        # user 2026-11-30: no mine next to our federation (the upgrade half moved to fedup2's _fed_up_out, E613);
        # the loop below restores a family whose members are all out ("최대한").
        pre = set()
        for members, out in families.values():
            if members - out:
                pre |= out
        families['fed_spread_mine'] = _fed_spread_out(state, player, candidates, pre)
    blocked = set()
    for members, out in families.values():
        if members - out:
            blocked |= out
    fed_block, ore_keep = _fed_tokens_out(state, actor, candidates)
    if fed_block and len(blocked | fed_block) < len(candidates):
        blocked |= fed_block
    up_block = _fed_up_out(state, actor, candidates)
    if up_block and len(blocked | up_block) < len(candidates):
        blocked |= up_block
    if _guide.get('prune_convs', True):
        convs = _prune_convs(state, player, candidates) - ore_keep
        if len(blocked | convs) < len(candidates):
            blocked |= convs
    return blocked


def prune_scores(env, snapshot, scores):
    out = prune_indices(snapshot)
    # Never empty the menu (_block_out): prune_indices counts indices, not what earlier filters left live
    # (147 · 147r · 148b `No eligible continuation`, E396).
    lifted = _block_out(scores, out, 'prune: pruning tables (E362)')
    if lifted is scores:
        return scores
    # The prune wrapper sits outside fed_remember_scores, so the root ranking the federation-N / flip-N goals read
    # was the unpruned one: flip-48 played a pruned federated lab (fed_up_cap debate 1/1). Keep it pruned too.
    remembered = _fed_scores.get(id(snapshot))
    if remembered is not None and len(remembered) == len(lifted):
        _fed_scores[id(snapshot)] = [lifted[i] if i in out else s for i, s in enumerate(remembered)]
    return lifted


# fed_site (part of fed_next; user 2026-12-03 「근데 토큰수 남기는게 문제가 아니잖아」, E494): in lab 155 the buildings after the first
# federation went where no second one could be made - Itars formed a planet 16 satellites from its other building with one
# 1 satellite away on offer, and formations and mines beside the old federation were absorbed by it. fed_gather measures the
# distance as the crow flies and neither it nor fed_spread looks at Gaia formations.
FED_SITE_SATELLITES = 5     # user 2026-12-01 「파워 8개 정도 있는데 5개 정도 쓰면 적절」
FED_SITE_FORM = frozenset({'GaiaFormation', 'RoundBoosterRangeGaiaFormation', 'TwilightRangeGaiaFormation', 'GleensGaiaFormation',
                           'RoundBoosterImmediateGaiaFormation', 'TFMarsGaiaFormation'})


def _fed_sites(state, actor):
    """(closed, outside, satellites): the hexes of our federations and beside them; our buildings and planets under way outside;
    {empty hex: satellites from the nearest of those up to and with this hex, not touching an old federation}."""
    player, hexes = state['players'][actor], state['board']['hexes']
    federated = {str(h) for h in player.get('federated_hexes') or ()}
    closed = federated | {str(n) for h in federated for n in _hex_neighbors(h)}
    ships = {str(c) for c in (state['board'].get('spaceship_tiles') or {}).values()}
    outside = {str(s['hex']) for s in player['structures'] if str(s['hex']) not in federated and _structure_power(s)}
    outside |= {c for c, cell in hexes.items() if (cell.get('planet') or {}).get('owner') == actor and c not in closed}
    satellites, edge, step = {}, outside, 0
    while edge:
        step += 1
        edge = {str(n) for h in edge for n in _hex_neighbors(h)} - closed - ships - outside - satellites.keys()
        edge = {h for h in edge if h in hexes and not hexes[h].get('planet') and not hexes[h].get('structures')}
        satellites.update(dict.fromkeys(edge, step))
    return closed, outside, satellites


def fed_site_scores(env, snapshot, scores):
    """After our first federation, rounds 1-5, until the third: while a live place can be joined to our buildings outside with at
    most FED_SITE_SATELLITES, the mines, formations and Lost Planet places that cannot - or that the old federation would
    absorb - are blocked. Our own formed planets are never blocked; without a place that can be joined nothing is."""
    from current_actions.conservation import blocked
    from economy.teacher import BUILD_TYPES
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not _guide.get('fed_next') or not 1 <= (state.get('round') or 0) < FED_TOKENS_LAST_ROUND:
        return scores
    player = state['players'][actor]
    if not player.get('federated_hexes') or player['faction'] in FED_TS_FIRST_EXCEPT \
            or _federations_formed(player) >= FED_PROGRESS_GOAL:
        return scores
    places = {}
    for i, c in enumerate(snapshot['candidates']):
        a = c['action']
        if isinstance(a, dict) and a.get('coord') and not blocked(scores[i]) \
                and (a.get('type') in BUILD_TYPES or a.get('type') in FED_SITE_FORM or a.get('type') == 'PlaceLostPlanet'
                     or (a.get('type') == 'PowerAction' and a.get('id') in (2, 6))):
            places[i] = str(a['coord'])
    if not places:
        return scores
    closed, outside, satellites = _fed_sites(state, actor)
    in_federation = any(isinstance(t, dict) and t.get('condition') == 'StructuresInFederation'
                        for t in state.get('final_scoring_tiles') or [])

    def good(coord):
        if coord in closed:
            return False
        near = [str(n) for n in _hex_neighbors(coord)]
        return not outside or any(n in outside for n in near) \
            or min((satellites.get(n, 99) for n in near), default=99) <= FED_SITE_SATELLITES
    out = {i for i, coord in places.items() if not good(coord)
           and ((state['board']['hexes'].get(coord) or {}).get('planet') or {}).get('owner') != actor
           and not (in_federation and coord in closed)}
    if not out or not any(good(coord) for coord in places.values()):
        return scores
    lifted = _block_out(scores, out, 'fed_site: no second federation from there (E494)')
    remembered = _fed_scores.get(id(snapshot))          # as prune_scores: the federation / flip goals read this ranking
    if lifted is not scores and remembered is not None and len(remembered) == len(lifted):
        _fed_scores[id(snapshot)] = [lifted[i] if i in out else s for i, s in enumerate(remembered)]
    return lifted


# fed_refill (part of fed_next; user 2026-12-03 「3파워만 남겼다가 3파워 2토큰 충전을 하면?」 · 「연방 효과로 얻는 토큰도 있을거 아냐」,
# E498): after the first federation, while the next one lacks tokens, power action 7 (3 power -> 2 tokens) is compared and the
# 3 power it needs are not turned into credits.
FED_REFILL_ACTION, FED_REFILL_POWER, FED_REFILL_TOKENS = 7, 3, 2


def _fed_refill_short(state, player):
    """Do the tokens held (Gaia area included before round 6) fall short of the next federation: its satellites, and what has to
    be left after it (_fed_tokens_left)?  The 2-token reward is not counted on (user 2026-12-03 「토큰 순서 2 3 1이 낫지 않나?」: the
    action and the booster, then ore, the reward last).  Satellites: the plan for the buildings outside; while those do not reach
    the threshold FED_SITE_SATELLITES, since the tokens have to be gathered while we build (E499: 155 had a complete plan in 1 of
    107 decisions).  In round 6 only a federation that the 2 tokens make payable counts."""
    rnd, federated = state.get('round') or 0, {str(h) for h in player.get('federated_hexes') or ()}
    if not _guide.get('fed_next') or not federated or rnd < 1 or player['faction'] in FED_TS_FIRST_EXCEPT \
            or _federations_formed(player) >= FED_PROGRESS_GOAL:
        return False
    outside = {str(s['hex']): _fed_power(player, s, state) for s in _fed_buildings(state, player)
               if _structure_power(s) and str(s['hex']) not in federated}
    if rnd >= FED_TOKENS_LAST_ROUND:
        if not outside:
            return False
        tokens = _fed_satellite_limit(state, player)
        held, satellites, _ = _fed_next(state, player, outside, tokens+FED_REFILL_TOKENS, 1)
        return held >= _fed_threshold(player) and satellites > tokens
    tokens = _power_tokens(player)
    held, satellites, _ = _fed_next(state, player, outside, max(tokens, FED_SITE_SATELLITES), 1) if outside else (0, 0, 0)
    if held < _fed_threshold(player):
        satellites = FED_SITE_SATELLITES
    return satellites+_fed_tokens_left(player) > tokens


def _fed_refill_power(player):
    """(power in bowl 3, power if every token were there); Nevlas' institute counts a token twice, the Brainstone is 3."""
    power = player['resources']['power']
    each = 2 if player['faction'] == 'Nevlas' and any(_kind_of(s) == 'PlanetaryInstitute' for s in player['structures']) else 1
    stone = power.get('brainstone')
    return (each*(power.get('bowl3') or 0) + 3*(stone == 'Area3'), each*_power_tokens(player) + 3*(stone is not None))


def fed_refill_scores(env, snapshot, scores):
    """Block power -> credit that leaves less than the 3 power of action 7 in bowl 3 while the next federation lacks tokens.
    Open: credits that a building we could otherwise pay lacks; when all our tokens together cannot make 3 power; in round 6
    once the action is not on offer."""
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not _guide.get('fed_next'):
        return scores
    candidates = snapshot['candidates']
    convs = {i: c['action'].get('count', 1) for i, c in enumerate(candidates) if _free_kind(c['action'], 'PowerToCredit')}
    if not convs:
        return scores
    player = state['players'][actor]
    ready, reachable = _fed_refill_power(player)
    convs = {i: n for i, n in convs.items() if ready-n < FED_REFILL_POWER}
    if not convs or reachable < FED_REFILL_POWER or ((state.get('round') or 0) >= FED_TOKENS_LAST_ROUND and not any(
            c['action'].get('type') == 'PowerAction' and c['action'].get('id') == FED_REFILL_ACTION for c in candidates)):
        return scores
    if not _fed_refill_short(state, player):
        return scores
    res = player['resources']
    lacking = [cost['credits']-res['credits'] for _, cost, _big, built in _pay_targets(state, player, candidates)
               if built and all(res.get(k, 0) >= cost.get(k, 0) for k in ('ore', 'knowledge', 'qic'))]
    need = max((n for n in lacking if 0 < n <= ready), default=0)
    return _block_out(scores, {i for i, n in convs.items() if n > need}, 'fed_refill: the power is for 2 tokens (E498)')


# burn_short (user 2026-12-01 「소각을 최대한 하지 말고」, 2026-12-03 「소각을 꼭 해야했던 순간이었나?」, E499 rest, E516): after the first
# federation a burn that leaves fewer tokens than the next federation needs (_fed_refill_short) is blocked. Open: a burn of 1
# that puts action 7 (3 power -> 2 tokens) on offer, one token more in the end; Itars before round 6 (burned tokens come back).
def burn_short_scores(env, snapshot, scores):
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not _guide.get('burn_short'):
        return scores
    from current_actions.conservation import blocked
    player, rnd = state['players'][actor], state.get('round') or 0
    burns = {i: c['action'].get('count', 1) for i, c in enumerate(snapshot['candidates'])
             if _free_kind(c['action'], 'BurnPower') and not blocked(scores[i])}
    if not burns or (player['faction'] == 'Itars' and rnd < FED_TOKENS_LAST_ROUND):
        return scores
    power = player['resources']['power']
    refill = lambda candidates: any(c['action'].get('type') == 'PowerAction' and c['action'].get('id') == FED_REFILL_ACTION
                                    for c in candidates)
    out = set()
    for i, n in burns.items():
        after = {**player, 'resources': {**player['resources'], 'power': {**power, 'bowl2': power['bowl2']-n}}}     # only the number of tokens counts
        if not _fed_refill_short(state, after):
            continue
        if n < FED_REFILL_TOKENS and not refill(snapshot['candidates']) and refill(
                json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())['candidates']):
            continue
        out.add(i)
    return _block_out(scores, out, 'burn_short: the next federation needs the tokens (user 2026-12-03, E516)')


# idle_credit (user 2026-12-04, E550-E551, tools/idle_credit.py): rounds 1-5, no power -> credit that buys nothing and is missing at the next income.
def idle_credit_scores(env, snapshot, scores):
    import idle_credit
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not _guide.get('idle_credit') or not 1 <= (state.get('round') or 0) <= idle_credit.LAST_ROUND \
            or 'ActionPhase' not in state['phase']:
        return scores
    acts = [c['action'] for c in snapshot['candidates']]
    convs = {i: a.get('count', 1) for i, a in enumerate(acts) if _free_kind(a, 'PowerToCredit') and not blocked(scores[i])}
    passes = [i for i, a in enumerate(acts) if a['type'] == 'Pass']
    if not convs or not passes:
        return scores
    booster = acts[max(passes, key=lambda i: (scores[i][0], -i))].get('booster_id')
    return _block_out(scores, idle_credit.idle(env, snapshot, convs, booster), 'idle_credit: the credits buy nothing, the power is missing next round (E551)')


# keep_token (user 2026-12-04 「그릇에 토큰이 아예 없으면 안되는데?」, E558): in rounds 1-5 no own move that leaves bowls 1-3 without a token.
# The Gaia area does not count: its tokens come back only after the next income, so offers and income charges before that move nothing.
# 162: Nevlas 4 times (power -> knowledge 3, ship entry 1), Bescods once (artifact, 6 -> 0); the games 155-161 never.  Federations
# (fed_tokens) and Gaia formations (form_tokens) have higher floors of their own; round 6 is free, nothing comes after it.
# Floor 2 and filling up (user 2026-12-04 「2개. 광석을 쓰든 해서 무조건 채우거나」, E559): a ship entry or federation that only the floor stops is
# made possible with ore -> token (at most FED_TOKENS_ORE), which then takes the stopped move's place in the ranking; with fewer than 2 in the
# bowls the ore that fills them up is kept and the pass waits for it.  Power -> knowledge is not paid with ore.
KEEP_TOKENS = 2
KEEP_TOKEN_LAST = 5
KEEP_TOKEN_WHY = 'keep_token: fewer than 2 power tokens would be in the bowls (user 2026-12-04, E558, E559)'
KEEP_TOKEN_FILL = 'keep_token: ore -> token, so that 2 stay in the bowls (user 2026-12-04, E559)'


def _bowl_tokens(player):
    power = player['resources']['power']
    return sum(power.get(k) or 0 for k in ('bowl1', 'bowl2', 'bowl3'))+(power.get('brainstone') in ('Area1', 'Area2', 'Area3'))


def _tokens_taken(player, action):
    """The most tokens a move can take out of the bowls; 0 for moves that only turn them."""
    kind = action.get('type')
    if kind == 'FreeAction':
        return action.get('count', 1) if action.get('kind') in ('BurnPower', 'PowerToGaiaKnowledge') else 0
    if kind in SHIP_ENTRIES:
        return 1
    if kind == 'ExamineArtifact':
        return ARTIFACT_TOKENS_DISCARDED
    if kind == 'FormFederation':
        return len(action.get('satellite_hexes') or ())
    return FORM_TOKENS_COST[player['research_tracks']['gaia']] if kind in FORM_TOKENS_TYPES else 0


def keep_token_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not _guide.get('keep_token') or not 1 <= (state.get('round') or 0) <= KEEP_TOKEN_LAST or 'ActionPhase' not in state['phase']:
        return scores
    player, acts = state['players'][actor], [c['action'] for c in snapshot['candidates']]
    held, ore = _bowl_tokens(player), player['resources']['ore']
    live = [i for i in range(len(acts)) if not blocked(scores[i])]
    # ore -> token moves by count; one that only the pruning tables stop may be opened again, any other ban holds
    fills = {a['count']: i for i, a in enumerate(acts) if _free_kind(a, 'OreToPower', a.get('count', 1)) and a.get('count')
             and (not blocked(scores[i]) or 'prune: pruning tables' in str(scores[i][1]))}
    out, wanted = set(), {}         # wanted: fill -> the best score among the moves it is for
    for i in live:
        taken = _tokens_taken(player, acts[i])
        if not taken or held-taken >= KEEP_TOKENS:
            continue
        left = _bowl_tokens(json.loads(env.preview_state_json(snapshot['decision_id'], i))['players'][actor])
        if left >= KEEP_TOKENS or left >= held:
            continue
        out.add(i)
        fill = fills.get(KEEP_TOKENS-left)
        if fill is not None and KEEP_TOKENS-left <= FED_TOKENS_ORE and (acts[i]['type'] in SHIP_ENTRIES or acts[i]['type'] == 'FormFederation') \
                and any(c['action'] == acts[i] for c in json.loads(env.fork(snapshot['decision_id'], fill).snapshot_json())['candidates']):
            wanted[fill] = max(wanted.get(fill, scores[i][0]), scores[i][0])
    fill = fills.get(max((n for n in fills if n <= KEEP_TOKENS-held), default=None))        # with less ore than that, what there is
    if fill is not None:
        for i in live:
            if i == fill or i in out:
                continue
            if acts[i]['type'] != 'Pass':
                after = json.loads(env.preview_state_json(snapshot['decision_id'], i))['players'][actor]
                if _bowl_tokens(after)+after['resources']['ore'] >= min(KEEP_TOKENS, held+ore):
                    continue
            out.add(i)
            wanted[fill] = max(wanted.get(fill, scores[i][0]), scores[i][0])
    if not out:
        return scores
    if wanted:
        scores = list(scores)
        for fill, score in wanted.items():
            if blocked(scores[fill]) or scores[fill][0] < score:
                scores[fill] = (score, KEEP_TOKEN_FILL, *scores[fill][2:])
    lifted = _block_out(scores, out, KEEP_TOKEN_WHY)
    remembered = _fed_scores.get(id(snapshot))          # as prune_scores: the federation / flip goals read this ranking
    if lifted is not scores and remembered is not None and len(remembered) == len(lifted):
        _fed_scores[id(snapshot)] = [lifted[i] if i in out else s for i, s in enumerate(remembered)]
    return lifted


# nevlas_tracks (E560-E561, tools/nevlas_tracks.py): the research order of Nevlas, and the 4th knowledge before a pass.
def nevlas_track_scores(env, snapshot, scores):
    import nevlas_tracks
    from current_actions.conservation import blocked
    if not _guide.get('nevlas_tracks') or not nevlas_tracks.ours(snapshot):
        return scores
    live = [i for i, s in enumerate(scores) if not blocked(s)]
    wanted = track_step_targets(snapshot['state'], snapshot['player'])
    return _block_out(scores, nevlas_tracks.off_order(snapshot, live, wanted[0] if wanted else None), nevlas_tracks.WHY)


def _knowledge_four_open(snapshot, scores):
    """The first step to the 4th knowledge when the pass leads the live moves, else None.  A burn may be banned by burn_short or burn_follow_up only."""
    import nevlas_tracks
    from current_actions.conservation import blocked
    if not nevlas_tracks.ours(snapshot):
        return None
    index = nevlas_tracks.next_step(snapshot, KEEP_TOKENS)
    live = [i for i, s in enumerate(scores) if not blocked(s)]
    if index is None or not live or snapshot['candidates'][max(live, key=lambda i: (scores[i][0], -i))]['action']['type'] != 'Pass':
        return None
    if blocked(scores[index]) and not any(why in str(scores[index][1]) for why in ('burn_short', 'burn_follow_up')):
        return None
    return index


def knowledge_four_hold(snapshot, scores, memory):
    """Root and rollouts: the burn that starts the way is open, behind every other move.  In its own rollout: the way, up to the research step."""
    import nevlas_tracks
    from current_actions.conservation import blocked
    if not _guide.get('nevlas_tracks') or not nevlas_tracks.ours(snapshot):
        return scores
    saved, player = (memory or {}).get(nevlas_tracks.KEY), snapshot['state']['players'][snapshot['player']]
    if saved and saved['player'] == snapshot['player'] and saved['round'] == snapshot['state']['round'] \
            and saved['levels'] == sum(player['research_tracks'].values()):
        index = nevlas_tracks.next_step(snapshot, KEEP_TOKENS)
        way = {i for i, c in enumerate(snapshot['candidates']) if c['action']['type'] == 'ResearchAdvance'} if player['resources']['knowledge'] >= 4 else {index}
        if any(i is not None and not blocked(scores[i]) for i in way):
            return _block_out(scores, {i for i in range(len(scores)) if i not in way}, 'knowledge_four: this comparison makes the 4th knowledge and the step (E561)')
        return scores
    index = _knowledge_four_open(snapshot, scores)
    if index is None or not blocked(scores[index]):
        return scores
    scores = list(scores)
    scores[index] = (min(s[0] for s in scores if not blocked(s))-1, 'knowledge_four: a burn for the 4th knowledge and a step (B8-01, E561)', *scores[index][2:])
    return scores


def knowledge_four_slot(snapshot, scores, goals):
    from four_factions.preparation import Goal
    from current_actions.conservation import blocked
    index = _knowledge_four_open(snapshot, scores)
    if index is not None and not blocked(scores[index]):
        import nevlas_tracks
        goals.insert(0, Goal(nevlas_tracks.NAME, 'root', first=index))


def install_nevlas_tracks():
    import four_factions.preparation as p
    import nevlas_tracks
    _guide['nevlas_tracks'] = True
    _wrap_rank('_nevlas_tracks', nevlas_track_scores)
    inner_rank = p.Policies.rank
    if not getattr(inner_rank, '_knowledge_four', False):
        def rank(self, env, snapshot):
            return knowledge_four_hold(snapshot, inner_rank(self, env, snapshot), self.memory)
        _wrapper_flags(rank, inner_rank, '_knowledge_four')
        rank.__wrapped__ = getattr(inner_rank, '__wrapped__', inner_rank)
        p.Policies.rank = rank
    inner_rollout = p.rollout
    if not getattr(inner_rollout, '_knowledge_four', False):
        def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            if goal.name == nevlas_tracks.NAME:
                policies, state = policies.clone(), snapshot['state']
                policies.memory[nevlas_tracks.KEY] = {'player': snapshot['player'], 'round': state['round'],
                                                      'levels': sum(state['players'][snapshot['player']]['research_tracks'].values())}
            return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        _wrapper_flags(rollout, inner_rollout, '_knowledge_four')
        rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
        p.rollout = rollout


# qic_ore (E562-E563, tools/qic_ore.py): 1 QIC -> 1 ore for a mine or a trading station, compared with keeping the QIC.
def _qic_opens(env, snapshot, index):
    """Whether the conversion makes a building legal that the pruning tables leave."""
    import qic_ore
    after, targets = qic_ore.opened(env, snapshot, index)
    pruned = prune_indices(after) if targets else ()
    return any(i not in pruned and qic_ore.identity(c['action']) in targets for i, c in enumerate(after['candidates']))


def qic_ore_scores(env, snapshot, scores):
    """Root and rollouts: a conversion that only qic_ore keeps open ranks behind every other live move, so no default move makes it;
    without a building that it makes legal at once it is banned."""
    import qic_ore
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if not _guide.get('qic_ore') or actor is None or 'ActionPhase' not in str(state.get('phase')):
        return scores
    index, player, candidates = qic_ore.conversion(snapshot), state['players'][actor], snapshot['candidates']
    if index is None or blocked(scores[index]) or not _qic_last_ore(state, player, candidates) \
            or any('QicToOre' in _pay_kinds(state, player, cost, big, candidates) for _, cost, big, _ in _pay_targets(state, player, candidates)):
        return scores
    if not _qic_opens(env, snapshot, index):     # the costs fit, but no place, or only a pruned one: no conversion, as before
        return _block_out(scores, {index}, 'qic_ore: the ore of the QIC opens no building (E563)')
    others = [s[0] for i, s in enumerate(scores) if i != index and not blocked(s)]
    if not others or scores[index][0] < min(others):
        return scores
    scores = list(scores)
    scores[index] = (min(others)-1, 'qic_ore: compared only, behind the other moves (E563)', *scores[index][2:])
    return scores


def qic_ore_slot(snapshot, scores):
    """The goal for the first root's comparison: convert and build at once, or the best move that keeps the QIC when the conversion leads; None."""
    import qic_ore
    from current_actions.conservation import blocked
    from four_factions.preparation import Goal
    from gaia_rl import Environment
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in str(state.get('phase')):
        return None
    index = qic_ore.conversion(snapshot)
    if index is None or blocked(scores[index]) or not _qic_last_ore(state, state['players'][actor], snapshot['candidates']):
        return None
    env = Environment.from_state_json(json.dumps(state), 2000)
    here = json.loads(env.snapshot_json())
    if [c['action'] for c in here['candidates']] != [c['action'] for c in snapshot['candidates']] or not _qic_opens(env, here, index):
        return None
    others = [i for i, s in enumerate(scores) if i != index and not blocked(s)]
    best = max(others, key=lambda i: (scores[i][0], -i), default=None)
    if best is not None and (scores[index][0], -index) > (scores[best][0], -best):
        return Goal(qic_ore.KEEP_NAME, 'root', first=best)
    return Goal(qic_ore.NAME, 'root', first=index)


def qic_ore_hold(snapshot, scores, memory):
    """Inside its own rollout: after the conversion only the buildings it opened, until one stands or the round ends."""
    import qic_ore
    from current_actions.conservation import blocked
    saved, state = (memory or {}).get(qic_ore.KEY), snapshot['state']
    if not saved or saved['player'] != snapshot.get('player') or 'ActionPhase' not in str(state.get('phase')):
        return scores
    if saved['round'] != state['round'] or saved['buildings'] != qic_ore.buildings(state['players'][saved['player']]):
        del memory[qic_ore.KEY]
        return scores
    way = {i for i, c in enumerate(snapshot['candidates']) if not blocked(scores[i]) and qic_ore.identity(c['action']) in saved['targets']}
    return _block_out(scores, set(range(len(scores)))-way, qic_ore.WHY) if way else scores


def install_qic_ore():
    import four_factions.preparation as p
    import qic_ore
    from current_actions.conservation import blocked
    _guide['qic_ore'] = True
    _wrap_rank('_qic_ore', qic_ore_scores)
    inner_rank = p.Policies.rank
    if not getattr(inner_rank, '_qic_ore_hold', False):
        def rank(self, env, snapshot):
            return qic_ore_hold(snapshot, inner_rank(self, env, snapshot), self.memory)
        _wrapper_flags(rank, inner_rank, '_qic_ore_hold')
        rank.__wrapped__ = getattr(inner_rank, '__wrapped__', inner_rank)
        p.Policies.rank = rank
    inner_rollout = p.rollout
    if not getattr(inner_rollout, '_qic_ore', False):
        def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            if goal.name == qic_ore.NAME:
                after, targets = qic_ore.opened(env, snapshot, first)
                policies, actor = policies.clone(), snapshot['player']
                branch = env.fork(snapshot['decision_id'], first)
                ranked = policies.clone().rank(branch, after)
                if not any(qic_ore.identity(c['action']) in targets and not blocked(s) for c, s in zip(after['candidates'], ranked)):
                    return {'complete': False, 'value': None, 'actions': [], 'remaining_goal': p.asdict(goal),
                            'reason': 'qic_ore: every building the ore opens is banned; the QIC is not turned into ore for nothing'}
                policies.memory[qic_ore.KEY] = {'player': actor, 'round': snapshot['state']['round'], 'targets': sorted(targets),
                                                'buildings': qic_ore.buildings(snapshot['state']['players'][actor])}
            return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        _wrapper_flags(rollout, inner_rollout, '_qic_ore')
        rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
        p.rollout = rollout


# lab_two (E521, user 2026-12-04 「일단 해봐」): old score of Xenos and Hadsch Hallas gives the first lab a base of 62 and every later one
# 37 (strategy_teacher.py:124) whatever the ore, credits and idle stations; 157 Xenos R3-R5: the second lab was never compared and, rolled
# out, beat the played move in 6 of 6; the ranking also plays the rollouts, so the switch changes both what is compared and how comparisons go on.
# Only the second lab (one standing): with every later lab at 62 the round-5 rollouts went on to three labs and lost value (E522).
LAB_FIRST_BASE, LAB_LATER_BASE = 62, 37


def install_lab_two():
    import strategy_teacher as st
    inner = st.StrategyTeacher.score
    if getattr(inner, '_lab_two', False):
        return

    def score(self, snapshot, action):
        got = inner(self, snapshot, action)
        is_lab = action['type'] == 'TwilightFreeResearchLab' or (action['type'] == 'Upgrade' and st.kind(action.get('to')) == 'ResearchLab')
        if is_lab:
            me = next(p for p in snapshot['state']['players'] if p['player_id'] == snapshot['player'])
            if sum(st.kind(x['kind']) == 'ResearchLab' for x in me['structures']) == 1:
                return (got[0] + LAB_FIRST_BASE - LAB_LATER_BASE, *got[1:])
        return got
    score._lab_two = True
    score.__wrapped__ = inner
    st.StrategyTeacher.score = score


# charge_tie (E500, E516): a neighbour's charge worth exactly its VP (round 4: 3 power = 2 VP) was declined, because the decline comes
# first among equals. Through round 5 a tie is accepted when the power really moves; what it opens is not in the value.
CHARGE_TIE_LAST = 5


def charge_tie_scores(env, snapshot, scores):
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not _guide.get('charge_tie') or not 1 <= (state.get('round') or 0) <= CHARGE_TIE_LAST:
        return scores
    from current_actions.conservation import blocked
    answer = {c['action'].get('accept'): i for i, c in enumerate(snapshot['candidates']) if c['action'].get('type') == 'ChargePower'}
    yes, no = answer.get(True), answer.get(False)
    if yes is None or no is None or blocked(scores[yes]) or blocked(scores[no]) or abs(scores[yes][0]-scores[no][0]) > 1e-9:
        return scores
    after = json.loads(env.fork(snapshot['decision_id'], yes).snapshot_json())['state']['players'][actor]
    if after['resources']['power'] == state['players'][actor]['resources']['power']:
        return scores
    lifted = list(scores)
    lifted[yes] = (scores[no][0]+1e-6, 'charge_tie: worth its VP, accepted through round 5 (E516)', *scores[yes][2:])
    return lifted


def fed_refill_slot(snapshot, scores, goals):
    """Comparison place for action 7 while the next federation lacks tokens: in front of search's goals list, or at the head of the
    roots when a federation, target mine, fed-seed or credit path is there (the 7-credit action keeps that head). Order only."""
    from current_actions.conservation import blocked
    from four_factions.preparation import Goal, best_index
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not isinstance(state.get('phase'), dict) or 'ActionPhase' not in state['phase']:
        return
    index = next((i for i, c in enumerate(snapshot['candidates']) if not blocked(scores[i]) and isinstance(c['action'], dict)
                  and c['action'].get('type') == 'PowerAction' and c['action'].get('id') == FED_REFILL_ACTION), None)
    if index is None or index == best_index(scores, range(len(scores))) or not _fed_refill_short(state, state['players'][actor]):
        return
    if goals and (goals[0].name.startswith(('target-mine@', 'fed-seed@', 'credit-path@')) or (
            goals[0].first is not None and snapshot['candidates'][goals[0].first]['action'].get('type') == 'FormFederation')):
        if _credit_root[0] is None:
            _credit_root[0] = index
        return
    goals.insert(0, Goal('fed-refill', 'root', first=index))


POWER_FIRST_PROGRESS = frozenset({'Build', 'Upgrade', 'ResearchAdvance', 'FormFederation', 'GaiaFormation',
                                  'PowerAction'})


def power_first_scores(env, snapshot, scores):
    """User 2026-11-26: when the top move does not progress (build, upgrade, research, federation, power
    action) and a legal power action's reward makes an unaffordable build or research affordable, the power
    action takes the top place (order only; no other conversions counted)."""
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or not _guide.get('power_first', True):
        return scores
    act = {i: c['action'] for i, c in enumerate(snapshot['candidates']) if not blocked(scores[i])}
    if not act:
        return scores
    top = max(act, key=lambda i: scores[i][0])
    if act[top].get('type') in POWER_FIRST_PROGRESS:
        return scores
    player = state['players'][actor]
    res = player['resources']
    have = {k: res.get(k, 0) for k in ('ore', 'credits', 'knowledge', 'qic')}
    best = None    # (score, index, target name)
    for name, cost, _big, _built in _pay_targets(state, player, snapshot['candidates']):
        if all(have[k] >= cost.get(k, 0) for k in have):
            continue
        for i, a in act.items():
            if a.get('type') != 'PowerAction':
                continue
            after = dict(have)
            for rewards, kind in ((POWER_ACTION_ORE, 'ore'), (POWER_ACTION_KNOWLEDGE, 'knowledge')):
                after[kind] += rewards.get(a.get('id'), 0)
            if after != have and all(after[k] >= cost.get(k, 0) for k in have) \
                    and (best is None or scores[i][0] > best[0]):
                best = (scores[i][0], i, name)
    if best is None:
        return scores
    lifted = list(scores)
    _swap(lifted, list(scores), best[1], top,
          f"{player['faction']} power action first for {best[2]} (user 2026-11-26, power_first)")
    bi = best[1]
    rivals = [lifted[j][0] for j in act if j != bi and isinstance(lifted[j][0], (int, float))]
    if rivals and isinstance(lifted[bi][0], (int, float)) and max(rivals) >= lifted[bi][0]:
        lifted[bi] = (max(rivals) + 1e-6, *lifted[bi][1:])    # strictly first even when another candidate tied the top
    return lifted


BALANCE_POWER = {'credits': 4, 'ore': 3}    # power action ids: 4 = 7 credits, 3 = 2 ore (engine apply_power_effect)
# Faction guides that override the common ratio (research/strategy/faction-claims-status.md): Hadsch Hallas
# B17-S04 "7돈 vs 2광석이면 보통 7돈" -> no 2-ore lift; Bescods (Mad Androids) PG13-S41 / B13-S12 "7크레딧 액션은
# 거의 필요 없음", credits come from two labs -> no 7-credit lift. Darkanians SHDK-S10 (ore focus) agree with the ratio.
BALANCE_SKIP = {'HadschHallas': frozenset({'ore'}), 'Bescods': frozenset({'credits'})}


def _balance_skip(player):
    """BALANCE_SKIP for `player`; hadschhallas_rules keeps the 2-ore lift until the institute (R8-1/R8-2, E660)."""
    if _guide.get('hadschhallas_rules') and player['faction'] == 'HadschHallas':
        import hadschhallas_rules
        return hadschhallas_rules.balance_skip(player)
    return BALANCE_SKIP.get(player['faction'], ())


def balance_scores(env, snapshot, scores):
    """User 2026-11-28 (E380): look one round ahead. Next-round holdings = current resources + next-round income
    (production, include_booster=False). Best ore:credits is 1:1.5, 1:1 to 1:2 allowed (conflicts/general-and-lf.md B5).
    When next credits < next ore, the 7-credit power action (id 4) takes the top place; when next credits >
    2 * next ore, the 2-ore power action (id 3). Order only; a power action on top is left alone, except the
    2-ore action (id 3) on top: when next credits < next ore the 7-credit action goes before it (2026-12-03); when a
    build/upgrade/research/federation/gaia move is on top, its forked result is the balance and only the 7-credit
    action is lifted before it (user 2026-11-28 「먼저해」). No conversions added.
    Faction exceptions in BALANCE_SKIP (faction guides)."""
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or not _guide.get('balance', True) \
            or state['round'] >= 6:
        return scores
    act = {i: c['action'] for i, c in enumerate(snapshot['candidates']) if not blocked(scores[i])}
    if not act:
        return scores
    top = max(act, key=lambda i: scores[i][0])
    top_type = act[top].get('type')
    ore_on_top = top_type == 'PowerAction' and act[top].get('id') == BALANCE_POWER['ore']
    if top_type == 'PowerAction' and not ore_on_top:
        return scores
    from four_factions.value import production
    player = state['players'][actor]
    progress = top_type in POWER_FIRST_PROGRESS and not ore_on_top
    if progress:
        after_player = json.loads(env.fork(snapshot['decision_id'], top).snapshot_json())['state']['players'][actor]
        res = after_player['resources']
        income = production(state, after_player, include_booster=False)
    else:
        res = player['resources']
        income = production(state, player, include_booster=False)
    o = res.get('ore', 0) + income[0]
    c = res.get('credits', 0) + income[1]
    want = 'credits' if c < o else 'ore' if (c > 2*o and not progress and not ore_on_top) else None
    if want is None:
        return scores
    if want in _balance_skip(player):
        return scores
    picks = [i for i, a in act.items() if a.get('type') == 'PowerAction' and a.get('id') == BALANCE_POWER[want]]
    if not picks:
        return scores
    pick = max(picks, key=lambda i: scores[i][0])
    if ore_on_top:
        reason = (f"{player['faction']} next-round credits short (credits {c} vs ore {o}), "
                  "7 credits before 2 ore (E483, balance)")
    elif progress:
        reason = (f"{player['faction']} next-round credits short after {top_type} (credits {c} vs ore {o}), "
                  "7 credits first (user 2026-11-28 먼저해, balance)")
    else:
        reason = (f"{player['faction']} next-round {want} short (credits {c} vs ore {o}), "
                  "power action now (user 2026-11-28, balance)")
    lifted = list(scores)
    _swap(lifted, list(scores), pick, top, reason)
    rivals = [lifted[j][0] for j in act if j != pick and isinstance(lifted[j][0], (int, float))]
    if rivals and isinstance(lifted[pick][0], (int, float)) and max(rivals) >= lifted[pick][0]:
        lifted[pick] = (max(rivals) + 1e-6, *lifted[pick][1:])    # strictly first even when another candidate tied the top
    return lifted


# fill_short (user 2026-12-05 「부족한걸 채우는 시도를 못하나」, E567 · E570): balance_scores only changes the order, and for ore only when
# the first choice is no progress; in rounds 1-3 of nine games 13 seat-rounds had the action open and did not take it at that turn. Now it
# gets one comparison (round 1: only while no other rule holds the first root's place, else it is the fifth). Not forced, no burning, no
# new threshold.
FILL_SHORT = 'fill-short'


def fill_short_goal(snapshot, scores):
    """The comparison of the open power action that gives what is short (credits: 7 credits, ore: 2 ore), or None. Short = balance_scores'
    numbers on the holdings of now: with the next income credits < ore, or credits > 2 * ore; rounds 1-5; BALANCE_SKIP stays."""
    from current_actions.conservation import blocked
    from four_factions.preparation import Goal, best_index
    from four_factions.value import production
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in str(state.get('phase')) or state['round'] >= 6:
        return None
    player = state['players'][actor]
    income = production(state, player, include_booster=False)
    ore, credits = player['resources']['ore']+income[0], player['resources']['credits']+income[1]
    short = 'credits' if credits < ore else 'ore' if credits > 2*ore else None
    if short is None or short in _balance_skip(player):
        return None
    index = next((i for i, c in enumerate(snapshot['candidates']) if c['action'].get('type') == 'PowerAction'
                  and c['action'].get('id') == BALANCE_POWER[short] and not blocked(scores[i])), None)
    if index is None or index == best_index(scores, range(len(scores))):        # the first choice is compared anyway
        return None
    return Goal(FILL_SHORT, 'root', first=index)


# User 2026-11-28 BalTaks only (rule of 2026-11-27, known-bad 30); every faction since owner 2026-12-16, E749
# (「포밍은 바로 지어야지 웬만하면」): the FORMED_MINE_FACTIONS gate is gone.


def _formed_gaia_hexes(state, actor):
    """Coords of the actor's own finished Gaia Project planets with no structure on them."""
    player = state['players'][actor]
    taken = {s.get('hex') for s in player.get('structures', [])}
    out = []
    for coord, hx in state['board']['hexes'].items():
        planet = hx.get('planet') or {}
        if planet.get('planet_type') == 'Transdim' and planet.get('is_gaia_formed') \
                and planet.get('owner') == actor and not hx.get('structures') and coord not in taken:
            out.append(coord)
    return out


def formed_mine_scores(env, snapshot, scores):
    """User 2026-11-27 (known-bad 30) 「즉시포밍 했으면 꼭 광산까지 지어」, applied to BalTaks only (2026-11-28): when the
    player has its own finished Gaia Project planet without a structure, the mine there goes on top and Pass is
    blocked. If the build is not legal for lack of resources, the first of a chain of up to 3 free conversions
    (QicToOre first, breadth-first, at most 24 forks; at most one QIC spent per chain: one QicToOre of count 1, and no
    OreToCredit after it) whose forked state makes the build legal is lifted instead (even
    when the pruning tables blocked it). Order only."""
    from current_actions.conservation import blocked, BLOCKED, PREFIX
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or 'ActionPhase' not in state['phase'] or not _guide.get('formed_mine', False):
        return scores
    faction = state['players'][actor]['faction']      # owner 2026-12-16, E749: no faction gate
    hexes = _formed_gaia_hexes(state, actor)
    if not hexes:
        return scores
    cands = snapshot['candidates']
    top = max([s[0] for s in scores if not blocked(s) and isinstance(s[0], (int, float))], default=0.0) + 1e-6

    def finish(i, reason):
        lifted = list(scores)
        lifted[i] = (top, reason, *scores[i][2:])
        for j, c in enumerate(cands):
            if c['action'].get('type') == 'Pass':
                lifted[j] = (BLOCKED, PREFIX+'formed_mine: build the formed Gaia planet first', *scores[j][2:])
        return lifted

    for i, c in enumerate(cands):
        a = c['action']
        if a.get('type') == 'Build' and a.get('coord') in hexes:
            return finish(i, f"{faction} mine on own formed Gaia planet {a['coord']} before passing (user 2026-11-27, formed_mine)")
    forks = 0
    level = [(env, snapshot, None, [])]    # nodes of the current chain length: (env, snapshot, first index, kinds)
    found = None
    for depth in (1, 2, 3):    # breadth-first: all chains of length 1, then 2, then 3
        nxt_level = []
        for cur_env, cur_snap, first0, kinds0 in level:
            cs = cur_snap['candidates']
            frees = [j for j, c in enumerate(cs) if c['action'].get('type') == 'FreeAction']
            frees.sort(key=lambda j: cs[j]['action'].get('kind') != 'QicToOre')    # stable: QicToOre first
            seen = set()
            for j in frees:
                a = cs[j]['action']
                if a.get('kind') == 'KnowledgeToCredit' and state['round'] < KNOWLEDGE_TO_CREDIT_ROUND:
                    continue    # user 2026-12-03 (E491, lab 155 row 102)
                # user 2026-11-28 「qic를 세번 써서 짓는 광산? 그건 아닌듯」: at most one QIC spend per chain
                if a.get('kind') == 'QicToOre' and ('QicToOre' in kinds0 or (a.get('count') or 1) > 1):
                    continue
                # no OreToCredit in the same chain as QicToOre (either order): QIC must not become credits
                if (a.get('kind') == 'OreToCredit' and 'QicToOre' in kinds0) or (a.get('kind') == 'QicToOre' and 'OreToCredit' in kinds0):
                    continue
                key = (a.get('kind'), a.get('count'))
                if key in seen:
                    continue
                seen.add(key)
                if forks >= 24:
                    break
                forks += 1
                child = cur_env.fork(cur_snap['decision_id'], j)
                nxt = json.loads(child.snapshot_json())
                first = j if first0 is None else first0
                kinds = kinds0 + [a.get('kind')]
                if any(c['action'].get('type') == 'Build' and c['action'].get('coord') in hexes for c in nxt['candidates']):
                    found = (first, kinds)
                    break
                if depth < 3 and nxt.get('player') == actor and 'ActionPhase' in nxt['state']['phase']:
                    nxt_level.append((child, nxt, first, kinds))
            if found or forks >= 24:
                break
        if found or forks >= 24:
            break
        level = nxt_level
    if found:
        first, kinds = found
        return finish(first, f"{faction} {' -> '.join(kinds)} to afford the mine on own formed Gaia planet (user 2026-11-27, formed_mine)")
    return scores


# target_mine (user 2026-12-02 「1개로 해」, E453; research/strategy/round-targets-baltaks-design.md 2a): one of the four
# comparisons, the remembered plan's place, goes to the mine the sources would build now. BalTaks first.
# BalTaks keeps its own timing (target_mine_time); every other faction rounds 2-5 since owner 2026-12-16 「광산 목표 비교? 넣어봐」, E752.
TARGET_MINE_FACTIONS = frozenset({'BalTaks'})
TARGET_MINE_KEEP = 2                                # mines kept before the expansion (B02-S17, E440)
RANGE_TILE = 12                                     # ship tech tile: range +1 (four_factions.value.navigation)
TARGET_MINE_FREE_STEPS = {'RoundBoosterTerraformBuild': 1, 'SpaceshipCreditTerraform': 1}
TARGET_MINE_TYPES = frozenset({'Build', 'RoundBoosterTerraformBuild', 'RoundBoosterRangeBuild', 'TwilightRangeBuild',
                               'SpaceshipCreditTerraform', 'EclipseAsteroidMine'})


def target_mine_time(state, player):
    """Whether a mine is this player's target now: never in round 1 before Gaia 4 (E447); below two mines always (E440);
    otherwise once the expansion is open — Gaia 4 or the range +1 tile (E440)."""
    gaia = (player.get('research_tracks') or {}).get('gaia', 0) or 0
    if state['round'] <= 1 and gaia < 4:
        return False
    if sum(kind == 'Mine' for kind in _structure_kinds(player).values()) < TARGET_MINE_KEEP:
        return True
    active = set(player.get('tech_tiles') or ()) - set(player.get('covered_tech_tiles') or ())
    return gaia >= 4 or RANGE_TILE in active


# keep_two (user 2026-12-02, E439-E440 「2번째 광산까지는 무조건 유지하면서 건물을 위로」, 2026-12-03 「다 고치고」, E517; B02-S17): the other
# factions too compare that mine while they have fewer than two. Round 1 belongs to the openings; in round 6 no income follows.
KEEP_TWO_ROUNDS = range(2, 6)


def keep_two_time(state, player):
    return bool(_guide.get('keep_two')) and state['round'] in KEEP_TWO_ROUNDS \
        and sum(kind == 'Mine' for kind in _structure_kinds(player).values()) < TARGET_MINE_KEEP


def _target_mine_price(state, player, action):
    """(QIC, terraforming ore) this mine-building action pays, or None when the sources would not build it: 2+ range QIC
    (PG14-S04), terraforming paid at 3 ore a step (conflicts C1), an Asteroid with a former in rounds 1-3 while a Transdim
    planet is in reach (user, gaia_asteroid_hold). A former spent on an Asteroid counts as its QIC (BalTaks)."""
    from economy.teacher import ORE_PER_STEP, RING, path_distance
    from four_factions.value import navigation
    kind, coord = action.get('type'), action.get('coord')
    free = {2: 2, 6: 1}.get(action.get('id'), 0) if kind == 'PowerAction' else TARGET_MINE_FREE_STEPS.get(kind, 0)
    if not coord or not (kind in TARGET_MINE_TYPES or (kind == 'PowerAction' and free)):
        return None
    planet = (state['board']['hexes'].get(coord) or {}).get('planet')
    if not planet:
        return None
    reach = navigation(player) + (3 if kind.endswith('RangeBuild') else 0)
    qic = max(0, (path_distance(state, [s['hex'] for s in player['structures']], coord)-reach+1)//2)
    if qic >= 2:
        return None
    planet_type = planet['planet_type']
    if planet_type == 'Asteroid':
        if kind == 'EclipseAsteroidMine':
            return qic, 0
        if state['round'] <= GAIA_ASTEROID_HOLD_LAST_ROUND and _reach_targets(state, player, ('Transdim',)):
            return None
        return qic+1, 0
    if planet_type == 'Gaia':
        return qic+1, 0
    steps = 3 if planet_type == 'ProtoPlanet' else (_terraform_steps(state, player, planet_type) or 0
                                                    if planet_type in RING else 0)
    paid, price = max(0, steps-free), ORE_PER_STEP[player['research_tracks'].get('terraforming', 0)]
    if paid and price >= 3:
        return None
    return qic, paid*price


def target_mine_index(snapshot, scores):
    """Index of the mine the sources would build now among the unblocked candidates, or None. Order: less QIC, less
    terraforming ore, then next to our buildings outside federations (the next federation), then more easy planets
    around it (PG14-S02), then the root score."""
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not isinstance(state.get('phase'), dict) or 'ActionPhase' not in state['phase']:
        return None
    player = state['players'][actor]
    if player['faction'] not in TARGET_MINE_FACTIONS:
        if not (_guide.get('keep_two') and state['round'] in KEEP_TWO_ROUNDS):
            return None
    elif not target_mine_time(state, player):
        return None
    federated = {str(h) for h in player.get('federated_hexes') or ()}
    outside = [s['hex'] for s in player['structures'] if str(s['hex']) not in federated]

    def easy(coord):
        count = 0
        for other, cell in state['board']['hexes'].items():
            planet = cell.get('planet')
            if not planet or planet.get('owner') is not None or cell.get('structures') or _hex_distance(coord, other) != 1:
                continue
            steps = _terraform_steps(state, player, planet['planet_type'])
            count += planet['planet_type'] in ('Gaia', 'Transdim') or (steps is not None and steps <= 1)
        return count

    best = None
    for i, c in enumerate(snapshot['candidates']):
        if blocked(scores[i]):
            continue
        price = _target_mine_price(state, player, c['action'])
        if price is None:
            continue
        coord = c['action']['coord']
        key = (*price, not any(_hex_distance(coord, h) == 1 for h in outside), -easy(coord), -scores[i][0], i)
        if best is None or key < best:
            best = key
    return None if best is None else best[-1]


def target_mine_slot(snapshot, scores, goals):
    """Put the target mine in front of search's goals list (in place): the first place after the current choice, which a
    remembered plan holds otherwise. The plan stays in the list behind it and in the memory (the mine is a single move,
    family 'root', never remembered). Nothing changes when the current choice already is that mine or a legal federation
    holds the place. The rollout judges."""
    from four_factions.preparation import Goal, best_index
    index = target_mine_index(snapshot, scores)
    if index is None or index == best_index(scores, range(len(scores))):
        return
    if goals and goals[0].first is not None \
            and snapshot['candidates'][goals[0].first]['action'].get('type') == 'FormFederation':
        return
    goals.insert(0, Goal(f"target-mine@{snapshot['candidates'][index]['action']['coord']}", 'root', first=index))


# fed_seed (E470, research/strategy/federation-mix-design.md draft E; SH03-S17 "do not scatter the mines, mind the empty space
# satellites would need"): 154 Firaks grew two groups in turn (power 4 · 3 · 1 at the end of round 3), so a federation needed 8
# satellites. fed_cluster links ALL our buildings; here the move that brings the first federation nearest gets one comparison.
# Nearest = _fed_reach (E473-E475), not groups within 2 hexes: the satellites of the whole federation count, not one gap (user
# 2026-12-03 「건물끼리 붙어있는 경우 + 다른 건물사이 간격이 4칸인 경우의 연방을 못하는거 아니야?」).


def fed_seed_index(snapshot, scores):
    """Index of the unblocked mine or mine -> trading station after which, before our first federation, one federation could
    hold the most power within the satellite limit, then with the fewest satellites, then the best ranked; None when no move
    improves on now or the power is there already. With fed_next (E492) the same for all federations still to form, from the
    buildings outside ours."""
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not isinstance(state.get('phase'), dict) or 'ActionPhase' not in state['phase']:
        return None
    player = state['players'][actor]
    later = _guide.get('fed_next')
    federated = {str(h) for h in player.get('federated_hexes') or ()}
    if (federated and not later) or player['faction'] in FED_TS_FIRST_EXCEPT:
        return None
    own = {str(s['hex']): _fed_power(player, s, state) for s in _fed_buildings(state, player)
           if _structure_power(s) and str(s['hex']) not in federated}
    if not own and not federated:
        return None
    joins = {str(n) for h in federated for n in _hex_neighbors(h)}      # a building there becomes part of the old federation
    kinds = _structure_kinds(player)

    def near(power):
        held, satellites, _ = (_fed_next if later else _fed_reach)(state, player, power)
        return held, -satellites
    now = near(own)
    if now[0] >= _fed_threshold(player)*(max(0, FED_PROGRESS_GOAL-_federations_formed(player)) if later else 1):
        return None
    best = cheap = None         # cheap: the best mine that pays no terraforming ore (fed_seed_cheap, E514)
    for i, c in enumerate(snapshot['candidates']):
        a = c['action']
        if blocked(scores[i]) or not isinstance(a, dict) or not a.get('coord'):
            continue
        target, coord = _fed_up_target(a), str(a['coord'])
        if coord in federated or coord in joins:
            continue
        if target is not None:
            if target[1] != 'TradingStation' or kinds.get(coord) != 'Mine':
                continue
            after = near({**own, coord: _POWER_VALUE['TradingStation']+_gray_bonus(state, player, coord)})
        elif coord not in own and (a.get('type') in TARGET_MINE_TYPES
                                   or (a.get('type') == 'PowerAction' and a.get('id') in (2, 6))):
            after = near({**own, coord: _POWER_VALUE['Mine']+_gray_bonus(state, player, coord)})
        else:
            continue
        key = (after, scores[i][0], -i)
        if after > now and (best is None or key > best):
            best = key
        if after > now and target is None and (cheap is None or key > cheap):
            steps, free = _terraform_paid(state, player, a)
            if steps <= free and (steps or not free):       # a given step on a planet that needs none is wasted
                cheap = key
    if (best is not None and cheap is not None and _guide.get('fed_seed_cheap')
            and _terraform_ore(state, player, snapshot['candidates'][-best[-1]]['action'])):
        best = cheap
    return None if best is None else -best[-1]


# fed_seed_cheap (user 2026-12-03 「테라포밍 부스터 썼는데 광석 4개를 왜 쓰는지」, E514): 156 Itars round 1 took a two-step planet with
# the one-step booster (3 + 1 ore) as its fed_seed; a mine that also brings the federation nearer without terraforming ore goes first.
TERRAFORM_FREE_STEPS = {**TARGET_MINE_FREE_STEPS, 2: 2, 6: 1}       # power action ids (engine free_terraform_steps_for_power_action)


def _terraform_paid(state, player, action):
    """(steps the planet of a mine action needs, steps the action gives); (0, 0) for anything but a mine on a ring / proto planet."""
    if _fed_up_target(action) is not None or action.get('type') == 'EclipseAsteroidMine':
        return 0, 0
    kind = ((state['board']['hexes'].get(str(action.get('coord'))) or {}).get('planet') or {}).get('planet_type')
    steps = 3 if kind == 'ProtoPlanet' else (_terraform_steps(state, player, kind) or 0)
    return steps, TERRAFORM_FREE_STEPS.get(action.get('id') if action.get('type') == 'PowerAction' else action.get('type'), 0)


def _terraform_ore(state, player, action):
    """Ore a mine action pays for terraforming beyond the steps the action gives."""
    from economy.teacher import ORE_PER_STEP
    steps, free = _terraform_paid(state, player, action)
    return max(0, steps-free)*ORE_PER_STEP[player['research_tracks'].get('terraforming', 0)]


# ts_onward (user 2026-12-03 「교역소에서 멈추지 말라그랬던거 같은데. 있어도 최대 2개?」, E514): a trading station alone adds no income
# (-1 ore +3 credits), it is the step to a research lab (IR01-03), and no more than two stay in rounds 1-3 (SH3-04).
# 156 Itars round 2 made trading stations of its last two mines: 1 ore at the start of round 3, no lab.
# Mine -> trading station in rounds 1-3 is blocked when the ore left + next round's income cannot pay the lab (the
# institute once three labs stand), or when it would be the third. Credits are not asked: the station brings them, and
# the uiqoo openings with a standing station start round 2 at 3 credits (B13-03). Open all the same: a federation it
# completes within the satellites we can pay, and Bescods (their trading stations bring knowledge, B13-01).
TS_ONWARD_ROUNDS = 3
TS_ONWARD_MOST = 2
TS_ONWARD_EXCEPT = frozenset({'Bescods'})
TS_ORE = {'Upgrade': 2, 'RebellionFreeTradingStation': 1}


def _ts_onward_ore(state, player, coord, paid):
    """Ore at the start of the next round with the mine at `coord` a trading station and `paid` ore spent (no booster income)."""
    from four_factions.value import production
    after = {**player, 'structures': [{**s, 'kind': 'TradingStation'} if str(s['hex']) == coord else s for s in player['structures']]}
    return player['resources']['ore']-paid+production(state, after, include_booster=False)[0]


def _ts_completes_federation(state, player, coord):
    """Whether our buildings outside, with the mine at `coord` a trading station, hold a federation we can pay the satellites of."""
    federated = {str(h) for h in player.get('federated_hexes') or ()}
    if coord in federated:
        return False
    power = {str(s['hex']): _fed_power(player, s, state) for s in _fed_buildings(state, player)
             if _structure_power(s) and str(s['hex']) not in federated}
    power[coord] = _POWER_VALUE['TradingStation']+_gray_bonus(state, player, coord)
    need = _fed_threshold(player)
    return sum(power.values()) >= need and _fed_next(state, player, power, _fed_satellite_limit(state, player), 1)[0] >= need


def ts_onward_scores(env, snapshot, scores):
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if (not _guide.get('ts_onward') or actor is None or not isinstance(state.get('phase'), dict) or 'ActionPhase' not in state['phase']
            or not 1 <= (state.get('round') or 0) <= TS_ONWARD_ROUNDS):
        return scores
    player = state['players'][actor]
    if player['faction'] in TS_ONWARD_EXCEPT:
        return scores
    kinds = _structure_kinds(player)
    count = list(kinds.values()).count
    many, need = count('TradingStation') >= TS_ONWARD_MOST, 3 if count('ResearchLab') < 3 else 4
    out, completes = set(), {}
    for i, c in enumerate(snapshot['candidates']):
        target = _fed_up_target(c['action'])
        if (target is None or target[1] != 'TradingStation' or kinds.get(target[0]) != 'Mine' or blocked(scores[i])
                or str(scores[i][1]).startswith('fed_ts_first')):
            continue
        coord = target[0]
        if many or _ts_onward_ore(state, player, coord, TS_ORE[c['action']['type']]) < need:
            if coord not in completes:
                completes[coord] = _ts_completes_federation(state, player, coord)
            if not completes[coord]:
                out.add(i)
    return _block_out(scores, out, 'ts_onward: a third trading station, or no ore for the research lab next round (IR01-03, SH3-04)')


# pi_after_lab (user decision trail E525-E527, 2026-12-04): 157 Firaks built the round-1 institute without a lab and first used
# its ability in round 3. The institute's ability takes a lab down, so without a lab it does nothing (BGGO1-S20: an institute
# without a lab is pointless; SH04-S39: lab first). Only that upgrade is blocked, in round 1, while no research lab and no academy
# stand; what is built instead is left to the usual comparison / PPO (user 2026-11-29, conflicts/weak-factions.md line 36).
def pi_after_lab_scores(env, snapshot, scores):
    state, actor = snapshot['state'], snapshot.get('player')
    if (not _guide.get('pi_after_lab') or actor is None or not isinstance(state.get('phase'), dict) or 'ActionPhase' not in state['phase']
            or state.get('round') != 1):
        return scores
    player = state['players'][actor]
    if player['faction'] != 'Firaks' or {'ResearchLab', 'Academy'} & set(_structure_kinds(player).values()):
        return scores
    out = {i for i, c in enumerate(snapshot['candidates'])
           if c['action'].get('type') == 'Upgrade' and (_fed_up_target(c['action']) or (None, None))[1] == 'PlanetaryInstitute'}
    return _block_out(scores, out, 'pi_after_lab: no institute in round 1 before the research lab (BGGO1-S20, SH04-S39)')


def fed_seed_slot(snapshot, scores, goals):
    """Put that move in front of search's goals list (in place), as target_mine_slot does; behind a target mine, and not at all
    when it is the current choice or a legal federation holds the place. Order only: the rollout judges."""
    from four_factions.preparation import Goal, best_index
    index = fed_seed_index(snapshot, scores)
    if index is None or index == best_index(scores, range(len(scores))):
        return
    first = goals[0].first if goals else None
    if first is not None and snapshot['candidates'][first]['action'].get('type') == 'FormFederation':
        return
    goals.insert(int(bool(goals) and goals[0].name.startswith('target-mine@')),
                 Goal(f"fed-seed@{snapshot['candidates'][index]['action']['coord']}", 'root', first=index))


def firaks_twilight_slot(snapshot, scores, goals):
    """E527-E528 (SH04-S38, MJ01-21: the Twilight lab action, 3 power + 2 ore, fits the Firaks downgrade cycle): in round 1,
    before a research lab or academy, a Firaks with a trading station gets entering Twilight in front of search's goals, so that
    it takes one of the four comparisons. Order only: the rollout judges."""
    from current_actions.conservation import blocked
    from four_factions.preparation import Goal, best_index
    state, actor = snapshot['state'], snapshot.get('player')
    if (not _guide.get('firaks_twilight') or actor is None or not isinstance(state.get('phase'), dict)
            or 'ActionPhase' not in state['phase'] or state.get('round') != 1):
        return
    player = state['players'][actor]
    kinds = set(_structure_kinds(player).values())
    if player['faction'] != 'Firaks' or {'ResearchLab', 'Academy'} & kinds or 'TradingStation' not in kinds:
        return
    index = next((i for i, c in enumerate(snapshot['candidates'])
                  if c['action'] == {'type': 'ExploreSpaceship', 'ship': 'Twilight'} and not blocked(scores[i])), None)
    if index is None or index == best_index(scores, range(len(scores))):
        return
    goals.insert(0, Goal('firaks-twilight', 'root', first=index))


# credit_paths (E484-E485, research/strategy/resource-shortage-design.md; user 2026-12-03 「확장 들어오고 나서 돈을 대체할 수단이
# 많아지긴 했지. 3파워 1/2광산 건설행동들」): Rebellion 3 power + 1 ore -> trading station (MJ01-05), Twilight 3 power + 2 ore ->
# research lab (MJ01-07) build without credits.  When credits are short such a move outside our federations is compared, with the
# 7-credit power action beside it.  Order and prices stay: the rollout judges.
CREDIT_PATHS = {'RebellionFreeTradingStation': 'TradingStation', 'TwilightFreeResearchLab': 'ResearchLab'}


def _credits_short_now(player, candidates, action):
    """Does the normal upgrade of the same building fail for credits (stock only, no income)?  A trading station costs 3
    credits beside an opponent and 6 alone; with the ore there, 3-5 credits and no such upgrade offered it is the 6."""
    target, coord = CREDIT_PATHS[action['type']], str(action['coord'])
    if any(_fed_up_target(c['action']) == (coord, target) and c['action'].get('type') == 'Upgrade' for c in candidates):
        return False
    _, _, ore, credits = UPGRADE_COST[target]
    res = player['resources']
    return res['credits'] < credits or (target == 'TradingStation' and res['credits'] < 6 and res['ore'] >= ore)


def _credits_short_next(state, player):
    """balance_scores' own test on the holdings now: next round's credits (stock + income) below next round's ore."""
    from four_factions.value import production
    if state['round'] >= 6:
        return False
    income, res = production(state, player, include_booster=False), player['resources']
    return res['credits']+income[1] < res['ore']+income[0]


def credit_paths_index(snapshot, scores):
    """(ship, seven): the best ranked unblocked ship build outside our federations while credits are short - for that building
    now, or for the next round - and the unblocked 7-credit power action beside it (None: not offered, or a BALANCE_SKIP
    faction). (None, None) when no such ship build is offered."""
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not isinstance(state.get('phase'), dict) or 'ActionPhase' not in state['phase']:
        return None, None
    player, candidates = state['players'][actor], snapshot['candidates']
    federated = {str(h) for h in player.get('federated_hexes') or []}
    ships = [i for i, c in enumerate(candidates) if not blocked(scores[i]) and isinstance(c['action'], dict)
             and c['action'].get('type') in CREDIT_PATHS and str(c['action']['coord']) not in federated]
    if not ships:
        return None, None
    if not _credits_short_next(state, player):
        ships = [i for i in ships if _credits_short_now(player, candidates, candidates[i]['action'])]
        if not ships:
            return None, None
    seven = None
    if 'credits' not in _balance_skip(player):
        seven = next((i for i, c in enumerate(candidates) if not blocked(scores[i]) and isinstance(c['action'], dict)
                      and c['action'].get('type') == 'PowerAction' and c['action'].get('id') == BALANCE_POWER['credits']), None)
    return max(ships, key=lambda i: (scores[i][0], -i)), seven


_credit_root = [None]       # candidate index that leads search's roots list this decision (install_task_dedup)


def credit_paths_slot(snapshot, scores, goals):
    """Comparison places of the two moves: the ship build in front of search's goals list (place 2), the 7-credit action in
    front of the roots (place 3). The current choice (place 1) needs none. A legal federation, target-mine or fed-seed keeps
    place 2; the ship build then leads the roots and the 7-credit action gets no place of its own."""
    from four_factions.preparation import Goal, best_index
    ship, seven = credit_paths_index(snapshot, scores)
    if ship is None:
        return
    current = best_index(scores, range(len(scores)))
    if seven != current:
        _credit_root[0] = seven
    if ship == current:
        return
    first = goals[0].first if goals else None
    if first == ship:
        return
    if first is not None and (snapshot['candidates'][first]['action'].get('type') == 'FormFederation'
                              or goals[0].name.startswith(('target-mine@', 'fed-seed@'))):
        _credit_root[0] = ship
        return
    goals.insert(0, Goal(f"credit-path@{snapshot['candidates'][ship]['action']['coord']}", 'root', first=ship))


# pass_alt (user 2026-12-03 「패스는 왜 고민을 많이 하지?」, E501): in lab 155 8 of 24 passes were chosen although all four comparisons
# started with a pass (the same one again, or another booster) and another move was open, e.g. round 5 with 13-14 ore left.
# Then the best move that is neither a pass nor a conversion takes the roots' first place. Order only: the rollout still decides.
PASS_ALT_HELD = 1000        # the holds (gaia_asteroid_hold …) push a move this far below every other one: not brought back here
PASS_ALT_FUNDING = frozenset({'FreeAction', 'PowerAction', 'AcademyQicAction', 'TechTileSpecialAction'})   # preparation.select_goal
_pass_alt = [None]          # (snapshot, scores, goals, pairs) of the search being built, for the roots list that follows


def pass_alt_roots(roots, snapshot, scores, goals, paired):
    """search's roots list with the best other move in front when every comparison of the budget starts with a pass. A plan that
    cannot start now starts with the current choice unless select_goal finds it a funding move by trial: while a move of those
    types is open its first move is not known here, and nothing changes (debate 1/1). Nor in round 1, where the opening plans
    choose their own first move."""
    from current_actions.conservation import blocked
    import budget_teacher
    import four_factions.preparation as p
    actions = [c['action'] for c in snapshot['candidates']]
    state, actor = snapshot['state'], snapshot.get('player')
    current = p.best_index(scores, range(len(scores)))
    if (actor is None or not isinstance(state.get('phase'), dict) or 'ActionPhase' not in state['phase'] or not roots
            or (state.get('round') or 0) <= 1 or actions[current]['type'] != 'Pass' or actions[roots[0].first]['type'] != 'Pass'):
        return roots
    funding = next((i for i, a in enumerate(actions) if a['type'] in PASS_ALT_FUNDING and not blocked(scores[i])), None)

    def first(goal):        # the candidate it starts with; a funding move stands for "not known"
        if goal.first is not None:
            return goal.first
        if p.achieved(snapshot, actor, goal) or not p.viable(snapshot, actor, goal):
            return current
        wanted = p.predicate_for(snapshot, goal)
        direct = p.best_index(scores, [i for i, a in enumerate(actions) if wanted(a)])
        if direct is not None:
            return direct
        return current if funding is None or goal.family in ('current', 'root') else funding
    order =[items[i] for i in range(max(len(goals), len(roots), len(paired))) for items in (goals, roots, paired) if i < len(items)]
    if any(actions[first(goal)]['type'] != 'Pass' for goal in order[:(budget_teacher._installed or 4)-1]):
        return roots
    others = [g for g in roots if actions[g.first]['type'] not in ('Pass', 'FreeAction') and not blocked(scores[g.first])
              and scores[g.first][0] > scores[current][0]-PASS_ALT_HELD]
    if not others:
        return roots
    best = max(others, key=lambda g: (scores[g.first][0], -g.first))
    return [best] + [g for g in roots if g is not best]


# form_tokens (user 2026-12-03 「가이아 포밍은 내 파워 토큰을 다 쓰면서 하는게 아니야. 최소 2 3개는 남겨야지」 · 「아니면 즉시
# 포밍을 하던지」, E474): a formation that moves tokens to the Gaia area leaves at least FORM_TOKENS_LEFT in the bowls. Instant
# formations (booster, TF Mars) move none and are free of it. 154: 4 of 8 left 0 or 1.
# Round 6 (user 2026-12-03 「6라운드는 가이아 포밍 하지마. 광산도 못짓는데」): a formation started then never completes (the
# Gaia phase runs only when a new round starts), so no mine follows; every token formation is blocked, however many tokens remain.
# On in ..._byfaction_guide and everything above it since E477.
FORM_TOKENS_LEFT = 2
FORM_TOKENS_COST = (0, 6, 6, 4, 3, 3)       # by Gaia track level (rulebook p.11; engine GAIA_POWER_COST)
FORM_TOKENS_TYPES = frozenset({'GaiaFormation', 'RoundBoosterRangeGaiaFormation', 'TwilightRangeGaiaFormation',
                               'GleensGaiaFormation'})


def form_tokens_scores(env, snapshot, scores):
    state, actor = snapshot['state'], snapshot.get('player')
    if not _guide.get('form_tokens') or actor is None:
        return scores
    out = {i for i, c in enumerate(snapshot['candidates'])
           if isinstance(c['action'], dict) and c['action'].get('type') in FORM_TOKENS_TYPES}
    if not out:
        return scores
    if (state.get('round') or 0) >= 6:
        return _block_out(scores, out, 'form_tokens: a formation started in round 6 never completes (user 2026-12-03)')
    player = state['players'][actor]
    power = player['resources']['power']
    tokens = sum(power.get(k) or 0 for k in ('bowl1', 'bowl2', 'bowl3'))
    tokens += power.get('brainstone') in ('Area1', 'Area2', 'Area3')        # moves as one token
    if tokens-FORM_TOKENS_COST[player['research_tracks']['gaia']] >= FORM_TOKENS_LEFT:
        return scores
    return _block_out(scores, out, 'form_tokens: the formation leaves fewer than 2 power tokens (user 2026-12-03)')


# fed_ts_first (E466–E468, research/strategy/federation-mix-design.md rule A; B2-05 "a federation with many mines is
# usually not declared", B2-06 "mine → trading station is the most efficient way to add power", SH03-S22 "no such upgrade
# inside a finished federation"): 154 BalTaks round 4 declared academy + 3 mines with 4 satellites holding 3 ore 10
# credits; one mine → trading station first makes academy + trading station + 1 mine with 2 satellites and leaves a mine
# outside.  While such an upgrade is open the declaration and Pass are blocked and the upgrade leads.
FED_TS_FIRST_EXCEPT = frozenset({'Ivits'})          # one growing federation


_fed_ts_memo = {}       # digest of the whole state -> (coord, type) of the upgrade or None


def _fed_shapes(snapshot):
    """{index: (buildings, satellites, mines)} of the federations offered."""
    kinds = _structure_kinds(snapshot['state']['players'][snapshot['player']])
    return {i: (len(c['action']['hexes']), len(c['action'].get('satellite_hexes') or ()),
                sum(kinds.get(str(h)) == 'Mine' for h in c['action']['hexes']))
            for i, c in enumerate(snapshot['candidates']) if c['action'].get('type') == 'FormFederation'}


def _after_upgrade(env, snapshot, index, satellites):
    """Snapshot of the same turn with upgrade `index` done (its board hex and our player taken from the engine's fork):
    what we could declare on our next turn when nobody interferes. The engine lists federations with at most `satellites`
    satellites only (that many tokens; 154 Firaks round 5 took 3 s with all of them); the returned state has the real power."""
    from gaia_rl import Environment
    state, actor = snapshot['state'], snapshot['player']
    coord = str(snapshot['candidates'][index]['action']['coord'])
    after = json.loads(env.fork(snapshot['decision_id'], index).snapshot_json())['state']
    player = after['players'][actor]
    power = player['resources']['power']
    tokens = min(satellites, power['bowl1'] + power['bowl2'] + power['bowl3'])
    few = {**power, 'bowl1': tokens, 'bowl2': 0, 'bowl3': 0}
    players = list(state['players'])
    players[actor] = {**player, 'resources': {**player['resources'], 'power': few}}
    hexes = {**state['board']['hexes'], coord: after['board']['hexes'][coord]}
    again = {**state, 'players': players, 'board': {**state['board'], 'hexes': hexes}}
    sub = json.loads(Environment.from_state_json(json.dumps(again), 2000).snapshot_json())
    sub['state']['players'][actor]['resources']['power'] = power
    return sub


# fed_ts_two (user 2026-12-03 「가끔 연방 2개 나올 자리를 하나씩밖에 못짓는 경우도 있는데」, E496, E517): when one trading station frees nothing,
# two are tried, both payable now (4 ore): they must free two buildings, or leave buildings for a second federation (at most
# FED_SITE_SATELLITES satellites each, the measure of E496). Not in round 6: two turns before the declaration.
def _fed_ts_two(once, members, satellites, buildings, better_feds):
    """Best (buildings, satellites, mines, -credits, (coord, type) of the first upgrade), or None; `once` = {name: snapshot after it}."""
    from gaia_rl import Environment
    best, done = None, set()
    for name, sub in once.items():
        actor = sub['player']
        if sub['state']['players'][actor]['resources']['ore'] < TS_ORE['Upgrade']:
            continue
        env = Environment.from_state_json(json.dumps(sub['state']), 2000)       # the real power again
        snap = json.loads(env.snapshot_json())
        kinds = _structure_kinds(snap['state']['players'][actor])
        for i, c in enumerate(snap['candidates']):
            target = _fed_up_target(c['action'])
            if (c['action'].get('type') != 'Upgrade' or target is None or target[1] != 'TradingStation' or target[0] not in members
                    or kinds.get(target[0]) != 'Mine' or (frozenset((name[0], target[0])), name[1]) in done):
                continue
            done.add((frozenset((name[0], target[0])), name[1]))
            after = _after_upgrade(env, snap, i, satellites)
            if after.get('player') != actor:
                continue
            player = after['state']['players'][actor]
            better = better_feds(after)
            if better and min(better)[0] > buildings-2 and not _two_federations(after['state'], player):
                continue
            if better:
                key = (*min(better), -player['resources']['credits'], name)
                if best is None or key < best:
                    best = key
    return best


# fed_ts_spare (user 2026-12-04 「추천 대로 해봐」, E523-E524): 157 Firaks round 4 joined its institute to a trading station far away with 6
# satellites; a trading station first made a federation of as many buildings with 2, and the far one stayed outside for the next. The
# rule above asks for fewer buildings and did not see it. With the switch as many buildings will do when the satellites get fewer and the
# buildings outside hold more of the next federation's power (joined with at most FED_SITE_SATELLITES, as fed_site). Rounds 1-5.
FED_SPARE_MOST = 20         # building sets looked at per position, fewest satellites first


def _fed_spare_power(state, player, hexes, satellites):
    """Power (up to the threshold) the next federation can hold once this one stands; what touches it can never be in another."""
    federated = {str(h) for h in (*(player.get('federated_hexes') or ()), *hexes, *satellites)}
    closed = federated | {str(n) for h in federated for n in _hex_neighbors(h)}
    power = {str(s['hex']): _fed_power(player, s, state) for s in _fed_buildings(state, player)
             if _structure_power(s) and str(s['hex']) not in closed}
    return _fed_next(state, {**player, 'federated_hexes': sorted(federated)}, power, FED_SITE_SATELLITES, 1)[0] if power else 0


def _fed_ts_spare(snapshot, live, once, buildings, satellites):
    """Best (-power held outside, satellites, -credits, (coord, type) of the upgrade), or None; `live` = the federations open now."""
    actor = snapshot['player']
    if _federations_formed(snapshot['state']['players'][actor])+1 >= FED_PROGRESS_GOAL:
        return None

    def most(snap, indices):
        """(power held outside, -satellites) of the best of these federations."""
        sets = {}
        for i in indices:
            a = snap['candidates'][i]['action']
            key = frozenset(map(str, a['hexes']))
            if key not in sets or len(a['satellite_hexes']) < len(sets[key]):
                sets[key] = a['satellite_hexes']
        few = sorted(sets.items(), key=lambda x: (len(x[1]), sorted(x[0])))[:FED_SPARE_MOST]
        return max(((_fed_spare_power(snap['state'], snap['state']['players'][actor], h, s), -len(s)) for h, s in few), default=None)
    best, held = None, None
    for name, sub in once.items():
        shapes = _fed_shapes(sub)
        out = _menu_fed_out(snapshot['state'], sub['state']['players'][actor], sub['candidates']) if shapes else ()
        fits = [i for i, f in shapes.items() if i not in out and f[0] <= buildings and f[1] < satellites]
        if not fits:
            continue
        if held is None:
            held = most(snapshot, [i for i, f in live.items() if f[0] == buildings])[0]
        power, less = most(sub, fits)
        if power > held:
            key = (-power, -less, -sub['state']['players'][actor]['resources']['credits'], name)
            if best is None or key < best:
                best = key
    return best


def _two_federations(state, player):
    """Whether the buildings outside our federations hold two more within FED_SITE_SATELLITES satellites each."""
    federated = {str(h) for h in player.get('federated_hexes') or ()}
    power = {str(s['hex']): _fed_power(player, s, state) for s in _fed_buildings(state, player)
             if _structure_power(s) and str(s['hex']) not in federated}
    need = 2*_fed_threshold(player)
    return _federations_formed(player)+2 <= FED_PROGRESS_GOAL and sum(power.values()) >= need \
        and _fed_next(state, player, power, FED_SITE_SATELLITES, 2)[0] >= need


def fed_ts_first_index(env, snapshot, scores):
    """Index of the live mine → trading station upgrade, on a mine of the best federation open now (fewest buildings, then
    satellites), after which a federation of fewer buildings and fewer mines without more satellites can be declared;
    None when there is none."""
    from current_actions.conservation import blocked
    state, actor = snapshot['state'], snapshot.get('player')
    if (not _guide.get('fed_ts_first') or env is None or actor is None or not isinstance(state.get('phase'), dict)
            or 'ActionPhase' not in state['phase'] or state['players'][actor]['faction'] in FED_TS_FIRST_EXCEPT):
        return None
    now = {i: shape for i, shape in _fed_shapes(snapshot).items() if not blocked(scores[i])}
    if not now:
        return None
    least = min(now.values())
    buildings, satellites, mines = least
    members = {str(h) for i, shape in now.items() if shape == least for h in snapshot['candidates'][i]['action']['hexes']}
    player = state['players'][actor]
    kinds = _structure_kinds(player)
    upgrades = {}
    for i, c in enumerate(snapshot['candidates']):
        target = _fed_up_target(c['action'])
        if (not blocked(scores[i]) and target is not None and target[1] == 'TradingStation' and target[0] in members
                and kinds.get(target[0]) == 'Mine'):
            upgrades[target[0], c['action']['type']] = i
    if not upgrades or not mines:
        return None
    # The whole state, opponents and board included: they decide which links and tokens are open (debate 1/1).
    memo = hashlib.sha1(json.dumps([actor, least, sorted(upgrades), bool(_guide.get('fed_ts_two')), bool(_guide.get('fed_ts_spare')), state],
                                   sort_keys=True, default=str).encode()).digest()
    if memo in _fed_ts_memo:
        return upgrades.get(_fed_ts_memo[memo])

    def better_feds(sub):
        better = {j: f for j, f in _fed_shapes(sub).items() if f[0] < buildings and f[1] <= satellites and f[2] < mines}
        if better:
            # Menu filters only: not more satellites than a federation that passed fed_tokens leaves enough tokens too.
            out = _menu_fed_out(state, sub['state']['players'][actor], sub['candidates'])
            better = [f for j, f in better.items() if j not in out]
        return better
    best, once = None, {}
    for name, i in upgrades.items():
        sub = _after_upgrade(env, snapshot, i, satellites)
        if sub.get('player') != actor:
            continue
        once[name] = sub
        better = better_feds(sub)
        if better:
            credits = sub['state']['players'][actor]['resources']['credits']
            key = (*min(better), -credits, name)
            if best is None or key < best:
                best = key
    if best is None and _guide.get('fed_ts_two') and (state.get('round') or 0) < FED_TOKENS_LAST_ROUND:
        best = _fed_ts_two(once, members, satellites, buildings, better_feds)
    if best is None and _guide.get('fed_ts_spare') and (state.get('round') or 0) < FED_TOKENS_LAST_ROUND:
        best = _fed_ts_spare(snapshot, now, once, buildings, satellites)
    if len(_fed_ts_memo) > 5000:
        _fed_ts_memo.clear()
    _fed_ts_memo[memo] = None if best is None else best[-1]
    return None if best is None else upgrades[best[-1]]


def fed_ts_first_scores(env, snapshot, scores):
    index = fed_ts_first_index(env, snapshot, scores)
    if index is None:
        return scores
    from current_actions.conservation import blocked
    why = 'fed_ts_first: trading station before the federation (fewer mines tied up)'
    out = {i for i, c in enumerate(snapshot['candidates']) if c['action'].get('type') in ('FormFederation', 'Pass')}
    lifted = list(_block_out(scores, out, why))
    top = max(s[0] for s in lifted if not blocked(s))
    lifted[index] = (max(top, lifted[index][0]) + 0.001, why, *lifted[index][2:])
    if len(_fed_scores.get(id(snapshot)) or ()) == len(lifted):     # federation-N / flip-N goals read these (prune_scores)
        _fed_scores[id(snapshot)] = [lifted[i] if i in out else s for i, s in enumerate(_fed_scores[id(snapshot)])]
    return lifted


# fed_queue (E534-E535, tools/fed_queue.py): the first federation as a queue "mines / trading stations, then the declaration".  It
# takes one comparison; once it won, it is kept in the memory ('_fed_queue') and every other move is blocked until the
# declaration.  It is dropped when one of its steps cannot be played any more, when a ban stops the next step, or when the round ends.
FED_QUEUE_WHY = 'fed_queue: the moves up to the declaration are fixed (E535)'


def _fed_queue_rank():
    """The whole ranking without parallel_search's cached root."""
    import four_factions.preparation as p
    rank = p.Policies.rank
    return rank.__wrapped__ if getattr(rank, '_parallel', False) else rank


def _fed_queue_allowed(env, snapshot):
    """Indices the teacher's bans leave in a position we only imagine (empty memory)."""
    from current_actions.conservation import blocked
    from four_factions.preparation import Policies, PolicyCache
    kept = dict(_fed_scores)        # ranking replaces the root's entry, which the federation / flip goals read
    try:
        scores = _fed_queue_rank()(Policies({}, cache=PolicyCache(), shared_factions=True), env, snapshot)
    finally:
        _fed_scores.clear()
        _fed_scores.update(kept)
    return {i for i, s in enumerate(scores) if not blocked(s)}


def fed_queue_slot(snapshot, scores, goals):
    """Put the best queue in front of search's goals (in place), so that it takes one of the four comparisons. The rollout judges."""
    import fed_queue
    from current_actions.conservation import blocked
    if not fed_queue.action_phase(snapshot):
        return
    live = {i for i, s in enumerate(scores) if not blocked(s)}
    steps = fed_queue.find(snapshot, live, _fed_queue_allowed)
    if not steps:
        return
    first = max((i for i in live if fed_queue.matches(steps[0], snapshot['candidates'][i]['action'])),
                key=lambda i: (scores[i][0], -i), default=None)
    if first is None and fed_queue.wide():      # the first step needs a conversion
        from gaia_rl import Environment
        env = Environment.from_state_json(json.dumps(snapshot['state']), 2000)
        first = next(iter(fed_queue.needed(env, json.loads(env.snapshot_json()), steps[0], live)), None)
    if first is not None:
        goals.insert(0, fed_queue.as_goal(snapshot['state'], steps, first))


def fed_queue_hold(env, snapshot, scores, memory):
    """Every candidate but the queue's next step blocked while a queue is kept and all its steps left can be played."""
    import fed_queue
    from current_actions.conservation import blocked
    from four_factions.preparation import goal_from_dict
    saved = ((memory or {}).get('_fed_queue') or {}).get(str(snapshot.get('player')))
    if not saved or not fed_queue.action_phase(snapshot):
        return scores
    if _guide.get('big_first'):     # before the queue leaves one move, as in round_queue_hold
        scores = big_first_hold(env, snapshot, scores, memory)
    scores = keep_token_scores(env, snapshot, scores)
    scores = _owner_ban_scores(env, snapshot, scores)
    now = {i for i in fed_queue.open_now(env, snapshot, goal_from_dict(saved)) if not blocked(scores[i])}
    if not now:
        return scores
    return _block_out(scores, {i for i in range(len(scores)) if i not in now}, FED_QUEUE_WHY)


def install_fed_queue():
    """Policies.rank: fed_queue_hold (inside rollouts only since E613: the root memory '_fed_queue' was never kept with round_queue).
    rollout: a queue's own comparison is played as if it were kept."""
    import four_factions.preparation as p
    from dataclasses import asdict
    import fed_queue
    _guide['fed_queue'] = True
    fed_queue._memo.clear()
    inner_rank = p.Policies.rank
    if not getattr(inner_rank, '_fed_queue', False):
        def rank(self, env, snapshot):
            return fed_queue_hold(env, snapshot, inner_rank(self, env, snapshot), self.memory)
        _wrapper_flags(rank, inner_rank, '_fed_queue')
        rank.__wrapped__ = getattr(inner_rank, '__wrapped__', inner_rank)
        p.Policies.rank = rank
    inner_rollout = p.rollout
    if not getattr(inner_rollout, '_fed_queue', False):
        def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            if goal.name == fed_queue.NAME:
                policies = policies.clone()
                policies.memory['_fed_queue'] = {**(policies.memory.get('_fed_queue') or {}), str(snapshot['player']): asdict(goal)}
            return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        _wrapper_flags(rollout, inner_rollout, '_fed_queue')
        rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
        p.rollout = rollout


# fed_round_keep switch removed in E601 (user 2026-12-06 「연방 큐 없애고 라운드 큐 안에 편입 안되나?」): with round_queue installed, a won
# first-federation queue is always kept by round_queue alone.  fed_queue still makes the first-federation candidate and plays its steps to the
# declaration inside the comparisons (install_fed_queue's rollout), and round_queue's better-federation break still uses fed_queue.find.
# E613: the root-level keep (observe) was removed; '_fed_queue' now lives only inside a fed-queue rollout's cloned memory.


# big_first (E540-E541, tools/big_first.py): Itars build the institute or the knowledge academy in round 1 while one can be paid;
# Nevlas the institute (E555).
BIG_FIRST_WHY = 'big_first: after this the institute (Itars: or the academy) cannot be paid in round 1 any more (E541, E555)'
PI_NOW_WHY = 'pi_now: Nevlas build the institute at once while the 2-ore power action is open (B8-03, E571)'
_big_root = [None]      # the goal that takes the first root's comparison of the search being built


def big_first_hold(env, snapshot, scores, memory):
    import big_first
    from current_actions.conservation import blocked
    if not big_first.applies(snapshot):
        return scores
    targets = big_first.open_targets(snapshot, ((memory or {}).get(big_first.KEY) or {}).get(str(snapshot['player'])))
    if not targets:
        return scores
    live = [i for i, s in enumerate(scores) if not blocked(s)]
    now = big_first.institute_now(snapshot, live) if _guide.get('pi_now') else ()
    if now:
        switch_hit('pi_now', snapshot)
        return _block_out(scores, set(range(len(scores)))-now, PI_NOW_WHY)
    return _block_out(scores, big_first.breaking(env, snapshot, live, targets), BIG_FIRST_WHY)


def big_first_slot(snapshot, scores, goals):
    """One comparison for each building that can be paid: the first in front of search's goals, the second returned for the roots."""
    import big_first
    from current_actions.conservation import blocked
    from four_factions.preparation import Goal
    from gaia_rl import Environment
    if not big_first.applies(snapshot):
        return None
    found, env = [], Environment.from_state_json(json.dumps(snapshot['state']), 2000)
    here = json.loads(env.snapshot_json())
    if [c['action'] for c in here['candidates']] != [c['action'] for c in snapshot['candidates']]:
        return None
    live = [i for i, s in enumerate(scores) if not blocked(s)]
    for target in big_first.open_targets(snapshot):
        out = big_first.breaking(env, here, live, (target,))
        first = big_first.first_move(snapshot, scores, [i for i in live if i not in out], target)
        if first is not None:
            found.append(Goal(big_first.NAME+target, 'root', target=target, first=first))
    if found:
        goals.insert(0, found[0])
    return found[1] if len(found) > 1 else None


def install_big_first():
    """Policies.rank: big_first_hold (root and rollouts). rollout: a building's own comparison is held to that building."""
    import four_factions.preparation as p
    import big_first
    _guide['big_first'] = True
    inner_rank = p.Policies.rank
    if not getattr(inner_rank, '_big_first', False):
        def rank(self, env, snapshot):
            return big_first_hold(env, snapshot, inner_rank(self, env, snapshot), self.memory)
        _wrapper_flags(rank, inner_rank, '_big_first')
        rank.__wrapped__ = getattr(inner_rank, '__wrapped__', inner_rank)
        p.Policies.rank = rank
    inner_rollout = p.rollout
    if not getattr(inner_rollout, '_big_first', False):
        def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            if goal.name.startswith(big_first.NAME):
                policies = policies.clone()
                policies.memory[big_first.KEY] = {str(snapshot['player']): goal.target}
            return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        _wrapper_flags(rollout, inner_rollout, '_big_first')
        rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
        p.rollout = rollout


# round_queue (E536-E537, tools/round_queue.py): the moves of the plan that was chosen are played to the end of the round without new
# comparisons, until one of them cannot be played, a federation not among them opens, a better first-federation queue comes into view
# (E538), or only the pass is left.
ROUND_QUEUE_WHY = 'round_queue: the moves of this round are fixed (E537)'


def _owner_ban_scores(env, snapshot, scores):
    """owner_bans.fed_sat5 before a queue leaves one move (184 Xenos R3: a 10-satellite first federation was the round queue's fixed move)."""
    import owner_bans
    if _guide.get('artifact_refill'):        # E719: a queued artifact is stopped like any other move
        scores = owner_bans.artifact_refill_scores(env, snapshot, scores)
    if _guide.get('fed_sat5'):
        scores = owner_bans.fed_sat5_scores(env, snapshot, scores)
    if _guide.get('burn_floor'):             # E725
        scores = owner_bans.burn_floor_scores(env, snapshot, scores)
    if _guide.get('ship_qic'):               # E766: a queued R1 ship entry cannot force 2+ QIC
        scores = owner_bans.ship_qic_scores(env, snapshot, scores)
    if _guide.get('nevlas_pi_knowledge'):    # E777
        scores = owner_bans.nevlas_pi_knowledge_scores(env, snapshot, scores)
    if _guide.get('fed_by_r3'):              # E720: after the cap, so only capped federations force the queue
        scores = owner_bans.fed_by_r3_scores(env, snapshot, scores)
    if _guide.get('hh_pi_r4'):               # E725
        scores = owner_bans.hh_pi_r4_scores(env, snapshot, scores)
    if _guide.get('fed_token_e871'):         # E880: before the queue leaves one move, so a queued federation token is judged and its hit recorded at the root (205)
        scores = owner_bans.fed_token_e871_scores(env, snapshot, scores)
    return scores


RS_QUEUE_FREE_LAST_ROUND = 3


def _queue_mine(action):
    """A mine move as owner_bans._range_site_banned counts it."""
    kind = action.get('type') or ''
    return kind != 'FormFederation' and (kind in TARGET_MINE_TYPES or (kind == 'PowerAction' and action.get('coord') is not None))


def _rs_queue_free(snapshot, saved, live):
    """rs_queue_free (E909, lab 220c): rounds 1-3, the kept queue has no mine and every mine the inner bans leave needs range QIC off a
    federation-plan site (owner_bans range_site) -> the queue is dropped and range_site steps aside on this root decision.  220c: queue
    kept + range_site off opened 0/33 such decisions, both off 24/33.  True when it acts."""
    import owner_bans
    state, actor = snapshot['state'], snapshot.get('player')
    if actor is None or not _guide.get('range_site') or (state.get('round') or 0) > RS_QUEUE_FREE_LAST_ROUND:
        return False
    if any(_queue_mine(a) for a in saved['todo']):
        return False
    mines = {i for i in live if _queue_mine(snapshot['candidates'][i]['action'])}
    if not mines or not mines <= owner_bans._range_site_banned(owner_bans._tp(), state, actor, snapshot):
        return False
    owner_bans.range_site_free(snapshot)
    switch_hit('rs_queue_free', snapshot)
    return True


def round_queue_hold(env, snapshot, scores, memory):
    import round_queue
    from current_actions.conservation import blocked
    saved = ((memory or {}).get(round_queue.KEY) or {}).get(str(snapshot.get('player')))
    if not saved or not saved['todo']:
        return scores
    if _guide.get('big_first'):     # before the queue leaves one move: a ban cannot empty the menu afterwards
        scores = big_first_hold(env, snapshot, scores, memory)
    scores = keep_token_scores(env, snapshot, idle_credit_scores(env, snapshot, scores))
    scores = _owner_ban_scores(env, snapshot, scores)
    live = {i for i, s in enumerate(scores) if not blocked(s)}
    index = round_queue.next_index(env, snapshot, saved, live)
    if index is not None and _guide.get('fed_queue') and str(snapshot['player']) not in (memory.get('_fed_queue') or {}):
        import fed_queue
        if round_queue.better_federation(snapshot, saved, fed_queue.find(snapshot, live, _fed_queue_allowed)):
            index = None            # E538: fed_queue_slot puts this queue among the comparisons; its audit then makes it 'seen'
    if index is not None and _guide.get('rs_queue_free') and _rs_queue_free(snapshot, saved, live):
        index = None
    if index is None and round_queue.ours(snapshot):        # broken: the search that follows must not meet it again in a fork
        memory[round_queue.KEY][str(snapshot['player'])] = {**saved, 'todo': []}        # what was compared stays known
    return scores if index is None else _block_out(scores, {i for i in range(len(scores)) if i != index}, ROUND_QUEUE_WHY)


def round_queue_budget(snapshot, scores, budget):
    """budget_teacher hook: nothing to compare while the queue names the move (parallel_search starts no rollout below 2)."""
    from current_actions.conservation import blocked
    if not _guide.get('round_queue') or not scores:
        return budget
    live = [i for i, s in enumerate(scores) if not blocked(s)]
    return min(budget, 1) if len(live) == 1 else budget


def install_round_queue():
    """Policies.rank: round_queue_hold at the root. rollout: played without the kept queue (a plan is compared when the queue is thought
    over again). TimedPreparationTeacher.observe: keep the chosen plan's moves, take off the one played, drop the rest at the round's end."""
    import budget_teacher
    import four_factions.preparation as p
    import round_queue
    from four_factions.timed import TimedPreparationTeacher
    _guide['round_queue'] = True
    if round_queue_budget not in budget_teacher.budget_hooks:
        budget_teacher.budget_hooks.append(round_queue_budget)
    inner_rank = p.Policies.rank
    if not getattr(inner_rank, '_round_queue', False):
        def rank(self, env, snapshot):
            return round_queue_hold(env, snapshot, inner_rank(self, env, snapshot), self.memory)
        _wrapper_flags(rank, inner_rank, '_round_queue')
        rank.__wrapped__ = getattr(inner_rank, '__wrapped__', inner_rank)
        p.Policies.rank = rank
    inner_rollout = p.rollout
    if not getattr(inner_rollout, '_round_queue', False):
        def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            if round_queue.KEY in policies.memory:
                policies = policies.clone()
                policies.memory.pop(round_queue.KEY)
            return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
        _wrapper_flags(rollout, inner_rollout, '_round_queue')
        rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
        p.rollout = rollout
    inner_observe = TimedPreparationTeacher.observe
    if not getattr(inner_observe, '_round_queue', False):
        def observe(self, before, index, after):
            kept, actor = dict(self.memory.get(round_queue.KEY) or {}), before.get('player')
            if round_queue.ours(before):
                entry = round_queue.after_move(kept.pop(str(actor), None), getattr(self, 'last_audit', None), before, index)
                if entry:
                    kept[str(actor)] = entry
            kept = {k: v for k, v in kept.items() if v['round'] == after['state']['round']}
            if kept:
                self.memory[round_queue.KEY] = kept
            else:
                self.memory.pop(round_queue.KEY, None)
            return inner_observe(self, before, index, after)
        _wrapper_flags(observe, inner_observe, '_round_queue')
        TimedPreparationTeacher.observe = observe


# queue_order (E542-E543, tools/queue_order.py): the user's order of a round, put on every compared plan before the comparison.
QUEUE_ORDER_WHY = 'queue_order: this comparison plays its moves in the order of the rules (E543)'


def queue_order_root(snapshot, scores):
    import queue_order
    from current_actions.conservation import blocked
    return queue_order.power_start(snapshot, scores, [i for i, s in enumerate(scores) if not blocked(s)])


def queue_order_hold(snapshot, scores, memory):
    """Inside the second rollout only: the next move of the order, taken off the list as the rollout plays it."""
    import queue_order
    import round_queue
    from current_actions.conservation import blocked
    saved = (memory or {}).get(queue_order.KEY)
    if not saved or saved['player'] != snapshot.get('player') or not saved['todo'] or not round_queue.ours(snapshot):
        return scores
    index = round_queue._find(snapshot, saved['todo'][0])
    if index is None or blocked(scores[index]) or saved['round'] != snapshot['state'].get('round'):
        del memory[queue_order.KEY]
        return scores
    saved['todo'] = saved['todo'][1:]
    return _block_out(scores, {i for i in range(len(scores)) if i != index}, QUEUE_ORDER_WHY)


def install_queue_order():
    """rollout: played once, its moves of the round ordered, played again in that order when it changed; the second result has its own
    'first' (search keeps it in the audit, value_max plays it). Policies.rank: queue_order_hold."""
    import four_factions.preparation as p
    import queue_order
    import round_queue
    from current_actions.conservation import blocked
    _guide['queue_order'] = True
    inner_rank = p.Policies.rank
    if not getattr(inner_rank, '_queue_order', False):
        def rank(self, env, snapshot):
            return queue_order_hold(snapshot, inner_rank(self, env, snapshot), self.memory)
        _wrapper_flags(rank, inner_rank, '_queue_order')
        rank.__wrapped__ = getattr(inner_rank, '__wrapped__', inner_rank)
        p.Policies.rank = rank
    inner_rollout = p.rollout
    if not getattr(inner_rollout, '_queue_order', False):
        def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            plan = inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
            if not plan.get('complete') or not queue_order.applies(snapshot):
                return plan
            rnd, todo = snapshot['state']['round'], round_queue.moves(plan, snapshot['state']['round'])
            if not todo:
                return plan
            ranked = policies.clone()
            ranked.memory.pop(round_queue.KEY, None)
            live = {i for i, s in enumerate(ranked.rank(env, snapshot)) if not blocked(s)}
            ordered = queue_order.order(env, snapshot, todo, live)
            if ordered is None:
                return plan
            held = policies.clone()
            held.memory[queue_order.KEY] = {'player': snapshot['player'], 'round': rnd, 'todo': ordered[1:]}
            start = round_queue._find(snapshot, ordered[0])
            try:
                again = inner_rollout(env, snapshot, start, goal, held, deadline, *args, **kwargs)
            except (p.SearchExpired, ValueError):       # no time left, or the order ends in a position without a move
                return {**plan, 'order': 'not finished'}
            if not again.get('complete') or round_queue.moves(again, rnd)[:len(ordered)] != ordered:
                return {**plan, 'order': 'broken'}
            return {**again, 'first': start, 'order': 'changed', 'unordered_value': plan['value'], 'unordered_first': first}
        _wrapper_flags(rollout, inner_rollout, '_queue_order')
        rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
        p.rollout = rollout


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune(seed, **kwargs):
    """Teacher factory: ships_menu1_all_tier + the user's candidate-pruning tables (E362, one game)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier(seed, **kwargs)
    _guide['prune'] = True
    _wrap_rank('_prune', prune_scores)
    _guide['power_first'] = True
    _wrap_rank('_power_first', power_first_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan(seed, **kwargs):
    """Teacher factory: ..._tier_prune + fed_plan (user 2026-11-27: federation planned from adjacent power 3, sets
    of 7 power with at most two two-power buildings; see fed_plan_goals). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune(seed, **kwargs)
    _guide['fed_plan'] = True
    install_eclipse_colony()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance(seed, **kwargs):
    """Teacher factory: ..._prune_fedplan + balance (user 2026-11-28, E380: next-round credit:ore ratio, power action 7 credits / 2 ore early). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan(seed, **kwargs)
    _guide['balance'] = True
    _wrap_rank('_balance', balance_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine(seed, **kwargs):
    """Teacher factory: ..._fedplan_balance + formed_mine (user 2026-11-28, BalTaks builds the mine on its own formed
    Gaia planet before passing; known-bad 30). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance(seed, **kwargs)
    _guide['formed_mine'] = True
    _wrap_rank('_formed_mine', formed_mine_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav(seed, **kwargs):
    """Teacher factory: ..._formedmine + fed_absorb (_coming_mines) + fed_prep (_fed_prep_order) + nav_good
    (_opened_colonies / _opened_ships) — user 2026-11-28 「ㄱ ㄴ는 하고 ㄷ은 딱 사거리가 맞는 좋은 행성 + 함선만 계산해」,
    known-bad 34–37, E383. Not in the base stack. + fed_group2 (user 2026-11-28, distance-2 groups from power 4)."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine(seed, **kwargs)
    _guide.update({'fed_absorb': True, 'fed_prep': True, 'nav_good': True, 'good_by_cost': True, 'fed_group2': True})
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad(seed, **kwargs):
    """Teacher factory: ..._formedmine_fednav + cut_bad (user 2026-11-30 「그대로 빼자」): LF02 C-grade advanced tiles
    and the unlimited-range mine federation token are dropped from the candidates (prune_indices; research/strategy/
    lf01-lf02-value-table.md §2, §4). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav(seed, **kwargs)
    _guide['cut_bad'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread(seed, **kwargs):
    """Teacher factory: ..._formedmine_fednav_cutbad + fed_spread (user 2026-11-30 「한번 연방 지으면 최대한 바로 인접한
    건물 짓지 말고, 파워가 늘어나는 업그레이드도 하지 말아야」): a mine next to our federation and an upgrade of a federated
    building are dropped while another choice remains (prune_indices; rulebook p.14). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad(seed, **kwargs)
    _guide['fed_spread'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3(seed, **kwargs):
    """Teacher factory: gather3 removed E613: dead once fed_next is on (kept so existing factory names resolve)."""
    return guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread(seed, **kwargs)


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2(seed, **kwargs):
    """Teacher factory: ..._fedspread_gather3 + fed_progress3 weight 2 (user 2026-12-01 「2 ㄱㄱ」): federation progress
    toward three federations, per directly adjacent component up to the threshold, power-4 tile and Xenos institute
    (_federation_progress3). Not in the base stack. E847 (owner 2026-12-20): weight 1, FED_PROGRESS_CHARGES 14."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3(seed, **kwargs)
    _guide['fed_progress3'] = 1.0
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst(seed, **kwargs):
    """Teacher factory: ..._gather3_fedprog2 + fed_first_slot (user 2026-12-01): before our first federation a legal
    federation takes menu slot 1 (plan_menu_goals). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2(seed, **kwargs)
    _guide['fed_first_slot'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(seed, **kwargs):
    """Teacher factory: ..._fedprog2_fedfirst + fed_tokens (user 2026-12-01, cycle 151d): before our first federation
    no burning while no federation leaves 2 tokens, ore→token up to 2 when it makes one, federations leave 2 tokens
    (not in the last round). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst(seed, **kwargs)
    _guide['fed_tokens'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2(seed, **kwargs):
    """Teacher factory: ..._fedfirst_fedtokens + fed_up_cap 2 (user 2026-12-01, E419): after our first federation a
    federated building is only upgraded TradingStation→ResearchLab, at most twice per game (_fed_up_out). Not in the
    base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(seed, **kwargs)
    install_fed_up_cap()
    _guide['fed_up_cap'] = 2
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine(seed, **kwargs):
    """Teacher factory: ..._fedtokens_fedup2 + target_mine (user 2026-12-02, E453): BalTaks compares the mine the sources
    would build now in the remembered plan's place (target_mine_slot). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2(seed, **kwargs)
    _guide['target_mine'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic(seed, **kwargs):
    """Teacher factory: ..._fedtokens_fedup2_targetmine + former_qic (user 2026-12-02, E462): every BalTaks Gaiaformer not
    spent on an asteroid counts 1 QIC for each later round, an unused one 1 QIC now (former_qic_value). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine(seed, **kwargs)
    _guide['former_qic'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst(seed, **kwargs):
    """Teacher factory: ..._targetmine_formerqic + fed_ts_first (E468): a mine outside becomes a trading station before a
    federation is declared when that ties up fewer buildings and mines without more satellites. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic(seed, **kwargs)
    _guide['fed_ts_first'] = True
    _wrap_rank('_fed_ts_first', fed_ts_first_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed(seed, **kwargs):
    """Teacher factory: ..._formerqic_tsfirst + fed_seed (E470): before our first federation the best move for our strongest
    group is always compared (fed_seed_slot). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst(seed, **kwargs)
    _guide['fed_seed'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach(seed, **kwargs):
    """Teacher factory: fedreach removed E613 (pass-through; kept so existing factory names resolve)."""
    return guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed(seed, **kwargs)


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens(seed, **kwargs):
    """Teacher factory: ..._fedseed_fedreach + form_tokens (user 2026-12-03, E474): no formation that leaves fewer than 2 power
    tokens, none at all in round 6; instant formations stay open. The rule is in ..._byfaction_guide since E477; the name is kept."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach(seed, **kwargs)
    _guide['form_tokens'] = True
    _wrap_rank('_form_tokens', form_tokens_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths(seed, **kwargs):
    """Teacher factory: ..._fedreach_formtokens + credit_paths (E485): while credits are short, the Rebellion trading station /
    Twilight research lab is compared with the 7-credit power action (credit_paths_slot). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens(seed, **kwargs)
    _guide['credit_paths'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext(seed, **kwargs):
    """Teacher factory: ..._formtokens_creditpaths + fed_next (user 2026-12-03 「둘째 세째 연방 계획도 다 맞춰」, E492): fed_seed and
    the federation score plan all federations still to form, not only the first. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths(seed, **kwargs)
    _guide['fed_next'] = True
    _wrap_rank('_fed_site', fed_site_scores)
    _wrap_rank('_fed_refill', fed_refill_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt(seed, **kwargs):
    """Teacher factory: ..._creditpaths_fednext + pass_alt (E501): when every comparison would start with a pass, the best move
    that is neither a pass nor a conversion takes one place. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext(seed, **kwargs)
    _guide['pass_alt'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward(seed, **kwargs):
    """Teacher factory: ..._fednext_passalt + ts_onward + fed_seed_cheap (user 2026-12-03, E514): no trading station in rounds 1-3
    that cannot go on to a research lab, at most two; fed_seed prefers a mine without terraforming ore. + burn_short + charge_tie
    (E516): no burn while the next federation lacks tokens; a charge worth its VP is accepted. + keep_two + start_spread + fed_ts_two (E517). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt(seed, **kwargs)
    _guide.update({'ts_onward': True, 'fed_seed_cheap': True, 'burn_short': True, 'charge_tie': True,
                   'keep_two': True, 'start_spread': True, 'fed_ts_two': True})      # E517
    _wrap_rank('_start_spread', start_spread_scores)
    _wrap_rank('_ts_onward', ts_onward_scores)
    _wrap_rank('_burn_short', burn_short_scores)
    _wrap_rank('_charge_tie', charge_tie_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo(seed, **kwargs):
    """Teacher factory: ..._passalt_tsonward + lab_two (E521): a second research lab of Xenos / Hadsch Hallas is ranked from the first lab's base. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward(seed, **kwargs)
    install_lab_two()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare(seed, **kwargs):
    """Teacher factory: ..._tsonward_labtwo + fed_ts_spare (E524): a trading station before the declaration also when it only saves
    satellites and leaves more for the next federation. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo(seed, **kwargs)
    _guide['fed_ts_spare'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab(seed, **kwargs):
    """Teacher factory: ..._tsonward_labtwo_tsspare + pi_after_lab (E528): Firaks build no institute in round 1 before a research lab
    (BGGO1-S20, SH04-S39). Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare(seed, **kwargs)
    _guide['pi_after_lab'] = True
    _wrap_rank('_pi_after_lab', pi_after_lab_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower(seed, **kwargs):
    """Teacher factory: ..._tsspare_pilab + fed_engine_power (E531): federation power counts the Bescods institute's +1 on gray
    planets and the Lost Planet mine, as the engine does. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab(seed, **kwargs)
    _guide['fed_engine_power'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue(seed, **kwargs):
    """Teacher factory: ..._pilab_fedpower + fed_queue (E535): the first federation's mines / trading stations and its declaration are
    compared as one queue and played to the end once it won. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower(seed, **kwargs)
    install_fed_queue()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue(seed, **kwargs):
    """Teacher factory: ..._fedpower_fedqueue + round_queue (E537): the chosen plan's own moves are played to the end of the round, thought
    over again only when they break. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue(seed, **kwargs)
    install_round_queue()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst(seed, **kwargs):
    """Teacher factory: ..._fedqueue_roundqueue + big_first (E541): Itars build the institute or the knowledge academy in round 1
    while one of them can be paid; the comparisons say which. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue(seed, **kwargs)
    install_big_first()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order(seed, **kwargs):
    """Teacher factory: ..._roundqueue_bigfirst + queue_order (E543): the moves of every compared plan are put in the user's order of a
    round before the comparison. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst(seed, **kwargs)
    install_queue_order()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit(seed, **kwargs):
    """Teacher factory: ..._bigfirst_order + idle_credit (E551): in rounds 1-5 no power -> credit that opens no action, unless the next
    income would overflow. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order(seed, **kwargs)
    _guide['idle_credit'] = True
    _wrap_rank('_idle_credit', idle_credit_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken(seed, **kwargs):
    """Teacher factory: ..._order_idlecredit + keep_token (E558, E559): in rounds 1-5 no own move leaves fewer than 2 tokens in bowls 1-3;
    ore fills them up for a ship entry or a federation and before the pass. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit(seed, **kwargs)
    _guide['keep_token'] = True
    _wrap_rank('_keep_token', keep_token_scores)
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks(seed, **kwargs):
    """Teacher factory: ..._idlecredit_keeptoken + nevlas_tracks (E561): Nevlas' research order in rounds 1-5 and one comparison for the 4th
    knowledge before a pass. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken(seed, **kwargs)
    install_nevlas_tracks()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore(seed, **kwargs):
    """Teacher factory: ..._keeptoken_nevlastracks + qic_ore (E563): 1 QIC -> 1 ore also for the last ore of a mine or a trading station,
    one comparison against keeping the QIC. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks(seed, **kwargs)
    install_qic_ore()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore_pinow(seed, **kwargs):
    """Teacher factory: ..._nevlastracks_qicore + pi_now (E571): Nevlas build the institute at the first move that can, while the 2-ore power
    action of round 1 is open. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore(seed, **kwargs)
    _guide['pi_now'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore_pinow_fillshort(seed, **kwargs):
    """Teacher factory: ..._qicore_pinow + fill_short (E581): the open power action that gives the ore or credits that are short gets one
    comparison. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore_pinow(seed, **kwargs)
    _guide['fill_short'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore_fedround(seed, **kwargs):
    """Teacher factory: same as ..._nevlastracks_qicore since E601 (round_queue always keeps a won first-federation queue); kept so the -qicore-fedround spec still loads. Not in the base stack."""
    return guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore(seed, **kwargs)


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore_fedwide(seed, **kwargs):
    """Teacher factory: ..._nevlastracks_qicore + fed_queue_wide (E578): the first federation's queue also looks for resource actions, booster
    and power-action builds and the conversions they need, and compares what the next federation still costs. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore(seed, **kwargs)
    _guide['fed_queue_wide'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_firstopen_twilight(seed, **kwargs):
    """Teacher factory: ..._tsspare_pilab + first_open + firaks_twilight (E529): the track-first ban does not count tiles the
    pruning blocks; entering Twilight gets one comparison for Firaks in round 1 before a lab. Not in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab(seed, **kwargs)
    _guide['first_open'] = True
    _guide['firaks_twilight'] = True
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_fedonly(seed, **kwargs):
    """Teacher factory: ..._creditpaths_fednext + fed_only (user 2026-12-03, E504): comparisons are decided by federations
    first, the old value breaks ties. A diagnosis, never in the base stack."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext(seed, **kwargs)
    install_fed_only()
    return teacher


def guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_openingneeds(seed, **kwargs):
    """Teacher factory: ..._fedreach_formtokens + opening_needs (E486): round-1 openings whose uiqoo needs are not met go last,
    and the starting booster comes from the opening's needs first. In ..._byfaction_guide since E488; the name is kept."""
    teacher = guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens(seed, **kwargs)
    _guide['opening_needs'] = True
    return teacher


def install_eclipse_colony():
    """fed_plan only (user 2026-11-27 「이클립스 … 던질 예정」, debate 1/1: the frozen baseline stays untouched): a colony
    step on an Asteroid also counts the Eclipse 6-credit asteroid mine (EclipseAsteroidMine) for a player with the
    fed_plan part. Wraps preparation.predicate_for once; other players and lanes keep the baseline matcher."""
    from four_factions import preparation
    if getattr(preparation.predicate_for, '_eclipse_colony', False):
        return
    original = preparation.predicate_for

    def predicate_for(snapshot, goal):
        matches = original(snapshot, goal)
        if goal.family != 'colony':
            return matches
        state, actor = snapshot['state'], snapshot['player']
        planet = state['board']['hexes'][goal.coord]['planet']
        if (planet['planet_type'] != 'Asteroid' or planet['owner'] not in (None, actor)
                or not _part(state['players'][actor], 'fed_plan')):
            return matches
        return lambda a: matches(a) or (a['type'] == 'EclipseAsteroidMine' and a.get('coord') == goal.coord)

    predicate_for._eclipse_colony = True
    predicate_for.__wrapped__ = original
    preparation.predicate_for = predicate_for


# ── Switches (user 2026-12-07 「스위치를 통합하고 앞으로 만드는 스위치도 잘 통합시키려면?」, E606) ─────────────────────────────────
# One table for the parts tried on top of the current base (current_base, the ..._nevlastracks_qicore factory). A switch is a _guide flag
# that is off in the base; teacher_current(seed, switches=[...]) turns the listed ones on, so a spec says only what differs from the base
# ("factory": "teacher_patches:teacher_current", "kwargs": {"switches": [...]}). The long-named factories stay so old specs and runs replay.
# Adding a switch: one row here (status 'trial', off in the base); gate the code on _guide[flag]; call switch_hit(name, snapshot) where the
# switch changes the search or the choice (teacher_ab logs the root decision's hits as `switch_hits`; hits=False = not wired yet); a test
# that the factory with the switch equals the old factory, and that the base without it is unchanged. A switch goes into the base only
# by an A/B verdict or the owner; once settled as always-on, its code path loses the flag and the row is removed (as fed_round_keep, E601).
SWITCHES = {
    'pi_now': {'flag': 'pi_now', 'status': 'trial', 'entry': 'E571', 'hits': True,
               'what': 'Nevlas build the institute at once while the 2-ore power action is open'},
    'fill_short': {'flag': 'fill_short', 'status': 'trial', 'entry': 'E581', 'hits': True,
                   'what': 'the open power action that gives the short ore or credits gets one comparison'},
    'fed_queue_wide': {'flag': 'fed_queue_wide', 'status': 'trial', 'entry': 'E578', 'hits': False,
                       'what': "the first federation's queue also looks for resource actions, booster and power-action builds"},
    'kind_slots': {'flag': 'kind_slots', 'status': 'trial', 'entry': 'E617-E619', 'hits': True,
                   'what': 'all comparison slots by action kind: one best task per kind first, then the kinds in turn'},
    'reuse_dup': {'flag': 'reuse_dup', 'status': 'trial', 'entry': 'E627', 'hits': True,
                  'what': 'a comparison identical to an earlier one in the same decision reuses its result (same slot, no new rollout)'},
    'own3': {'flag': 'own3', 'status': 'trial', 'entry': 'E628', 'hits': True,
             'what': 'rounds 1-6 (E742): a comparison ends after the root seat finished 3 of its own turns (a turn = a main action; rounds 1-3 charge leaf, not at the start of round 4; rounds 4-6 normal leaf)'},
    'fast_rollout': {'flag': 'fast_rollout', 'status': 'trial', 'entry': 'E742', 'hits': False,
                     'what': 'owner 2026-12-15: own3 (all rounds) + solo_rollout + reuse_dup together'},
    'solo_rollout': {'flag': 'solo_rollout', 'status': 'trial', 'entry': 'E741', 'hits': True,
                     'what': 'owner 2026-12-15: in search rollouts the seats other than the root seat do not run the ranking: they pass (first Pass candidate) or decline charge offers, else rank as usual; the root seat is unchanged'},
    'bigbooster_value': {'flag': 'bigbooster_value', 'status': 'trial', 'entry': 'E707/E715', 'hits': False,
                         'what': "starting booster: the big-building booster counts full pass VP with a planned big building, else sits just below the mine 1-VP booster (4 power as 0.01 tie-break, above plain 4-charge boosters); round-tile priority only with a planned big building; Taklons/Nevlas first boosters unchanged"},
    'needs_per_booster': {'flag': 'needs_per_booster', 'status': 'trial', 'entry': 'E710', 'hits': False,
                          'what': "starting booster value and big-building priority read the opening plan each booster allows (its booster needs as if held), not the plan of any open booster"},
    'place_rules': {'flag': 'place_rules', 'status': 'trial', 'entry': 'E635', 'hits': True,
                    'what': 'starting structures by the placement rules table, no search or rollout (boosters already by tier)'},
    'bescods_rules': {'flag': 'bescods_rules', 'status': 'trial', 'entry': 'E653', 'hits': True,
                      'what': 'Bescods rules table (rules/bescods-code-plan-20261213.md): no fixed institute round, second lab by round 2, track targets by grey rush, R1-2 no Gaia/Terraforming research, tile and booster order, charge decline after the institute'},
    'hadschhallas_rules': {'flag': 'hadschhallas_rules', 'status': 'trial', 'entry': 'E660', 'hits': True,
                           'what': 'HadschHallas rules table (rules/hadschhallas-code-plan-20261213.md): guide tracks economy/navigation/terraforming, Gaia only with no Gaia rival and a Transdim in reach, token replay from round 5, 2-ore lift until the institute, knowledge academy, mine before trading station, advanced tile order'},
    'gleens_rules': {'flag': 'gleens_rules', 'status': 'trial', 'entry': 'E662', 'hits': True,
                     'what': 'Gleens rules table (rules/gleens-code-plan-20261213.md): mines-only openings, prune tiles, range booster first and no QIC booster, rounds 1-2 building bans (non-Gaia), off tracks until Navigation 2, Gaia ban with a Gaia rival, institute by reason, burns only to open a power action, tile order'},
    'nevlas_rules': {'flag': 'nevlas_rules', 'status': 'trial', 'entry': 'E664', 'hits': True,
                     'what': 'Nevlas rules table (rules/nevlas-code-plan-20261213.md): Science 3 first, guide tracks science/terraforming/economy, charge-4 tile under Gaia when a former can be thrown, power 4 + big buildings booster, no power before the institute in round 1 of the institute opening, power-4 tile with the first academy, knowledge academy before a new lab, advanced tile order, burns only for their exceptions'},
    'baltaks_rules': {'flag': 'baltaks_rules', 'status': 'trial', 'entry': 'E666', 'hits': True,
                      'what': 'BalTaks rules table (rules/baltaks-code-plan-20261213.md): guide tracks gaia/ai/terraforming, prune tiles 5/4/3/6/7/12 (Gaia mine tile by plan or round tiles), cut_bad keeps 2 VP per Gaia planet with no Gaia rival, either academy kind in the round-1 coach (knowledge with the 4-credit tile), knowledge + credit tile at the academy, pass boosters big-building into round 6 and 2 tokens with 3 formers, no former on an Asteroid through round 6; advanced tile order not coded'},
    'ambas_rules': {'flag': 'ambas_rules', 'status': 'trial', 'entry': 'E667', 'hits': True,
                    'what': 'Ambas rules table (rules/ambas-code-plan-20261213.md): guide tracks navigation/terraforming/science, trading-station opening 1TS+6M, Gaia cap 3 with no cheap planet in reach or Gaia round scoring, Navigation 2 in round 1 on every plan, standard tile order and prune (4 credits at the first lab/academy), institute due round 3 with the power-4 tile else 4, power-4 tile not covered, last trading station kept in rounds 2-5, power actions 7 credits/2 knowledge, knowledge academy only and none in round 6; advanced tile order not coded'},
    'itars_rules': {'flag': 'itars_rules', 'status': 'trial', 'entry': 'E668', 'hits': True,
                    'what': 'Itars rules table (rules/itars-code-plan-20261213.md): one opening pair by round tiles or a round-1 Gaia formation, guide tracks by plan (institute gaia/science, academy economy/science), Gaia 1 from round 2 on the academy plan, Gaia cap 1 with BalTaks, institute tile 8 first then charge-4/4 credits (BalTaks the only Gaia rival), round-1 academy tile 8, knowledge + credit tile late with the knowledge academy, no paid research below an untaken column tile, a 5th institute tile after finishing, burns keep the next formation + 2 tokens, cut_bad keeps 2 VP per Gaia planet; advanced tile order not coded'},
    'xenos_rules': {'flag': 'xenos_rules', 'status': 'trial', 'entry': 'E669', 'hits': True,
                    'what': 'Xenos rules table (rules/xenos-code-plan-20261213.md): Gaia factions Terrans/Itars/Ivits/BalTaks and the niche Gaia lead only with no opponent at Gaia 1+ and a Transdim within range + 1, Gaia mine tile after the first tile with Gaia 1+, power-4 tile before the 2nd federation on a federation game, no tech-federation institute opening, no 2 QIC on a natural Gaia planet, third start mine beside an orange/brown rival, QIC booster first (4th seat step/range) and no trading-station booster, round-1 tech QIC action before a Gaia mine, AI with the Rebellion and Science with the research-step tile on AI, Navigation cap 2, standard tile order by plan, no institute before round 6 (round 3 on a federation game), burns only when they open a move; advanced tile order not coded'},
    'lantids_rules': {'flag': 'lantids_rules', 'status': 'trial', 'entry': 'E670', 'hits': True,
                      'what': 'Lantids rules table (rules/lantids-code-plan-20261213.md): round targets by a neighbour within 1 (Economy 2 then Science, or Economy 3 with a good advanced tile on Economy; without one Navigation 1, Economy 2, Navigation 2 after the institute), guide tracks economy/science/ai, Economy cap 3 with that tile, big-building start booster unpenalised, charge-4 tile with 6 tokens or a sure 7-credit action, first 4-credit tile kept by the prune, every round-1 charge taken, round-1 power actions 7 credits/2 ore then 2 knowledge, at most 6 cohabiting mines in rounds 1-5, no own-planet mine in a federation, satellites 2 (first federation 1), first token tech tile/credits/2 ore, QIC academy only, token replay compared first; advanced tile order not coded'},
    'taklons_rules': {'flag': 'taklons_rules', 'status': 'trial', 'entry': 'E671', 'hits': True,
                      'what': 'Taklons rules table (rules/taklons-code-plan-20261213.md): guide tracks economy/science/terraforming, round targets Science 3 then Economy 2 (Economy 2 then Science 3 with the charge-4 tile under Economy or the mine 3 VP advanced tile on it), charge-4 tile under Gaia when a Gaia-1 former can be thrown in rounds 1-2, power 4 + big buildings and 1 knowledge + lab start boosters first, credits/Gaia, trading-station and mine pass boosters behind, no institute in rounds 1-3 except a big-building round or booster, a Gaia plan or a short federation, institute first from round 5 with a satellites final tile, burns before the institute keep 3 tokens and none with a Gaia plan (except one that opens the 7-power 3-knowledge action), range booster second after the first boosters, round-end 3-knowledge power action or research step before a pass; advanced tile order not coded'},
    'terrans_rules': {'flag': 'terrans_rules', 'status': 'trial', 'entry': 'E672', 'hits': True,
                      'what': 'Terrans rules table (rules/terrans-code-plan-20261213.md): council opening only when its condition holds (2 Transdim planets near, both starts beside a rival, 12 tokens) else lab openings by reachable planets and round tile, academy first on a bad map, early Gaia research on a council start, tracks Gaia/AI/Navigation/Economy (+ Science on its tiles) with no Gaia rival and Terraforming cap 1, Terraforming/AI/Navigation/Economy with Gaia cap 1 against BalTaks/Gleens/Itars, knowledge academy only, tiles 10/8/3 good and 9 avoided, ore + 2 tokens booster no longer avoided, credits/Gaia pass booster first and instant Gaia last with the council, no institute from round 2 without a former, burns only when they open a move, no former on an Asteroid in rounds 1-4, advanced tile 9 released from cut_bad; advanced tile order not coded'},
    'geodens_rules': {'flag': 'geodens_rules', 'status': 'trial', 'entry': 'E673', 'hits': True,
                      'what': 'Geodens rules table (rules/geodens-code-plan-20261213.md): openings academy + 2 mines, lab + trading station + 2 mines, institute + trading station + 2 mines, range +3 booster up and terraforming booster down, Terraforming 3 / Navigation 2 targets only from the institute (first with a planet-types final tile), knowledge-per-type tile late from round 6, mine pass booster first from round 2, no mine on a new planet type before the institute (from round 2), institute round 2 with a big-building tile in rounds 1-2, round 3 with one in round 3, else round 3 after an academy and round 2 after a lab; advanced tile order not coded'},
    'ivits_rules': {'flag': 'ivits_rules', 'status': 'trial', 'entry': 'E674', 'hits': True,
                    'what': 'Ivits rules table (rules/ivits-code-plan-20261213.md): openings with a mine only, Navigation cap 0 and no Navigation 2 added by the prune, guide tracks Science/Economy/AI until Science 5 then Terraforming/Economy/AI with Gaia in front from round 3 at Gaia 0, Gaia cap lifted with no Gaia rival and 3 free Transdim planets in reach, AI one step a round in rounds 2-4, standard tiles 4, 3, 10, 2, 5, 9 (all good for the prune) and the power-4 tile behind as the first tile and ahead with the second academy, no burn in round 1 until our first power action (the engine per-player power_actions_this_round; a state without the key keeps the ban for all of round 1), the academy with the federation 3 VP advanced tile first from the end of round 2; advanced tile order not coded'},
    'firaks_rules': {'flag': 'firaks_rules', 'status': 'trial', 'entry': 'E675', 'hits': True,
                     'what': 'Firaks rules table (rules/firaks-code-plan-20261213.md): council + trading station opening needs the credits + QIC or an ore income booster, round-1 opening order by the round tiles (lab + trading station + 2 mines first when round 2 scores big buildings and round 1 does not score trading station or big building upgrades), no Economy cap and Economy 4 / Navigation 2 round steps with Gaia 1 / 3 / 4 in rounds 3 / 4 / 5, AI behind the guide tracks from round 4 with Economy 4, standard tiles 2, 5, 10 preferred with 4 credits avoided and 2, 5, 10, 4, 6 good for the prune, no mine to trading station upgrade on the last trading station with institute and lab until the downgrade is used and the lab upgrade first with none left, 2 ore power action first in rounds 1-2 (no per-player power action record) and 2 knowledge power action for the 4th knowledge before a pass, advanced tile 1 released from cut_bad; advanced tile order not coded'},
    'darkanians_rules': {'flag': 'darkanians_rules', 'status': 'trial', 'entry': 'E676', 'hits': True,
                         'what': 'Darkanians rules table (rules/darkanians-code-plan-20261213.md): 1-terraforming booster then instant Gaia booster first with T F Mars near and no Moweyds (instant Gaia counted as terraforming supply), Economy cap 4 and income counted to 4 when Economy 4 pays at once, Terraforming cap 0 lifted, tracks other than Economy / Navigation capped at 3 with an academy and no institute unless 3 to 4 pays, QIC academy once Rebellion is explored else knowledge academy, Economy / Navigation research first under a pass advanced tile, T F Mars action first unless the Moweyds explored it, planet-types pass booster first from round 2 at 4 planet types; advanced tile order not coded'},
    'moweyds_rules': {'flag': 'moweyds_rules', 'status': 'trial', 'entry': 'E677', 'hits': True,
                      'what': 'Moweyds rules table (rules/moweyds-code-plan-20261213.md): guide tracks Navigation / Science / AI after a lab opening and Science / AI after a council start, artifact token floor 2 instead of 4 when the tokens left plus the next income tokens (institute 1, ore + 2 tokens booster 2) are 3 or more, the tech federation token first among the tokens of the same federation, rounds 1-3 the Rebellion tech tile action ahead of the T F Mars / Eclipse / Twilight 3 QIC actions and from round 4 behind them; advanced tile order not coded'},
    'spacegiants_rules': {'flag': 'spacegiants_rules', 'status': 'trial', 'entry': 'E678', 'hits': True,
                          'what': 'Space Giants rules table (rules/spacegiants-code-plan-20261213.md): mj01 Terraforming cap 0 lifted and guide tracks Navigation / Terraforming / Gaia, round 1 the Rebellion tech tile action first with 3 QIC in hand, the Eclipse research boost on a guide track first every round and the Eclipse planet type action first in rounds 5-6, no pass while the council mine action is unused and legal; advanced tile order not coded'},
    'tinkeroids_rules': {'flag': 'tinkeroids_rules', 'status': 'trial', 'entry': 'E679', 'hits': True,
                         'what': 'Tinkeroids rules table (rules/tinkeroids-code-plan-20261213.md): AI joins the guide tracks Science / Terraforming from round 4, standard tiles 2, 3, 5, 11 good for the prune in rounds 2-3, with the opening goal 1PI+4M the 1-terraforming booster then the instant Gaia booster (at an instant Gaia spot) first, round 1 the Tinkering tile 1 first, the Tinkering tile 5 first in the round of 4-6 that scores 2 VP per terraforming step and not on top before it (unless the advanced tile 17 is held), the tech federation token first among the tokens of the same federation; advanced tile order not coded'},
    'advanced_lead': {'flag': 'advanced_lead', 'status': 'trial', 'entry': 'E682', 'hits': True,
                      'what': 'advanced tile preference order (LEAD_ADVANCED / AVOID_ADVANCED) of every faction rules table, B grade and above only (LF02 grades; C tiles 1, 5, 6, 9, 12, 15, 16 and 14 without Eclipse never lifted, avoided or picked), immediate-VP tiles 2, 10, 13 lead only from round 5, column conditions of Ambas and Tinkeroids; the Bescods, Nevlas, Gleens and HadschHallas tile hooks step aside (advanced_lead.py)'},
    'solo_view': {'flag': 'solo_view', 'status': 'trial', 'entry': 'E689', 'hits': False,
                  'what': 'owner 2026-12-13: the faction rules tables and advanced_lead read no other seat (Gaia rivals, neighbours, opponent levels or passes count as absent); opponent interaction is left to PPO'},
    'academy_economy': {'flag': 'academy_economy', 'status': 'trial', 'entry': 'E772', 'hits': False,
                        'what': 'owner 2026-12-16: rounds 1-3, a seat with an academy below Economy 2 (BalTaks excepted) puts the Economy advance first among research moves and the Economy tile variant first (install_academy_economy; sources B17-03, B14-03, B15-03, IT01, B12-02)'},
    'fed_token_e871': {'flag': 'fed_token_e871', 'status': 'trial', 'entry': 'E879', 'hits': True,
                       'what': 'rounds 1-5: among the tokens of the same federation (same hexes and satellites) only the highest E871 value stays (owner_bans.fed_token_value; VP at charges_per_vp, tokens up to the need), the others hard-banned'},
}
SWITCHES['rs_queue_free'] = {
    'flag': 'rs_queue_free', 'status': 'trial', 'entry': 'E909', 'hits': True,
    'what': 'rounds 1-3: a kept round queue with no mine while every mine left needs range QIC off a federation-plan site -> queue dropped and '
            'range_site (owner 2026-12-21) lifted on that root decision only (lab 220c: 0/33 open with the queue kept, 24/33 with both off)'}
SWITCHES['burn_route_r1'] = {
    'flag': 'burn_route_r1', 'status': 'trial', 'entry': 'E919', 'hits': True,
    'what': 'round 1: pa_first stays off the PowerToOre/PowerToCredit steps of the fixed coach\'s proven burn route when no live power action gives '
            'the missing ore/credits (owner_bans.pa_first_scores); and BurnPower is blocked while the opening core upgrade is reachable over '
            'gaiaformer/QIC/power conversions without it (teacher_patches.burn_needless_scores)'}
SWITCH_HITS = []        # (switch, snapshot steps); teacher_ab clears it before each choice and keeps the root decision's names


def switch_hit(name, snapshot):
    """Record that switch `name` acted on `snapshot` (pure logging: never changes a decision)."""
    SWITCH_HITS.append((name, (snapshot or {}).get('steps')))


def root_switch_hits(snapshot):
    """Sorted switch names that acted on the decision of `snapshot` itself (hits inside rollouts have other step counts)."""
    steps = (snapshot or {}).get('steps')
    return sorted({name for name, at in SWITCH_HITS if at == steps})


def current_base(seed, **kwargs):
    """The base the switches sit on (E606): today the ..._nevlastracks_qicore factory."""
    return guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore(seed, **kwargs)


def teacher_current(seed, switches=(), **kwargs):
    """Teacher factory: current_base plus the named switches of SWITCHES (E606). Unknown names stop the start."""
    switches = list(switches or ())
    unknown = [name for name in switches if name not in SWITCHES]
    if unknown:
        raise ValueError(f'unknown switches {unknown}; known: {sorted(SWITCHES)}')
    if 'fast_rollout' in switches:      # bundle (E742)
        switches += [name for name in ('own3', 'solo_rollout', 'reuse_dup') if name not in switches]
    teacher = current_base(seed, **kwargs)
    for name in switches:
        _guide[SWITCHES[name]['flag']] = True
    if 'kind_slots' in switches:
        install_kind_slots()
    if 'reuse_dup' in switches:
        install_reuse_dup()
    if 'own3' in switches:
        install_own3_late()
    if 'place_rules' in switches:
        install_place_rules_choose()
    if 'bescods_rules' in switches:
        import bescods_rules
        bescods_rules.install()
    if 'hadschhallas_rules' in switches:
        import hadschhallas_rules
        hadschhallas_rules.install()
    if 'gleens_rules' in switches:
        import gleens_rules
        gleens_rules.install()
    if 'nevlas_rules' in switches:
        import nevlas_rules
        nevlas_rules.install()
    if 'baltaks_rules' in switches:
        import baltaks_rules
        baltaks_rules.install()
    if 'ambas_rules' in switches:
        import ambas_rules
        ambas_rules.install()
    if 'itars_rules' in switches:
        import itars_rules
        itars_rules.install()
    if 'xenos_rules' in switches:
        import xenos_rules
        xenos_rules.install()
    if 'lantids_rules' in switches:
        import lantids_rules
        lantids_rules.install()
    if 'taklons_rules' in switches:
        import taklons_rules
        taklons_rules.install()
    if 'terrans_rules' in switches:
        import terrans_rules
        terrans_rules.install()
    if 'geodens_rules' in switches:
        import geodens_rules
        geodens_rules.install()
    if 'ivits_rules' in switches:
        import ivits_rules
        ivits_rules.install()
    if 'firaks_rules' in switches:
        import firaks_rules
        firaks_rules.install()
    if 'darkanians_rules' in switches:
        import darkanians_rules
        darkanians_rules.install()
    if 'moweyds_rules' in switches:
        import moweyds_rules
        moweyds_rules.install()
    if 'spacegiants_rules' in switches:
        import spacegiants_rules
        spacegiants_rules.install()
    if 'tinkeroids_rules' in switches:
        import tinkeroids_rules
        tinkeroids_rules.install()
    if 'advanced_lead' in switches:
        import advanced_lead
        advanced_lead.install()
    if 'academy_economy' in switches:
        install_academy_economy()
    # owner 2026-12-13 (E688): always on, not a switch
    import owner_bans
    owner_bans.install()
    if 'fed_token_e871' in switches:
        owner_bans.install_fed_token_e871()
    if 'solo_rollout' in switches:      # last: outermost Policies.rank wrapper, nothing ranks the synthetic scores
        install_solo_rollout()
    return teacher


