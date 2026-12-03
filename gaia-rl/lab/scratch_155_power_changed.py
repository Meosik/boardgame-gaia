"""155: the decisions whose quick first place was a power action, a tile button or a federation and whose comparison played another move: the position,
the compared moves, and what the seat did next in the round. Then every power action that stayed, for contrast. Read only."""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path.home()/'projects/gaia-lab/gaia-rl'
GAME = ROOT/'runs/lab-155-openingneeds-one-game/pair-000/game-0-A02'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'python')]
from gaia_rl import Environment  # noqa: E402

env = Environment(json.loads((GAME/'result.json').read_text())['seed'], 2000)
rows = [json.loads(x) for x in gzip.open(GAME/'decisions.jsonl.gz', 'rt')]


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'id', 'to', 'coord', 'ship', 'track', 'tile') if a.get(k) is not None)


for n, r in enumerate(rows):
    s = json.loads(env.snapshot_json())
    acts = [c['action'] for c in s['candidates']]
    cur = next((c for c in r.get('compared') or [] if c['family'] == 'current'), None)
    if r['round'] >= 1 and cur and acts[cur['first']]['type'] in ('PowerAction', 'TechTileSpecialAction', 'FormFederation'):
        p = s['state']['players'][r['seat']]
        res, changed = p['resources'], r['index'] != cur['first']
        w = res['power']
        head = (f"row{n} R{r['round']} {p['faction']} o{res['ore']} c{res['credits']} k{res['knowledge']} q{res['qic']} p{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"
                f" used {s['state']['used_power_actions']} first: {short(acts[cur['first']])}")
        if changed:
            print('CHANGED', head)
            for c in r['compared']:
                print('    ', '*' if c['first'] == r['index'] else ' ', c['goal'], c['value'], short(acts[c['first']]))
            later = [short(x['chosen']['action']) for x in rows[n:] if x['seat'] == r['seat'] and x['round'] == r['round']
                     and x['chosen']['action']['type'] != 'ChargePower']
            print('     then:', ' | '.join(later[:7]))
        elif acts[cur['first']]['type'] == 'PowerAction':
            others = [c['value'] for c in r['compared'] if c['first'] != cur['first'] and c['value'] is not None]
            print('stayed ', head, 'margin over another first move', round(cur['value']-max(others), 1) if others else 'none compared')
    env.step(r['decision_id'], r['index'])
