"""190c: where the time goes in decisions that hit the 60 s cap (owner 12-15 「측정 해」).
Per comparison family: count, status, seconds (ended or stopped or search end, minus started)."""
import collections
import gzip
import json
import sys

path = sys.argv[1] if len(sys.argv) > 1 else ('/home/sohegi/projects/gaia-lab/gaia-rl/runs/'
    'lab-190c-fedsat4-artkeep6-seed2-one-game/pair-000/game-0-A02/decisions.jsonl.gz')
rows = [json.loads(line) for line in gzip.open(path)]
capped = [r for r in rows if r['seconds'] > 59]
print('decisions', len(rows), 'capped', len(capped), 'capped seconds', round(sum(r['seconds'] for r in capped)))
stage = collections.Counter()
for r in capped:
    for k, v in ((r.get('timing') or {}).get('stages') or {}).items():
        stage[k] += v or 0
print('stages', {k: round(v) for k, v in stage.most_common(6)})
fam_n, fam_t, fam_status = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
flags = collections.Counter()
per_dec = []
for r in capped:
    t = r.get('timing') or {}
    flags['time_capped'] += bool(t.get('time_capped'))
    flags['budget_stopped'] += bool(t.get('budget_stopped'))
    flags['fallback'] += bool(r.get('fallback_timeout'))
    end = t.get('search') or r['seconds']
    comps = t.get('comparisons') or []
    per_dec.append((len(comps), r['completed_comparisons'], r['unsearched_comparisons']))
    for c in comps:
        if c.get('started') is None:
            fam_status[c['family']]['not_started'] += 1
            continue
        stop = c.get('ended') or c.get('stopped') or end
        fam_n[c['family']] += 1
        fam_t[c['family']] += stop - c['started']
        fam_status[c['family']][c.get('status')] += 1
print('flags', dict(flags))
print('family: n, seconds, mean, status')
for f, v in fam_t.most_common():
    print(' ', f, fam_n[f], round(v), round(v / fam_n[f], 1), dict(fam_status[f]))
print('comparisons per decision (n, completed, unsearched):', collections.Counter(per_dec).most_common(6))
by_seat = collections.Counter((r['seat'], r['round']) for r in capped)
print('seat,round', sorted(by_seat.items()))
cands = sorted(r['candidates'] for r in capped)
print('candidates median', cands[len(cands) // 2], 'min', cands[0], 'max', cands[-1])
