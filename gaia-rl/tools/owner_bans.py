"""Owner hard bans, always on in teacher_current (not a switch). Owner order 2026-12-13 ("다시는 그런일 없게"), E688.

1. ts_cheap: no trading station upgrade that pays 6 credits (no opponent structure within distance 2, so the
   cheap 3-credit price is not available). Lab 183 scan: 44 of 179 trading stations paid 6 credits, 26 of them
   with a 3-credit one legal (lab/scratch_183b_scan.py).
2. nav_first: no move that pays QIC for range while one Navigation research step (4 knowledge, legal now)
   would reduce that QIC. Only for factions whose guide tracks include Navigation (owner 2026-12-13 clarification:
   a faction that normally goes Navigation must not pay QIC to reach a place one Navigation step would reach). Lab 183 scan: with knowledge >= 4 and a range-adding Navigation step, 27 of 155 QIC moves.

3. fed_sat5: no federation with more than 5 satellites, the first one more than 4 (owner 2026-12-15, E733; was 3) (owner 2026-12-13, E690 · E691). Lab 183: 20 of 90 federations had 6+ satellites; 18 of 48 first federations had 4+. Owner 2026-12-16 (E773) 「연방에 넣는 행성 5개 초과 하지 마」: also no federation with more than 5 buildings (lab 193 Terrans R2: 6 buildings for exactly 7 power).

4. artifact_refill: before the seat's first federation (rounds 1-5), no Artifact (6 power tokens discarded) unless the
   tokens left in bowls 1-3 plus the 3 tokens of Gaia Project level 2 (when that step is payable now) are at least 6
   (first-federation satellites 4 + bowl floor 2; E734, was 5). Artifact 2 (+2 tokens to bowl III every income) is exempt. Owner
   2026-12-14 (E718 · E719): 「유물은 제안대로 해. 3파워 토큰 2개 수입 추가는 예외」; lab 186 Ambas took artifact 3 in R2,
   bowls 8 -> 2, no Gaia 2, no federation possible in R3.
5. fed_by_r3: the first federation in round 3 at the latest (owner 2026-12-14 「첫 연방 무조건 3라운드 이전」, E422 · E720).
   Rounds 1-3 before the first federation: a legal federation within the satellite cap is formed at once (only
   federations and free actions stay); from round 2, when teacher_patches.fed_plan_goals has a plan for the strongest
   group, building moves off every plan's coordinates (and upgrades there that add no planned power), artifacts, and
   the pass while a plan move is open are banned. Lab 186: Xenos spent R3 ore on a lab (+0 power) and a far
   asteroid mine with federation-plan-up2 in its menu; Ambas took an artifact.
   Owner 2026-12-16 (E749): a Build on the seat's own formed Gaia planet is never blocked, and when no live building move is on
   any plan (every plan step illegal) building moves are not blocked at all, only artifacts (lab 192d R3, Twilight mine -8,6).
   Before the first federation in rounds 1-3 fed_plan_goals starts plans at group power FED_PLAN_START (3) instead of
   FED_GROUP2_START (4) (lab 187 Ambas, E722).

6. burn_floor: in rounds 1-5, no BurnPower that leaves fewer bowl tokens than the adequate count (5; Nevlas 6, Taklons 4;
   Ivits and Itars exempt). Owner 2026-12-14 「자료대로 따라」 (E725); sources B02-S03 (adequate tokens about 5, start 6, keep or
   burn one), B8-01 (Nevlas 6-7), B10-S02 / B18-S53 (Taklons burn freely until about 4 incl. brainstone), PG22-S02 (Ivits need
   not save), B18-S32 / PG23-S02 (Itars burn). Round 6 is free: tokens have no later refill value.
   A burn must also leave at least 3 power in bowl III (the cheapest power action), so no first burn waits on a second one
   the floor bans (lab 188 HadschHallas R1).
   A burn whose purpose target is a power action that would need further burns below the floor is banned too
   (lab 188 HadschHallas R1, decision 52).
7. hh_pi_r4: HadschHallas without a Planetary Institute from round 4: when a live institute upgrade is open, every other
   move except free actions is banned. Owner 2026-12-14 「하드쉬 4라 의회로 해」 (E725); lab 188 HadschHallas: institute legal in
   5 round-5 decisions, scored 42 vs 58-63, never compared, never built, 76 VP.
   No live institute upgrade and no trading station outside the federations: a live trading station upgrade on a
   non-federated hex that still leaves 4 ore and 6 credits is forced (everything but free actions banned). Owner
   2026-12-14 (E728) 「이미 연방 올렸으면 … 다른 연방할곳은 교역소를 못올리는 상황이었을리가」; lab 189 R4: the only
   trading station was federated, the institute there was pruned by fed_up_cap, an outside mine -> trading station was open.
8. proto_tf: with Terraforming research level 0, no mine on a ProtoPlanet (Build, RoundBoosterTerraformBuild, TwilightRangeBuild, PowerAction with a coord, any other '*Build' type except FormFederation). Owner 2026-12-16 「테라포밍 안올렸으면 원시행성 건들이지도 마. 3테라포밍 연방 먹은건 예외」 (E750): the federation's free 3-step mine is inside FormFederation and stays legal. Owner 2026-12-16 「기술 타일이 주는 무료 광산은 2테라포밍 광산인데, 일단 막아둬」 (E751): every other bonus_build_coord free mine (tech tile, Twilight token, follow-ups) on a ProtoPlanet is blocked too; only the Eclipse 3-step federation token (kind 14) stays exempt.
9. pa_first: in an action-phase decision with a live PowerAction candidate, no FreeAction that converts 3+ power into another resource (power -> QIC 4, ore 3, knowledge 4, ore+credit 4, credit x count). Owner 2026-12-16 「파워행동 안하고 자유변환하는건 별론거」 (E755); lab 192e Ambas R1 step 45: bowl III 6, the 7-credit power action was legal, the teacher took PowerToQic instead. BurnPower and non-power conversions are never blocked by this item.
10. ship_qic: a ship-entry candidate (ExploreSpaceship, RoundBoosterRangeExploreSpaceship, TwilightRangeExploreSpaceship) that spends more than 1 QIC is banned, all factions, all rounds. Owner 2026-12-16 「정보큐브 3개 리벨리온 진입이 말이 안되네. 정보큐브 최대 1개만 쓰도록 해」 (E766); lab 193 geo-quartet-1080336 R1 step 29: Xenos entered the Rebellion ship paying 3 QIC (3 -> 0).
11. fed_adjacent: in rounds 1-5, no mine (Build-type candidates and every bonus_build_coord free mine) on a hex at distance 1 from the acting player's own federated hexes, all factions except Ivits; no exception for the own formed Gaia planet (owner E775: it should have joined the federation earlier). Owner 2026-12-16 「이미 연방 지어진 곳 바로 옆에 주황색 행성 테라포밍했던데」 (E774); lab 193 Terrans terraformed and mined a planet right next to their own federation. Engine reason (gaia-engine/src/rules/engine.rs federation_touches_an_existing_federation): a new federation may not have a building or satellite adjacent to an own federated hex, so such a mine can never join a later federation.
12. approach: in rounds 1-4, all factions, when none of the acting seat's structures is within 2 hexes of an opponent structure (and an opponent structure exists), mine candidates (Build-type and proto-TF coords, not FormFederation) are narrowed toward the opponents: if the best candidate gets within 2, every mine farther than 2 is banned, otherwise every mine farther than the best distance is banned. Mines on a current federation-plan coordinate and on the own formed Gaia planet are exempt and do not count for the best distance; non-mine candidates are never touched. Owner 2026-12-16 「배치가 이상한 경우 어디에도 상대방과 근접하지 않은 경우가 있지. 그럴 때 최대한 상대방에게 가까워지려는 시도를 했으면」 (E773 · E775).
13. nevlas_pi_knowledge: Nevlas FreeAction PowerToGaiaKnowledge is banned when it moves more than 2 tokens before the Planetary Institute (more than 1 after it), or does not complete a research step (allowed only with knowledge < 4 and knowledge + count >= 4), any round. Owner 2026-12-16 「네블라스 의회 이후 파워->지식 최대 2」 (E777), revised 「의회 열기전은 2개 의회 연 후 한개」 (E778).
14. (removed 2026-12-16, owner 「지우고」: upgrade_ore read only stock ore, not income)
15. fed_gather: Ambas and Itars, rounds 1-3, before the first federation: when a live mine lies within 2 of the main building group (highest power chain, link distance 2), live mines not near it are banned (federation-plan and formed Gaia coords exempt). Owner 2026-12-16.
16. resource_balance (env GAIA_RESOURCE_BALANCE=1): the stock value counts credits only up to 1.8 x (ore + next ore income), B1-1. Owner 2026-12-16 「자료에 기반해서 자원 밸런스를 맞출 수 있도록」.
17. ore_terraform: a mine that spends at least 4 ore (the mine's 1 ore + more than 2 terraform ore) is banned, at every terraforming level, every faction and round: at most 2 ore of terraforming per mine; Darkanians with no terraforming supply in round 1 excepted (source C1 B01-S47 · SH03-S05, SHDK-S18, B1-8). Owner 2026-12-16 「광산 하나에 건설비 말고 테라포밍 광석 합계 2개까지는 인정」. Companion (E793): in rounds 1-2, when this ban leaves no live mine and a live Pass with the terraform or range booster exists, the other live Passes are banned too. Companion tf_reserve (E797): in rounds 1-3, when this ban leaves no live mine, power actions other than the 1/2 terraform ones and power-to-resource conversions that leave bowl III under 3 are banned, so next round's terraform power action stays affordable.
18. source_tracks: every research step (ResearchAdvance, EclipseResearchBoost, RebellionGainTechTile, any action with a tech_tile_choice) must be on a faction source track: the guide tracks below their cap plus teacher_patches.prune_tracks (Navigation below 2, per-faction extras). Candidates are grouped in families (the action without its track; the tile stays, so only the track variants of one and the same tile compete — between different tiles the tile prune decides, owner E369 「좋은 기술 + 적당한 트랙 ≥ 안 좋은 기술 + 좋은 트랙」, 2026-12-16 question); in a family with a live on-track candidate every live off-track one is banned, in a family with none nothing is banned. All rounds, all factions. Owner 2026-12-16 「트랙도 무조건 자료 추천대로 가게해야지. 물론 다른 요소들도 있겠지」 (E809); lab 201: Taklons R3 ResearchAdvance ArtificialIntelligence (6.67) over Economy (6.03), Taklons RebellionGainTechTile tile 2 in the AI column, Itars R4 EclipseResearchBoost AI.
19. ore_credit: the free conversion ore to credits (FreeAction OreToCredit) is banned completely, in every round and for every faction, also as a payment step (teacher_patches CONV_PAY / _prune_convs, E368) and inside formed_mine chains; other conversion kinds are untouched. Owner 2026-12-17 「광석 >돈을 막아야 자원 밸런스를 지키려고 노력이나 하지」 (E816); lab 202: 7 ore to credits conversions, Taklons 6 ore, Moweyds R4 3 ore to credits to a ship credit-terraform around ore_terraform (E788).
20. income_next: income_term counts only the next round's income x 0.7. Owner 2026-12-20 「0.7로 해」 (E843). Replaced by income_all 0.5 (every remaining round's income x 0.5, owner 2026-12-21, E858).
21. station_gain: per-round base gain of a cheap trading station so its total net gain is 1.5 charges (rounds 2-5 -9.3/-4.5/-3.2/-0.3, round 6 1.2, round 1 unset). Owner 2026-12-20 (E851); refit 2026-12-21 under income_all 0.5 + fed_progress_fixed (E860, scratch_214).
22. range_site: a mine candidate (action types in teacher_patches.TARGET_MINE_TYPES: Build, RoundBoosterTerraformBuild, RoundBoosterRangeBuild, TwilightRangeBuild, SpaceshipCreditTerraform, EclipseAsteroidMine, plus PowerAction with a coord; not FormFederation) whose coord needs range QIC (economy.teacher.range_qic > 0, with the +3 range bonus for RoundBoosterRangeBuild/TwilightRangeBuild as in economy/teacher.py) is banned unless the coord is a federation-plan build coordinate (_fed_plan_moves value None) or the own formed Gaia planet; all rounds, all factions. Owner 2026-12-21 「날아가는 것도 연방 될 자리 안에서 날아가야지」 (E858).
23. leech_a: leech_value / lf_leech_value (rounds left x best nearby building power) replaced by a flat leech_a charges per own building with an opponent building within 2 hexes, a unset = 0.0. Owner 2026-12-21 (E866).
24. charges_per_vp: guide_value.CHARGES_PER_VP by round 1.0 (R0-R1), 1.2, 1.4, 1.6, 1.8, 2.0 (R6), was 1.5 everywhere. Owner 2026-12-21 (E865).
25. fed_token_e871 (trial switch, not always on; teacher_patches.SWITCHES): in action-phase decisions of rounds 1-5, among the FormFederation candidates of one and the same federation (same hexes and satellite hexes) only the token(s) with the highest E871 value (fed_token_value, VP at charges_per_vp, power tokens up to the need) stay live; the other live members of that family are hard-banned, ties keep all tied members, families with fewer than 2 live members are skipped, the route choice (which family) is untouched. E871 values, E873 value table, E879 first A/B (HANDOFF 2026-12-30). The banned teacher top of a family gets the reason 'fed_token_e871 top <fed_family_key>' so a played FormFederation counts as changed only when its own family's top was banned (codex debate 2/2).

All are hard bans through teacher_patches._block_out, which never empties the menu."""
import json
import os

