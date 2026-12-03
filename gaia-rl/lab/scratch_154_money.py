"""Credits and ore ledger of one game, every seat and round: stock at the start of the actions, round income, gains and spending
by purpose, what is left when the round ends. Differences of the real states, engine replay only, read only.
Income = every change outside the action phase or on the step that ends the round. Conversions are their own lines.
  scratch_154_money.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
facs = result['factions']
env = Environment(result['seed'], 2000)


def label(a):
    t = a.get('type', '?')
    if t == 'Upgrade':
        to = a['to']
        return 'up ' + (next(iter(to)) if isinstance(to, dict) else to)
    if t == 'FreeAction':
        return 'free ' + a['kind']
    if t == 'PowerAction':
        return f"power action {a.get('id')}{' mine' if a.get('coord') else ''}"
    return t


def have(st):
    return [(p['resources']['credits'], p['resources']['ore']) for p in st['players']]


book = defaultdict(lambda: defaultdict(lambda: [0, 0, 0]))      # (seat, round) -> label -> [credits, ore, times]
start, left = {}, {}
st = json.loads(env.snapshot_json())['state']
for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    st, seat = snap['state'], snap.get('player')
    rnd, action_phase = st['round'], 'ActionPhase' in str(st['phase'])
    if action_phase:
        for s, h in enumerate(have(st)):
            start.setdefault((s, rnd), h)
            left[s, rnd] = h
    a = snap['candidates'][row['index']]['action']
    env.step(row['decision_id'], row['index'])
    after = json.loads(env.snapshot_json())['state']
    for s, (b, c) in enumerate(zip(have(st), have(after))):
        d = c[0]-b[0], c[1]-b[1]
        if d == (0, 0):
            continue
        if not action_phase or after['round'] != rnd:
            key, name = (s, after['round']), 'INCOME'
        elif s == seat:
            key, name = (s, rnd), label(a) if isinstance(a, dict) else str(a)
        else:
            key, name = (s, rnd), 'other seat step'
        e = book[key][name]
        e[0] += d[0]
        e[1] += d[1]
        e[2] += 1
st = json.loads(env.snapshot_json())['state']
for s, h in enumerate(have(st)):
    left[s, 6] = h

for s, f in enumerate(facs):
    print('##', f)
    total = defaultdict(lambda: [0, 0, 0])
    for r in range(1, 7):
        lines = book[s, r]
        check = [start[s, r][k] + sum(v[k] for n, v in lines.items() if n != 'INCOME') for k in (0, 1)]
        print(f"R{r} start c{start[s, r][0]} o{start[s, r][1]} | income c{lines['INCOME'][0]} o{lines['INCOME'][1]} | left c{left[s, r][0]} o{left[s, r][1]}"
              f"{'' if tuple(check) == left[s, r] else f' CHECK {check}'} | "
              + ', '.join(f"{n} x{v[2]} c{v[0]:+d} o{v[1]:+d}" for n, v in sorted(lines.items(), key=lambda kv: kv[1][0]) if n != 'INCOME'))
        for n, v in lines.items():
            for k in range(3):
                total[n][k] += v[k]
    print('TOTAL', ', '.join(f"{n} x{v[2]} c{v[0]:+d} o{v[1]:+d}" for n, v in sorted(total.items(), key=lambda kv: kv[1][0])))
