import ast, re, sys, collections, statistics
p = sys.argv[1]
seat = None; cond = None
S = collections.defaultdict(lambda: collections.Counter())
J = collections.Counter()
MP = collections.defaultdict(collections.Counter)
DIFF = collections.defaultdict(list)
TOP = {}
FORMED_MISS = collections.Counter()
for line in open(p):
    m = re.match(r'^(\d{3} s\d) (\w+) ', line)
    if m: seat = m.group(1) + ' ' + m.group(2); continue
    m = re.match(r'^  conds (\w+) (\{.*\})', line)
    if m:
        cond = m.group(1); d = ast.literal_eval(m.group(2))
        if cond == 'joint': J.update(d)
        else: S[cond].update({k: v for k, v in d.items()})
        continue
    m = re.match(r'^    miss_pick (\{.*\})', line)
    if m and cond: MP[cond].update(ast.literal_eval(m.group(1))); continue
    m = re.match(r'^    miss (\w+) R(\d) step (\d+) chose (\w+) val (\S+); best open (\w+) gain (\d+) val (\S+) diff (\S+)', line)
    if m:
        c = m.group(1); diff = float(m.group(9)); DIFF[c].append(diff)
        if 'formed' in line: FORMED_MISS[c] += 1
        if c == 'clear_queue':
            k = seat
            if k not in TOP or diff > TOP[k][0]: TOP[k] = (diff, line.strip())
for c in S: print(c, dict(S[c]))
print('joint', dict(J))
for c in MP:
    print('miss_pick', c, sum(MP[c].values()), MP[c].most_common())
for c, xs in DIFF.items():
    xs = sorted(xs); q = statistics.quantiles(xs, n=4)
    print('diff', c, len(xs), 'min', xs[0], 'q', [round(v, 2) for v in q], 'max', xs[-1], 'neg', sum(v < 0 for v in xs), 'abs_le1', sum(abs(v) <= 1 for v in xs), 'gt5', sum(v > 5 for v in xs), 'formed', FORMED_MISS[c])
for k in ['210 s1 Darkanians', '206 s2 Nevlas', '209 s0 Tinkeroids', '209 s3 Taklons']:
    print('top', k, TOP.get(k))