RANGE_TYPES = ('Build', 'RoundBoosterTerraformBuild', 'GaiaFormation', 'EclipseAsteroidMine')
NAV_COST = 4
NAV_MAX = 5
FED_SAT_MAX = 5
FED_BUILDINGS_MAX = 5                # owner 2026-12-16, E773: at most 5 buildings (hexes) in a federation
FED_SAT_FIRST_MAX = 4                # owner 2026-12-15, E733: first federation 4 in every round (was 3; E691)
ARTIFACT_DISCARD = 6                 # engine.rs ARTIFACT_EXAMINE_POWER_COST
ARTIFACT_KEEP = 6                    # owner 2026-12-15, E734: first-federation satellites 4 (E733) + bowl floor 2 (was 5)
ARTIFACT_EXEMPT = frozenset({2})     # +2 tokens to bowl III every income (engine.rs income, artifacts 2)
ARTIFACT_LAST_ROUND = 5
GAIA2_TOKENS = 3                     # research_tracks.toml GaiaProject level 2 power_tokens
RESEARCH_KNOWLEDGE = 4


def _tp():
    import teacher_patches
    return teacher_patches


def _acting(snapshot):
    """(state, actor) when an action-phase decision of a player is open, else None."""
    actor = snapshot.get('player')
    state = snapshot.get('state') or {}
    if actor is None or 'ActionPhase' not in str(state.get('phase')):
        return None
    return state, actor


def _remember(tp, snapshot, result, out):
    """The ban wrapper sits outside fed_remember_scores: keep the ranking federation-N goals read banned too (184 Ambas R3)."""
    remembered = tp._fed_scores.get(id(snapshot))
    if remembered is not None and len(remembered) == len(result):
        tp._fed_scores[id(snapshot)] = [result[i] if i in out else s for i, s in enumerate(remembered)]


def ts_cheap_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    from economy.teacher import neighbors
    from strategy_teacher import kind
    state, actor = found
    player = state['players'][actor]
    out = set()
    for i, candidate in enumerate(snapshot['candidates']):
        action = candidate['action']
        if action.get('type') == 'Upgrade' and kind(action.get('to')) == 'TradingStation' \
                and not neighbors(state, player, action['coord']):
            out.add(i)
    if not out:
        return scores
    tp = _tp()
    result = tp._block_out(scores, out, 'owner 2026-12-13: no 6-credit trading station (no neighbour within 2)')
    if result is not scores:
        tp.switch_hit('ts_cheap', snapshot)
        _remember(tp, snapshot, result, out)
    return result


