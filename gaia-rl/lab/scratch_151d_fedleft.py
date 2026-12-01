"""151d: power tokens (bowls 1-3, gaia) right before and after every FormFederation, and satellites placed. Read only.

  scratch_151d_fedleft.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]


def bowls(p):
    pw = p['resources']['power']
    return pw['bowl1'], pw['bowl2'], pw['bowl3'], pw['gaia_bowl'] + pw['gaia_forming']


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
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        a = snap['candidates'][row['index']]['action']
        seat = snap.get('player')
        before = bowls(snap['state']['players'][seat]) if seat is not None else None
        env.step(row['decision_id'], row['index'])
        if isinstance(a, dict) and a.get('type') == 'FormFederation':
            after = bowls(json.loads(env.snapshot_json())['state']['players'][seat])
            sats = a.get('satellites') or a.get('satellite_hexes') or []
            print(f"{facs[seat]} R{snap['state'].get('round')} row{i} tokens {before}={sum(before)} -> {after}={sum(after)} "
                  f"satellites {len(sats) if isinstance(sats, list) else sats} keys {sorted(a)}")


if __name__ == '__main__':
    main()
