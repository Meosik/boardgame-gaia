"""175: per-family time between published completions in rounds 1-3 (2 processes, so a rough share), and the duplicate."""
import gzip, json, sys
from collections import defaultdict
from pathlib import Path

run = Path(sys.argv[1]).expanduser()
gap = defaultdict(lambda: defaultdict(list))   # arm -> family -> seconds since the previous publication
for g in sorted(run.glob('pair-*/game-*')):
    for l in gzip.open(g/'decisions.jsonl.gz', 'rt'):
        r = json.loads(l)
        if not 1 <= int(r['round']) <= 3:
            continue
        comp = r.get('compared') or []
        keys = [json.dumps(c.get('first'), sort_keys=True) + str(c.get('goal')) for c in comp]
        if len(keys) != len(set(keys)):
            print('dup', g.relative_to(run), 'step', r['step'], r['arm'], 'R', r['round'], [(c['goal'], c['family'], c['first']) for c in comp])
        pub = (r.get('timing') or {}).get('published_at') or []
        if len(pub) < len(comp) or len(comp) < 2:
            continue
        cap = float(r['seconds']) > 60
        for i, c in enumerate(comp[1:], 1):
            gap[(r['arm'], cap)][c['family']].append(pub[i] - pub[i - 1])
for key in sorted(gap):
    fams = gap[key]
    print(key, ' '.join(f"{f}:{len(v)}x{sum(v)/len(v):.1f}s" for f, v in sorted(fams.items(), key=lambda x: -len(x[1]))[:8]))
