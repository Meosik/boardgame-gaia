"""155: how many decisions ran into the 60 s cap, and how many comparisons each finished (read only)."""
import collections
import glob
import gzip
import json
import sys

paths = sys.argv[1:] or glob.glob('/home/sohegi/projects/gaia-lab/gaia-rl/runs/**/*155-openingneeds*/**/decisions.jsonl.gz',
                                  recursive=True)
for path in paths:
    rows = [json.loads(line) for line in gzip.open(path, 'rt')]
    print(path, len(rows))
    print('keys', sorted(k for k in rows[40] if k not in ('snapshot', 'state')))
    full = [r for r in rows if r.get('completed_comparisons', 0) >= 4]
    for key in ('candidates', 'unsearched_comparisons', 'seconds'):
        values = sorted(r[key] if not isinstance(r[key], list) else len(r[key]) for r in full)
        print('>=4 comparisons:', key, 'median', values[len(values)//2], 'max', values[-1])
    # a comparison that repeats an earlier first move: same end value (likely the same line, not proven) or another value
    repeat = collections.Counter()
    for r in full:
        seen = {}
        for c in r['compared']:
            if c['first'] in seen:
                repeat['same value' if c['value'] in seen[c['first']] else 'other value'] += 1
            seen.setdefault(c['first'], set()).add(c['value'])
    print('comparisons', sum(len(r['compared']) for r in full), 'repeating a first move', dict(repeat))
    first = [len({c.get('first', c.get('index')) for c in r['compared']}) for r in full]
    print('distinct first moves', sorted(collections.Counter(first).items()))
    wide = [(n, r) for n, r in zip(first, full) if (r['candidates'] if isinstance(r['candidates'], int) else len(r['candidates'])) >= 4]
    print('distinct first moves, >=4 candidates', len(wide), sorted(collections.Counter(n for n, _ in wide).items()))
    print('winner', collections.Counter('current-choice' if r['selected'] == 'current-choice' else
                                        str(r['selected']).split('-')[0].split('@')[0] for r in full).most_common(12))
    timed = [r for r in rows if r.get('seconds') is not None]
    total = sum(r['seconds'] for r in timed)
    for name, group in (('all', timed), ('>=58s', [r for r in timed if r['seconds'] >= 58]),
                        ('<1s', [r for r in timed if r['seconds'] < 1])):
        print(name, len(group), 'seconds', round(sum(r['seconds'] for r in group)), 'of', round(total),
              'finished comparisons', sorted(collections.Counter(r.get('completed_comparisons') for r in group).items(),
                                             key=str))
