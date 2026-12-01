"""151d: why no second federation for the given seats. Replays with the lab build; after the seat's first federation,
for every build/upgrade it chose: round, type, hex, whether the hex joins the federation (distance 1 to a federated
hex) or grows an outside group (distance <=2 to an outside structure) or is far; the legal mine sites left after
pruning in the same three classes; and the outside power after the move. Read only.

  scratch_151d_secondfed.py <game dir> <faction>...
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
            return 'JOIN'
        if any(d(coord, h) <= 2 for h in outside):
            return 'GROW'
        return 'FAR'
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        if seat is not None and facs[seat] in want:
            p = state['players'][seat]
            fed = {str(h) for h in p.get('federated_hexes') or []}
            a = cands[row['index']]['action']
            t = a.get('type') if isinstance(a, dict) else str(a)
            if fed and isinstance(a, dict) and a.get('coord') and ('Build' in t or 'Upgrade' in t or 'Mine' in t
                                                                   or t == 'PowerAction'):
                outside = [s['hex'] for s in p['structures'] if str(s['hex']) not in fed]
                opow = sum(POWER.get(kind(s), 0) for s in p['structures'] if str(s['hex']) not in fed)
                blocked = tp.prune_indices(snap)
                sites = {'JOIN': 0, 'GROW': 0, 'FAR': 0}
                for j, c in enumerate(cands):
                    ca = c['action']
                    if j in blocked or not isinstance(ca, dict) or not ca.get('coord') or 'Upgrade' in str(ca.get('type')):
                        continue
                    if any(w in str(ca.get('type')) for w in ('Build', 'Mine')):
                        sites[classify(ca['coord'], fed, outside)] += 1
                where = ('INSIDE' if str(a['coord']) in fed else 'outside') if 'Upgrade' in t else classify(a['coord'], fed, outside)
                print(f"{facs[seat]} R{state['round']} row{i} {t}@{a['coord']} -> {where} | outside power {opow} "
                      f"in {len(outside)} bldg | legal mine sites after prune {sites} | sel {row.get('selected')}")
        env.step(row['decision_id'], row['index'])


if __name__ == '__main__':
    main()
