"""192f vs 192e: decision seconds, first diverging decision, federations by round."""
import gzip
import json
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')


def rows(name):
    g = sorted((RUNS / name).glob('pair-*/game-*'))[0]
    res = json.loads((g / 'result.json').read_text())
    return res, [json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')]


e_res, e = rows('lab-192e-formedmine-all-seed2-one-game')
f_res, f = rows('lab-192f-creditfix-seed2-one-game')
fac = f_res['factions']
print('scores e', e_res['scores'], 'f', f_res['scores'])
for name, rs in (('e', e), ('f', f)):
    secs = [r.get('seconds') or 0 for r in rs]
    print(name, 'decisions', len(rs), 'sum s %.0f max %.1f over10 %d' % (sum(secs), max(secs), sum(s > 10 for s in secs)))
for a, b in zip(e, f):
    if a['chosen'] != b['chosen']:
        print('first diff step', b['step'], 'R', b['round'], fac[b['seat']])
        print(' e:', json.dumps((a['chosen'] or {}).get('action'))[:160])
        print(' f:', json.dumps((b['chosen'] or {}).get('action'))[:160])
        break
