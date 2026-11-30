"""150b: R1-3 ore ledger per seat (income, spending by action type, conversions). Read only.

  scratch_150b_ore.py <game dir> [faction ...]

Replays the game; every ore change of a seat is attributed to the step that caused it: the seat's own action
(by action type, conversions shown separately), or 'income/phase' when the round changes, or 'other seat' otherwise.
"""
import gzip
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python')]


def label(action):
    if not isinstance(action, dict):
        return str(action)
    t = action.get('type', '?')
    if t == 'Upgrade' or 'Upgrade' in t:
        return f"{t}->{action.get('to') or action.get('target') or action.get('kind') or ''}"
    return t


def main():
    from gaia_rl import Environment
    game = Path(sys.argv[1]).expanduser()
    want = set(sys.argv[2:])
    env = Environment(json.loads((game/'result.json').read_text())['seed'], 2000)
    led = defaultdict(lambda: defaultdict(lambda: [0, 0]))  # faction -> label -> [ore sum, count]
    low = defaultdict(int)
    trace = defaultdict(list)
    for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        state = snap['state']
        rnd = state.get('round') or 0
        if rnd >= 4:
            break
        before = [p['resources']['ore'] for p in state['players']]
        actor = snap['player']
        act = snap['candidates'][row['index']]['action']
        env.step(row['decision_id'], row['index'])
        after_state = json.loads(env.snapshot_json())['state']
        after = [p['resources']['ore'] for p in after_state['players']]
        changed_round = (after_state.get('round') or 0) != rnd
        for i, p in enumerate(after_state['players']):
            f = p['faction']
            if want and f not in want:
                continue
            d = after[i] - before[i]
            if i == actor and rnd >= 1 and not changed_round:
                key = label(act)
                if d or key not in ('Pass',):
                    led[f][key][0] += d
                    led[f][key][1] += 1
                if d:
                    trace[f].append(f"R{rnd} {key} {before[i]}->{after[i]}")
                if before[i] <= 1 and act.get('type') not in ('Pass',) if isinstance(act, dict) else False:
                    low[f] += 1
            elif d:
                key = 'income/phase' if changed_round or rnd < 1 else 'other seat'
                led[f][key][0] += d
                led[f][key][1] += 1
                trace[f].append(f"R{rnd}->{after_state.get('round')} {key} {before[i]}->{after[i]}")
    for f, items in led.items():
        print(f"== {f}  (own actions taken at ore<=1: {low[f]})")
        for k, (s, n) in sorted(items.items(), key=lambda kv: kv[1][0]):
            if s:
                print(f"  {k:40s} ore {s:+d}  ({n}x)")
        print('  trace:', ' | '.join(trace[f]))


if __name__ == '__main__':
    main()