def nav_first_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    from current_actions.conservation import blocked
    from economy.teacher import range_qic
    state, actor = found
    player = state['players'][actor]
    tp = _tp()
    if 'navigation' not in tp._faction_tracks(player):
        return scores
    level = player['research_tracks']['navigation']
    if player['resources']['knowledge'] < NAV_COST or level >= NAV_MAX:
        return scores
    actions = [c['action'] for c in snapshot['candidates']]
    if not any(a.get('type') == 'ResearchAdvance' and a.get('track') == 'Navigation' and not blocked(scores[j])
               for j, a in enumerate(actions)):
        return scores
    plus = dict(player, research_tracks=dict(player['research_tracks'], navigation=level + 1))
    out = set()
    for i, action in enumerate(actions):
        coord = action.get('coord')
        if not coord or not (action.get('type') in RANGE_TYPES or action.get('type') == 'PowerAction'):
            continue
        try:
            if range_qic(state, player, coord) > range_qic(state, plus, coord):
                out.add(i)
        except Exception:
            continue
    if not out:
        return scores
    result = tp._block_out(scores, out, 'owner 2026-12-13: Navigation first, not QIC for range (knowledge >= 4)')
    if result is not scores:
        tp.switch_hit('nav_first', snapshot)
        _remember(tp, snapshot, result, out)
    return result


def source_tracks_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    from current_actions.conservation import blocked
    from research_plans.teacher import research_track
    state, actor = found
    player = state['players'][actor]
    tp = _tp()
    # Caps (mj01 Economy 2, MJ01-10) apply to the prune_tracks extras too: prune_tracks reads TRACK_CAPS only,
    # so Taklons Economy 3-4 would pass through it.
    caps = tp._track_caps(player, state=state)
    allowed = {t for t in set(tp._faction_tracks(player)) | set(tp.prune_tracks(player, state, actor))
               if player['research_tracks'].get(t, 0) < caps.get(t, 5)}
    families = {}
    for i, candidate in enumerate(snapshot['candidates']):
        action = candidate['action']
        try:
            track = research_track(state, action)
        except Exception:
            continue
        key = tp.TRACK_KEYS.get(track) if track else None
        if key is None:
            continue
        # The tile stays in the family key: only the track of one and the same tile is decided here. Between
        # different tiles the tile prune decides (owner E369: good tile + middling track >= middling tile + good track).
        choice = action.get('tech_tile_choice') if isinstance(action.get('tech_tile_choice'), dict) else {}
        base = {k: v for k, v in action.items() if k not in ('track', 'tech_tile_choice')}
        base['_tile'] = [choice.get('kind'), choice.get('tile')]
        family = json.dumps(base, sort_keys=True, default=str)
        families.setdefault(family, []).append((i, key))
    out = set()
    for members in families.values():
        live_members = [(i, key) for i, key in members if not blocked(scores[i])]
        if any(key in allowed for _, key in live_members):
            out.update(i for i, key in live_members if key not in allowed)
    if not out:
        return scores
    result = tp._block_out(scores, out, 'owner 2026-12-16: research only on the faction source tracks (source_tracks, E809)')
    if result is not scores:
        tp.switch_hit('source_tracks', snapshot)
        _remember(tp, snapshot, result, out)
    return result


def ore_credit_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    out = {i for i, candidate in enumerate(snapshot['candidates'])
           if candidate['action'].get('type') == 'FreeAction' and candidate['action'].get('kind') == 'OreToCredit'}
    if not out:
        return scores
    tp = _tp()
    result = tp._block_out(scores, out, 'owner 2026-12-17: no ore to credits (ore_credit, E816)')
    if result is not scores:
        tp.switch_hit('ore_credit', snapshot)
        _remember(tp, snapshot, result, out)
    return result


FED_TOKEN_REASON = 'fed_token_e871 (E879): the federation token with the highest E871 value'


def _free_mine_cost(state, player):
    """Charges to make the cheapest empty site buildable: terraform ore, or one QIC for a Gaia planet."""
    import guide_value as gv
    from economy.teacher import RING, ORE_PER_STEP
    tp = _tp()
    ore_step = gv.CHARGE['ore'] * ORE_PER_STEP[player['research_tracks'].get('terraforming', 0)]
    best = None
    for cell in state['board']['hexes'].values():
        if not cell.get('planet') or cell.get('structures'):
            continue
        kind = cell['planet']['planet_type']
        if kind in RING:
            cost = tp._terraform_steps(state, player, kind) * ore_step
        elif kind == 'Gaia':
            cost = gv.CHARGE['qic']
        else:
            continue
        if best is None or cost < best:
            best = cost
    return ore_step if best is None else best


def fed_token_value(state, player, kind, satellites):
    """E871 value of federation token `kind` in charges at this round (VP x guide_value.charges_per_vp)."""
    import guide_value as gv
    cpv = gv.charges_per_vp(state)
    C = gv.CHARGE
    T = gv.TOKEN
    power = player['resources']['power']
    left = power['bowl1'] + power['bowl2'] + power['bowl3']
    if player.get('faction') != 'Ivits':     # Ivits satellites cost QIC, not power tokens
        left -= satellites
    room = max(0, gv.tokens_needed(player) - left)
    if kind == 15:
        # E871: 18 minus the cheapest empty site's terraform ore (QIC 7 for a Gaia planet); codex debate 1/1
        return 18.0 - _free_mine_cost(state, player)
    values = {
        1: 12*cpv,
        2: 8*cpv + C['qic'],
        3: 8*cpv + T*min(2, room),
        4: 7*cpv + 2*C['ore'],
        5: 7*cpv + 6*C['credits'],
        6: 6*cpv + 2*C['knowledge'],
        7: C['ore'] + C['knowledge'] + 2*C['credits'],
        16: C['ore'] + C['knowledge'] + 2*C['credits'],
        8: 8*cpv + 8*C['credits'],
        9: 12*cpv,
        10: 4*cpv + 4*C['knowledge'],
        11: 4*cpv + 2*C['ore'] + C['qic'],
        12: 30.0,                            # E871 tech tile 30 (LF01)
        13: 7*cpv + 2*2 + T*min(2, room),    # two tokens in bowl III, 2 charges each
        14: 18.0,
    }
    return values.get(kind)


def fed_family_key(action):
    """8-hex id of a federation route (hexes + satellite hexes), as fed_token_e871 groups them."""
    import hashlib
    return hashlib.sha1(json.dumps([action.get('hexes'), action.get('satellite_hexes')]).encode()).hexdigest()[:8]


def fed_token_e871_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    if not 1 <= state['round'] <= 5:
        return scores
    from current_actions.conservation import blocked
    player = state['players'][actor]
    groups = {}
    for i, candidate in enumerate(snapshot['candidates']):
        action = candidate['action']
        if action.get('type') == 'FormFederation' and not blocked(scores[i]):
            groups.setdefault(json.dumps([action.get('hexes'), action.get('satellite_hexes')]), []).append(i)
    out = set()
    tops = {}
    for members in groups.values():
        if len(members) < 2:
            continue
        values = []
        for i in members:
            action = snapshot['candidates'][i]['action']
            values.append(fed_token_value(state, player, (action.get('token') or {}).get('kind'),
                                          len(action.get('satellite_hexes') or [])))
        if any(v is None for v in values):
            continue
        best = max(values)
        family_out = {i for i, v in zip(members, values) if v < best - 1e-9}
        top = max(members, key=lambda i: (scores[i][0], -i))
        if family_out and top in family_out:
            tops[top] = fed_family_key(snapshot['candidates'][top]['action'])
        out |= family_out
    if not out:
        return scores
    tp = _tp()
    result = tp._block_out(scores, out - set(tops), FED_TOKEN_REASON)
    for i, key in sorted(tops.items()):
        result = tp._block_out(result, {i}, f'fed_token_e871 top {key}')
    if result is not scores:
        if tops:
            tp.switch_hit('fed_token_e871', snapshot)
        _remember(tp, snapshot, result, out)
    return result


