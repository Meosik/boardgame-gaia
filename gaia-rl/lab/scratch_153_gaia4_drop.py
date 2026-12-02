"""153 BalTaks R1: why track-plan-GaiaProject-4 is dropped by plan_affordable — budget vs cost, power cover. Read only.
  scratch_153_gaia4_drop.py <game dir> <rows comma>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    want = {int(x) for x in sys.argv[2].split(',')}
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    for i, row in enumerate(rows):
        if i > max(want):
            break
        if i in want:
            snap = json.loads(env.snapshot_json())
            st = snap['state']
            p = st['players'][snap['player']]
            budget = tp._plan_budget(st, p)
            pw = p['resources']['power']
            print(f"row{i} budget {budget} power b2 {pw['bowl2']} b3 {pw['bowl3']} tracks {p['research_tracks']}")
            for g in tp.track_plan_goals(snap):
                if 'Gaia' not in g.name:
                    continue
                steps = [(s.family, s.target, getattr(s, 'level', None), s.coord) for s in g.steps]
                print('  ', g.name, 'multi', tp._menu_multi_step(snap, g), 'cost', tp._plan_cost(snap, g),
                      'affordable', tp.plan_affordable(snap, g), 'steps', steps)
        env.step(row['decision_id'], row['index'])


main()
