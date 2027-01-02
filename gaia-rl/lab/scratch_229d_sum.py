import re, sys
p = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-229d-power-chances-explain.txt'
for line in open(p):
    s = line.rstrip()
    t = s.strip()
    if s.startswith('== ') or s.startswith('explain') or t.startswith('audit selected =') or t.startswith('audit completed') or t.startswith('audit planned'):
        print(s[:170])
    elif t.startswith('plan '):
        g = re.search(r"'goal': '([^']+)'", t); f = re.search(r"'family': '([^']+)', 'first': (\w+)", t[t.find('}'):]); v = re.search(r"'value': ([-\d.e]+)", t)
        print('   plan', g and g.group(1), f and f.group(2), v and v.group(1))
    elif t.startswith('chosen idx') or t.startswith('best_gain idx'):
        print('  ', t[:60])
    elif t.startswith('rank '):
        m = re.match(r'rank (\d+) idx (\d+) type (\S+) val (\S+) gain (\d)', t)
        if m: print('   r', *m.groups())
