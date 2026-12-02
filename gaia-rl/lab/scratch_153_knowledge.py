"""153 BalTaks R1-R2: every row where BalTaks acts or its knowledge/QIC/ore/credits change; research levels.
Read only.  scratch_153_knowledge.py <game dir> [faction] [last round]
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
KEYS = ('knowledge', 'qic', 'ore', 'credits')


def main():
    game = Path(sys.argv[1])
    want = sys.argv[2] if len(sys.argv) > 2 else 'BalTaks'
    last = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    seat_of = result['factions'].index(want)
    prev = None
    for i, row in enumerate(rows + [None]):
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        p = st['players'][seat_of]
        r = p['resources']
        t = p['research_tracks']
        cur = tuple(r.get(k) for k in KEYS)
        tr = f"gaia{t['gaia']} eco{t['economy']} tf{t['terraforming']} sci{t['science']} ai{t['ai']} nav{t['navigation']}"
        pw = {k: r[k] for k in r if 'power' in k.lower() or 'bowl' in k.lower()}
        mine = seat == seat_of
        if mine or cur != prev:
            act = ''
            if row is not None:
                a = snap['candidates'][row['index']]['action']
                act = f"{a.get('type')}:{a.get('coord') or a.get('to') or a.get('track') or a.get('kind') or ''}" if isinstance(a, dict) else str(a)[:50]
                if isinstance(a, dict) and a.get('type') == 'FreeAction':
                    act += ' ' + json.dumps(a)[:80]
            who = 'ME ' if mine else f's{seat} '
            print(f"row{i} R{st['round']} {str(st['phase'])[:14]} {who}{dict(zip(KEYS, cur))} {pw} {tr} | {act[:110]}")
        if row is not None and str(i) in (sys.argv[4] if len(sys.argv) > 4 else '').split(','):
            for j, c in enumerate(snap['candidates']):
                if 'coord' in str(c['action']) and str(c['action'].get('coord')) != '-9,2':
                    continue
                print('   cand', j, '*' if j == row['index'] else ' ', json.dumps(c['action'])[:150])
        if mine and row is not None and st['round'] >= 1:
            print('   tiles', str(p.get('tech_tiles'))[:160])
        prev = cur
        if row is None or st['round'] > last:
            break
        env.step(row['decision_id'], row['index'])


main()
