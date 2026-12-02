"""154: health, research levels per round end, and every decision of one seat with resources before it. Read only.

  scratch_154_review.py <game dir> [faction] [last round]
"""
import gzip
import json
import os
import statistics
import sys
from collections import Counter
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]


def short(a):
    if not isinstance(a, dict):
        return str(a)
    return a.get('type', '?') + ' ' + ' '.join(f'{k}={v}' for k, v in a.items() if k != 'type' and v not in (None, [], False))[:150]


def main():
    game = Path(sys.argv[1])
    who = sys.argv[2] if len(sys.argv) > 2 else 'BalTaks'
    last = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    from gaia_rl import Environment
    result = json.loads((game/'result.json').read_text())
    facs = result['factions']
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    secs = [r['seconds'] for r in rows]
    print('rows', len(rows), 'median', round(statistics.median(secs), 1), 'max', round(max(secs), 1),
          'fallback', sum(bool(r['fallback_timeout']) for r in rows), 'blocked decisions', sum(r['prune_blocked'] > 0 for r in rows),
          'blocked sum', sum(r['prune_blocked'] for r in rows), 'menu_tie', sum(bool(r['menu_tie']) for r in rows))
    tm = [(i, facs[r['seat']], r['round'], r['selected']) for i, r in enumerate(rows)
          if any('target-mine' in str(c.get('goal')) for c in r.get('compared') or [])]
    print('target-mine compared', len(tm), 'won', sum('target-mine' in str(t[3]) for t in tm), tm)
    reasons = Counter()
    for r in rows:
        if facs[r['seat']] == who and r['round'] <= 2:
            reasons.update(r.get('blocked_reasons') or {})
    print(who, 'R1-2 blocked reasons', dict(reasons))
    rnd, levels = None, {}
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        state, seat = snap['state'], snap.get('player')
        if state['round'] != rnd:
            if rnd is not None:
                print('=== end R', rnd, {facs[s]: p['research_tracks'] for s, p in enumerate(state['players'])})
            rnd = state['round']
        a = snap['candidates'][row['index']]['action']
        if a != row['chosen']['action']:
            sys.exit(f'row {i}: replay differs')
        if seat is not None and facs[seat] == who and state['round'] <= last:
            p = state['players'][seat]
            print(f"row{i} R{state['round']} {json.dumps(p['resources'])} | {short(a)} | sel {row['selected']} "
                  f"| cmp {[(c['goal'], c.get('value')) for c in row.get('compared') or []]} | tie {row['menu_tie']}")
        env.step(row['decision_id'], row['index'])
    state = json.loads(env.snapshot_json())['state']
    print('final', {facs[s]: p['research_tracks'] for s, p in enumerate(state['players'])})


if __name__ == '__main__':
    main()
