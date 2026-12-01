"""151d debug: at one row, OreToPower count-1 forks and the tokens each FormFederation leaves. Read only.

  scratch_151d_fedtokens_dbg.py <game dir> <row>
"""
import gzip
import json
import os
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(WORK/'baseline-teacher-20260917'), str(WORK/'tools')]


def main():
    game, stop = Path(sys.argv[1]), int(sys.argv[2])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    for row in rows[:stop]:
        env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
    seat = snap['player']
    e = Environment.from_state_json(json.dumps(snap['state']), 2000)
    for n in range(3):
        s = json.loads(e.snapshot_json())
        p = s['state']['players'][seat]
        feds = [(i, len(c['action'].get('satellite_hexes') or []),
                 tp._power_tokens(json.loads(e.preview_state_json(s['decision_id'], i))['players'][seat]))
                for i, c in enumerate(s['candidates']) if c['action'].get('type') == 'FormFederation']
        print(n, 'tokens', tp._power_tokens(p), p['resources']['power'], 'feds (idx, sats, left)', feds[:8], len(feds))
        js = [j for j, c in enumerate(s['candidates']) if tp._free_kind(c['action'], 'OreToPower', 1)]
        if not js:
            print('no OreToPower1', sorted({tp.json.dumps(c['action'])[:50] for c in s['candidates'] if c['action'].get('type') == 'FreeAction'}))
            break
        e = e.fork(s['decision_id'], js[0])


if __name__ == '__main__':
    main()
