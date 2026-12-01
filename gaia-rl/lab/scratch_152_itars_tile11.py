"""152: at each tech-tile decision of a seat, was Standard tile 11 (TF Mars free mine) a legal candidate,
was it pruned, and what did the log compare. Read only.

  scratch_152_itars_tile11.py <game dir> [seat]
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def tile_of(action):
    c = action.get('tech_tile_choice') or {}
    return c.get('kind'), c.get('tile'), c.get('bonus_build_coord')


def main():
    game = Path(sys.argv[1])
    seat = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if snap.get('player') == seat and any(c['action'].get('tech_tile_choice') for c in cands):
            st = snap['state']
            p = st['players'][seat]
            tiles = {}
            for k, c in enumerate(cands):
                t = tile_of(c['action'])
                if t[0]:
                    tiles.setdefault((t[0], t[1]), []).append(k)
            t11 = tiles.get(('Standard', 11), [])
            try:
                pruned = set(tp.prune_indices(snap))
            except Exception as e:  # noqa: BLE001
                pruned = f'err {e}'
            chosen = cands[int(row['index'])]['action']
            print(f"R{st['round']} row{i} {p['faction']} chosen {chosen.get('type')} {chosen.get('coord')} {chosen.get('to')} tile={tile_of(chosen)}")
            print('   tile11 cand idx', t11[:8], 'n', len(t11), '| coords', sorted({tile_of(cands[k]['action'])[2] for k in t11})[:8])
            if isinstance(pruned, set):
                print('   tile11 pruned', len([k for k in t11 if k in pruned]), 'of', len(t11))
            else:
                print('   prune', pruned)
            print('   tiles offered', sorted(f'{a}{b}' for a, b in tiles))
            print('   selected', row.get('selected'), [(c['goal'], c.get('value')) for c in row.get('compared') or [] if c.get('complete')][:5])
            builds = [c['action']['coord'] for c in cands if c['action'].get('type') == 'Build']
            print('   explored', p.get('explored_ships'), '| legal Build now', len(builds), builds[:8])
            print('   res', {k: p['resources'].get(k) for k in ('credits', 'ore', 'knowledge', 'qic')})
        if st_round(snap) > 6:
            break
        env.step(row['decision_id'], row['index'])


def st_round(snap):
    return snap['state']['round']


main()
