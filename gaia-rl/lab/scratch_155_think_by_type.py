"""155, from the record: per kind of the quick first place (family 'current'), the seconds spent comparing, how often the comparison played another
move, to which kind, and how much higher the winner's value was. Read only; a higher value is the teacher's own estimate, not a better game."""
import gzip
import json
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path.home()/'projects/gaia-lab/gaia-rl'
GAME = ROOT/'runs/lab-155-openingneeds-one-game/pair-000/game-0-A02'
import os  # noqa: E402
import sys  # noqa: E402
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'python')]
from gaia_rl import Environment  # noqa: E402

env = Environment(json.loads((GAME/'result.json').read_text())['seed'], 2000)
d = defaultdict(lambda: {'n': 0, 's': 0.0, 'changed': 0, 'same_kind': 0, 'to': Counter(), 'gain': []})
for line in gzip.open(GAME/'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    acts = [c['action'] for c in json.loads(env.snapshot_json())['candidates']]
    cur = next((c for c in r.get('compared') or [] if c['family'] == 'current'), None)
    if r['round'] >= 1 and cur:
        a, b = acts[cur['first']], r['chosen']['action']
        for k in (a['type'], 'ALL'):
            x = d[k]
            x['n'] += 1
            x['s'] += r['seconds']
            if r['index'] != cur['first']:
                x['changed'] += 1
                x['same_kind'] += a['type'] == b['type']
                x['to'][b['type']] += 1
                best = max((c['value'] for c in r['compared'] if c['first'] == r['index'] and c['value'] is not None), default=None)
                if best is not None and cur['value'] is not None:
                    x['gain'].append(round(best-cur['value'], 1))
    env.step(r['decision_id'], r['index'])
for k, x in sorted(d.items(), key=lambda i: -i[1]['s']):
    print(f"{k}: n {x['n']} seconds {x['s']:.0f} changed {x['changed']} (same kind {x['same_kind']}) to {dict(x['to'].most_common(5))} "
          f"gain median {st.median(x['gain']) if x['gain'] else '-'} all {sorted(x['gain']) if k != 'ALL' else ''}")
