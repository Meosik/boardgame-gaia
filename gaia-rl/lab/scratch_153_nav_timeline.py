"""153 BalTaks: per action-phase decision, research levels (nav, gaia, eco, terra), building counts, chosen action.
Read only.  scratch_153_nav_timeline.py <game dir> [faction] [last round]
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    want = sys.argv[2] if len(sys.argv) > 2 else 'BalTaks'
    last = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    seat_of = result['factions'].index(want)
    shown = False
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if st['round'] > last:
            break
        p = st['players'][seat_of]
        if not shown:
            print('tracks', str(p.get('research_tracks'))[:200], 'structures', str(p.get('structures'))[:300])
            shown = True
        if seat == seat_of and 'ActionPhase' in str(st['phase']):
            t = p['research_tracks']
            research = f"nav{t['navigation']} gaia{t['gaia']} eco{t['economy']} tf{t['terraforming']} sci{t['science']}"
            bld = Counter()
            for b in (p.get('structures') or []):
                if isinstance(b, dict):
                    k = next((b[x] for x in ('structure', 'building', 'kind', 'type') if x in b), str(b)[:30])
                else:
                    k = b
                bld[str(k)] += 1
            a = snap['candidates'][row['index']]['action']
            act = f"{a.get('type')}:{a.get('coord') or a.get('to') or a.get('track') or ''}" if isinstance(a, dict) else str(a)[:40]
            print(f"row{i} R{st['round']} res {research} bld {dict(bld)} | {act[:50]}")
        env.step(row['decision_id'], row['index'])


main()
