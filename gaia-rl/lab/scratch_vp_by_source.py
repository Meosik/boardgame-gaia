"""VP by source per faction for one lab game (192e/192f; owner 2026-12-16 「점수도 봤으면」): replay, book each VP change
to the acting seat's action group (other seats' moves = charge costs etc.), income / round-end changes between decisions
to 'between', and the end scoring split into research tracks (4 VP per level 3/4/5) and the rest (final goals +
leftover resources). Also VP by round. Args: run name [run name ...] (engine flags of 192b+ set here)."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
from gaia_rl import Environment

TRACKS = ('terraforming', 'navigation', 'ai', 'gaia', 'economy', 'science')
GROUP = {'Build': 'mine', 'RoundBoosterTerraformBuild': 'mine', 'TwilightRangeBuild': 'mine', 'EclipseAsteroidMine': 'mine',
         'GaiaFormation': 'gaia', 'Upgrade': 'upgrade', 'FormFederation': 'federation', 'ResearchAdvance': 'research',
         'Pass': 'pass', 'ChargePower': 'charge'}
for name in sys.argv[1:] or ['lab-192e-formedmine-all-seed2-one-game']:
    g = sorted((Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs') / name).glob('pair-*/game-*'))[0]
    res = json.loads((g / 'result.json').read_text())
    fac = res['factions']
    env = Environment(res['seed'], 2000)
    src = collections.defaultdict(collections.Counter)
    by_round = collections.defaultdict(collections.Counter)
    vp = None
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        r = json.loads(line)
        s = json.loads(env.snapshot_json())['state']
        now = [p['vp'] for p in s['players']]
        if vp is not None:
            for i, (a, b) in enumerate(zip(vp, now)):
                if b != a:
                    src[i]['between'] += b - a
                    by_round[i][r['round']] += b - a
        t = ((r.get('chosen') or {}).get('action') or {}).get('type') or '?'
        env.step(r['decision_id'], r['index'])
        state = json.loads(env.snapshot_json())['state']
        after = [p['vp'] for p in state['players']]
        for i, (x, y) in enumerate(zip(now, after)):
            if y != x:
                src[i][GROUP.get(t, t) if i == r['seat'] else 'others'] += y - x
                by_round[i][r['round']] += y - x
        vp = after
    print(name)
    for i, f in enumerate(fac):
        p = state['players'][i]
        tracks = sum(4 * max((p['research_tracks'].get(k) or 0) - 2, 0) for k in TRACKS)
        end = res['scores'][str(i)] - vp[i]
        src[i]['end tracks'] += tracks
        src[i]['end goals+rest'] += end - tracks
        print(f"  {f:12} {res['scores'][str(i)]:>3} | " + ', '.join(f'{k} {v:+d}' for k, v in src[i].most_common()))
        print(f"  {'':12}     by round " + ' '.join(f'R{k} {v:+d}' for k, v in sorted(by_round[i].items())))
