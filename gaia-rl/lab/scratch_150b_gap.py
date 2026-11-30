"""150b: why did the mine-first plan lose? For each R1-3 decision where a mine-first plan reached the comparison
complete and the move played was not a mine, re-run that seat's teacher (run manifest spec, like explain_decision)
and split each plan's forecast value into endpoint_value terms. Read only; no game is played.

  scratch_150b_gap.py <game dir> [max_round] > out.txt

Value split (research_plans.value.endpoint_value, forecast end = income of round+2): vp, standing (final-tile
standings), tracks, stock (resources at root prices), income (.7*horizon*ore/credit income), knowledge, power_bowls
(.8*(bowl2+2*bowl3)), circulation (penalty), other = value - sum (tech tiles, econ overlay). Also end building power
(mine 1, TS/RL 2, PI/AC 3) and mine count — diagnostics, not value terms. Opponents in the forecast play uniform random.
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
TERMS = ('vp', 'standing', 'tracks', 'stock', 'income', 'knowledge', 'power_bowls', 'circulation')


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
            mine_first = [c for c in row.get('compared') or [] if c.get('complete') and c.get('value') is not None
                          and isinstance(c.get('first'), int) and c['first'] < len(cands)
                          and is_mine(cands[c['first']]['action'])]
            if mine_first:
                out.append(i)
        env.step(row['decision_id'], row['index'])
    return out


def split(reference):
    """summarize() for forecast_many: endpoint_value terms at the forecast end (reference = root player)."""
    from research_plans.value import standing_points
    from integrated.features import remaining, resource_value, income
    from research_context.teacher import knowledge_stream, material_capacity, track_room
    from strategy_teacher import kind

    def summarize(state, actor, frames):
        p = next(q for q in state['players'] if q['player_id'] == actor)
        horizon = remaining(state)
        rec = income(p, state)
        power = p['resources']['power']
        circ = sum(power[k] for k in ('bowl1', 'bowl2', 'bowl3'))
        kinds = [kind(s['kind']) for s in p['structures']]
        return {'vp': p['vp'], 'standing': standing_points(state, actor),
                'tracks': 4*sum(max(0, min(5, v)-2) for v in p['research_tracks'].values()),
                'stock': resource_value(reference, {k: p['resources'][k] for k in ('ore', 'credits', 'qic')}),
                'income': .7*horizon*resource_value(reference, {k: rec[k] for k in ('ore', 'credits')}),
                'knowledge': knowledge_stream(p['resources']['knowledge'], rec['knowledge'], horizon,
                                              track_room(state, p))*material_capacity(state, p),
                'power_bowls': .8*(power['bowl2']+2*power['bowl3']),
                'circulation': -(3*max(0, (6 if horizon >= 3 else 4)-circ)+5*max(0, 4-circ)) if horizon else 0,
                'building_power': sum(BASE_POWER.get(k, 0) for k in kinds), 'mines': kinds.count('Mine'),
                'end_round': state['round']}
    return summarize


def install():
    """Wrap every loaded forecast_many so plans carry the split (only when the caller passes no summarize)."""
    import conditional_plans.forecast as fm
    original = fm.forecast_many

    def wrapped(env, snapshot, tasks, selector, achieved, **kw):
        if kw.get('summarize') is None:
            kw['summarize'] = split(snapshot['state']['players'][snapshot['player']])
        return original(env, snapshot, tasks, selector, achieved, **kw)
    for mod in list(sys.modules.values()):
        if getattr(mod, 'forecast_many', None) is original:
            mod.forecast_many = wrapped


def row_text(plan, cands):
    d = plan.get('diagnostics') or {}
    if not d:
        return f"  {plan.get('goal')}: value {plan.get('value')} — no split (caller passed its own summarize?)"
    other = plan['value'] - sum(d[t] for t in TERMS)
    first = plan.get('first')
    what = cands[first]['action'] if isinstance(first, int) and first < len(cands) else '?'
    what = what.get('type', '?') + ('@'+str(what.get('coord')) if isinstance(what, dict) and what.get('coord') else '') \
        if isinstance(what, dict) else str(what)
    acts = ' > '.join((a['action'].get('type', '?') if isinstance(a['action'], dict) else str(a['action']))
                      for a in plan.get('actions', [])[:8])
    return (f"  {plan.get('goal')} first={what} value={plan['value']:.1f} | "
            + ' '.join(f"{t}={d[t]:.1f}" for t in TERMS) + f" other={other:.1f}"
            + f" | end R{d['end_round']} building_power={d['building_power']} mines={d['mines']}\n    own moves: {acts}")


def main():
    game = Path(sys.argv[1]).expanduser()
    last = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    import explain_decision as ed
    steps = targets(game, last)
    print(f'{len(steps)} decisions: {steps}')
    import importlib
    import fast_teacher
    import budget_teacher
    fast_teacher.install()
    install()
    for step in steps:
        actor, seed, a_seats = ed.actor_at(game, step)
        arm = 'A' if actor in a_seats else 'B'
        spec = ed.load_spec(game, arm, None)
        budget_teacher.install(spec.get('comparisons', 2))
        budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
        module, _, name = spec['factory'].partition(':')
        teacher = getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
        result, snap, recorded = ed.rebuild(game, step, teacher)
        _, chosen = teacher.choose(snap)
        audit = teacher.last_audit or {}
        cands, state = snap['candidates'], snap['state']
        plans = [p for p in audit.get('plans') or [] if p.get('complete') and p.get('value') is not None]
        mines = [p for p in plans if isinstance(p.get('first'), int) and is_mine(cands[p['first']]['action'])]
        best = max(plans, key=lambda p: p['value'], default=None)
        best_mine = max(mines, key=lambda p: p['value'], default=None)
        print(f"\n== step {step} R{state['round']} seat {actor} {state['players'][actor]['faction']} "
              f"recorded={recorded} rechosen={chosen}{' (DIFFERS)' if chosen != recorded else ''} "
              f"selected={audit.get('selected')}")
        for label, p in (('best', best), ('best mine', best_mine)):
            print(f" {label}:" if p else f" {label}: none complete in this re-run")
            if p:
                print(row_text(p, cands))
        if best and best_mine and best.get('diagnostics') and best_mine.get('diagnostics'):
            a, b = best['diagnostics'], best_mine['diagnostics']
            diff = {t: a[t]-b[t] for t in TERMS}
            diff['other'] = (best['value']-sum(a[t] for t in TERMS))-(best_mine['value']-sum(b[t] for t in TERMS))
            print(f" gap best-mine {best['value']-best_mine['value']:+.1f}: "
                  + ' '.join(f"{k}={v:+.1f}" for k, v in sorted(diff.items(), key=lambda kv: -abs(kv[1]))))


if __name__ == '__main__':
    main()
