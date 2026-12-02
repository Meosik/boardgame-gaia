"""153 BalTaks R1: what gaia4_first blocks / leads and the Gaia plans' affordability at given rows. Read only.
  scratch_153_gaia4_first.py <game dir> <rows comma>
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
    from current_actions.conservation import blocked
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
            scores = [(-float(j), 'x') for j, _ in enumerate(snap['candidates'])]
            out = tp.gaia4_first_scores(env, snap, scores)
            act = [c['action'] for c in snap['candidates']]
            nb = [i for i, s in enumerate(out) if blocked(s)]
            kinds = sorted({(act[j]['type'], act[j].get('track') or act[j].get('kind') or act[j].get('id')
                             or (act[j].get('tech_tile_choice') or {}).get('tile')) for j in nb}, key=str)
            lead = [(act[j], out[j][1]) for j, s in enumerate(out) if not blocked(s) and 'gaia4_first:' in s[1]]
            print(f"row{i} blocked {len(nb)}/{len(act)} {kinds}")
            print(f"   lead {lead}")
            for g in tp.track_plan_goals(snap):
                if 'Gaia' in g.name:
                    print('  ', g.name, 'cost', tp._plan_cost(snap, g), 'affordable', tp.plan_affordable(snap, g))
        env.step(row['decision_id'], row['index'])


main()
