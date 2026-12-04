"""big_first (user 2026-12-04 「아이타 고칠거 없어?」, E540-E541): Itars build the institute or the knowledge academy in round 1.

Sources: one of the two in round 1 without exception (B18-S30, B07-S08), the lab alone is the weak opening (BGGO1-S11).  Lab 159 could
pay for either and the moves in between spent it.  While one of them can still be paid this round, moves after which none can be are
blocked, the pass too.  Which of the two is left to the comparisons: each gets one (teacher_patches.big_first_slot), and a rollout
of its own is held to its building (memory KEY).  Payable = bgg_openings.fixed.r1_reachable: the open power actions, terraforming
0->1 and the free conversions, no charge still to come.

Nevlas (user 2026-12-04 「네블라는 의회 고정이잖아」, E555): the institute alone, an academy does not end the rule.  Sources: the first
opening is institute + lab + mine (B8-03 (1)); with it a token in bowl III pays 2 (B08-S04).  The teacher built it in 3 of 26 games (E554)."""
import json

from fed_queue import action_phase

TARGETS = ('PlanetaryInstitute', 'Science')
FACTIONS = {'Itars': TARGETS, 'Nevlas': ('PlanetaryInstitute',)}
KEY = '_big_first'
NAME = 'big-first-'
TWO_ORE = 3     # power action: 4 power -> 2 ore
STEPS = {'PlanetaryInstitute': ('PlanetaryInstitute', 'TradingStation'),         # last step first
         'Science': ({'Academy': 'Science'}, 'ResearchLab', 'TradingStation')}


def _is(kind, target):
    return kind == ({'Academy': 'Science'} if target == 'Science' else target)


def built(player):
    academy = 'Science' in FACTIONS[player['faction']]      # either academy ends the rule where the academy is one of the buildings
    return any(s['kind'] == 'PlanetaryInstitute' or (academy and isinstance(s['kind'], dict) and 'Academy' in s['kind'])
               for s in player['structures'])


def applies(snapshot):
    if not action_phase(snapshot) or snapshot['state'].get('round') != 1:
        return False
    player = snapshot['state']['players'][snapshot['player']]
    return player['faction'] in FACTIONS and not built(player)


def _terraforming_banned(state, actor):
    import teacher_patches as tp
    wanted = tp.track_step_targets(state, actor) if state['round'] <= tp.TRACK_FIRST_LAST_ROUND else ()
    return bool(wanted) and 'Terraforming' not in wanted


def payable(state, actor, target, memo=None):
    """The building stands, or one of our sites can still be brought to it in this round."""
    import bgg_openings.fixed as fixed
    player = state['players'][actor]
    if any(_is(s['kind'], target) for s in player['structures']):
        return True
    key = None
    if memo is not None:
        key = json.dumps([target, player['resources'], player['structures'], player.get('research_tracks'), state.get('used_power_actions')],
                         sort_keys=True, default=str)
        if key in memo:
            return memo[key]
    start = STEPS[target][1:]
    sites = [s['hex'] for s in player['structures'] if s['kind'] == 'Mine' or s['kind'] in start]
    view = {'state': state, 'player': actor}
    counted = player
    if _terraforming_banned(state, actor):      # no way over Terraforming 0->1 (+2 ore) while track_first_scores bans that research (E557)
        tracks = player.get('research_tracks') or {}
        counted = {**player, 'research_tracks': {**tracks, 'terraforming': max(1, tracks.get('terraforming', 0))}}
    out = any(fixed.r1_reachable(state, counted, fixed.chain_need(view, hex_, target)) for hex_ in sites)
    if memo is not None:
        memo[key] = out
    return out


def open_targets(snapshot, only=None):
    """The buildings that can still be paid; just `only` while that one can."""
    found = [t for t in FACTIONS[snapshot['state']['players'][snapshot['player']]['faction']] if payable(snapshot['state'], snapshot['player'], t)]
    return [only] if only in found else found


def breaking(env, snapshot, live, targets):
    """Live candidates after which none of `targets` can be paid in this round any more."""
    actor, memo, out = snapshot['player'], {}, set()
    for i in live:
        if snapshot['candidates'][i]['action']['type'] == 'Pass':
            out.add(i)
            continue
        state = json.loads(env.preview_state_json(snapshot['decision_id'], i))
        if not any(payable(state, actor, t, memo) for t in targets):
            out.add(i)
    return out


def institute_now(snapshot, live):
    """pi_now (E571), Nevlas: the live moves that build the institute, and the 2-ore power action when it is open already; empty when
    the institute cannot be built at this move or that action is gone.  Source: the institute as soon as the game starts, aiming at
    the 2-ore power action (B8-03 (1), base game); lab 163 built it four moves late and BalTaks took the action."""
    state = snapshot['state']
    if state['players'][snapshot['player']]['faction'] != 'Nevlas' or TWO_ORE in (state.get('used_power_actions') or ()):
        return set()
    actions = {i: snapshot['candidates'][i]['action'] for i in live}
    out = {i for i, a in actions.items() if a['type'] == 'Upgrade' and a['to'] == 'PlanetaryInstitute'}
    return out | {i for i, a in actions.items() if a['type'] == 'PowerAction' and a.get('id') == TWO_ORE} if out else out


def first_move(snapshot, scores, live, target):
    """The next building of the way when it can be built now, else the best move that keeps the way open; None without one."""
    best = lambda found: max(found, key=lambda i: (scores[i][0], -i), default=None)
    for step in STEPS[target]:
        now = best([i for i in live if snapshot['candidates'][i]['action']['type'] == 'Upgrade'
                    and snapshot['candidates'][i]['action']['to'] == step])
        if now is not None:
            return now
    return best(live)
