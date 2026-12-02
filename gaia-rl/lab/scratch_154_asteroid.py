"""154 BalTaks: the three moves that spent a former on an asteroid (rows 75, 110, 149). Planet type, Transdim planets in
reach (gaia_asteroid_hold's condition), and the one-step evaluation of every candidate with former_qic off and on.
Real engine forks, one step, no rollouts, read only.
  scratch_154_asteroid.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
ROWS = (75, 110, 149)


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine(
        result['seed'], bgg_openings=True, shared_factions=True)
    import four_factions.preparation as prep
    env = Environment(result['seed'], 2000)
    seat = result['factions'].index('BalTaks')
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        if i in ROWS:
            snap = json.loads(env.snapshot_json())
            st = snap['state']
            p = st['players'][seat]
            assert snap['player'] == seat
            assert snap['candidates'][row['index']]['action'] == row['chosen']['action']
            hexes = st['board']['hexes']

            def planet(a):
                return ((hexes.get(str(a.get('coord'))) or {}).get('planet') or {}).get('planet_type')
            a = row['chosen']['action']
            print(f"row{i} R{st['round']} {a['type']} {a['coord']} planet {planet(a)} | Transdim in reach {tp._reach_targets(st, p, ('Transdim',))} "
                  f"| hold last round {tp.GAIA_ASTEROID_HOLD_LAST_ROUND} rider {p['faction'] in tp.GAIA_RIDERS} mj01 {bool(tp._part(p, 'mj01'))} "
                  f"| gaia {p['research_tracks']['gaia']} power {p['resources']['power']} formers {p['gaiaformers_total']} spent {p['resources']['spent_gaia_formers']}")
            print('   compared', [(c['goal'], c['first'], c.get('value')) for c in row['compared']])
            after = [json.loads(env.fork(snap['decision_id'], j).snapshot_json())['state'] for j in range(len(snap['candidates']))]
            for on in (False, True):
                tp._guide['former_qic'] = on
                base = prep.potential(st, seat)
                vals = [prep.potential(s, seat)-base for s in after]
                order = sorted(range(len(vals)), key=lambda j: -vals[j])
                print(f"   former_qic {on}: chosen {vals[row['index']]:+.2f} rank {order.index(row['index'])+1}/{len(vals)}")
                shown = set()
                for j in order:
                    b = snap['candidates'][j]['action']
                    if planet(b) is None or 'Build' not in b['type'] and 'Mine' not in b['type'] and b['type'] != 'GaiaFormation':
                        continue
                    key = (b['type'], b['coord'])
                    if key not in shown and len(shown) < 14:
                        shown.add(key)
                        print(f"      {vals[j]:+7.2f} {b['type']} {b['coord']} {planet(b)} spent "
                              f"{after[j]['players'][seat]['resources']['spent_gaia_formers']}")
            tp._guide['former_qic'] = False
        env.step(row['decision_id'], row['index'])


main()
