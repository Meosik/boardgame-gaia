"""198: right after each FormFederation (R1-3), the seat's power tokens (bowl1+2+3) and bowl3; then the same at its
first turn of the next round and the max bowl3 reached before then."""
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

RUNS = Path(sys.argv[1] if len(sys.argv) > 1 else '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-198-oreterra2-supply-183seeds-r3')


def pw(p):
    b = p['resources']['power']
    return b['bowl1'] + b['bowl2'] + b['bowl3'], b['bowl3']


out = []
for g in sorted(RUNS.glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    env = Environment(res['seed'], 2000)
    open_ = {}
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap['player']
        p = st['players'][seat]
        rnd = st['round']
        if seat in open_ and rnd > open_[seat]['round'] and 'next' not in open_[seat]:
            open_[seat]['next'] = pw(p)
            out.append(open_.pop(seat))
        act = snap['candidates'][row['index']]['action']
        env.step(row['decision_id'], row['index'])
        p1 = json.loads(env.snapshot_json())['state']['players'][seat]
        if seat in open_:
            open_[seat]['max3'] = max(open_[seat]['max3'], pw(p1)[1])
        if act.get('type') == 'FormFederation' and rnd <= 3:
            t, b3 = pw(p1)
            open_[seat] = {'f': p['faction'], 'round': rnd, 'after': (t, b3), 'max3': b3}
    for d in open_.values():
        d['next'] = None
        out.append(d)
print('federations R1-3', len(out))
print('tokens right after', collections.Counter(d['after'][0] for d in out))
low = [d for d in out if d['after'][0] <= 2]
print('<=2 tokens after:', len(low))
for d in low:
    print('  %s R%d after %s next-round first turn %s max bowl3 meanwhile %d' % (d['f'], d['round'], d['after'], d['next'], d['max3']))
