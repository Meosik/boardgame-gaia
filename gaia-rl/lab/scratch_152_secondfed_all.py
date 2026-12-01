"""152 (debate 1/1): after a seat's first federation, EVERY action turn: chosen move, resources, outside power, and
legal mine sites (Build/Mine candidates with a coord) before and after pruning, by class JOIN/GROW/FAR. Read only.

  scratch_152_secondfed_all.py <game dir> <faction>...
"""
import gzip
import json
import os
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]

POWER = {'Mine': 1, 'TradingStation': 2, 'ResearchLab': 2, 'Academy': 3, 'PlanetaryInstitute': 3}


def kind(s):
    k = s['kind']
    return next(iter(k)) if isinstance(k, dict) else str(k)


def main():
    game = Path(sys.argv[1])
    want = set(sys.argv[2:])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    d = tp._hex_distance

    def classify(coord, fed, outside):
        if any(d(coord, h) <= 1 for h in fed):
            return 'J'
        if any(d(coord, h) <= 2 for h in outside):
            return 'G'
        return 'F'
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        if seat is not None and facs[seat] in want and 'ActionPhase' in str(state.get('phase')):
            p = state['players'][seat]
            fed = {str(h) for h in p.get('federated_hexes') or []}
            if fed:
                outside = [s['hex'] for s in p['structures'] if str(s['hex']) not in fed]
                opow = sum(POWER.get(kind(s), 0) for s in p['structures'] if str(s['hex']) not in fed)
                blocked = tp.prune_indices(snap)
                pre = {'J': 0, 'G': 0, 'F': 0}
                post = {'J': 0, 'G': 0, 'F': 0}
                for j, c in enumerate(cands):
                    ca = c['action']
                    if not isinstance(ca, dict) or not ca.get('coord') or 'Upgrade' in str(ca.get('type')):
                        continue
                    if any(w in str(ca.get('type')) for w in ('Build', 'Mine')):
                        k = classify(ca['coord'], fed, outside)
                        pre[k] += 1
                        if j not in blocked:
                            post[k] += 1
                a = cands[row['index']]['action']
                t = a.get('type') if isinstance(a, dict) else str(a)
                if t == 'FreeAction':
                    t = a.get('kind')
                r = p['resources']
                pw = r['power']
                print(f"{facs[seat]} R{state['round']} row{i} {t} | c{r['credits']} o{r['ore']} q{r['qic']} k{r['knowledge']} "
                      f"p{pw['bowl1']}/{pw['bowl2']}/{pw['bowl3']} | out {opow} | mine pre {pre} post {post} | {row.get('selected')}")
        env.step(row['decision_id'], row['index'])


if __name__ == '__main__':
    main()
