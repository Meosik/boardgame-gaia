"""R2-R6: decisions with a legal ship action - was one chosen, compared (first move of a compared plan), or never compared."""
import gzip, json, sys, collections
from gaia_rl import Environment
SHIPS = ('Rebellion', 'Eclipse', 'Twilight', 'TFMars', 'Spaceship')
names = ['Ambas', 'HadschHallas', 'Xenos', 'Terrans']
tot = collections.Counter()
for g in sys.argv[1:]:
    res = json.loads(open(g + '/result.json').read())
    facs = res['factions'] if isinstance(res['factions'], list) else eval(res['factions'])
    rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
    env = Environment(res['seed'], 2000)
    for r in rows:
        s = json.loads(env.snapshot_json())
        rnd = s['state'].get('round')
        if rnd and rnd >= 2:
            idx = {i for i, c in enumerate(s['candidates']) if c.get('action', c).get('type', '').startswith(SHIPS)}
            if idx:
                fac = facs[s['player']]
                firsts = {c.get('first') for c in (r.get('compared') or [])}
                if r['index'] in idx:
                    k = 'chosen'
                elif idx & firsts:
                    k = 'compared_lost'
                elif not r.get('compared'):
                    k = 'no_comparison_at_all'
                    sel = str(r.get('selected'))
                    tot[('SEL', sel.split('@')[0][:28] + ' unsearched=%s' % bool(r.get('unsearched_comparisons')))] += 1
                else:
                    k = 'not_compared'
                tot[(fac, k)] += 1
                tot[('ALL', k)] += 1
        env.step(r['decision_id'], r['index'])
print('no-comparison decisions by selected label:', sorted(((k[1], v) for k, v in tot.items() if k[0] == 'SEL'), key=lambda x: -x[1]))
for f in names + ['ALL']:
    print(f, {k: tot[(f, k)] for k in ('chosen', 'compared_lost', 'not_compared', 'no_comparison_at_all')})
