"""fed_up_cap through the real lab path (debate 1/1): fedup2 spec teacher, budget_teacher, parallel_search installed
after the factory (as teacher_ab.py:268-277), replay to STEP with observe, then set memory '_fed_up'[seat] = COUNT
and choose. Prints the chosen move and whether federated TS->lab candidates came back blocked in the scores.

  scratch_fedup_parallel_check.py <game dir> <step> <count>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
SPEC = ROOT/'tools/teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-prune-fedplan-balance-formedmine-fednav-cutbad-fedspread-gather3-fedprog2-fedfirst-fedtokens-fedup2-cap60-p2.json'


def main():
    game, step, count = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    spec = json.loads(SPEC.read_text())
    import budget_teacher
    import parallel_search
    import teacher_patches as tp
    from current_actions.conservation import blocked
    from gaia_rl import Environment
    budget_teacher.install(spec['comparisons'], max_seconds=spec['max_seconds'])
    budget_teacher.set_horizon(spec['horizon_incomes'])
    result = json.loads((game/'result.json').read_text())
    teacher = getattr(tp, spec['factory'].partition(':')[2])(result['seed'], **spec['kwargs'])
    parallel_search.install(spec['parallel'])
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    env = Environment(result['seed'], 2000)
    teacher.bind(env)
    snap = json.loads(env.snapshot_json())
    for row in rows[:step]:
        before = snap
        env.step(row['decision_id'], row['index'])
        snap = json.loads(env.snapshot_json())
        teacher.observe(before, row['index'], snap)
    seat = snap['player']
    player = snap['state']['players'][seat]
    print('observed count', teacher.memory.get('_fed_up'), '| parallel', getattr(tp.prune_indices, '__name__', ''),
          'pool', parallel_search._state['processes'])
    teacher.memory.setdefault('_fed_up', {})[str(seat)] = count
    inside = [i for i, c in enumerate(snap['candidates']) if tp._fed_inside_lab(player, c['action'])]
    _, chosen = teacher.choose(snap)
    scores = (teacher.last_audit or {}).get('scores') or teacher.last_scores
    print(f"seat {seat} {player['faction']} count set {count}: inside TS->lab candidates {inside}, "
          f"blocked {[i for i in inside if blocked(scores[i])]}, chosen {chosen} {snap['candidates'][chosen]['action'].get('type')}, "
          f"recorded {rows[step]['index']}")
    from collections import Counter
    print('candidate types', dict(Counter(c['action'].get('type') for c in snap['candidates'])))
    print('chosen score', scores[chosen][:2], '| selected', (teacher.last_audit or {}).get('selected'),
          '| live', sum(1 for s in scores if not blocked(s)), '| prune blocks', len(tp.prune_indices(snap)))


if __name__ == '__main__':
    main()