def install_fed_token_e871():
    tp = _tp()
    tp._guide['fed_token_e871'] = True
    tp._wrap_rank('_fed_token_e871', fed_token_e871_scores)


def first_sat_max(state):
    """Satellite cap of the first federation: 4 in every round (E733)."""
    return FED_SAT_FIRST_MAX


def fed_sat_limit(state, actor):
    first = _tp()._federations_formed(state['players'][actor]) == 0
    return first_sat_max(state) if first else FED_SAT_MAX


def fed_sat_ok(state, actor, action):
    """False for a FormFederation over the satellite cap or with more than FED_BUILDINGS_MAX buildings (E773);
    also used by capped_critical_paths (E693)."""
    if action.get('type') != 'FormFederation':
        return True
    return (len(action.get('satellite_hexes') or []) <= fed_sat_limit(state, actor)
            and len(action.get('hexes') or []) <= FED_BUILDINGS_MAX)


def capped_paths(snapshot, paths):
    """A follow-up proof (state identity -> required action identities) without federations over the satellite cap
    (fed_sat5 leak, lab 184b Xenos R3, E693). A state whose required federations are all over the cap is dropped;
    when no federation state is left, the ore->power steps that only led there go too. Other keys stay as they are
    (free_conversions' "allowed, no follow-up" key holds an empty set and is kept)."""
    import json
    if not paths:
        return paths
    actor = snapshot['player']
    state = snapshot['state']
    def over(identity):
        try:
            action = json.loads(identity)
        except (TypeError, ValueError):
            return False
        return isinstance(action, dict) and not fed_sat_ok(state, actor, action)
    out, dropped_fed_state, kept_fed_state = {}, False, False
    for key, required in paths.items():
        kept = {r for r in required if not over(r)}
        if required and not kept:
            dropped_fed_state = True
            continue
        if any(json.loads(r).get('type') == 'FormFederation' for r in kept if r.startswith('{')):
            kept_fed_state = True
        out[key] = kept
    if dropped_fed_state and not kept_fed_state:
        for key, required in list(out.items()):
            rest = {r for r in required if '"OreToPowerBowl3"' not in r}
            if required and not rest:
                del out[key]
            else:
                out[key] = rest
    return out


def _capped(fn, fallback):
    """Wrap a proof function; when the cap empties a real proof and fn is free_conversions' wrapper, return its
    "allowed, no follow-up" answer instead of an empty (= blocked) one."""
    inner = getattr(fn, '__wrapped__', None)
    def wrapped(env, snapshot, *rest):
        result = capped_paths(snapshot, fn(env, snapshot, *rest))
        if not result and inner is not None:
            return {fallback: set()}
        return result
    wrapped.__wrapped__ = inner if inner is not None else fn
    wrapped._fed_sat5 = True
    return wrapped


def install_follow_up_cap():
    """Patch every holder of the QIC follow-up proofs (the baseline is frozen, FROZEN.json): conservation and
    resource_plans.funding share critical_paths (as install_free_conversions does), four_factions.teacher has
    critical_proofs for the native factions."""
    from current_actions import conservation
    import resource_plans.funding as funding
    import four_factions.teacher as native
    fallback = getattr(_tp(), '_NOT_BLOCKED', '')
    if not getattr(conservation.critical_paths, '_fed_sat5', False):
        paths = _capped(conservation.critical_paths, fallback)
        conservation.critical_paths = paths
        funding.critical_paths = paths
    if not getattr(native.critical_proofs, '_fed_sat5', False):
        native.critical_proofs = _capped(native.critical_proofs, fallback)


def fed_sat5_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    tp = _tp()
    out = set()
    for i, candidate in enumerate(snapshot['candidates']):
        if not fed_sat_ok(state, actor, candidate['action']):
            out.add(i)
    if not out:
        return scores
    result = tp._block_out(scores, out, 'owner 2026-12-13/12-15/12-16: federation satellites at most 4 (first) / 5, buildings at most 5')
    if result is not scores:
        tp.switch_hit('fed_sat5', snapshot)
        _remember(tp, snapshot, result, out)
    return result


def artifact_refill_ok(state, actor, action):
    """False for an Artifact that would leave the seat short of its first federation's tokens (item 4)."""
    if action.get('type') != 'ExamineArtifact' or action.get('artifact') in ARTIFACT_EXEMPT:
        return True
    if not 1 <= (state.get('round') or 0) <= ARTIFACT_LAST_ROUND:
        return True
    tp = _tp()
    player = state['players'][actor]
    if tp._federations_formed(player) > 0:
        return True
    left = max(0, tp._bowl_tokens(player) - ARTIFACT_DISCARD)
    gaia = player['research_tracks']['gaia']
    refill = GAIA2_TOKENS if gaia < 2 and player['resources']['knowledge'] >= RESEARCH_KNOWLEDGE * (2 - gaia) else 0
    return left + refill >= ARTIFACT_KEEP


def artifact_refill_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    out = {i for i, c in enumerate(snapshot['candidates']) if not artifact_refill_ok(state, actor, c['action'])}
    if not out:
        return scores
    tp = _tp()
    result = tp._block_out(scores, out, 'owner 2026-12-15: no artifact without 6 tokens left or refilled before the first federation')
    if result is not scores:
        tp.switch_hit('artifact_refill', snapshot)
        _remember(tp, snapshot, result, out)
    return result


FED_BY_ROUND = 3
PLAN_FROM_ROUND = 2
UPGRADE_PATH = {'TradingStation': ('TradingStation',), 'PlanetaryInstitute': ('TradingStation', 'PlanetaryInstitute')}


def _fed_plan_moves(tp, snapshot):
    """coord -> allowed upgrade targets (None: any build there) over every federation-plan-* goal; {} without a plan."""
    allowed = {}
    for plan in tp.fed_plan_goals(snapshot):
        for step in plan.steps:
            coord = str(step.coord) if step.coord is not None else None
            if coord is None:
                continue
            if step.family == 'upgrade':
                if allowed.get(coord, ()) is not None:
                    allowed[coord] = tuple(allowed.get(coord, ())) + UPGRADE_PATH.get(step.target, (step.target,))
            else:
                allowed[coord] = None
    return allowed


def fed_by_r3_scores(env, snapshot, scores):
    """Item 5: rounds 1-3 before the first federation. A capped legal federation is formed now (only federations and free
    actions stay); from round 2, with a federation plan, no building move off the plan, no artifact, no pass while a plan
    move is open."""
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    if not 1 <= (state.get('round') or 0) <= FED_BY_ROUND:
        return scores
    tp = _tp()
    player = state['players'][actor]
    if tp._federations_formed(player) > 0:
        return scores
    from current_actions.conservation import blocked
    actions = [c['action'] for c in snapshot['candidates']]
    live = [i for i in range(len(actions)) if not blocked(scores[i])]
    feds = [i for i in live if actions[i].get('type') == 'FormFederation' and fed_sat_ok(state, actor, actions[i])]
    if feds:
        out = {i for i in live if actions[i].get('type') not in ('FormFederation', 'FreeAction')}
        why = 'owner 2026-12-14: first federation by round 3, form it now'
    else:
        if state['round'] < PLAN_FROM_ROUND:
            return scores
        allowed = _fed_plan_moves(tp, snapshot)
        if not allowed:
            return scores
        out, on_plan, off_plan = set(), [], set()
        for i in live:
            a = actions[i]
            kind = a.get('type')
            coord = a.get('coord')
            if kind == 'ExamineArtifact':
                out.add(i)
            elif coord is not None and kind not in ('FormFederation', 'ChargePower'):
                coord = str(coord)
                if coord not in allowed:
                    off_plan.add(i)
                elif kind == 'Upgrade' and allowed[coord] is not None and a.get('to') not in allowed[coord]:
                    off_plan.add(i)
                else:
                    on_plan.append(i)
        if on_plan:         # owner 2026-12-16, E749: no live plan move -> building moves are not blocked (only artifacts)
            out |= off_plan
            out |= {i for i in live if actions[i].get('type') == 'Pass'}
        why = 'owner 2026-12-14: first federation by round 3, building moves only on the federation plan'
    # owner 2026-12-16, E749: the mine on the own formed Gaia planet is never blocked
    if out:
        formed = {str(c) for c in tp._formed_gaia_hexes(state, actor)}
        out = {i for i in out if not (actions[i].get('type') == 'Build' and str(actions[i].get('coord')) in formed)}
    if not out:
        return scores
    result = tp._block_out(scores, out, why)
    if result is not scores:
        tp.switch_hit('fed_by_r3', snapshot)
        _remember(tp, snapshot, result, out)
    return result


