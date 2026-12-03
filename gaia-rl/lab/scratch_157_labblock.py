"""157 (E528): every round-1 decision of the Firaks - the lab candidates (tile, track), and which rule blocks them.  Ranking only, read only.
  scratch_157_labblock.py <game dir> [faction]
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import teacher_patches as tp
    from current_actions.conservation import blocked
    from faction_teachers.clock import AdaptiveClock
    from gaia_rl import Environment
    game, faction = Path(sys.argv[1]), (sys.argv[2:] or ['Firaks'])[0]
    spec = json.loads((ROOT/'tools/teacher-a-search4-h1-all-tier-openingneeds-creditpaths-fednext-passalt-tsonward-labtwo-tsspare-pilab-cap60-p2.json').read_text())
    result = json.loads((game/'result.json').read_text())
    budget_teacher.install(spec['comparisons'], max_seconds=spec['max_seconds'])
    budget_teacher.set_horizon(spec['horizon_incomes'])
    clock = AdaptiveClock()
    getattr(tp, spec['factory'].split(':')[1])(result['seed'], target_seconds=clock.target_seconds, maximum_seconds=clock.long_seconds,
                                               adaptive_clock=clock, **spec['kwargs'])
    import four_factions.preparation as p
    seat, env, memory = result['factions'].index(faction), Environment(result['seed'], 2000), {}
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row, s = json.loads(line), json.loads(env.snapshot_json())
        if s['state']['round'] > 1:
            break
        if s.get('player') == seat:
            memory, _ = tp.forget_unaffordable_plan(s, memory)
            pol = p.Policies(memory, cache=p.PolicyCache(), shared_factions=True, delta_factions=(), fixed_openings=False)
            scores = pol.rank(env, s)
            memory = pol.memory
            why = Counter()
            for c, score in zip(s['candidates'], scores):
                a = c['action']
                if a['type'] == 'TwilightFreeResearchLab' or (a['type'] == 'Upgrade' and a.get('to') == 'ResearchLab'):
                    t = a['tech_tile_choice'] or {}
                    why[(t.get('tile'), t.get('advance_track'), str(score[1])[:110] if blocked(score) else f'open {score[0]:.1f}')] += 1
            print('row', i, s['state']['players'][seat]['research_tracks'])
            for k, n in sorted(why.items(), key=str):
                print('   ', k, n)
        env.step(row['decision_id'], row['index'])


main()
