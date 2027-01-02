"""229g review: (가') chosen - net-gain leaf_split diff per base decision (booster, inline separate);
(나) long (own12/hor2) vs base."""
import re, sys
from collections import Counter

path = sys.argv[1]
cond = None; game = None; cur = None
decs = []
for line in open(path):
    s = line.rstrip('\n')
    m = re.match(r'== (\S+) (\S+) (\d+) (\d+) explain', s)
    if m:
        cond = m.group(1); game = f"{m.group(2)}:{m.group(3)}:{m.group(4)}"; continue
    m = re.match(r'explain R(\d) step (\d+) cls \S+ recorded (\S+) rechosen (\S+) idx (\d+)', s)
    if m:
        cur = dict(cond=cond, game=game, rnd=int(m.group(1)), step=int(m.group(2)), rec=m.group(3),
                   re=m.group(4), idx=int(m.group(5)), plans=[], gain={}, types={}, top=None, best_gain=None)
        decs.append(cur); continue
    if cur is None: continue
    m = re.match(r'  plan goal (\S+) family (\S+) first (\d+) complete (\S+) value (\S+)', s)
    if m:
        cur['plans'].append(dict(goal=m.group(1), first=int(m.group(3)), complete=m.group(4) == 'True',
                                 value=None if m.group(5) == 'None' else float(m.group(5)), split={}, inc=None,
                                 stop=None, sc=None))
        continue
    m = re.match(r'    stop (\S+) start_round \d+ end_round \d+ incomes_crossed (\d+)', s)
    if m and cur['plans']:
        cur['plans'][-1]['stop'] = m.group(1); cur['plans'][-1]['inc'] = int(m.group(2)); continue
    m = re.match(r'    sum_check (\S+)', s)
    if m and cur['plans']:
        cur['plans'][-1]['sc'] = float(m.group(1)); continue
    if s.startswith('    leaf_split') and cur['plans']:
        toks = s.split()[1:]
        d = {}
        for i in range(0, len(toks) - 1, 2):
            try: d[toks[i]] = float(toks[i + 1])
            except ValueError: pass
        d['model'] = 1.0 if toks[-1] == 'charge' else 0.0
        cur['plans'][-1]['split'] = d; continue
    m = re.match(r'  rank \d+ idx (\d+) type (\S+) val \S+ gain (\d+)', s)
    if m:
        cur['gain'][int(m.group(1))] = int(m.group(3)); cur['types'][int(m.group(1))] = m.group(2); continue
    m = re.match(r'  best_gain idx (\d+)', s)
    if m: cur['best_gain'] = int(m.group(1)); continue
    m = re.match(r'explain_check chosen_is_top (\S+)', s)
    if m: cur['top'] = m.group(1); continue

print('conds', Counter(d['cond'] for d in decs))
bad = [(d['cond'], d['step'], p['goal']) for d in decs for p in d['plans']
       if p['complete'] and (p['stop'] is None or p['sc'] is None or abs(p['sc']) >= 1e-6)]
print('health bad (no stop / |sum_check|>=1e-6)', bad)
print('stops', Counter((d['cond'], p['stop']) for d in decs for p in d['plans'] if p['complete']))

def key(d): return (d['game'], d['step'])

def chosen_plan(d):
    ps = [p for p in d['plans'] if p['complete'] and p['value'] is not None]
    return max(ps, key=lambda p: p['value']) if ps else None

def gain_plan(d):
    ps = [p for p in d['plans'] if p['complete'] and p['value'] is not None and d['gain'].get(p['first']) == 1]
    return max(ps, key=lambda p: p['value']) if ps else None

base = [d for d in decs if d['cond'] == 'base']
cnt = Counter(); kindcnt = {}
for d in base:
    c, g = chosen_plan(d), gain_plan(d)
    tag = f"R{d['rnd']} s{d['step']} {d['game']} re={d['re']} idx{d['idx']} top={d['top']}"
    if not c or not g:
        print(tag, 'no chosen/gain plan'); continue
    if c['first'] == g['first'] or d['gain'].get(c['first']) == 1:
        print(tag, 'chosen plan is net-gain', c['goal'], c['value']); continue
    diffs = {k: c['split'].get(k, 0) - g['split'].get(k, 0) for k in set(c['split']) | set(g['split']) if k != 'model'}
    tag += ' model=' + ('charge' if c['split'].get('model') else 'guide')
    diffs = {k: v for k, v in diffs.items() if abs(v) > 1e-9}
    top = max(diffs, key=lambda k: abs(diffs[k])) if diffs else None
    cnt[top] += 1
    kind = 'charge' if d['rnd'] <= 3 else 'guide'
    kindcnt.setdefault(kind, Counter())[top] += 1
    print(tag, f"chosen {c['goal']}({d['types'].get(c['first'])}) {c['value']:.2f} vs gain {g['goal']}({d['types'].get(g['first'])}) {g['value']:.2f}",
          'diffs', ' '.join(f"{k} {v:+.2f}" for k, v in sorted(diffs.items(), key=lambda kv: -abs(kv[1]))[:5]))
print('top term counts', dict(cnt), 'by kind', {k: dict(v) for k, v in kindcnt.items()})

bmap = {key(d): d for d in base}
rows = [d for d in decs if d['cond'] == 'long']
den = 0; flip = 0
for d in rows:
    b = bmap.get(key(d))
    if not b: print('long no base', key(d)); continue
    bg = {p['goal']: p for p in b['plans'] if p['complete']}
    dg = {p['goal']: p for p in d['plans'] if p['complete']}
    common = set(bg) & set(dg)
    gp = [gl for gl in common if d['gain'].get(dg[gl]['first']) == 1]
    longer = [gl for gl in gp if (dg[gl]['inc'] or 0) > (bg[gl]['inc'] or 0)]
    inc_s = ' '.join(f"{gl}:{bg[gl]['inc']}->{dg[gl]['inc']}" for gl in sorted(common))
    flipped = d['gain'].get(d['idx']) == 1 and b['gain'].get(b['idx']) != 1
    print('long', f"R{d['rnd']} s{d['step']} base {b['re']}/{b['idx']} -> {d['re']}/{d['idx']} gain_longer={bool(longer)} flip_to_gain={flipped} | {inc_s}")
    if longer:
        den += 1; flip += flipped
print('long denominator', den, 'flipped', flip)