BURN_FLOOR = 5
BURN_FLOOR_BY_FACTION = {'Nevlas': 6, 'Taklons': 4}
BURN_EXEMPT = frozenset({'Ivits', 'Itars'})
BURN_LAST_ROUND = 5
BURN_MIN_BOWL3 = 3


POWER_ACTION_COST = {1: 7, 2: 5, 3: 4, 4: 4, 5: 4, 6: 3, 7: 3}
FOLLOW_UP_MARK = 'native-legal follow-up '


def _burn_floor(player):
    """The faction's token floor, or None when the faction is exempt."""
    faction = player.get('faction')
    if faction in BURN_EXEMPT:
        return None
    return BURN_FLOOR_BY_FACTION.get(faction, BURN_FLOOR)


def _follow_up_power_action(reason):
    """The power action id a burn's purpose reason names, or None."""
    import json
    start = str(reason).find(FOLLOW_UP_MARK)
    if start < 0:
        return None
    start += len(FOLLOW_UP_MARK)
    end = str(reason).find('}', start)
    if end < 0:
        return None
    try:
        obj = json.loads(str(reason)[start:end + 1])
    except ValueError:
        return None
    if not isinstance(obj, dict) or obj.get('type') != 'PowerAction':
        return None
    return obj.get('id')


def burn_floor_ok(state, actor, action):
    """False for a BurnPower that leaves fewer bowl tokens than the faction's adequate count (item 6)."""
    if action.get('type') != 'FreeAction' or action.get('kind') != 'BurnPower':
        return True
    if not 1 <= (state.get('round') or 0) <= BURN_LAST_ROUND:
        return True
    player = state['players'][actor]
    floor = _burn_floor(player)
    if floor is None:
        return True
    count = action.get('count') or 1
    if _tp()._bowl_tokens(player) - count < floor:
        return False
    power = player['resources']['power']
    bowl3 = (power.get('bowl3') or 0) + (3 if power.get('brainstone') == 'Area3' else 0)
    return bowl3 + count >= BURN_MIN_BOWL3


def _orphan_burn(state, actor, action, reason, tp):
    """True when the burn's purpose is a power action that would need further burns below the floor."""
    cost = POWER_ACTION_COST.get(_follow_up_power_action(reason))
    if cost is None or not 1 <= (state.get('round') or 0) <= BURN_LAST_ROUND:
        return False
    player = state['players'][actor]
    floor = _burn_floor(player)
    if floor is None:
        return False
    power = player['resources']['power']
    bowl3 = (power.get('bowl3') or 0) + (3 if power.get('brainstone') == 'Area3' else 0)
    count = action.get('count') or 1
    extra = cost - (bowl3 + count)
    return extra > 0 and tp._bowl_tokens(player) - count - extra < floor


def burn_floor_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    from current_actions.conservation import blocked
    tp = _tp()
    out = set()
    for i, c in enumerate(snapshot['candidates']):
        action = c['action']
        if not burn_floor_ok(state, actor, action):
            out.add(i)
        elif (action.get('type') == 'FreeAction' and action.get('kind') == 'BurnPower'
              and not blocked(scores[i]) and _orphan_burn(state, actor, action, scores[i][1], tp)):
            out.add(i)
    if not out:
        return scores
    result = tp._block_out(scores, out, 'owner 2026-12-14: burn only down to the adequate tokens (5, Nevlas 6, Taklons 4)')
    if result is not scores:
        tp.switch_hit('burn_floor', snapshot)
        _remember(tp, snapshot, result, out)
    return result


PROTO_TF_REASON = 'owner 2026-12-16: no ProtoPlanet mine with Terraforming level 0'
PROTO_TF_TYPES = ('Build', 'RoundBoosterTerraformBuild', 'TwilightRangeBuild', 'PowerAction')


def _is_proto(state, coord):
    hexes = ((state.get('board') or {}).get('hexes') or {})
    planet = (hexes.get(str(coord)) or {}).get('planet') or {}
    return planet.get('planet_type') == 'ProtoPlanet'


def _bonus_coords(action):
    """Every bonus_build_coord at the top level or one level down inside a dict value."""
    found = [action.get('bonus_build_coord')]
    for value in action.values():
        if isinstance(value, dict):
            found.append(value.get('bonus_build_coord'))
    return [c for c in found if c is not None]


def _three_step_token(action):
    """True when the action's top-level bonus mine is the 3-step federation token (kind 14, Eclipse ship)."""
    kind = action.get('type')
    if kind == 'FormFederation':
        token = action.get('token') or {}
        return token.get('ship') == 'Eclipse' or (token.get('source') == 'Supply' and token.get('kind') == 14)
    if kind == 'TwilightReplayFederationToken':
        return action.get('token_kind') == 14
    if kind == 'ExamineArtifact':
        return action.get('copy_federation_token_kind') == 14
    return False


def proto_tf_ok(state, actor, action):
    """False for a mine on a ProtoPlanet while the player's Terraforming track is level 0 (item 8)."""
    kind = action.get('type') or ''
    blocked = False
    if kind != 'FormFederation' and (kind in PROTO_TF_TYPES or kind.endswith('Build')):
        coord = action.get('coord')
        blocked = coord is not None and _is_proto(state, coord)
    if not blocked:
        top = action.get('bonus_build_coord')
        for coord in _bonus_coords(action):
            if coord == top and top is not None and _three_step_token(action):
                continue
            if _is_proto(state, coord):
                blocked = True
                break
    if not blocked:
        return True
    tracks = (state['players'][actor].get('research_tracks') or {})
    return (tracks.get('terraforming') or 0) != 0


def proto_tf_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    tp = _tp()
    out = {i for i, c in enumerate(snapshot['candidates']) if not proto_tf_ok(state, actor, c['action'])}
    if not out:
        return scores
    result = tp._block_out(scores, out, PROTO_TF_REASON)
    if result is not scores:
        tp.switch_hit('proto_tf', snapshot)
        _remember(tp, snapshot, result, out)
    return result


FED_ADJ_LAST_ROUND = 5
FED_ADJ_REASON = 'owner 2026-12-16: no mine next to an own federation (fed_adjacent)'


def fed_adjacent_ok(state, actor, action):
    """False for a mine on a hex next to an own federated hex in rounds 1-5, Ivits exempt (item 11)."""
    if (state.get('round') or 0) > FED_ADJ_LAST_ROUND:
        return True
    player = state['players'][actor]
    if player.get('faction') == 'Ivits':
        return True
    federated = {str(h) for h in player.get('federated_hexes') or ()}
    if not federated:
        return True
    kind = action.get('type') or ''
    coords = []
    if kind != 'FormFederation' and (kind in PROTO_TF_TYPES or kind.endswith('Build')):
        if action.get('coord') is not None:
            coords.append(str(action['coord']))
    coords.extend(str(c) for c in _bonus_coords(action))
    tp = _tp()
    near = [c for c in coords if any(tp._hex_distance(c, f) == 1 for f in federated)]
    return not near


def fed_adjacent_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    tp = _tp()
    out = {i for i, c in enumerate(snapshot['candidates']) if not fed_adjacent_ok(state, actor, c['action'])}
    if not out:
        return scores
    result = tp._block_out(scores, out, FED_ADJ_REASON)
    if result is not scores:
        tp.switch_hit('fed_adjacent', snapshot)
        _remember(tp, snapshot, result, out)
    return result


APPROACH_LAST_ROUND = 4
APPROACH_NEAR = 2
APPROACH_REASON = 'owner 2026-12-16: get closer to the opponents when no building is near one (approach)'


