"""150b: R1-3 main-action turns where a colony@X plan won but the chosen first move was not a mine —
was a mine at X itself legal (and not pruned) at that decision or at a grouped conversion before it? Read only.

  scratch_150b_colony.py <game dir> [max_round]
"""
import gzip
import json
import os
import re
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools'), str(Path(__file__).parent)]
from scratch_150b_mines import is_mine  # noqa: E402


def coord_key(c):
    if isinstance(c, str):
        return c.replace(' ', '')
    return ','.join(str(v) for v in (c.values() if isinstance(c, dict) else c))


def main():
    game = Path(sys.argv[1])
    last = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    pend = {}
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        rnd = state.get('round') or 0
        if seat is not None and 1 <= rnd <= last and 'ActionPhase' in str(state.get('phase')) \
                and any(isinstance(c['action'], dict) and 'Pass' in str(c['action'].get('type')) for c in cands):
            a = cands[row['index']]['action']
            t = a.get('type') if isinstance(a, dict) else str(a)
            blocked = tp.prune_indices(snap)
            live = [c['action'] for j, c in enumerate(cands) if is_mine(c['action']) and j not in blocked]
            goal = row.get('selected') or ''
            allm = [c['action'] for c in cands if is_mine(c['action'])]
            info = {'goal': goal, 'live_coords': sorted({coord_key(m['coord']) for m in live}),
                    'all_coords': sorted({coord_key(m['coord']) for m in allm})}
            if t == 'FreeAction':
                pend.setdefault(seat, []).append(info)
            else:
                prev = pend.pop(seat, [])
                if not is_mine(a) and (live or prev):
                    for d in [info] + prev:
                        g = d['goal']
                        mt = re.search(r'colony@(-?\d+,-?\d+)', g)
                        if mt:
                            x = mt.group(1)
                            print(facs[seat], f'R{rnd}', t, g, 'target_legal=' + str(x in d['all_coords']), 'target_after_prune=' + str(x in d['live_coords']),
                                  'legal=', d['live_coords'])
        env.step(row['decision_id'], row['index'])


if __name__ == '__main__':
    main()
