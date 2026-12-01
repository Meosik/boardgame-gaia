"""152 (debate 1/1): Xenos action turns before its first federation, R2-R4: how many OreToPowerBowl3 steps (engine
forks) until a FormFederation is legal, and the most tokens (bowls 1-3) a legal federation leaves (tokens - satellites,
reward ignored). Also the strategy_teacher.py:202 condition parts (tokens<6, ore>=3, bowl3<3). Read only.

  scratch_152_xenos_ore3_steps.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]


def atype(c):
    a = c['action']
    if isinstance(a, dict) and a.get('type') == 'FreeAction':
        return f"{a.get('kind')}{a.get('count')}"
    return a.get('type') if isinstance(a, dict) else str(a)


def best_left(snap, seat):
    pw = snap['state']['players'][seat]['resources']['power']
    tokens = pw['bowl1'] + pw['bowl2'] + pw['bowl3']
    sats = [len(c['action'].get('satellite_hexes') or []) for c in snap['candidates'] if atype(c) == 'FormFederation']
    return (tokens - min(sats)) if sats else None


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    from gaia_rl import Environment
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        if seat is not None and facs[seat] == 'Xenos' and 'ActionPhase' in str(state.get('phase')) \
                and 2 <= state['round'] <= 4:
            p = state['players'][seat]
            if p.get('federated_hexes'):
                break
            r = p['resources']
            pw = r['power']
            tokens = pw['bowl1'] + pw['bowl2'] + pw['bowl3']
            out = []
            e = env
            s = snap
            for n in range(0, r['ore'] + 1):
                left = best_left(s, seat)
                if left is not None:
                    out.append(f'{n}:{left}')
                js = [j for j, c in enumerate(s['candidates']) if atype(c) == 'OreToPowerBowl31']
                if not js:
                    break
                e = e.fork(s['decision_id'], js[0])
                s = json.loads(e.snapshot_json())
            print(f"R{state['round']} row{i} tok {tokens} ore {r['ore']} b3 {pw['bowl3']} "
                  f"cond tok<6 {tokens < 6} ore>=3 {r['ore'] >= 3} b3<3 {pw['bowl3'] < 3} | steps:tokens-left {out or 'none'}")
        env.step(row['decision_id'], row['index'])


if __name__ == '__main__':
    main()
