import gzip, json, sys
from gaia_rl import Environment
import teacher_patches as tp
from current_actions import conservation
import resource_plans.funding as funding
import four_factions.teacher as native
g = sys.argv[1]
target = int(sys.argv[2])
res = json.loads(open(g + '/result.json').read())
spec = json.load(open('gaia-rl/tools/teacher-current-allrules-advlead-cmp4-cap60-p2.json'))
tp.teacher_current(res['seed'], **spec['kwargs'])
print('installed cap: conservation', getattr(conservation.critical_paths, '_fed_sat5', False),
      'funding same', funding.critical_paths is conservation.critical_paths,
      'native', getattr(native.critical_proofs, '_fed_sat5', False))
inner = conservation.critical_paths.__wrapped__
rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
env = Environment(res['seed'], 2000)
for i, r in enumerate(rows):
    if i == target:
        s = json.loads(env.snapshot_json())
        for j, c in enumerate(s['candidates']):
            a = c['action']
            if a.get('type') == 'FreeAction' and a.get('kind') == 'QicToOre':
                before = inner(env, s, j)
                after = conservation.critical_paths(env, s, j)
                print('QicToOre', a.get('count'), 'base', {k[:8]: len(v) for k, v in before.items()},
                      'capped', {k[:8]: len(v) for k, v in after.items()}, 'chosen' if j == r['index'] else '')
        break
    env.step(r['decision_id'], r['index'])
