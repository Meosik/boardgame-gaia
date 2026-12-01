"""152 row112 (Firaks R3 academy via root-74): does building_limits now block every academy candidate? Read only.
  scratch_firaks_block_check.py
"""
import gzip
import json
import os
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(WORK/'tools'), str(LAB/'python'), str(LAB/'baseline-teacher-20260917')]
G = LAB/'runs/lab-152-fedtokens-one-game/pair-000/game-0-A02'

import teacher_patches as tp
from gaia_rl import Environment
from current_actions.conservation import blocked

print('teacher_patches from', tp.__file__)
result = json.loads((G/'result.json').read_text())
tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
    result['seed'], bgg_openings=True, shared_factions=True)
env = Environment(result['seed'], 2000)
rows = [json.loads(l) for l in gzip.open(G/'decisions.jsonl.gz', 'rt')]
for i, row in enumerate(rows):
    if i in (112, 258):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        scores = [(float(len(cands)-k), 'x') for k in range(len(cands))]
        out = tp.building_limits_scores(env, snap, scores)
        ac = [k for k, c in enumerate(cands) if tp._upgrade_target(c['action']) == 'Academy']
        print(f"row{i} R{snap['state']['round']} chosen idx {row['index']} academies {ac} "
              f"blocked {[k for k in ac if blocked(out[k])]} live {sum(not blocked(s) for s in out)}/{len(out)}")
    env.step(row['decision_id'], row['index'])
    if i >= 258:
        break
