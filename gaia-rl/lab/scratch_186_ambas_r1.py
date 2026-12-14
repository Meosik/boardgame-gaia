"""186 Ambas (seat 0) round 1: resources and bowls before each own move, so the 1AC+1M budget can be read."""
import gzip, json
from gaia_rl import Environment
G = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-186-bigbooster-fed-one-game/pair-000/game-0-A02'
res = json.load(open(G + '/result.json'))
env = Environment(res['seed'], 2000)
for l in gzip.open(G + '/decisions.jsonl.gz', 'rt'):
    r = json.loads(l)
    s = json.loads(env.snapshot_json())
    if r['round'] > 1:
        break
    if r['seat'] == 0 and r['round'] == 1 and r['chosen']['action'].get('type') != 'ChargePower':
        p = s['state']['players'][0]
        x = p['resources']
        pw = x['power']
        print(r['step'], 'o', x['ore'], 'c', x['credits'], 'k', x['knowledge'], 'q', x['qic'], 'pw', pw['bowl1'], pw['bowl2'], pw['bowl3'],
              '|', json.dumps(r['chosen']['action'])[:70], '|', r.get('selected'), '|', json.dumps(r.get('menu'))[:80])
    env.step(r['decision_id'], r['index'])
