"""152 row180 Xenos: every legal FormFederation candidate by satellites, starting mines inside, buildings/power left
outside, whether the prune (work tree, fedtokens factory) blocks it, and where the played one sits. Read only.

  scratch_152_xenos_fed180.py <game dir> <row> [start hexes comma-separated by ;]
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
    game, stop = Path(sys.argv[1]), int(sys.argv[2])
    starts = set(sys.argv[3].split(';')) if len(sys.argv) > 3 else set()
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    for row in rows[:stop]:
        env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
    seat, cands = snap['player'], snap['candidates']
    p = snap['state']['players'][seat]
    power = {str(s['hex']): tp._structure_power(s) for s in p['structures']}
    blocked = tp.prune_indices(snap)
    feds = [i for i, c in enumerate(cands) if c['action'].get('type') == 'FormFederation']
    print(p['faction'], 'R', snap['state']['round'], 'row', stop, '| candidates', len(cands), '| federations', len(feds),
          '| played', rows[stop]['index'], '| tokens', p['resources']['power'])
    print('keys', sorted(cands[feds[0]]['action'].keys()) if feds else None)
    table = Counter()
    for i in feds:
        a = cands[i]['action']
        sats = [str(h) for h in a.get('satellite_hexes') or []]
        hexes = {str(h) for h in a.get('hexes') or a.get('building_hexes') or []}
        inside = [h for h in power if h in hexes]
        out_power = sum(v for h, v in power.items() if h not in hexes)
        n_start = len(starts & set(inside))
        key = (len(sats), n_start, len(power)-len(inside), out_power, i in blocked)
        table[key] += 1
        if i == rows[stop]['index']:
            print('PLAYED', i, 'sats', len(sats), 'start inside', n_start, 'inside', inside, 'outside power', out_power,
                  'token', a.get('token'))
    print('(satellites, start mines inside, buildings outside, outside power, pruned): count')
    for key in sorted(table):
        print(' ', key, table[key])


if __name__ == '__main__':
    main()
