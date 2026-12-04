"""E567: does a seat fill what it lacks?  Rounds 1-3 of recorded games, the 2-ore (id 3) and the 7-credit (id 4) power action.
A: every 7-credit (and 2-ore) action played: ore and credits with the next income (balance_scores' numbers), whether the other one was open, compared, values.
B: per seat and round, what happened to the action that gives the short kind at the first own turn: taken by us, open but not taken, power short, taken by others.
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
        seen = defaultdict(lambda: {'open': set(), 'took': set(), 'used': set(), 'burn': set(), 'short': Counter()})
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
                e = seen[who, rnd]
                e['open'] |= set(opened)
                e['short'][short(o, c)] += 1
                used = set(st.get('used_power_actions') or ()) & set(NAME)
                e['used'] |= used
                w = p['resources']['power']
                burns = max(0, 4-w['bowl3'])
                if 2*burns <= w['bowl2'] and w['bowl1']+w['bowl2']+w['bowl3']-burns >= 2:       # 4 power by burning, 2 tokens left (keep_token)
                    e['burn'] |= set(NAME)-used
                if a['type'] == 'PowerAction' and a.get('id') in NAME:
                    e['took'].add(a['id'])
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
        for (who, rnd), e in seen.items():
            need = e['short'].most_common(1)[0][0]
            for i, kind in ((3, 'ore'), (4, 'credits')):
                state = 'taken' if i in e['took'] else 'open, not taken' if i in e['open'] else 'only by burning' if i in e['burn'] else 'used by others' if i in e['used'] else 'power short'
                fate[who, kind, 'needed' if need == kind else 'not needed'][state] += 1
                if need == kind:
                    fate['all', 'both', 'needed'][state] += 1
                    if state == 'open, not taken':
                        print('open, needed, not taken:', run.name[4:7], f'R{rnd}', who, kind)
print()
for k, v in sorted(plays.items()):
    print('played', k, dict(v))
for k, v in sorted(fate.items()):
    print('seat-rounds', k, dict(v))
