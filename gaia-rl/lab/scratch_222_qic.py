import re, collections
seen, tot, n = set(), collections.defaultdict(lambda: [0, 0]), collections.Counter()
game = None
for line in open('/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_221_out.txt'):
    m = re.match(r'221 (\S+) s', line)
    if m:
        game = m.group(1)
    if line.startswith('  qic spent') and game not in seen:
        seen.add(game)
        for fac, arm, q in re.findall(r'(\w+)\((A|B)\) (\d+)', line):
            tot[fac][arm == 'B'] += int(q); n[(fac, arm)] += 1
sa = sum(v[0] for v in tot.values()); sb = sum(v[1] for v in tot.values())
print('games', len(seen), 'A', sa, 'B', sb)
for f, (a, b) in sorted(tot.items()):
    print(f, 'A', a, n[(f, 'A')], 'B', b, n[(f, 'B')])
