import re, sys
path = sys.argv[1]
cond = game = None
dec = None
out = []
T = ['vp', 'research', 'materials', 'buildings', 'ships', 'rest']
for line in open(path):
    s = line.rstrip('\n')
    m = re.match(r'== (\w+) (\S+) (\d+) (\d+) explain', s)
    if m:
        cond, game = m.group(1), m.group(2)[4:7] + ' s' + m.group(3)
        continue
    m = re.match(r'explain R(\d) step (\d+) cls \S+ recorded (\S+) rechosen (\S+) idx (\d+)', s)
    if m:
        dec = dict(cond=cond, game=game, r=m.group(1), step=m.group(2), rec=m.group(3), re=m.group(4), idx=m.group(5), plans=[], audit={})
        out.append(dec)
        continue
    if dec is None:
        continue
    m = re.match(r'\s+audit (completed_comparisons|time_capped|budget_stopped|expired_before_search|selected) = (\S+)', s)
    if m:
        dec['audit'][m.group(1)] = m.group(2)
    m = re.match(r'\s+plan goal (\S+) family (\S+) first (\S+) complete (\S+) value (\S+)', s)
    if m:
        dec['plans'].append(dict(goal=m.group(1), value=(float(m.group(5)) if m.group(5) != 'None' else float('nan'))))
    m = re.match(r'\s+terms end_round (\d+) .*?vp (\S+) research (\S+) materials (\S+) buildings (\S+) \((\d+)\) ships (\S+) rest\S* (\S+)', s)
    if m and dec['plans']:
        p = dec['plans'][-1]
        p.update(vp=float(m.group(2)), research=float(m.group(3)), materials=float(m.group(4)), buildings=float(m.group(5)), nb=int(m.group(6)), ships=float(m.group(7)), rest=float(m.group(8)), er=m.group(1))
    if 'terms error' in s:
        dec['err'] = s.strip()
for d in out:
    a = d['audit']
    sel = a.get('selected')
    ch = next((p for p in d['plans'] if p['goal'] == sel), None)
    head = f"{d['cond']} {d['game']} R{d['r']} s{d['step']} rec {d['rec']} re {d['re']} sel {sel} cmp {a.get('completed_comparisons')} tc {a.get('time_capped')} err {d.get('err','-')}"
    print(head)
    for p in d['plans']:
        if 'vp' not in p:
            print('   ', p['goal'], p['value'], 'no terms'); continue
        diff = ''
        if ch and 'vp' in ch and p is not ch:
            diff = ' d(ch-p) ' + ' '.join(f"{t}{ch[t]-p[t]:+.1f}" for t in T)
        print(f"    {'*' if p is ch else ' '} {p['goal'][:40]:40s} v{p['value']:.1f} nb{p['nb']} er{p['er']}{diff}")
