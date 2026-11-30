"""150b: resource ledger of the best plan vs the best mine-first plan at given decisions (debate 1/1).
Same re-run as scratch_150b_gap.py; for each plan, the root player and the leaf player (R4 action start) are
compared item by item: ore/credits/knowledge/QIC/power bowls, research levels, tech tiles, structures, income,
and the plan's own moves in full (research advances paid with knowledge vs other levels). Read only.

  scratch_150b_ledger.py <game dir> <step> [<step> ...] > out.txt
"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import scratch_150b_gap as g  # noqa: E402

LEAVES = {}   # (first, value) -> leaf player snapshot


def player_view(state, actor):
    import teacher_patches as tp
    p = state['players'][actor]
    r, pw = p['resources'], p['resources']['power']
    kinds = [g.kind_of(s) for s in p['structures']]
    return {'ore': r['ore'], 'credits': r['credits'], 'knowledge': r['knowledge'], 'qic': r['qic'],
            'power': f"{pw['bowl1']}/{pw['bowl2']}/{pw['bowl3']}", 'tracks': sum(p['research_tracks'].values()),
            'track_list': dict(p['research_tracks']),
            'tiles': {k: p[k] for k in p if 'tile' in k.lower()},
            'structures': {k: kinds.count(k) for k in sorted(set(kinds))}, 'vp': p['vp'],
            'income': tp._value.production(state, p, include_booster=False)}


def install():
    import four_factions.preparation as fp
    g.install()
    if getattr(fp.rollout, '_ledger', False):
        return
    roll, leaf = fp.rollout, fp.leaf_value
    last = {}

    def leaf_value(snapshot, actor, root_player, **kw):
        last['p'] = player_view(snapshot['state'], actor)
        return leaf(snapshot, actor, root_player, **kw)

    def rollout(env, snapshot, first, goal, policies, deadline, *a, **kw):
        last.clear()
        result = roll(env, snapshot, first, goal, policies, deadline, *a, **kw)
        if result.get('complete') and 'p' in last:
            LEAVES[(first, round(result['value'], 3))] = {
                **last['p'], 'moves': [x['action'].get('type', '?') if isinstance(x['action'], dict) else str(x['action'])
                                       for x in result.get('actions', [])]}
        return result
    rollout._ledger = True
    for mod in list(sys.modules.values()):
        if getattr(mod, 'leaf_value', None) is leaf:
            mod.leaf_value = leaf_value
        if getattr(mod, 'rollout', None) is roll:
            mod.rollout = rollout


def main():
    from strategy_teacher import kind
    g.kind_of = lambda s: kind(s['kind'])
    game = Path(sys.argv[1]).expanduser()
    import explain_decision as ed
    import fast_teacher
    import budget_teacher
    fast_teacher.install()
    for step in map(int, sys.argv[2:]):
        actor, seed, a_seats = ed.actor_at(game, step)
        spec = ed.load_spec(game, 'A' if actor in a_seats else 'B', None)
        budget_teacher.install(spec.get('comparisons', 2))
        budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
        module, _, name = spec['factory'].partition(':')
        teacher = getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
        install()
        result, snap, recorded = ed.rebuild(game, step, teacher)
        LEAVES.clear()
        _, chosen = teacher.choose(snap)
        audit = teacher.last_audit or {}
        cands, state = snap['candidates'], snap['state']
        plans = [p for p in audit.get('plans') or [] if p.get('complete') and p.get('value') is not None]
        mines = [p for p in plans if isinstance(p.get('first'), int) and g.is_mine(cands[p['first']]['action'])]
        best = max(plans, key=lambda p: p['value'], default=None)
        best_mine = max(mines, key=lambda p: p['value'], default=None)
        root = player_view(state, actor)
        print(f"\n== step {step} R{state['round']} seat {actor} {state['players'][actor]['faction']} "
              f"recorded={recorded} rechosen={chosen}")
        print(f" root: {root}")
        for label, p in (('best', best), ('best mine', best_mine)):
            if not p:
                print(f" {label}: none")
                continue
            leaf = LEAVES.get((p.get('first'), round(p['value'], 3)))
            print(f" {label} {p.get('goal')} value={p['value']:.1f}")
            if not leaf:
                print('   no leaf record')
                continue
            delta = {k: leaf[k]-root[k] for k in ('ore', 'credits', 'knowledge', 'qic', 'tracks', 'vp')}
            paid = leaf['moves'].count('ResearchAdvance')
            print(f"   leaf: {leaf}")
            print(f"   delta root->leaf: {delta} research advances paid by move: {paid}, other levels: {delta['tracks']-paid}")
            print(f"   track delta: { {k: leaf['track_list'][k]-root['track_list'][k] for k in root['track_list'] if leaf['track_list'][k] != root['track_list'][k]} }")


if __name__ == '__main__':
    main()
