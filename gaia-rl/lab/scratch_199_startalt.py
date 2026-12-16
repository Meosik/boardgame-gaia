"""199: at each seat's 2nd starting placement, chosen distance to own 1st start vs the closest legal alternative."""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
os.environ['GAIA_FEDERATION_SATELLITE_CAP'] = '4,5'
os.environ['GAIA_FEDERATION_ONE_ROUTE'] = '1'
ROOT = Path('/home/sohegi/projects/gaia-work/gaia-rl')
sys.path[:0] = [str(ROOT / 'python'), str(ROOT / 'baseline-teacher-20260917'), str(ROOT / 'tools')]
from gaia_rl import Environment  # noqa: E402

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-199-tfreserve-183seeds-r3')


def h(c):
    return tuple(int(x) for x in c.split(','))


def dist(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2


for g in sorted(RUNS.glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    fac = res['factions']
    rows = [json.loads(x) for x in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
    fed = {r['seat'] for r in rows if r['round'] <= 3 and r['chosen']['action'].get('type') == 'FormFederation'}
    env = Environment(res['seed'], 2000)
    first = {}
    for r in rows:
        if r['round'] > 0:
            break
        snap = json.loads(env.snapshot_json())
        a = snap['candidates'][r['index']]['action']
        s = snap['player']
        if a.get('type') == 'PlaceStartingStructure':
            if s in first:
                cands = [h(c['action']['coord']) for c in snap['candidates'] if c['action'].get('coord')]
                d = dist(first[s], h(a['coord']))
                alts = sorted({dist(first[s], c) for c in cands})
                print('%-12s %-20s fed=%d chosen %2d closest %2d  options<=6: %d of %d' % (
                    fac[s], res['seed'], s in fed, d, alts[0], sum(dist(first[s], c) <= 6 for c in cands), len(cands)))
            else:
                first[s] = h(a['coord'])
        env.step(r['decision_id'], r['index'])
