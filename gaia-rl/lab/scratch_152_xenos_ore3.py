"""152: Xenos action turns before its first federation (R2-R4): is OreToPowerBowl3 (count 1) a candidate, pruned
(work-tree prune_indices with fed_tokens on), does strategy_teacher.py:202 condition hold, its StrategyTeacher score and
rank, compared by search, and what was chosen. Read only.

  scratch_152_xenos_ore3.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(WORK/'baseline-teacher-20260917'), str(WORK/'tools')]


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from strategy_teacher import StrategyTeacher
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2(
        result['seed'], bgg_openings=True, shared_factions=True)
    tp._guide['fed_tokens'] = True
    tp._guide['fed_first_slot'] = True
    st = StrategyTeacher()
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        if seat is not None and facs[seat] == 'Xenos' and 'ActionPhase' in str(state.get('phase')) \
                and 2 <= state['round'] <= 4:
            p = state['players'][seat]
            if p.get('federated_hexes'):
                break
            r = p['resources']
            pw = r['power']
            tokens = pw['bowl1'] + pw['bowl2'] + pw['bowl3']
            cond = tokens < 6 and r['ore'] >= 3 and pw['bowl3'] < 3
            ore3 = [j for j, c in enumerate(cands) if isinstance(c['action'], dict)
                    and c['action'].get('kind') == 'OreToPowerBowl3' and c['action'].get('count', 1) == 1]
            a = cands[row['index']]['action']
            chosen = a.get('kind') or a.get('type')
            if not ore3:
                print(f"R{state['round']} row{i} ore {r['ore']} tok {tokens} b3 {pw['bowl3']} cond {cond} | no candidate | chose {chosen}")
            else:
                j = ore3[0]
                blocked = tp.prune_indices(snap)
                scores = [s[0] for s in st.rank(snap)]
                rank = 1 + sum(s > scores[j] for s in scores)
                comp = any(c.get('first') == j for c in row.get('compared') or [])
                print(f"R{state['round']} row{i} ore {r['ore']} tok {tokens} b3 {pw['bowl3']} cond {cond} | pruned {j in blocked} "
                      f"score {scores[j]} rank {rank}/{len(cands)} compared {comp} | chose {chosen}")
        env.step(row['decision_id'], row['index'])


if __name__ == '__main__':
    main()