def _approach_banned(tp, state, actor, snapshot):
    """Indices of mine candidates to ban under item 12 (empty when it does not apply)."""
    if (state.get('round') or 0) > APPROACH_LAST_ROUND:
        return set()
    opp = []
    own = []
    for p, pl in enumerate(state['players']):
        coords = [str(s['hex']) for s in (pl.get('structures') or ()) if s.get('hex') is not None]
        (own if p == actor else opp).extend(coords)
    if not opp:
        return set()

    def near(c):
        return min(tp._hex_distance(str(c), o) for o in opp)

    if any(near(h) <= APPROACH_NEAR for h in own):
        return set()
    exempt = set(_fed_plan_moves(tp, snapshot)) | {str(c) for c in tp._formed_gaia_hexes(state, actor)}
    cands = {}
    for i, c in enumerate(snapshot['candidates']):
        a = c['action']
        kind = a.get('type') or ''
        if kind == 'FormFederation' or not (kind in PROTO_TF_TYPES or kind.endswith('Build')):
            continue
        if a.get('coord') is None or str(a['coord']) in exempt:
            continue
        cands[i] = near(a['coord'])
    if not cands:
        return set()
    best = min(cands.values())
    limit = APPROACH_NEAR if best <= APPROACH_NEAR else best
    return {i for i, d in cands.items() if d > limit}


def approach_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    tp = _tp()
    out = _approach_banned(tp, state, actor, snapshot)
    if not out:
        return scores
    result = tp._block_out(scores, out, APPROACH_REASON)
    if result is not scores:
        tp.switch_hit('approach', snapshot)
        _remember(tp, snapshot, result, out)
    return result


RANGE_SITE_REASON = 'owner 2026-12-21: QIC range jumps only onto a federation-plan site (range_site, E858)'


def _range_site_banned(tp, state, actor, snapshot):
    """Indices of mine candidates that need range QIC off a federation-plan site (item 22)."""
    from economy.teacher import range_qic
    player = state['players'][actor]
    plan = _fed_plan_moves(tp, snapshot)
    exempt = {c for c in plan if plan[c] is None} | {str(c) for c in tp._formed_gaia_hexes(state, actor)}
    out = set()
    for i, c in enumerate(snapshot['candidates']):
        a = c['action']
        kind = a.get('type') or ''
        if kind == 'FormFederation' or not (kind in tp.TARGET_MINE_TYPES or (kind == 'PowerAction' and a.get('coord') is not None)):
            continue
        if a.get('coord') is None or str(a['coord']) in exempt:
            continue
        bonus = 3 if kind in ('RoundBoosterRangeBuild', 'TwilightRangeBuild') else 0
        try:
            if range_qic(state, player, a['coord'], bonus) > 0:
                out.add(i)
        except Exception:
            continue
    return out


_RS_FREE = [None]      # the root decision where teacher_patches._rs_queue_free lifted range_site (E909)


def _root_key(snapshot):
    return (snapshot.get('decision_id'), snapshot.get('player'), hash(json.dumps(snapshot['state'], sort_keys=True)))


def range_site_free(snapshot):
    _RS_FREE[0] = _root_key(snapshot)


def _range_site_lifted(snapshot):
    key = _RS_FREE[0]
    return key is not None and key[:2] == (snapshot.get('decision_id'), snapshot.get('player')) and key == _root_key(snapshot)


def range_site_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found or _range_site_lifted(snapshot):
        return scores
    state, actor = found
    tp = _tp()
    out = _range_site_banned(tp, state, actor, snapshot)
    if not out:
        return scores
    result = tp._block_out(scores, out, RANGE_SITE_REASON)
    if result is not scores:
        tp.switch_hit('range_site', snapshot)
        _remember(tp, snapshot, result, out)
    return result


ORE_TERRAFORM_MIN_SPENT = 4      # the mine's 1 ore + more than 2 terraform ore (owner 2026-12-16: at most 2 terraform ore per mine)
ORE_TERRAFORM_REASON = 'B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1): at most 2 ore of terraforming per mine, every level; Darkanians without terraforming supply in round 1 excepted (ore_terraform)'

FED_GATHER_FACTIONS = frozenset({'Ambas', 'Itars'})
FED_GATHER_LAST_ROUND = 3
FED_GATHER_LINK = 2
FED_GATHER_REASON = 'owner 2026-12-16: Ambas and Itars build mines next to their main building group until the first federation (fed_gather)'
FED_GATHER_POWER = {'Mine': 1, 'TradingStation': 2, 'ResearchLab': 2, 'PlanetaryInstitute': 3, 'Academy': 3}


def _live_mines(snapshot, scores):
    """{index: coord} of live mine candidates (same test as approach)."""
    from current_actions.conservation import blocked
    found = {}
    for i, c in enumerate(snapshot['candidates']):
        a = c['action']
        kind = a.get('type') or ''
        if kind == 'FormFederation' or not (kind in PROTO_TF_TYPES or kind.endswith('Build')):
            continue
        if a.get('coord') is None or blocked(scores[i]):
            continue
        found[i] = str(a['coord'])
    return found


def _ore_terraform_banned(state, actor, snapshot, scores, ore_after, darkanian_supply):
    """Mine candidates (live mines and PowerAction with a coord) that spend >= 4 ore (more than 2 terraform ore beyond the mine's 1), every terraforming level; ore_after(i) = ore after candidate i."""
    player = state['players'][actor]
    if player.get('faction') == 'Darkanians' and state.get('round') == 1 and darkanian_supply() == 0:
        return set()
    from current_actions.conservation import blocked
    cands = set(_live_mines(snapshot, scores))
    for i, c in enumerate(snapshot['candidates']):
        a = c['action']
        if a.get('type') == 'PowerAction' and a.get('coord') is not None and not blocked(scores[i]):
            cands.add(i)
    if not cands:
        return set()
    ore_now = (player.get('resources') or {}).get('ore') or 0
    return {i for i in cands if ore_now - ore_after(i) >= ORE_TERRAFORM_MIN_SPENT}


TF_SUPPLY_REASON = 'owner 2026-12-16: no mine without a 3-ore terraform step is left, pass with the terraform or range booster (ore_terraform supply, E793)'


def _supply_pass_banned(state, snapshot, scores, out):
    """Rounds 1-2, every live mine banned by ore_terraform and a live terraform/range booster pass exists: the other live passes."""
    if (state.get('round') or 0) > 2:
        return set()
    mines = _live_mines(snapshot, scores)
    if any(i not in out for i in mines):
        return set()
    from current_actions.conservation import blocked
    tp = _tp()
    passes = {}
    for i, c in enumerate(snapshot['candidates']):
        a = c['action']
        if a.get('type') == 'Pass' and not blocked(scores[i]):
            passes[i] = a.get('booster_id')
    wanted = {tp.TERRA_B, tp.RANGE_B}
    if not any(b in wanted for b in passes.values()):
        return set()
    return {i for i, b in passes.items() if b not in wanted}


TF_RESERVE_BOWL3 = 3
TF_RESERVE_LAST_ROUND = 3
TF_RESERVE_REASON = 'owner 2026-12-16: no mine without a 3-ore terraform step is left, keep bowl III at 3 for next round terraform power action (tf_reserve, E797)'


def _tf_reserve_banned(state, actor, snapshot, scores, out, bowl3_after):
    """Rounds 1-3, every live mine banned by ore_terraform: power actions (not the 1/2 terraform ones) and power FreeActions that leave bowl III under 3."""
    if not 1 <= (state.get('round') or 0) <= TF_RESERVE_LAST_ROUND or not out:
        return set()
    if any(i not in out for i in _live_mines(snapshot, scores)):
        return set()
    from current_actions.conservation import blocked
    now = (((state['players'][actor].get('resources') or {}).get('power')) or {}).get('bowl3') or 0
    banned = set()
    for i, c in enumerate(snapshot['candidates']):
        a = c['action']
        if blocked(scores[i]):
            continue
        kind = a.get('type')
        if kind == 'PowerAction':
            spends = a.get('id') not in (2, 6)
        elif kind == 'FreeAction':
            spends = str(a.get('kind') or '').startswith('Power')
        else:
            spends = False
        if spends:
            after = bowl3_after(i)
            if after < TF_RESERVE_BOWL3 and after < now:
                banned.add(i)
    return banned


