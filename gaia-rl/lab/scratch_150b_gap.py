"""150b: why did the mine-first plan lose? For each R1-3 decision where a mine-first plan reached the comparison
complete and the move played was not a mine, re-run that seat's teacher (run manifest spec, like explain_decision)
and split each plan's forecast value into its leaf-value terms. Read only; no game is played.

  scratch_150b_gap.py <game dir> [max_round] > out.txt

Search path (debate 1/1): four_factions.preparation.rollout -> leaf_value -> potential (four_factions/value.py:196)
for most factions, endpoint_value only for FACTIONS[:2]. Opponents in the rollout play their best-ranked move
(preparation.py:552), not random. The horizon follows the spec (150b: horizon_incomes 1 = next income,
budget_teacher.set_horizon). Instrumented: preparation.leaf_value (exact term split, other = leaf - sum) and
preparation.rollout (first move, plan value). Also end building power (mine 1, TS/RL 2, PI/AC 3) and mine count.
Caveat: the teacher starts without the game's plan memory (explain_decision), so its choice may differ; printed.
"""
import gzip
import json
import os
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]

MINE_TYPES = {'Build', 'RoundBoosterRangeBuild', 'RoundBoosterTerraformBuild', 'TwilightRangeBuild',
              'SpaceshipCreditTerraform', 'EclipseAsteroidMine'}
BASE_POWER = {'Mine': 1, 'TradingStation': 2, 'ResearchLab': 2, 'PlanetaryInstitute': 3, 'Academy': 3}
RECORDS = []      # (first index, plan value, split) per finished rollout of the current decision
_LEAF = []        # split of the last leaf_value call (rollout calls it right before returning)


def is_mine(a):
    return isinstance(a, dict) and a.get('coord') and (a.get('type') in MINE_TYPES or a.get('type') == 'PowerAction')


def targets(game, last):
    """Decision steps: R1..last action phase, a complete mine-first plan was compared, the move played was no mine."""
    from gaia_rl import Environment
    result = json.loads((game/'result.json').read_text())
    env = Environment(result['seed'], 2000)
    out = []
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        cands, state = snap['candidates'], snap['state']
        if 1 <= (state.get('round') or 0) <= last and 'ActionPhase' in str(state.get('phase')) \
                and not is_mine(cands[row['index']]['action']):
            if any(c.get('complete') and c.get('value') is not None and isinstance(c.get('first'), int)
                   and c['first'] < len(cands) and is_mine(cands[c['first']]['action'])
                   for c in row.get('compared') or []):
                out.append(i)
        env.step(row['decision_id'], row['index'])
    return out


def potential_split(state, actor, home=None, guide_tracks=False):
    """Term by term copy of four_factions.value.potential (lines 196-240)."""
    import four_factions.value as fv
    player = state['players'][actor]
    h = max(0, 6-state['round'])
    inc = fv.production(state, player, include_booster=False)
    future = dict(zip(fv.RESOURCE_KEYS, inc[:4]))
    res, power = player['resources'], player['resources']['power']
    t = {'vp': player['vp'], 'standing': fv.standings(state, actor),
         'tracks': 4*sum(max(0, v-2) for v in player['research_tracks'].values())}
    if h:
        t['stock'] = fv.materials(res)
        t['power'] = fv.power_value(power) + (.6 if player['faction'] == 'Terrans' else .2)*power['gaia_forming']
    else:
        t['stock'] = sum(res[k] for k in ('ore', 'credits', 'knowledge'))/3
        t['power'] = (power['bowl3'] + 3*(power['brainstone'] == 'Area3'))/3
    t['income'] = .7*h*(fv.materials(future) + .5*inc[4] + .4*inc[5] + inc[6])
    if h and (player['passed'] or state['round'] == 0):
        b = fv.INCOME['boosters'].get(str(player['booster']), [0]*7)
        t['income'] += .7*(fv.materials(dict(zip(fv.RESOURCE_KEYS, b[:4]))) + .5*b[4] + .4*b[5])
    t['structures'] = min(h, 2)*2*len(player['structures'])
    t['ships'] = min(h, 2)*2*len(player['explored_ships'])
    if guide_tracks:
        from four_factions.track_guidance import expansion_potential
        t['gaia'], t['expansion'] = fv.gaia_value(state, player), expansion_potential(state, player)
    else:
        t['gaia'] = fv.gaia_value(state, player)
        t['expansion'] = fv.expansion_value(state, player, home=home) if h else 0
    t['research_opt'] = fv.research_options(state, player)
    return t


