"""153 BalTaks R1-R5: per action-phase decision, mine-build candidates (count, pruned), resources, chosen, selected/compared.
Read only.

  scratch_153_baltaks_mines.py <game dir> [faction] [last round]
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
        return str(a)[:40]
    t = a.get('type')
    extra = a.get('coord') or a.get('to') or a.get('track') or ''
    return f"{t}:{extra}"[:60]


def main():
    game = Path(sys.argv[1])
    want = sys.argv[2] if len(sys.argv) > 2 else 'BalTaks'
    last = int(sys.argv[3]) if len(sys.argv) > 3 else 5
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
        if st['round'] > last:
            break
        cands = snap['candidates']
        if seat == seat_of and 'ActionPhase' in str(st['phase']):
            mines = [j for j, c in enumerate(cands) if isinstance(c['action'], dict)
                     and c['action'].get('coord') and 'Upgrade' not in str(c['action'].get('type'))
                     and any(w in str(c['action'].get('type')) for w in ('Build', 'Mine'))]
            pruned = set(tp.prune_indices(snap))
            r = st['players'][seat_of]['resources']
            res = {k: r.get(k) for k in ('ore', 'credits', 'qic', 'knowledge') if k in r}
            pw = {k: r.get(k) for k in r if 'power' in k.lower() or 'bowl' in k.lower()}
            ch = cands[row['index']]['action']
            comp = [(c.get('spec') or c.get('name'), c.get('score') or c.get('value')) if isinstance(c, dict) else c
                    for c in (row.get('compared') or [])]
            tgt = [short(cands[j]['action']) for j in mines if str(cands[j]['action'].get('coord')) == '2,-4']
            print(f"row{i} tgt2,-4 {tgt} R{st['round']} cands {len(cands)} mines {len(mines)} (pruned {len(mines & pruned) if isinstance(mines, set) else len(set(mines) & pruned)}) "
                  f"res {res} {pw} | chose {short(ch)} | sel {row.get('selected')} | cmp {str(comp)[:160]} | menu {row.get('menu')}")
        env.step(row['decision_id'], row['index'])
    if len(sys.argv) > 4:
        print('resources keys', list(st['players'][seat_of]['resources'].keys()))


main()