def ore_terraform_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    tp = _tp()

    def ore_after(i):
        after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())
        return (after['state']['players'][actor]['resources'] or {}).get('ore') or 0

    def bowl3_after(i):
        after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())
        return ((after['state']['players'][actor]['resources'] or {}).get('power') or {}).get('bowl3') or 0

    out = _ore_terraform_banned(state, actor, snapshot, scores, ore_after, lambda: tp.darkanian_terraforming(snapshot))
    if not out:
        return scores
    result = tp._block_out(scores, out, ORE_TERRAFORM_REASON)
    if result is not scores:
        tp.switch_hit('ore_terraform', snapshot)
        _remember(tp, snapshot, result, out)
    extra = _supply_pass_banned(state, snapshot, scores, out)
    if extra:
        supplied = tp._block_out(result, extra, TF_SUPPLY_REASON)
        if supplied is not result:
            tp.switch_hit('ore_terraform_supply', snapshot)
            _remember(tp, snapshot, supplied, extra)
            result = supplied
    reserve = _tf_reserve_banned(state, actor, snapshot, scores, out, bowl3_after)
    if reserve:
        reserved = tp._block_out(result, reserve, TF_RESERVE_REASON)
        if reserved is not result:
            tp.switch_hit('tf_reserve', snapshot)
            _remember(tp, snapshot, reserved, reserve)
            result = reserved
    return result


def _structure_power(kind):
    if isinstance(kind, dict):
        kind = 'Academy' if 'Academy' in kind else None
    return FED_GATHER_POWER.get(kind, 0)


def _main_group(tp, structures):
    """Hexes of the highest-power chain (link distance <= FED_GATHER_LINK); tie -> more structures."""
    items = [(str(s['hex']), _structure_power(s.get('kind'))) for s in structures]
    seen = set()
    best = None
    for start in range(len(items)):
        if start in seen:
            continue
        group, stack = [], [start]
        seen.add(start)
        while stack:
            k = stack.pop()
            group.append(k)
            for j in range(len(items)):
                if j not in seen and tp._hex_distance(items[k][0], items[j][0]) <= FED_GATHER_LINK:
                    seen.add(j)
                    stack.append(j)
        key = (sum(items[k][1] for k in group), len(group))
        if best is None or key > best[0]:
            best = (key, [items[k][0] for k in group])
    return best[1] if best else []


def _fed_gather_banned(tp, state, actor, snapshot, scores):
    player = state['players'][actor]
    if player.get('faction') not in FED_GATHER_FACTIONS or not 1 <= (state.get('round') or 0) <= FED_GATHER_LAST_ROUND:
        return set()
    if tp._federations_formed(player) != 0:
        return set()
    own = [s for s in (player.get('structures') or ()) if s.get('hex') is not None]
    main = _main_group(tp, own)
    if not main:
        return set()
    exempt = set(_fed_plan_moves(tp, snapshot)) | {str(c) for c in tp._formed_gaia_hexes(state, actor)}
    mines = {i: h for i, h in _live_mines(snapshot, scores).items() if h not in exempt}
    near = {i for i, h in mines.items() if min(tp._hex_distance(h, m) for m in main) <= FED_GATHER_LINK}
    if not near:
        return set()
    return set(mines) - near


def fed_gather_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    tp = _tp()
    out = _fed_gather_banned(tp, state, actor, snapshot, scores)
    if not out:
        return scores
    result = tp._block_out(scores, out, FED_GATHER_REASON)
    if result is not scores:
        tp.switch_hit('fed_gather', snapshot)
        _remember(tp, snapshot, result, out)
    return result


PA_FIRST_REASON = 'owner 2026-12-16: a power action before a 3+ power free conversion (pa_first)'
PA_FIRST_MIN_POWER = 3
# FreeActionKind strings (gaia-engine/src/rules/actions.rs as_str) -> power paid per unit (engine.rs free_action_cost)
PA_FIRST_RATES = {'PowerToQic': 4, 'PowerToOre': 3, 'PowerToKnowledge': 4, 'PowerToCredit': 1, 'PowerToOreAndCredit': 4}


def pa_first_ok(state, actor, action, live_power_action):
    """False for a power -> resource FreeAction spending 3+ power while a live PowerAction candidate exists (item 9)."""
    if not live_power_action or action.get('type') != 'FreeAction':
        return True
    rate = PA_FIRST_RATES.get(action.get('kind'))
    if rate is None:
        return True
    return rate * (action.get('count') or 1) < PA_FIRST_MIN_POWER


def _burn_route_exempt(env, snapshot, scores, state, actor, out, blocked):
    """Indices of `out` that are PowerToOre/PowerToCredit steps of the coach's proven burn route (E919)."""
    candidates = snapshot['candidates']
    steps = {i for i in out if candidates[i]['action'].get('type') == 'FreeAction'
             and candidates[i]['action'].get('kind') in ('PowerToOre', 'PowerToCredit') and not blocked(scores[i])}
    if not steps:
        return set()
    if not any(j not in steps and blocked(scores[j]) and 'complete verified power spend' in str(scores[j][1])
               for j in range(len(candidates))):
        return set()
    res = state['players'][actor]['resources']
    for k, c in enumerate(candidates):
        if c['action'].get('type') != 'PowerAction' or blocked(scores[k]):
            continue
        try:
            after = json.loads(env.preview_state_json(snapshot['decision_id'], k))['players'][actor]['resources']
        except Exception:
            return set()
        if after['ore'] > res['ore'] or after['credits'] > res['credits']:
            return set()
    return steps


def pa_first_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    from current_actions.conservation import blocked
    tp = _tp()
    candidates = snapshot['candidates']
    live_pa = any(c['action'].get('type') == 'PowerAction' and not blocked(scores[i]) for i, c in enumerate(candidates))
    if not live_pa:
        return scores
    out = {i for i, c in enumerate(candidates) if not pa_first_ok(state, actor, c['action'], live_pa)}
    if out and tp._guide.get('burn_route_r1') and state['round'] == 1 and env is not None:
        # E919 (owner 2027-01-02 delegated: pa_first kept, narrow R1 exemption): a conversion that is a step of the
        # coach's proven burn route (every other move blocked 'complete verified power spend') stays when no live
        # power action gives the missing ore/credits.
        exempt = _burn_route_exempt(env, snapshot, scores, state, actor, out, blocked)
        if exempt:
            out -= exempt
            tp.switch_hit('burn_route_r1', snapshot)
    if not out:
        return scores
    result = tp._block_out(scores, out, PA_FIRST_REASON)
    if result is not scores:
        tp.switch_hit('pa_first', snapshot)
        _remember(tp, snapshot, result, out)
    return result


SHIP_QIC_MAX = 1
SHIP_QIC_REASON = 'owner 2026-12-16: ship entry spends at most 1 QIC (E766)'


def ship_qic_ok(qic_before, qic_after):
    """False when a ship entry spends more than SHIP_QIC_MAX QIC (item 10)."""
    return qic_before - qic_after <= SHIP_QIC_MAX


def ship_qic_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found or env is None:
        return scores
    state, actor = found
    from current_actions.conservation import blocked
    tp = _tp()
    before = state['players'][actor]['resources']['qic']
    out = set()
    for i, c in enumerate(snapshot['candidates']):
        if c['action'].get('type') not in tp.SHIP_ENTRIES or blocked(scores[i]):
            continue
        try:
            after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())['state']['players'][actor]['resources']['qic']
        except Exception:
            continue
        if not ship_qic_ok(before, after):
            out.add(i)
    if not out:
        return scores
    result = tp._block_out(scores, out, SHIP_QIC_REASON)
    if result is not scores:
        tp.switch_hit('ship_qic', snapshot)
        _remember(tp, snapshot, result, out)
    return result


