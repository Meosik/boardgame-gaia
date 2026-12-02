"""153 BalTaks: would target_mine (E453) put a mine into the four comparisons?  Replays the logged game, rebuilds the
comparison order with a remembered plan like the logged one (colony@2,-4); no rollouts, read only.
  scratch_153_target_mine.py <game dir> [first round] [last round]
"""
import gzip
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    lo = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    hi = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine(
        result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Goal, Policies, PolicyCache, best_index
    import parallel_search as ps
    env = Environment(result['seed'], 2000)
    seat_of = result['factions'].index('BalTaks')
    count = {}
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st = snap['state']
        if st['round'] > hi:
            break
        if snap.get('player') == seat_of and st['round'] >= lo and 'ActionPhase' in str(st['phase']):
            player = st['players'][seat_of]
            saved = asdict(Goal('colony@2,-4', 'colony', '2,-4'))
            pol = Policies({'_plans': {str(seat_of): saved}}, cache=PolicyCache(), shared_factions=True)
            scores = pol.rank(env, snap)
            tasks, _ = ps._planned_tasks(env, snap, pol.memory, scores, pol, {'shared_factions': True, 'bgg_openings': True})
            pick = tp.target_mine_index(snap, scores)
            time_now = tp.target_mine_time(st, player)
            head = [t.name for t in tasks[:4]]
            inside = any(n.startswith('target-mine') for n in head)
            control = pick is not None and pick == best_index(scores, range(len(scores)))
            c = count.setdefault(st['round'], [0, 0, 0, 0])
            c[0] += 1
            c[1] += time_now
            c[2] += pick is not None
            c[3] += inside or control
            r = player['resources']
            print(f"row{i} R{st['round']} gaia {player['research_tracks']['gaia']} ore {r['ore']} cr {r['credits']} qic {r['qic']} "
                  f"time {time_now} pick {snap['candidates'][pick]['action'] if pick is not None else None} head {head}")
        env.step(row['decision_id'], row['index'])
    for rnd, c in sorted(count.items()):
        print(f'R{rnd}: decisions {c[0]}, mine time {c[1]}, mine found {c[2]}, in the four {c[3]}')


main()
