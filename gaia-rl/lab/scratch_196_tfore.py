"""196: mines R1-R3 per faction: ore paid beyond the mine's 1 ore (= terraform steps paid with ore), terraforming level,
and whether a cheaper legal mine existed at that decision (fork every Build candidate, read ore after)."""
import collections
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

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
name = sys.argv[1] if len(sys.argv) > 1 else 'lab-196-resbalance-183seeds-r3'
stat = collections.defaultdict(lambda: collections.Counter())
for g in sorted((RUNS / name).glob('pair-*/game-*')):
    result = json.loads((g / 'result.json').read_text())
    if not result.get('complete'):
        continue
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
    for row in rows:
        snap = json.loads(env.snapshot_json())
        state, seat = snap['state'], snap['player']
        p = state['players'][seat]
        act = snap['candidates'][row['index']]['action']
        if act.get('type') == 'Build' and 1 <= state['round'] <= 3:
            ore0 = p['resources'].get('ore', 0)
            env.step(row['decision_id'], row['index'])
            ore1 = json.loads(env.snapshot_json())['state']['players'][seat]['resources'].get('ore', 0)
            extra = ore0 - ore1 - 1
            s = stat[p['faction']]
            s['mines'] += 1
            s['tf_level%d' % p['research_tracks'].get('terraforming', 0)] += 1
            if extra > 0:
                s['ore_tf_mines'] += 1
                s['ore_tf_ore'] += extra
            continue
        env.step(row['decision_id'], row['index'])
for f in sorted(stat):
    print(f, dict(stat[f]))
