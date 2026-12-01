"""151d: fed_tokens (work-tree teacher_patches) on the real game: at action turns before a seat's first federation
with building power >= threshold, what prune_indices blocks / keeps with the flag on vs off (federations, burns,
OreToPower). Read only.

  scratch_151d_fedtokens_check.py <game dir>
"""
import gzip
import json
import os
import sys
import time
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(WORK/'baseline-teacher-20260917'), str(WORK/'tools')]


def name(a):
    return f"{a.get('kind')}{a.get('count')}" if a.get('type') == 'FreeAction' else a.get('type')


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    slow = 0.0
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        if seat is not None and 'ActionPhase' in str(state.get('phase')):
            p = state['players'][seat]
            if not p.get('federated_hexes') and \
                    sum(tp._structure_power(s) for s in p['structures']) >= tp._fed_threshold(p):
                tp._guide['fed_tokens'] = False
                off = tp.prune_indices(snap)
                tp._guide['fed_tokens'] = True
                t = time.time()
                on = tp.prune_indices(snap)
                slow = max(slow, time.time()-t)
                tp._guide['fed_tokens'] = False
                diff = lambda s: sorted({name(cands[j]['action']) for j in s
                                         if name(cands[j]['action']) in ('FormFederation', 'BurnPower1', 'BurnPower2', 'OreToPower1')})
                print(f"{facs[seat]} R{state['round']} row{i} ore {p['resources']['ore']} +blocked {diff(on - off)} "
                      f"-blocked {diff(off - on)} ore1-live "
                      f"{any(name(c['action']) == 'OreToPower1' and j not in on for j, c in enumerate(cands))}")
        env.step(row['decision_id'], row['index'])
    print(f'slowest prune_indices with fed_tokens {slow:.2f} s')


if __name__ == '__main__':
    main()
