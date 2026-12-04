"""E554: power conversions as one bundle (o ore, c credits, k knowledge, q QIC paid together).  Recorded games are replayed (no search) and at every
action-phase decision with power in bowl III the first choices are counted:
  raw     = the engine's PowerTo{Ore,Credit,Knowledge,Qic} candidates, every count
  menu    = raw minus teacher_patches._prune_convs (kinds that pay for nothing; power -> credit is always kept)
  all     = every bundle the power pays for; orders = the same bundles as sequences of one batch per kind (what several decisions make of them)
  short   = only bundles that are exactly the shortfall of a cost of teacher_patches._pay_targets (places not checked, nothing burnt, no other payment)
Also: turns in which two or more kinds were converted, and tokens Nevlas' institute would have saved.
  scratch_power_bundle.py <run dir> [...]"""
import gzip
import json
import os
import sys
import time
from collections import Counter, defaultdict
from math import factorial
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment  # noqa: E402
import teacher_patches as tp  # noqa: E402

COST = {'PowerToOre': 3, 'PowerToCredit': 1, 'PowerToKnowledge': 4, 'PowerToQic': 4}
NAMES = ('ore', 'credits', 'knowledge', 'qic')
PRICE = (3, 1, 4, 4)
REACT = ('ChargePower', 'TaklonsChargePower', 'ChooseIncomeOrder')


def double(p):
    return p['faction'] == 'Nevlas' and any(tp._kind_of(s) == 'PlanetaryInstitute' for s in p['structures'])


def power_of(p):
    w = p['resources']['power']
    return w['bowl3']*(2 if double(p) else 1)+3*(w.get('brainstone') == 'Area3')


def bundles(power):
    return [(o, c, k, q) for q in range(power//4+1) for k in range((power-4*q)//4+1)
            for o in range((power-4*q-4*k)//3+1) for c in range(power-4*q-4*k-3*o+1) if o+c+k+q]


def shorts(state, p, cands, power):
    out = set()
    for _, cost, _, _ in tp._pay_targets(state, p, cands):
        need = tuple(max(0, cost.get(n, 0)-p['resources'][n]) for n in NAMES)
        if any(need) and sum(a*b for a, b in zip(need, PRICE)) <= power:
            out.add(need)
    return out


if __name__ == '__main__':
    assert len(bundles(8)) == 34 and sum(8//x for x in PRICE) == 14
    rows, turns, t0 = defaultdict(list), Counter(), time.time()
    for run in map(Path, sys.argv[1:]):
        for file in sorted(run.glob('**/result.json')):
            result = json.loads(file.read_text())
            env, turn, first = Environment(result['seed'], 2000), {}, {}
            for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt'):
                row, s = json.loads(line), json.loads(env.snapshot_json())
                state, seat, cands = s['state'], s['player'], s['candidates']
                chosen = cands[row['index']] if row['index'] < len(cands) else None
                if chosen is None or s['player'] != row['seat'] or ('chosen' in row and row['chosen'] != chosen):
                    print('   the replay leaves the log at step', row['step'], '- the rest of this game is not counted')
                    break
                a = chosen['action']
                if 'ActionPhase' in state['phase'] and not all(c['action']['type'] in REACT for c in cands):
                    p = state['players'][seat]
                    power = power_of(p)
                    raw = {i for i, c in enumerate(cands) if c['action'].get('kind') in COST}
                    if power and raw:
                        menu = raw-tp._prune_convs(state, p, cands)
                        every = bundles(power)
                        group = 'Nevlas+PI' if double(p) else 'Nevlas' if p['faction'] == 'Nevlas' else 'others'
                        rows[group].append((power, len(raw), len(menu), len(every), sum(factorial(sum(x > 0 for x in b)) for b in every),
                                            len(shorts(state, p, cands, power)), len(cands)))
                        if group == 'Nevlas':       # the same bowls, every token worth 2; menu is not known
                            twice, single = 2*power, sum(2*power//x for x in PRICE)
                            every = bundles(twice)
                            rows['Nevlas as if with PI'].append((twice, single, single, len(every), sum(factorial(sum(x > 0 for x in b)) for b in every),
                                                                 len(shorts(state, p, cands, twice)), len(cands)))
                    if a.get('kind') in COST:
                        if seat not in turn:
                            first[seat] = shorts(state, p, cands, power)
                        turn.setdefault(seat, []).append((a['kind'], a['count']))
                    elif a['type'] != 'FreeAction':
                        got = turn.pop(seat, [])
                        if got:
                            group = 'Nevlas+PI' if double(p) else 'others'
                            turns[group, 'turns with a power conversion'] += 1
                            turns[group, 'two or more kinds'] += len({k for k, _ in got}) > 1
                            turns[group, 'two or more steps'] += len(got) > 1
                            total = tuple(sum(n for k, n in got if k == kind) for kind in COST)       # COST has the order of NAMES
                            turns[group, 'R6' if state['round'] == 6 else 'R1-5', 'the played total is a short bundle' if total in first[seat]
                                  else f"not in short, before {a['type']}"] += 1
                            if group == 'Nevlas+PI':
                                costs = [COST[k]*n for k, n in got]
                                turns[group, 'tokens a bundle saves'] += sum((c+1)//2 for c in costs)-(sum(costs)+1)//2
                env.step(row['decision_id'], row['index'])
            print(run.name, result['factions'], f'{time.time()-t0:.0f}s', flush=True)
    for group, r in sorted(rows.items()):
        n = len(r)
        print(f'{group}: {n} decisions; mean (max) of:')
        for i, name in enumerate(('power', 'raw', 'menu', 'all', 'orders', 'short', 'all candidates')):
            v = [x[i] for x in r]
            print(f'  {name:15s} {sum(v)/n:7.1f} ({max(v)})')
        print('  short = 0 in', sum(x[5] == 0 for x in r), 'decisions; short < menu in', sum(x[5] < x[2] for x in r), '; short > menu in', sum(x[5] > x[2] for x in r))
    for k, v in sorted(turns.items(), key=str):
        print(k, v)