def charge_split(state, actor):
    """Term by term copy of teacher_patches.charge_value = guide_potential - standings (- vp) - booster_pass_vp
    (teacher_patches.py:649-738, 1554-1571); the leaf in rounds 1-3 (install_charge_r3), in charges."""
    import teacher_patches as tp
    import guide_value as gv
    from faction_teachers.profiles import profiles
    v, g = tp._value, tp._guide
    player = state['players'][actor]
    home = None if player['faction'] in v.HOME else profiles()[player['faction']].home
    h = max(0, 6-state['round'])
    power = player['resources']['power']
    t = {'vp': player['vp'] if g['charge_vp'] else 0}
    if not h and (g['endgame_prices'] or tp._part(player, 'endgame_prices')):
        t['stock'] = tp.endgame_stock_vp(player)
    else:
        t['research'] = gv.research_value(state, player)
        t['stock'] = gv.materials(state, player['resources'])
        t['power'] = tp.lf_power_value(state, player) if g['lf_frozen'] else gv.power_value(state, player)
    if h:
        t['power'] = t.get('power', 0) + {'Area1': .5, 'Area2': 1.5, 'Area3': 4.2, 'Gaia': 0, None: 0}[power['brainstone']]
        if not g['lf_frozen']:
            t['power'] += (.6 if player['faction'] == 'Terrans' else .2)*power['gaia_forming']
    income = v.production(state, player, include_booster=False)
    ti = g['track_income']
    if ti is False and tp._part(player, 'track_income'):
        ti = 'sweet'
    if ti == 'sweet':
        income = [a-b for a, b in zip(income, tp._track_income_excess(state, player))]
    elif not ti:
        income = [a-b for a, b in zip(income, tp._track_income(state, player))]
    t['income'] = gv.incomes_value(state, income)
    if h and (player['passed'] or state['round'] == 0):
        t['booster'] = tp._booster_value(state, player, player['booster'])
    elif h and tp._action_phase(state):
        t['booster'] = max((tp._booster_value(state, player, b) for b in state['boosters']), default=0)
    t['structures'] = gv.planet_value(state)*len(player['structures'])
    t['ships'] = (gv.ships_value(state, player) + gv.green_tokens_value(state, player)) if g['lf_tables'] \
        else gv.ship_value(state)*len(player['explored_ships'])
    if g['lf_frozen']:
        t['expansion'] = tp.colony_options(state, player, home=home)
        t['research_opt'] = tp.lf_research_options(state, player)
        t['federation'] = tp.federation_progress(state, player)
        t['leech'] = tp.lf_leech_value(state, player)
    else:
        reach = player if g['qic_reach'] else {**player, 'resources': {**player['resources'], 'qic': 0}}
        t['expansion'] = v.gaia_value(state, reach) + (v.expansion_value(state, reach, home=home) if h else 0)
        if g['lf_more']:
            t['research_opt'] = tp.lf_research_options(state, player)
            t['federation'] = tp.federation_progress(state, player)
            t['leech'] = tp.leech_value(state, player)
        else:
            t['research_opt'] = v.research_options(state, player)
    t['tiles'] = tp._guide_tiles(state, player, h)
    return t


def endpoint_split(state, actor, reference):
    """Named terms of research_plans.value.endpoint_value; the rest falls into other."""
    from research_plans.value import standing_points
    from integrated.features import remaining, resource_value, income
    p = next(q for q in state['players'] if q['player_id'] == actor)
    h, rec, power = remaining(state), income(p, state), p['resources']['power']
    return {'vp': p['vp'], 'standing': standing_points(state, actor),
            'tracks': 4*sum(max(0, min(5, v)-2) for v in p['research_tracks'].values()),
            'stock': resource_value(reference, {k: p['resources'][k] for k in ('ore', 'credits', 'qic')}),
            'income': .7*h*resource_value(reference, {k: rec[k] for k in ('ore', 'credits')}),
            'power': .8*(power['bowl2']+2*power['bowl3'])}


