"""200: one game, per seat per round new buildings / upgrades / feds / passes, and R2-3 action types for all seats."""
import collections
import gzip
import json
from pathlib import Path

G = next(Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-200-gimt-one-game').glob('pair-*/game-*'))
res = json.loads((G / 'result.json').read_text())
f = res['factions']
SKIP = ('Upgrade', 'Gaia', 'Downgrade', 'TradingStation', 'ResearchLab', 'PlaceStarting')
new = collections.defaultdict(collections.Counter)
upg = collections.defaultdict(collections.Counter)
fed = collections.defaultdict(collections.Counter)
types = collections.defaultdict(collections.Counter)
for line in gzip.open(G / 'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    a = r['chosen']['action']
    t = a.get('type') or ''
    s, rd = r['seat'], r['round']
    if t == 'FormFederation':
        fed[s][rd] += 1
    if 'Upgrade' in t:
        upg[s][rd] += 1
    if a.get('coord') and rd >= 1 and not any(x in t for x in SKIP):
        new[s][rd] += 1
    if rd in (2, 3):
        types[s][t] += 1
for s in range(4):
    print('%d %-8s VP %3d new %s upg %s fed %s' % (
        s, f[s], res['scores'][str(s)],
        ' '.join(str(new[s][k]) for k in range(1, 7)),
        ' '.join(str(upg[s][k]) for k in range(1, 7)),
        ' '.join(str(fed[s][k]) for k in range(1, 7))))
    print('   R2-3', dict(types[s].most_common(8)))
