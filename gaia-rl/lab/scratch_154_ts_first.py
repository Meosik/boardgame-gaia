"""154 BalTaks. (1) R4 rows 158, 163, 168: upgrade one mine outside to a trading station (engine fork), then the federations
legal on the same resulting board when BalTaks is to move again (state of the fork with the turn given back, opponents do
not move in between). (2) row106: is -7,-1 blocked by prune_scores, and what formed_mine_scores makes of it. Read only.
  scratch_154_ts_first.py <game dir>
"""
import copy
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def kind(s):
    return next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']


def feds(state, seat, Environment):
    snap = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())
    at = {s['hex']: kind(s) for s in state['players'][seat]['structures']}
    found = {}
    for c in snap['candidates']:
        a = c['action']
        if a.get('type') == 'FormFederation':
            inside = tuple(sorted((h, at.get(h, '?')) for h in a['hexes']))
            found[inside, len(a['satellite_hexes'])] = a['satellite_hexes']
    return snap.get('player'), found


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine(
        result['seed'], bgg_openings=True, shared_factions=True)
    from current_actions.conservation import blocked
    env = Environment(result['seed'], 2000)
    seat = result['factions'].index('BalTaks')
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        if i in (106, 158, 163, 168):
            snap = json.loads(env.snapshot_json())
            st, cands = snap['state'], snap['candidates']
            assert snap['player'] == seat and cands[row['index']]['action'] == row['chosen']['action']
        if i == 106:
            plain = [(0.0, 'x')]*len(cands)
            first = tp.prune_scores(env, snap, plain)
            print('row106 prune blocks the chosen mine:', blocked(first[row['index']]), '| live mines after prune',
                  sorted({(c['action']['type'], c['action']['coord']) for j, c in enumerate(cands)
                          if not blocked(first[j]) and 'Build' in c['action'].get('type', '')}))
            for name, start in (('formed_mine after prune', first), ('formed_mine on unpruned scores', plain)):
                out = tp.formed_mine_scores(env, snap, start)
                best = max((j for j in range(len(out)) if not blocked(out[j])), key=lambda j: out[j][0])
                print('  ', name, '-> chosen blocked', blocked(out[row['index']]), 'score', out[row['index']][:2], '| best', cands[best]['action'], out[best][:2])
        elif i in (158, 163, 168):
            p = st['players'][seat]
            inside = set(p['federated_hexes'])
            _, now = feds(st, seat, Environment)
            print(f"row{i} now: o{p['resources']['ore']} c{p['resources']['credits']} power {p['resources']['power']}; federations {[(k[0], k[1]) for k in now]}")
            for j, c in enumerate(cands):
                a = c['action']
                if a.get('type') != 'Upgrade' or a['coord'] in inside or a['to'] != 'TradingStation':
                    continue
                after = json.loads(env.fork(snap['decision_id'], j).snapshot_json())['state']
                q = after['players'][seat]
                again = copy.deepcopy(st)           # BalTaks to move, with its own board and resources from the fork
                again['players'][seat] = q
                for h, cell in again['board']['hexes'].items():
                    if h == a['coord']:
                        again['board']['hexes'][h] = after['board']['hexes'][h]
                who, found = feds(again, seat, Environment)
                print(f"   TS at {a['coord']}: o{q['resources']['ore']} c{q['resources']['credits']} to move {who == seat}")
                for (hexes, sats), where in sorted(found.items(), key=lambda kv: (len(kv[0][0]), kv[0][1])):
                    left = [s['hex'] for s in q['structures'] if s['hex'] not in inside and s['hex'] not in dict(hexes)]
                    print('      ', dict(hexes), 'satellites', sats, where, 'left outside', left)
        env.step(row['decision_id'], row['index'])


main()
