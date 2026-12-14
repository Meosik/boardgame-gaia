"""E726 (ㄱ): why hh_pi_r4 did not fire at 189 step 154 (HadschHallas R4, institute legal). Prints the institute candidates' scores."""
import importlib, sys
from pathlib import Path
import explain_decision as ed
game = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-189-burnfloor-hhpi-one-game/pair-000/game-0-A02')
step = int(sys.argv[1]) if len(sys.argv) > 1 else 154
import fast_teacher; fast_teacher.install()
import budget_teacher
actor, seed, a_seats = ed.actor_at(game, step)
spec = ed.load_spec(game, 'A' if actor in a_seats else 'B', None)
budget_teacher.install(spec.get('comparisons', 2)); budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
module, _, name = spec['factory'].partition(':')
teacher = getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
result, snap, rec = ed.rebuild(game, step, teacher)
_, chosen = teacher.choose(snap)
audit = teacher.last_audit or {}
scores = audit.get('scores') or getattr(teacher, 'last_scores', None) or []
print('chosen', chosen, 'switch', audit.get('switch_hits'))
print(snap['candidates'][chosen]['action'])
for i, c in enumerate(snap['candidates']):
    a = c['action']
    if a.get('type') == 'Upgrade' and 'Planetary' in str(a.get('to')):
        print(i, a, scores[i][:2] if i < len(scores) else None)
import owner_bans, teacher_patches as tp
print('guide hh_pi_r4', tp._guide.get('hh_pi_r4'), 'burn_floor', tp._guide.get('burn_floor'))
