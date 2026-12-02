"""154 row106: why fed_spread did not stop the BalTaks mine at -7,-1 beside its first federation. Read only.
  scratch_154_row106.py <game dir>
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
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    seat = result['factions'].index('BalTaks')
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        if i == 106:
            snap = json.loads(env.snapshot_json())
            st, cands = snap['state'], snap['candidates']
            members, out, _, _ = tp._fed_spread_out(st, st['players'][seat], cands)
            print('final scoring', st.get('final_scoring_tiles'))
            print('chosen', row['chosen']['action'], row['selected'], 'index', row['index'], 'in mine_out', row['index'] in out)
            print('mine members', sorted({(cands[j]['action']['type'], cands[j]['action']['coord'], j in out) for j in members}))
            print('logged reasons', row['blocked_reasons'])
            return
        env.step(row['decision_id'], row['index'])


main()
