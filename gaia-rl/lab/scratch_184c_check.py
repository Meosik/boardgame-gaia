import gzip, json, sys
from gaia_rl import Environment
from current_actions import conservation
import owner_bans
g = sys.argv[1]
target = int(sys.argv[2])
res = json.loads(open(g + '/result.json').read())
rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
env = Environment(res['seed'], 2000)
for i, r in enumerate(rows):
    if i == target:
        s = json.loads(env.snapshot_json())
        idx = [j for j, c in enumerate(s['candidates']) if c['action'].get('type') == 'FreeAction' and c['action'].get('kind') == 'QicToOre']
        for j in idx:
            conservation.FEDERATION_OK = None
            before = conservation.critical_paths(env, s, j)
            conservation.FEDERATION_OK = owner_bans.fed_sat_ok
            after = conservation.critical_paths(env, s, j)
            print('QicToOre', s['candidates'][j]['action'].get('count'), 'paths without cap', sum(len(v) for v in before.values()), 'with cap', sum(len(v) for v in after.values()), 'chosen' if j == r['index'] else '')
        break
    env.step(r['decision_id'], r['index'])