def install():
    import four_factions.preparation as fp
    from four_factions import FACTIONS
    from strategy_teacher import kind
    if getattr(fp.leaf_value, '_gap', False):
        return
    leaf, roll = fp.leaf_value, fp.rollout

    def leaf_value(snapshot, actor, root_player, *, guide_tracks=False):
        value = leaf(snapshot, actor, root_player, guide_tracks=guide_tracks)
        state = snapshot['state']
        faction = state['players'][actor]['faction']
        try:
            import teacher_patches as tp
            if 'Ended' in str(state['phase']):
                t, kind_ = {}, 'ended'
            elif getattr(tp, '_charge', {}).get('active'):
                t, kind_ = charge_split(state, actor), 'charge'
            elif faction in FACTIONS[:2]:
                t, kind_ = endpoint_split(state, actor, root_player), 'endpoint'
            elif faction not in FACTIONS:
                from faction_teachers.profiles import profiles
                t, kind_ = potential_split(state, actor, home=profiles()[faction].home), 'potential'
            else:
                t, kind_ = potential_split(state, actor, guide_tracks=guide_tracks), 'potential'
        except Exception as e:      # diagnostics only: keep the search untouched
            t, kind_ = {}, f'split failed: {e!r}'
        t['other'] = value - sum(t.values())
        kinds = [kind(s['kind']) for s in state['players'][actor]['structures']]
        _LEAF[:] = [{'terms': t, 'eval': kind_, 'end_round': state['round'],
                     'building_power': sum(BASE_POWER.get(k, 0) for k in kinds), 'mines': kinds.count('Mine')}]
        return value
    leaf_value._gap = True

    def rollout(env, snapshot, first, goal, policies, deadline, *args, **kw):
        _LEAF.clear()
        result = roll(env, snapshot, first, goal, policies, deadline, *args, **kw)
        if result.get('complete') and _LEAF:
            RECORDS.append((first, result['value'], {**_LEAF[0], 'opening_loss': result.get('fixed_opening_utility_loss', 0),
                            'moves': [a['action'].get('type', '?') if isinstance(a['action'], dict) else str(a['action'])
                                      for a in result.get('actions', [])[:8]]}))
        return result
    for mod in list(sys.modules.values()):
        if getattr(mod, 'leaf_value', None) is leaf:
            mod.leaf_value = leaf_value
        if getattr(mod, 'rollout', None) is roll:
            mod.rollout = rollout


def split_for(plan):
    """Match an audit plan to a recorded rollout by first move and value."""
    for first, value, rec in RECORDS:
        if first == plan.get('first') and abs(value - plan['value']) < 1e-3:
            return rec
    return None


def row_text(plan, rec, cands):
    first = plan.get('first')
    a = cands[first]['action'] if isinstance(first, int) and first < len(cands) else '?'
    what = a.get('type', '?') + ('@'+str(a.get('coord')) if a.get('coord') else '') if isinstance(a, dict) else str(a)
    head = f"  {plan.get('goal')} first={what} value={plan['value']:.1f}"
    if rec is None:
        return head + ' | no split (no matching rollout record)'
    return (head + f" [{rec['eval']}] | " + ' '.join(f"{k}={v:.1f}" for k, v in rec['terms'].items())
            + f" opening_loss={rec['opening_loss']:.1f} | leaf at R{rec['end_round']} action start (= R{rec['end_round']-1} end + income) building_power={rec['building_power']}"
            + f" mines={rec['mines']}\n    own moves: {' > '.join(rec['moves'])}")


def main():
    game = Path(sys.argv[1]).expanduser()
    last = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    import importlib
    import explain_decision as ed
    import fast_teacher
    import budget_teacher
    steps = targets(game, last)
    print(f'{len(steps)} decisions: {steps}')
    fast_teacher.install()
    for step in steps:
        actor, seed, a_seats = ed.actor_at(game, step)
        arm = 'A' if actor in a_seats else 'B'
        spec = ed.load_spec(game, arm, None)
        budget_teacher.install(spec.get('comparisons', 2))
        budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
        module, _, name = spec['factory'].partition(':')
        teacher = getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
        install()
        result, snap, recorded = ed.rebuild(game, step, teacher)
        RECORDS.clear()
        _, chosen = teacher.choose(snap)
        audit = teacher.last_audit or {}
        cands, state = snap['candidates'], snap['state']
        plans = [p for p in audit.get('plans') or [] if p.get('complete') and p.get('value') is not None]
        mines = [p for p in plans if isinstance(p.get('first'), int) and is_mine(cands[p['first']]['action'])]
        best = max(plans, key=lambda p: p['value'], default=None)
        best_mine = max(mines, key=lambda p: p['value'], default=None)
        print(f"\n== step {step} R{state['round']} seat {actor} {state['players'][actor]['faction']} "
              f"horizon_incomes={spec.get('horizon_incomes', 1)} recorded={recorded} rechosen={chosen}"
              f"{' (DIFFERS)' if chosen != recorded else ''} selected={audit.get('selected')} rollouts={len(RECORDS)}")
        recs = {}
        for label, p in (('best', best), ('best mine', best_mine)):
            if not p:
                print(f" {label}: none complete in this re-run")
                continue
            recs[label] = split_for(p)
            print(f" {label}:\n" + row_text(p, recs[label], cands))
        a, b = recs.get('best'), recs.get('best mine')
        if a and b:
            keys = set(a['terms']) | set(b['terms'])
            diff = {k: a['terms'].get(k, 0)-b['terms'].get(k, 0) for k in keys}
            diff['opening_loss'] = b['opening_loss']-a['opening_loss']
            print(f" gap best-mine {best['value']-best_mine['value']:+.1f}: "
                  + ' '.join(f"{k}={v:+.1f}" for k, v in sorted(diff.items(), key=lambda kv: -abs(kv[1]))))


if __name__ == '__main__':
    main()
