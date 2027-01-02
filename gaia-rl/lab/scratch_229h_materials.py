"""229h: for s141 / s179 / s55 (base), chosen vs net-gain plan: leaf resources, kinds, leaf_split, materials at LF01 prices."""
import ast, re, sys

path = sys.argv[1]
want = {141, 179, 55}
CHARGE = {'credits': 1.2, 'ore': 4.0, 'knowledge': 4.0, 'qic': 7.0}
# owner's per-round charges-per-VP rate, gaia-rl/tools/owner_bans.py:1304 (E865), indexed by the leaf's round
RATE = {0: 1.0, 1: 1.0, 2: 1.2, 3: 1.4, 4: 1.6, 5: 1.8, 6: 2.0}
cond = None; cur = None; plan = None; out = {}
for line in open(path):
    s = line.rstrip('\n')
    m = re.match(r'== (\S+) ', s)
    if m: cond = m.group(1); cur = None; continue
    m = re.match(r'explain R(\d) step (\d+) .* rechosen (\S+) idx (\d+)', s)
    if m:
        cur = None
        if cond == 'base' and int(m.group(2)) in want:
            cur = out.setdefault(int(m.group(2)), dict(rnd=int(m.group(1)), plans=[], gain={}, types={}))
        continue
    if cur is None: continue
    m = re.match(r'  plan goal (\S+) family \S+ first (\d+) complete (\S+) value (\S+)', s)
    if m:
        plan = dict(goal=m.group(1), first=int(m.group(2)), value=float(m.group(4)) if m.group(4) != 'None' else None)
        cur['plans'].append(plan); continue
    m = re.match(r'    kinds (.*) res (\{.*\})', s)
    if m and plan is not None:
        plan['kinds'] = m.group(1); plan['res'] = ast.literal_eval(m.group(2)); continue
    m = re.match(r'    stop (\S+) start_round (-?\d+) end_round (-?\d+) incomes_crossed (\d+)', s)
    if m and plan is not None:
        plan['end_round'] = int(m.group(3)); continue
    if s.startswith('    moves') and plan is not None:
        plan['moves'] = s.split(None, 1)[1]; continue
    if s.startswith('    leaf_split') and plan is not None:
        t = s.split()[1:]
        plan['split'] = {t[i]: float(t[i + 1]) for i in range(0, len(t) - 1, 2) if re.match(r'-?\d', t[i + 1])}
        plan['model'] = t[-1]; continue
    m = re.match(r'  rank \d+ idx (\d+) type (\S+) val \S+ gain (\d+)', s)
    if m: cur['gain'][int(m.group(1))] = int(m.group(3)); cur['types'][int(m.group(1))] = m.group(2)

for step, d in sorted(out.items()):
    ps = [p for p in d['plans'] if p['value'] is not None and 'split' in p]
    c = max(ps, key=lambda p: p['value'])
    g = max((p for p in ps if d['gain'].get(p['first']) == 1), key=lambda p: p['value'])
    print(f"== s{step} R{d['rnd']} model {c['model']}")
    rate = lambda p: RATE[min(max(p.get('end_round', 0), 0), 6)]
    for tag, p in (('chosen', c), ('gain', g)):
        lf = sum(CHARGE[k] * p['res'].get(k, 0) for k in CHARGE)
        print(f"  {tag} {p['goal']} v {p['value']:.2f} moves {p.get('moves')}")
        print(f"    res {p['res']} LF01 charges {lf:.1f} (= {lf/rate(p):.2f} VP at rate {rate(p)}) end_round {p.get('end_round')} leaf materials {p['split'].get('materials'):.2f}")
        print(f"    kinds {p['kinds']}")
    dr = {k: c['res'].get(k, 0) - g['res'].get(k, 0) for k in CHARGE}
    dl = sum(CHARGE[k] * v for k, v in dr.items())
    diffs = {k: c['split'].get(k, 0) - g['split'].get(k, 0) for k in c['split'] if abs(c['split'].get(k, 0) - g['split'].get(k, 0)) > 1e-9}
    if c.get('end_round') != g.get('end_round'):
        print(f"  WARNING end_round differs: chosen {c.get('end_round')} gain {g.get('end_round')}")
    print(f"  rates chosen {rate(c)} gain {rate(g)}")
    print(f"  res diff chosen-gain {dr} LF01 {dl:.1f} ch = {dl/rate(c):.2f} VP at rate {rate(c)}; leaf diffs {diffs}")
