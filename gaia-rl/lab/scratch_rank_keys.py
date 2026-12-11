"""Where did the winning comparison come from? Read only.  scratch_rank_keys.py <run dir>...
Action-phase decisions with >=2 comparisons: did the chosen move equal current-choice (first-stage top 1)?
Otherwise which family (plan kinds / root) won, the action type, the root's place among the roots compared, and the margin."""
import collections
import gzip
import json
import sys
from pathlib import Path

tot = collections.Counter()
fam = collections.Counter()
kind = collections.Counter()
rootpos = collections.Counter()
ncmp = collections.Counter()
margins = []
for run in sys.argv[1:]:
    for f in sorted(Path(run).glob('pair-*/game-*/decisions.jsonl.gz')):
        tot['games'] += 1
        for line in gzip.open(f, 'rt'):
            r = json.loads(line)
            ch = r.get('chosen') or {}
            tot['phase:'+str(ch.get('phase'))[:20]] += 1
            if ch.get('phase') != 'Game':
                continue
            tot['action'] += 1
            cmp = [c for c in r.get('compared') or [] if c.get('complete') and c.get('value') is not None]
            if len(cmp) < 2:
                tot['single'] += 1
                c = r.get('candidates')
                tot['single_one_cand' if (c if isinstance(c, int) else len(c or [])) <= 1 else 'single_many_cand'] += 1
                tot['single_type:'+str((ch.get('action') or {}).get('type'))[:14]] += 1
                continue
            ncmp[len(cmp)] += 1
            tot['multi'] += 1
            cur = next((c for c in cmp if c['family'] == 'current'), None)
            if cur is None:
                tot['no_current'] += 1
                continue
            if r['index'] == cur['first']:
                tot['top1'] += 1
                continue
            win = max((c for c in cmp if c['first'] == r['index']), key=lambda c: c['value'], default=None)
            fam[win['family'] if win else '?'] += 1
            kind[str((ch.get('action') or {}).get('type'))] += 1
            if win and win['family'] == 'root':
                roots = [c for c in cmp if c['family'] == 'root']
                rootpos[roots.index(win)+1] += 1
            if win:
                margins.append(win['value'] - cur['value'])
print(dict(tot))
print('compared per decision', sorted(ncmp.items()))
print('non-top1 winner family', fam.most_common())
print('non-top1 winner action', kind.most_common(8))
print('root winner place among roots compared', sorted(rootpos.items()))
if margins:
    margins.sort()
    print('margin over current: median %.1f, p25 %.1f, p75 %.1f' % (margins[len(margins)//2], margins[len(margins)//4], margins[3*len(margins)//4]))