NEVLAS_KNOWLEDGE_MAX_BEFORE_PI = 2
NEVLAS_KNOWLEDGE_MAX_AFTER_PI = 1
NEVLAS_PI_KNOWLEDGE_REASON = 'owner 2026-12-16: Nevlas moves at most 2 tokens to the Gaia area (1 after the institute), only for the 4th knowledge (E777, E778)'


def nevlas_pi_knowledge_ok(faction, has_institute, knowledge, count):
    """False for a Nevlas power -> knowledge move above the cap (2 before the institute, 1 after) or one that does not complete a research step (item 13)."""
    if faction != 'Nevlas':
        return True
    cap = NEVLAS_KNOWLEDGE_MAX_AFTER_PI if has_institute else NEVLAS_KNOWLEDGE_MAX_BEFORE_PI
    return count <= cap and knowledge < RESEARCH_KNOWLEDGE <= knowledge + count


def nevlas_pi_knowledge_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    player = state['players'][actor]
    if player.get('faction') != 'Nevlas':
        return scores
    tp = _tp()
    has_institute = any(tp._structure_kind(s) == 'PlanetaryInstitute' for s in player.get('structures') or [])
    from current_actions.conservation import blocked
    knowledge = player['resources']['knowledge']
    out = set()
    for i, c in enumerate(snapshot['candidates']):
        a = c['action']
        if a.get('type') != 'FreeAction' or a.get('kind') != 'PowerToGaiaKnowledge' or blocked(scores[i]):
            continue
        if not nevlas_pi_knowledge_ok('Nevlas', has_institute, knowledge, a.get('count') or 0):
            out.add(i)
    if not out:
        return scores
    result = tp._block_out(scores, out, NEVLAS_PI_KNOWLEDGE_REASON)
    if result is not scores:
        tp.switch_hit('nevlas_pi_knowledge', snapshot)
        _remember(tp, snapshot, result, out)
    return result


HH_PI_ROUND = 4
HH_PI_ORE = 4                        # standard institute cost
HH_PI_CREDITS = 6


def _is_institute_upgrade(action):
    if action.get('type') != 'Upgrade':
        return False
    to = action.get('to')
    try:
        from strategy_teacher import kind
        return kind(to) == 'PlanetaryInstitute'
    except Exception:
        return to == 'PlanetaryInstitute'


def _outside_ts_moves(env, snapshot, state, actor, player, actions, live, tp):
    """Live trading station moves on a non-federated hex that leave the institute cost (4 ore, 6 credits), when the
    player owns no trading station outside its federations (owner 2026-12-14, E728)."""
    federated = {str(h) for h in player.get('federated_hexes') or []}
    for s in player.get('structures') or []:
        if tp._structure_kind(s) == 'TradingStation' and str(s['hex']) not in federated:
            return set()
    try:
        from strategy_teacher import kind
    except Exception:
        def kind(to):
            return next(iter(to)) if isinstance(to, dict) else to
    keep = set()
    for i in live:
        action = actions[i]
        if action.get('type') == 'Upgrade':
            if kind(action.get('to')) != 'TradingStation':
                continue
        elif action.get('type') != 'RebellionFreeTradingStation':
            continue
        if not action.get('coord') or str(action['coord']) in federated:
            continue
        after = json.loads(env.fork(snapshot['decision_id'], i).snapshot_json())['state']['players'][actor]['resources']
        if after['ore'] >= HH_PI_ORE and after['credits'] >= HH_PI_CREDITS:
            keep.add(i)
    return keep


def hh_pi_r4_scores(env, snapshot, scores):
    found = _acting(snapshot)
    if not found:
        return scores
    state, actor = found
    if (state.get('round') or 0) < HH_PI_ROUND:
        return scores
    player = state['players'][actor]
    if player.get('faction') != 'HadschHallas':
        return scores
    tp = _tp()
    if any(tp._structure_kind(s) == 'PlanetaryInstitute' for s in player.get('structures') or []):
        return scores
    from current_actions.conservation import blocked
    actions = [c['action'] for c in snapshot['candidates']]
    live = [i for i in range(len(actions)) if not blocked(scores[i])]
    if any(_is_institute_upgrade(actions[i]) for i in live):
        out = {i for i in live if not _is_institute_upgrade(actions[i]) and actions[i].get('type') != 'FreeAction'}
        reason = 'owner 2026-12-14: HadschHallas institute from round 4 when legal'
    else:
        keep = _outside_ts_moves(env, snapshot, state, actor, player, actions, live, tp)
        if not keep:
            return scores
        out = {i for i in live if i not in keep and actions[i].get('type') != 'FreeAction'}
        reason = 'owner 2026-12-14: HadschHallas trading station outside federations for the institute (E728)'
    if not out:
        return scores
    result = tp._block_out(scores, out, reason)
    if result is not scores:
        tp.switch_hit('hh_pi_r4', snapshot)
        _remember(tp, snapshot, result, out)
    return result


def install():
    tp = _tp()
    if os.environ.get('GAIA_RESOURCE_BALANCE') == '1':
        tp._guide['resource_balance'] = True
    tp._guide['income_all'] = 0.5     # E858 owner 2026-12-21, replaces E843 0.7 next round
    tp._guide['fed_progress_fixed'] = True
    tp._guide['leech_a'] = 0.0   # E866 owner 2026-12-21: leech gain removed from every building, +a only (a unset)
    import guide_value as gv
    gv.CHARGES_PER_VP.update({0: 1.0, 1: 1.0, 2: 1.2, 3: 1.4, 4: 1.6, 5: 1.8, 6: 2.0})   # E865 owner 2026-12-21
    # E851 (owner 2026-12-20): cheap TS total net gain 1.5 charges per round (E850 re-score, 3-credit TS only); round 1 not set (already +11 without it, owner to decide)
    tp._guide['station_gain'] = {2: -9.3, 3: -4.5, 4: -3.2, 5: -0.3}   # E860 refit under income_all 0.5 + fed_progress_fixed (scratch_214)
    tp._guide['station_gain_r6'] = 1.2
    tp._guide['burn_floor'] = True
    tp._guide['proto_tf'] = True
    tp._wrap_rank('_proto_tf', proto_tf_scores)
    tp._guide['fed_adjacent'] = True
    tp._wrap_rank('_fed_adjacent', fed_adjacent_scores)
    tp._guide['approach'] = True
    tp._wrap_rank('_approach', approach_scores)
    tp._guide['range_site'] = True
    tp._wrap_rank('_range_site', range_site_scores)
    tp._guide['ore_terraform'] = True
    tp._wrap_rank('_ore_terraform', ore_terraform_scores)
    tp._guide['fed_gather'] = True
    tp._wrap_rank('_fed_gather', fed_gather_scores)
    tp._guide['pa_first'] = True
    tp._wrap_rank('_pa_first', pa_first_scores)
    tp._guide['ship_qic'] = True
    tp._wrap_rank('_ship_qic', ship_qic_scores)
    tp._guide['nevlas_pi_knowledge'] = True
    tp._wrap_rank('_nevlas_pi_knowledge', nevlas_pi_knowledge_scores)
    tp._guide['hh_pi_r4'] = True
    tp._wrap_rank('_burn_floor', burn_floor_scores)
    tp._wrap_rank('_hh_pi_r4', hh_pi_r4_scores)
    tp._guide['fed_by_r3'] = True
    tp._wrap_rank('_fed_by_r3', fed_by_r3_scores)
    tp._guide['ts_cheap'] = True
    tp._guide['nav_first'] = True
    tp._guide['fed_sat5'] = True
    tp._guide['artifact_refill'] = True
    install_follow_up_cap()
    tp._wrap_rank('_artifact_refill', artifact_refill_scores)
    tp._wrap_rank('_fed_sat5', fed_sat5_scores)
    tp._wrap_rank('_ts_cheap', ts_cheap_scores)
    tp._wrap_rank('_nav_first', nav_first_scores)
    tp._guide['source_tracks'] = True
    tp._wrap_rank('_source_tracks', source_tracks_scores)
    tp._guide['ore_credit'] = True
    tp._wrap_rank('_ore_credit', ore_credit_scores)
    import prefilter
    prefilter.install()
