"""151d: per seat, rounds 1-5 action turns where a FormFederation was legal: how many, pruned or not, chosen or not,
and building power / power tokens at that turn. Read only, lab build replay.

  scratch_151d_fedlegal.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import defaultdict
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
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    first_power7 = {}
    out = defaultdict(list)
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        rnd = state.get('round') or 0
        if seat is not None and 1 <= rnd <= 5 and 'ActionPhase' in str(state.get('phase')):
            p = state['players'][seat]
            f = facs[seat]
            if p.get('federated_hexes'):
                env.step(row['decision_id'], row['index'])
                continue
            bp = sum(POWER.get(kind(s), 0) for s in p['structures'])
            if bp >= 7 and f not in first_power7:
                first_power7[f] = f'R{rnd} row{i}'
            feds = [j for j, c in enumerate(cands) if isinstance(c['action'], dict) and c['action'].get('type') == 'FormFederation']
            if feds:
                blocked = tp.prune_indices(snap)
                live = [j for j in feds if j not in blocked]
                comp = {c.get('first') for c in row.get('compared') or []}
                a = cands[row['index']]['action']
                res = p['resources']
                out[f].append(f"R{rnd} row{i} legal {len(feds)} live {len(live)} compared {len(comp & set(feds))} "
                              f"chosen {a.get('type') if isinstance(a, dict) else a} bp {bp} sel {row.get('selected')}")
        env.step(row['decision_id'], row['index'])
    for f in facs:
        print(f, 'building power >=7 first at', first_power7.get(f), '| fed-legal turns', len(out[f]))
        for ln in out[f][:8]:
            print('  ', ln)


if __name__ == '__main__':
    main()
