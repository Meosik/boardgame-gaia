"""192e vs 192d: max decision seconds, first diverging decision, builds per faction/round, ProtoPlanet builds."""
import collections
import gzip
import json
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')


def rows(name):
    g = sorted((RUNS / name).glob('pair-*/game-*'))[0]
    res = json.loads((g / 'result.json').read_text())
    return res, [json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')]


d_res, d = rows('lab-192d-cap15-p4-seed2-one-game')
e_res, e = rows('lab-192e-formedmine-all-seed2-one-game')
fac = e_res['factions']
print('scores d', d_res['scores'], 'e', e_res['scores'])
for name, rs in (('d', d), ('e', e)):
    secs = [r.get('seconds') or 0 for r in rs]
    print(name, 'decisions', len(rs), 'sum s %.0f max %.1f over10 %d' % (sum(secs), max(secs), sum(s > 10 for s in secs)))
for i, (a, b) in enumerate(zip(d, e)):
    if a['chosen'] != b['chosen']:
        print('first diff step', b['step'], 'R', b['round'], fac[b['seat']], '\n d:', a['chosen'], '\n e:', b['chosen'])
        break
for name, rs in (('d', d), ('e', e)):
    c = collections.Counter()
    for r in rs:
        a = (r.get('chosen') or {}).get('action') or {}
        t = a.get('type')
        if t in ('Build', 'GaiaFormation', 'Upgrade', 'FormFederation'):
            c[(fac[r['seat']], t, r['round'])] += 1
    out = collections.defaultdict(list)
    for (f, t, rd), n in sorted(c.items()):
        out[f].append(f'{t[:5]}R{rd}x{n}')
    for f in fac:
        print(name, f, ' '.join(out[f]))
for r in e:
    a = (r.get('chosen') or {}).get('action') or {}
    if 'Proto' in json.dumps(a):
        print('proto', r['step'], r['round'], fac[r['seat']], a)
