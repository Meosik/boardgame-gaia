"""199: research track levels per faction at the end of R3 (start levels subtracted), averaged over seats."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
os.environ['GAIA_RESOURCE_BALANCE'] = '1'
os.environ['GAIA_FEDERATION_SATELLITE_CAP'] = '4,5'
os.environ['GAIA_FEDERATION_ONE_ROUTE'] = '1'
ROOT = Path('/home/sohegi/projects/gaia-work/gaia-rl')
sys.path[:0] = [str(ROOT / 'python'), str(ROOT / 'baseline-teacher-20260917'), str(ROOT / 'tools')]
from gaia_rl import Environment  # noqa: E402

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-199-tfreserve-183seeds-r3')
TR = ('terraforming', 'navigation', 'ai', 'gaia', 'economy', 'science')
KO = dict(terraforming='테라', navigation='항법', ai='AI', gaia='가이아', economy='경제', science='과학')
gain = collections.defaultdict(collections.Counter)
seats = collections.Counter()
for g in sorted(RUNS.glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    env = Environment(res['seed'], 2000)
    start = None
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        r = json.loads(line)
        st = json.loads(env.snapshot_json())['state']
        if start is None and st['round'] >= 1:
            start = [dict(p['research_tracks']) for p in st['players']]
        if st['round'] > 3:
            break
        env.step(r['decision_id'], r['index'])
    st = json.loads(env.snapshot_json())['state']
    for i, p in enumerate(st['players']):
        seats[p['faction']] += 1
        for t in TR:
            gain[p['faction']][t] += p['research_tracks'][t] - start[i][t]
print('faction       seats  ' + ' '.join('%4s' % KO[t] for t in TR) + '  total')
for f in sorted(seats, key=lambda x: -sum(gain[x].values()) / seats[x]):
    n = seats[f]
    print('%-12s %3d   ' % (f, n) + ' '.join('%4.1f' % (gain[f][t] / n) for t in TR) + '  %4.1f' % (sum(gain[f].values()) / n))
tot = collections.Counter()
for f in gain:
    tot.update(gain[f])
print('all seats', sum(seats.values()), {KO[t]: round(tot[t] / sum(seats.values()), 2) for t in TR})
