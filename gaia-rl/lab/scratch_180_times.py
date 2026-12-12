import gzip, json, glob, statistics as st, collections

R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'


def load(pattern):
    out = []
    for f in sorted(glob.glob(R + pattern)):
        for l in gzip.open(f):
            out.append(json.loads(l))
    return out


def p90(x):
    x = sorted(x)
    return x[max(0, int(round(0.9 * len(x))) - 1)] if x else None


def summ(rows, label):
    for rnd in ('0', 'R1-3', '1', '2', '3'):
        if rnd == 'R1-3':
            s = [float(d['seconds']) for d in rows if str(d['round']) in ('1', '2', '3')]
        else:
            s = [float(d['seconds']) for d in rows if str(d['round']) == rnd]
        if not s:
            continue
        print(label, 'round', rnd, 'n', len(s), 'med %.1f' % st.median(s), 'mean %.1f' % st.mean(s),
              'p90 %.1f' % p90(s), 'max %.1f' % max(s), '>=59.5:', sum(x >= 59.5 for x in s), '>20:', sum(x > 20 for x in s))


a = load('lab-180-own3-fixed-one-game/pair-*/game-*/decisions.jsonl.gz')
summ(a, '180')
r13 = [d for d in a if str(d['round']) in ('1', '2', '3')]
print('fallback', sum(str(d.get('fallback_timeout')) == 'True' for d in a),
      'unsearched>0', sum(int(d.get('unsearched_comparisons') or 0) > 0 for d in r13))
c = collections.Counter()
for d in a:
    for h in (d.get('switch_hits') or []):
        c[str(h)[:40]] += 1
print('switch_hits', dict(c))
print('seat x arm', dict(collections.Counter((d['seat'], d['arm']) for d in a)))
for seat in sorted({d['seat'] for d in r13}):
    s = [float(d['seconds']) for d in r13 if d['seat'] == seat]
    print('seat', seat, 'n', len(s), 'med %.1f' % st.median(s), 'p90 %.1f' % p90(s), 'max %.1f' % max(s))
top = sorted(r13, key=lambda d: -float(d['seconds']))[:6]
for d in top:
    print('slow', d['round'], d['seat'], '%.1f' % float(d['seconds']), d.get('unsearched_comparisons'), str(d.get('switch_hits'))[:60])
print('keys', sorted(a[0].keys()))
