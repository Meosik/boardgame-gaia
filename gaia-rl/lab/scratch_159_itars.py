"""159 Itars rounds 1-2: resources, the big buildings offered, and what was compared at each own turn (no game, reads the log).
  scratch_159_itars.py <game dir> [last round]"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game, last = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 2
env = Environment(json.loads((game/'result.json').read_text())['seed'], 2000)


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id', 'booster_id', 'ship') if a.get(k) not in (None, ''))


for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    r = json.loads(line)
    snap = json.loads(env.snapshot_json())
    if (snap['state'].get('round') or 0) > last:
        break
    if r['seat'] == 1:
        p = snap['state']['players'][1]
        q, w = p['resources'], p['resources']['power']
        big = sorted({short(c['action']) for c in snap['candidates'] if c['action']['type'] == 'Upgrade'})
        print(f"{i} R{r['round']} o{q['ore']} c{q['credits']} k{q['knowledge']} q{q['qic']} power {w['bowl1']}/{w['bowl2']}/{w['bowl3']} "
              f"-> {short(snap['candidates'][r['index']]['action'])} [{r.get('selected')}]")
        if big:
            print('     upgrades:', big)
        for c in r.get('compared') or ():
            print('     cmp', {k: c[k] for k in ('goal', 'value', 'first') if k in c} if isinstance(c, dict) else c)
    env.step(r['decision_id'], r['index'])
