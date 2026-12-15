"""196 review vs 195: credits > 1.8 x (ore + ore income) at pass (R1-R3), ore->credit conversions,
power action 7 credits vs 2 ore, first federation <=R3, decisions, max seconds. Replays every game."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
os.environ['GAIA_FEDERATION_SATELLITE_CAP'] = '4,5'
os.environ['GAIA_FEDERATION_ONE_ROUTE'] = '1'
ROOT = Path('/home/sohegi/projects/gaia-work/gaia-rl')
sys.path[:0] = [str(ROOT / 'baseline-teacher-20260917'), str(ROOT / 'tools')]
from gaia_rl import Environment  # noqa: E402
from four_factions import value as v  # noqa: E402

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')


def load(name):
    out = collections.Counter()
    seats, maxs, ndec = {}, 0.0, 0
    excess = collections.Counter()
    excess_amt = 0.0
    pass_rows = []
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        env = Environment(res['seed'], 2000)
        if not res.get('complete'):
            continue
        rows = [json.loads(line) for line in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
        fed = {}
        for row in rows:
            ndec += 1
            maxs = max(maxs, float(row.get('seconds') or 0))
            snap = json.loads(env.snapshot_json())
            state, seat = snap['state'], snap['player']
            rd = state['round']
            act = snap['candidates'][row['index']]['action']
            t = act.get('type')
            fac = state['players'][seat]['faction']
            if 1 <= rd <= 3:
                if t == 'FormFederation' and seat not in fed:
                    fed[seat] = rd
                if t == 'FreeAction':
                    out['free:' + str(act.get('kind'))] += 1
                if t in ('PowerAction', 'Power'):
                    out['power:' + json.dumps({k: x for k, x in act.items() if k != 'type'})[:40]] += 1
                if t == 'Pass':
                    p = state['players'][seat]
                    r = p['resources']
                    inc = v.production(state, p, include_booster=False)[0]
                    cap = 1.8 * (r.get('ore', 0) + max(0, inc))
                    cr = r.get('credits', 0)
                    pass_rows.append(1)
                    if cr > cap:
                        excess[fac] += 1
                        excess_amt += cr - cap
            env.step(row['decision_id'], row['index'])
        for i, f in enumerate(res['factions']):
            seats[(res['seed'], f)] = fed.get(i)
    ok = sum(1 for x in seats.values() if x is not None and x <= 3)
    print('==', name, 'decisions', ndec, 'max s', round(maxs, 2))
    print(' passes R1-3', len(pass_rows), 'credits>cap', sum(excess.values()), 'excess credits total', round(excess_amt, 1))
    print(' excess by faction', dict(excess.most_common()))
    print(' first fed <=R3', ok, '/', len(seats))
    zero = collections.Counter(f for (s, f), x in seats.items() if not (x is not None and x <= 3))
    print(' no fed <=R3', dict(zero.most_common()))
    print(' actions', dict(sorted((k, n) for k, n in out.items())))


for name in ('lab-195-todayfixes-183seeds-r3', 'lab-196-resbalance-183seeds-r3'):
    load(name)
