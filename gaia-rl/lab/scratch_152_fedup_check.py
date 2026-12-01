"""fed_up_cap (E419) on a finished game: per action turn after a seat's first federation, the federated upgrades the
rule blocks, whether the move actually played would have been blocked, and the running count of played federated
TradingStation→ResearchLab upgrades. Uses the work tree's teacher_patches. Read only.

  scratch_152_fedup_check.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'),str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    tp._guide['fed_up_cap'] = 2
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    played = Counter()
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        state, seat = snap['state'], snap.get('player')
        if seat is not None and 'ActionPhase' in str(state.get('phase')):
            p = state['players'][seat]
            if p.get('federated_hexes'):
                tp._fed_up_used.clear()
                tp._fed_up_used.update({str(k): v for k, v in played.items()})
                out = tp._fed_up_out(state, seat, cands)
                chosen = cands[row['index']]['action']
                inside_lab = tp._fed_inside_lab(p, chosen)
                if out or inside_lab:
                    kinds = Counter(f"{tp._fed_up_target(cands[j]['action'])[1]}" for j in out)
                    print(f"{facs[seat]} R{state['round']} row{i} blocked {len(out)} {dict(kinds)} | played "
                          f"{chosen.get('type')}{'(inside TS->lab)' if inside_lab else ''} chosen_blocked={row['index'] in out} "
                          f"| count {played[seat]}")
                if inside_lab:
                    played[seat] += 1
        env.step(row['decision_id'], row['index'])
    print('played inside TS->lab', {facs[s]: n for s, n in played.items()})


if __name__ == '__main__':
    main()
