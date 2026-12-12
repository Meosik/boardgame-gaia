"""E626: 175 decision logs — where time goes in R1-3 decisions over 60 s (recorded fields only, no per-comparison start/abort)."""
import glob, gzip, json, statistics as st, sys
from collections import Counter

root = sys.argv[1]
rows = []
for path in glob.glob(f'{root}/pair-*/game-*/decisions.jsonl.gz'):
    for line in gzip.open(path, 'rt'):
        r = json.loads(line)
        if 1 <= r.get('round', 0) <= 3:
            rows.append(r)


def q(xs):
    xs = sorted(xs)
    if not xs:
        return '-'
    return f'n={len(xs)} med={st.median(xs):.1f} p90={xs[int(0.9*(len(xs)-1))]:.1f} max={xs[-1]:.1f}'


for arm in 'AB':
    a = [r for r in rows if r['arm'] == arm]
    slow = [r for r in a if r['seconds'] > 60]
    fast = [r for r in a if r['seconds'] <= 60]
    print(f'== arm {arm}: R1-3 decisions {len(a)}, over 60 s {len(slow)} ({100*len(slow)/len(a):.1f}%)')
    for name, g in (('slow', slow), ('fast', fast)):
        t = [r.get('timing') or {} for r in g]
        print(f' [{name}] seconds {q([r["seconds"] for r in g])}')
        print(f'  root_rank {q([x.get("stages", {}).get("root_rank", 0) for x in t])}')
        print(f'  completed {Counter(r.get("completed_comparisons") for r in g).most_common(6)}')
        print(f'  unsearched {Counter(r.get("unsearched_comparisons") for r in g).most_common(5)}')
        print(f'  time_capped {sum(bool(x.get("time_capped")) for x in t)} budget_stopped {sum(bool(x.get("budget_stopped")) for x in t)}'
              f' expired_before_search {sum(bool(x.get("expired_before_search")) for x in t)}')
        print(f'  candidates {q([r.get("candidates", 0) for r in g])}')
        first = [x['published_at'][1] - x['published_at'][0] for x in t if len(x.get('published_at') or []) > 1]
        print(f'  first comparison done after root (s) {q(first)}')
        none = [x['published_at'][-1] for x in t if len(x.get('published_at') or []) == 1]
        print(f'  no comparison finished: {len(none)}; their root published at {q(none)}')
        over = [r['seconds'] - (r.get('timing') or {}).get('search', r['seconds']) for r in g]
        print(f'  outside search (s) {q(over)}')
