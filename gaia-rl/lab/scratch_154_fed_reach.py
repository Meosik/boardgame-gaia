"""154, every action decision before a seat's first federation (E472): the most power one federation can hold under
  two   - buildings chained within 2 hexes (no satellite limit),
  cur   - satellites <= tokens in the bowls - 2,
  rew   - satellites payable from the bowls and >= 2 tokens left after the best reward in the supply (kind 3: +2 tokens,
          Gaia area counted, as fed_tokens); no rest needed in round 6.
Fewest satellites per building set: exact node-weighted Steiner tree (Dreyfus-Wagner, own buildings free, empty space 1, the rest
closed).  Checked against the engine's fewest satellites (tokens unlimited) wherever a federation's power is there.  Read only.
  scratch_154_fed_reach.py <game dir>
"""
import copy
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import teacher_patches as tp
from gaia_rl import Environment

INF = 99


def sets(state, player):
    """[(satellites, power, hexes)] of every set of own building groups (touching buildings are one group)."""
    cells, ships = state['board']['hexes'], {str(c) for c in (state['board'].get('spaceship_tiles') or {}).values()}
    power = {str(s['hex']): tp._fed_power(player, s) for s in player['structures'] if tp._structure_power(s)}
    groups, left = [], set(power)
    while left:
        group, todo = set(), [left.pop()]
        while todo:
            h = todo.pop()
            group.add(h)
            near = {n for n in tp._hex_neighbors(h) if n in left}
            left -= near
            todo.extend(near)
        groups.append(group)
    room = [h for h, c in cells.items() if h not in power and not c.get('planet') and not c.get('structures') and h not in ships]
    names = list(power)+room
    at = {h: i for i, h in enumerate(names)}
    n = len(names)
    w = np.array([0]*len(power)+[1]*len(room)+[INF])
    near = np.array([[at.get(x, n) for x in tp._hex_neighbors(h)] for h in names]+[[n]*6])

    def relax(d):
        while True:
            new = np.minimum(d, d[near].min(axis=1)+w)
            new[n] = INF
            if (new == d).all():
                return d
            d = new

    full = 1 << len(groups)
    dp = np.full((full, n+1), INF)
    out = []
    for mask in range(1, full):
        d = np.full(n+1, INF)
        if mask & (mask-1) == 0:
            d[[at[h] for h in groups[mask.bit_length()-1]]] = 0
        else:
            sub = (mask-1) & mask
            while sub > mask ^ sub:
                d = np.minimum(d, dp[sub]+dp[mask ^ sub]-w)
                sub = (sub-1) & mask
            d[n] = INF
        dp[mask] = relax(d)
        hexes = set().union(*(g for k, g in enumerate(groups) if mask >> k & 1))
        out.append((int(dp[mask].min()), sum(power[h] for h in hexes), hexes))
    return out


def engine_least(state, seat):
    rich = copy.deepcopy(state)
    rich['players'][seat]['resources']['power']['bowl1'] = 30
    snap = json.loads(Environment.from_state_json(json.dumps(rich), 2000).snapshot_json())
    return min((len(c['action']['satellite_hexes']) for c in snap['candidates'] if c['action'].get('type') == 'FormFederation'), default=None)


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    env, facs, count = Environment(result['seed'], 2000), result['factions'], Counter()
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if seat is not None and 'ActionPhase' in str(st['phase']) and not st['players'][seat].get('federated_hexes'):
            p, who, a = st['players'][seat], facs[seat], row['chosen']['action']
            need, w = tp._fed_threshold(p), p['resources']['power']
            pay = w['bowl1']+w['bowl2']+w['bowl3']
            gain = 2*(3 in st['research_board']['federation_tokens'])
            last = st['round'] >= 6
            limit = {'cur': max(0, pay-2), 'rew': pay if last else max(0, min(pay, tp._power_tokens(p)+gain-2))}
            found = sets(st, p)
            best = {k: max(q for s, q, _ in found if s <= v) for k, v in limit.items()}
            left = {str(s['hex']) for s in p['structures'] if tp._structure_power(s)}
            power, two = {str(s['hex']): tp._fed_power(p, s) for s in p['structures']}, 0
            while left:
                todo, total = [left.pop()], 0
                while todo:
                    h = todo.pop()
                    total += power[h]
                    near = {o for o in left if tp._hex_distance(h, o) <= 2}
                    left -= near
                    todo.extend(near)
                two = max(two, total)
            best['two'] = two
            ready = [s for s, q, _ in found if q >= need]
            least = min(ready, default=None)
            check = ''
            if ready:
                real = engine_least(st, seat)
                count['engine check equal' if real == least else 'engine check DIFFERENT'] += 1
                check = f'engine {real}'
            legal = any(c['action'].get('type') == 'FormFederation' for c in snap['candidates'])
            count[who, 'decisions'] += 1
            count[who, 'cur < rew'] += best['cur'] < best['rew']
            count[who, 'two != rew'] += best['two'] != best['rew']
            count[who, 'two > rew'] += best['two'] > best['rew']
            count[who, 'two < rew'] += best['two'] < best['rew']
            for k in best:
                count[who, f'{k} reaches {need}'] += best[k] >= need
            fed = a.get('type') == 'FormFederation'
            print(f"row{i} {who} R{st['round']} need {need} all {sum(power.values())} | two {best['two']} cur {best['cur']} rew {best['rew']} | "
                  f"bowls {pay} total {tp._power_tokens(p)} limits cur {limit['cur']} rew {limit['rew']} | least satellites {least} {check} legal {legal} | "
                  f"{a.get('type')} {a.get('coord') or ''}{' FIRST FEDERATION ' + str(len(a['satellite_hexes'])) if fed else ''}")
        env.step(row['decision_id'], row['index'])
    for key in sorted(count, key=str):
        print(key, count[key])


if __name__ == '__main__':
    main()
