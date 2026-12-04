"""E567: does a seat fill what it lacks?  Rounds 1-3 of recorded games, the 2-ore (id 3) and the 7-credit (id 4) power action.
A: every 7-credit (and 2-ore) action played: ore and credits with the next income (balance_scores' numbers), whether the other one was open, compared, values.
B: every own turn at which a kind is short: at that same decision, is the action that gives it taken, open, possible after burning (2 tokens left), gone, or is the
power short.  Then per seat, round and kind the best of these states.  (Until the debate of 163 the round was pooled: wrong, a burn could belong to another turn.)
Replay of the logs, read only.  Run with scratch_162_run.py (engine copy).   scratch_fill_short.py <run dir> [...]"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment  # noqa: E402
from four_factions.value import production  # noqa: E402

NAME = {3: '2ore', 4: '7credits'}
ORDER = ['taken', 'open, not taken', 'only by burning', 'gone, we took it before', 'gone, used by others', 'power short']


def ahead(state, p):
    inc = production(state, p, include_booster=False)
    return p['resources']['ore']+inc[0], p['resources']['credits']+inc[1]


def short(o, c):
    return 'credits' if c < o else 'ore' if c > 2*o else 'even'


fate, plays = defaultdict(Counter), defaultdict(Counter)
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        result = json.loads(file.read_text())
        env = Environment(result['seed'], 2000)
        s = json.loads(env.snapshot_json())
        seen, ours, cost = defaultdict(list), set(), {}
        for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt'):
            row, st, me = json.loads(line), s['state'], s['player']
            rnd, acts = st['round'], [c['action'] for c in s['candidates']]
            if rnd > 3:
                break
            a, who = acts[row['index']], result['factions'][me]
            turn = any(x['type'] == 'Pass' for x in acts)
            if turn and rnd >= 1:
                p = st['players'][me]
                o, c = ahead(st, p)
                opened = {x['id']: i for i, x in enumerate(acts) if x['type'] == 'PowerAction' and x.get('id') in NAME}
                need = short(o, c)
                if need != 'even':
                    i = 3 if need == 'ore' else 4
                    w = p['resources']['power']
                    each = 2 if who == 'Nevlas' and any(x['kind'] == 'PlanetaryInstitute' for x in p['structures']) else 1
                    tokens = 4//each
                    burns = max(0, tokens-w['bowl3'])
                    can_burn = burns > 0 and 2*burns <= w['bowl2'] and w['bowl1']+w['bowl2']+w['bowl3']-burns >= 2
                    if a['type'] == 'PowerAction' and a.get('id') == i:
                        state = 'taken'
                    elif i in opened:
                        state = 'open, not taken'
                    elif i in set(st.get('used_power_actions') or ()):
                        state = 'gone, we took it before' if (who, rnd, i) in ours else 'gone, used by others'
                    else:
                        state = 'only by burning' if can_burn else 'power short'
                    seen[who, rnd, need].append(state)
                    if state == 'only by burning':      # fewest burns of the round, tokens held before and left after
                        held = w['bowl1']+w['bowl2']+w['bowl3']
                        cost[who, rnd, need] = min(cost.get((who, rnd, need), (9, 0, 0)), (burns, held, held-burns))
                    if state in ('open, not taken', 'only by burning'):
                        print(f"{state}: {run.name[4:7]} R{rnd} {who} row{row['step']} {need} short, o{p['resources']['ore']} c{p['resources']['credits']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']}")
                if a['type'] == 'PowerAction' and a.get('id') in NAME:
                    ours.add((who, rnd, a['id']))
                    other = 7-a['id']
                    value = {}
                    for x in row['compared']:
                        if x.get('complete') and x.get('first') is not None:
                            value[x['first']] = max(value.get(x['first'], -1e9), x['value'])
                    mine, his = value.get(row['index']), value.get(opened.get(other))
                    need = short(o, c)
                    plays[who, NAME[a['id']]][f"{need} short" if need != 'even' else 'even'] += 1
                    print(f"{run.name[4:7]} R{rnd} {who} row{row['step']} took {NAME[a['id']]} | now o{p['resources']['ore']} c{p['resources']['credits']} "
                          f"with income o{o} c{c} short: {need} | {NAME[other]} {'open' if other in opened else 'not open'}"
                          f"{'' if his is None else f', compared {his:.1f} against {mine}'} | {row['selected']} of {[x['goal'] for x in row['compared']]}")
            env.step(row['decision_id'], row['index'])
            s = json.loads(env.snapshot_json())
        for (who, rnd, need), states in seen.items():
            best = next(x for x in ORDER if x in states)
            fate[who, need][best] += 1
            if best in ORDER[1:3] and (who, rnd, 3 if need == 'ore' else 4) in ours:
                fate['all', 'taken in the same round at a turn that did not count as short'][best] += 1
            elif best == 'only by burning':
                burns, held, left = cost[who, rnd, need]
                fate['burn', need, 'burns'][burns] += 1
                fate['burn', need, 'burns, tokens held -> left'][f'{burns}: {held}->{left}'] += 1
            fate['all', 'both'][best] += 1
            for x in states:
                fate['all', 'decisions'][x] += 1
print()
for k, v in sorted(plays.items()):
    print('played', k, dict(v))
for k, v in sorted(fate.items()):
    print('seat-rounds', k, dict(v))
