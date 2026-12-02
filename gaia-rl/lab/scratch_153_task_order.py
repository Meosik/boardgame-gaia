"""153 BalTaks R3-R5: rebuild the comparison order (parallel_search._planned_tasks, 1-step scores, no rollouts).
Per decision: does the rebuilt head match the logged compared names, where is the first mine-build task,
what is the best mine's 1-step rank among roots, and what is task 5 (the one that would enter if a slot were freed).
Read only.  scratch_153_task_order.py <game dir> [faction] [first round] [last round]
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    if not isinstance(a, dict):
        return str(a)[:30]
    extra = a.get('coord') or a.get('to') or a.get('track') or ''
    return f"{a.get('type')}:{extra}"[:40]


def is_mine(a):
    return (isinstance(a, dict) and a.get('coord') and 'Upgrade' not in str(a.get('type'))
            and any(w in str(a.get('type')) for w in ('Build', 'Mine')))


def main():
    game = Path(sys.argv[1])
    want = sys.argv[2] if len(sys.argv) > 2 else 'BalTaks'
    lo = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    hi = int(sys.argv[4]) if len(sys.argv) > 4 else 5
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    import four_factions.preparation as p
    from four_factions.preparation import Policies, PolicyCache, blocked
    import parallel_search as ps
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    seat_of = result['factions'].index(want)
    match = total = 0
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if st['round'] > hi:
            break
        if seat == seat_of and st['round'] >= lo and 'ActionPhase' in str(st['phase']):
            cands = snap['candidates']
            pol = Policies({}, cache=PolicyCache(), shared_factions=True)
            scores = pol.rank(env, snap)
            tasks, _ = ps._planned_tasks(env, snap, pol.memory, scores, pol, {'shared_factions': True, 'bgg_openings': True})
            logged = [c.get('goal') for c in row.get('compared') or []]
            head = [t.name for t in tasks[:len(logged)]]
            total += 1
            match += head == logged
            order = sorted((j for j in range(len(scores)) if not blocked(scores[j])), key=lambda j: (-scores[j][0], j))
            mine_rank = next((r for r, j in enumerate(order) if is_mine(cands[j]['action'])), None)
            mine_pos = next((k for k, t in enumerate(tasks) if t.first is not None and is_mine(cands[t.first]['action'])), None)
            nmines = sum(1 for j in order if is_mine(cands[j]['action']))
            t5 = tasks[4] if len(tasks) > 4 else None
            t5s = f"{t5.name}({short(cands[t5.first]['action']) if t5.first is not None else 'plan'})" if t5 else '-'
            mp = f"{mine_pos}:{tasks[mine_pos].name}" if mine_pos is not None else 'none'
            print(f"row{i} R{st['round']} head_match {head == logged} unblocked {len(order)} mines {nmines} "
                  f"best_mine_1step_rank {mine_rank} first_mine_task {mp} of {len(tasks)} | task5 {t5s}")
            if head != logged:
                print(f"    rebuilt {head} logged {logged}")
            import time
            g1 = tasks[1]
            f1 = g1.first if g1.first is not None else p.select_goal(env, snap, scores, g1, pol, time.monotonic()+30)
            print(f"    slot1-without-saved {g1.name} first#{f1} {short(cands[f1]['action']) if f1 is not None else '-'} mine={bool(f1 is not None and is_mine(cands[f1]['action']))}")
        env.step(row['decision_id'], row['index'])
    print(f"head match {match}/{total}")


main()
