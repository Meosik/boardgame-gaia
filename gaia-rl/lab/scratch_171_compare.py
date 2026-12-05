import gzip, json, collections
B = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-171-fedround-161-offon/'
G = '/pair-000/game-0-A02/'
def load(arm):
    return [json.loads(l) for l in gzip.open(B + arm + G + 'decisions.jsonl.gz')]
d = {a: load(a) for a in ('off', 'on')}
for a, rows in d.items():
    secs = [float(r.get('seconds') or 0) for r in rows]
    print(a, 'decisions', len(rows), 'max s', max(secs), 'over60', sum(s > 60 for s in secs),
          'fallback', sum(str(r.get('fallback_timeout')) == 'True' for r in rows))
first = None
for i, (x, y) in enumerate(zip(d['off'], d['on'])):
    if x['chosen'] != y['chosen'] or x.get('digest') != y.get('digest'):
        first = i
        break
print('first divergence index', first)
if first is not None:
    for a in ('off', 'on'):
        r = d[a][first]
        sel = r.get('selected')
        goals = [(c.get('goal'), c.get('family')) for c in r.get('compared') or []]
        print(a, 'step', r['step'], 'round', r['round'], 'seat', r['seat'], 'same_digest', d['off'][first].get('digest') == d['on'][first].get('digest'))
        print('   chosen', json.dumps(r['chosen'])[:220])
        print('   selected', sel, 'compared', goals)
def selgoal(r):
    sel = r.get('selected') or ''
    comp = r.get('compared') or []
    if sel.startswith('root-'):
        try:
            return comp[int(sel.split('-')[1])].get('goal')
        except Exception:
            return sel
    return sel
for a, rows in d.items():
    fq = [(r['step'], r['round'], r['seat'], selgoal(r)) for r in rows if 'fed' in str(selgoal(r)).lower()]
    print(a, 'fed-goal wins', len(fq), fq[:12])
    feds = collections.defaultdict(list)
    for r in rows:
        act = (r['chosen'] or {}).get('action') or {}
        if 'Federation' in str(act.get('type')):
            feds[r['seat']].append((r['round'], r['step'], act.get('type')))
    print(a, 'federations', dict(feds))
