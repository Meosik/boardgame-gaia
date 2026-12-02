"""153 BalTaks R3-R5: each compared plan -> goal, first action (decoded), value, whether first action is a mine build.
Read only.  scratch_153_compared.py <game dir> [faction] [first round] [last round]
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
    t = a.get('type')
    extra = a.get('coord') or a.get('to') or a.get('track') or a.get('action') or ''
    return f"{t}:{extra}"[:45]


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
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    seat_of = result['factions'].index(want)
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if st['round'] > hi:
            break
        cands = snap['candidates']
        if seat == seat_of and st['round'] >= lo and 'ActionPhase' in str(st['phase']):
            nm = sum(1 for c in cands if is_mine(c['action']))
            ore = st['players'][seat_of]['resources'].get('ore')
            print(f"row{i} R{st['round']} ore {ore} mines {nm} chose#{row['index']} {short(cands[row['index']]['action'])} sel {row.get('selected')}")
            for c in row.get('compared') or []:
                f = c.get('first')
                a = cands[f]['action'] if isinstance(f, int) and f < len(cands) else None
                print(f"   {c.get('goal')[:34]:34} {c.get('family'):8} first#{f} {short(a):45} mine={bool(is_mine(a))} v={c.get('value')}")
        env.step(row['decision_id'], row['index'])


main()
