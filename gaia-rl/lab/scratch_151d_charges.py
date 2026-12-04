"""151d: R1-3 charges (charge_rounds.game_charges, lab build) and tech tiles per seat at each round start. Read only.

  scratch_151d_charges.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]


def main():
    game = Path(sys.argv[1])
    import charge_rounds as cr
    import teacher_patches as tp
    tp._guide.update(qic_reach=False, track_income=False, lf_tables=True)      # as charge_rounds.main; missing until E565 (cycles 151d-162)
    _, vals = cr.game_charges(game)
    result = json.loads((game/'result.json').read_text())
    facs = result['factions']
    print('R1-3 charges', {facs[s]: round(b - a, 1) for s, (a, b) in vals.items()})
    from gaia_rl import Environment
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    rnd = None
    for row in rows:
        state = json.loads(env.snapshot_json())['state']
        if state['round'] != rnd:
            rnd = state['round']
            print('R', rnd, {facs[s]: (p['tech_tiles'], p['advanced_tech_tiles']) for s, p in enumerate(state['players'])})
        env.step(row['decision_id'], row['index'])
    state = json.loads(env.snapshot_json())['state']
    print('final', {facs[s]: (p['tech_tiles'], p['advanced_tech_tiles']) for s, p in enumerate(state['players'])})


if __name__ == '__main__':
    main()
