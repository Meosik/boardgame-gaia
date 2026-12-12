import gzip, json, glob, statistics as st, collections

R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'


def p90(x):
    x = sorted(x)
    return x[max(0, int(round(0.9 * len(x))) - 1)] if x else None


a = []
for f in sorted(glob.glob(R + 'lab-181-place-own3-one-game/pair-*/game-*/decisions.jsonl.gz')):
    for l in gzip.open(f):
        a.append(json.loads(l))
for rnd in ('0', 'R1-3', '1', '2', '3'):
    rr = ('1', '2', '3') if rnd == 'R1-3' else (rnd,)
    s = [float(d['seconds']) for d in a if str(d['round']) in rr]
    if s:
        print('round', rnd, 'n', len(s), 'med %.2f' % st.median(s), 'p90 %.1f' % p90(s), 'max %.1f' % max(s),
              '>=59.5:', sum(x >= 59.5 for x in s), '>20:', sum(x > 20 for x in s))
r13 = [d for d in a if str(d['round']) in ('1', '2', '3')]
print('fallback', sum(str(d.get('fallback_timeout')) == 'True' for d in a),
      'unsearched>0', sum(int(d.get('unsearched_comparisons') or 0) > 0 for d in r13))
c = collections.Counter()
for d in a:
    for h in (d.get('switch_hits') or []):
        c[(str(d['round']), str(h)[:30])] += 1
print('switch_hits', dict(c))
r0 = [d for d in a if str(d['round']) == '0']
for d in r0:
    print('R0', d['seat'], '%.2f' % float(d['seconds']), str(d.get('switch_hits'))[:50],
          json.dumps(d.get('chosen_action') or d.get('action'))[:90])
for seat in sorted({d['seat'] for d in r13}):
    s = [float(d['seconds']) for d in r13 if d['seat'] == seat]
    print('seat', seat, 'n', len(s), 'med %.1f' % st.median(s), 'p90 %.1f' % p90(s), 'max %.1f' % max(s))
print('keys', sorted(a[0].keys()))
