import gzip, json, sys
from gaia_rl import Environment
import teacher_patches as tp
g = sys.argv[1]
target = int(sys.argv[2])
res = json.loads(open(g + '/result.json').read())
spec = json.load(open('gaia-rl/tools/teacher-current-allrules-advlead-cmp4-cap60-p2.json'))
try:
    tp.teacher_current(res['seed'], **spec['kwargs'])
except Exception as e:
    print('factory', type(e).__name__, str(e)[:200])
print('fed_group2', tp._guide.get('fed_group2'))
rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
env = Environment(res['seed'], 2000)
for i, r in enumerate(rows):
    if i == target:
        s = json.loads(env.snapshot_json())
        st = s['state']
        p = st['players'][s['player']]
        print('seat', s['player'], p['faction'], 'round', st['round'], 'res', p['resources'])
        print('power bowls', {k: p[k] for k in p if 'bowl' in k.lower() or k == 'power'})
        fb = tp._fed_buildings(st, p)
        print('buildings', [(str(b['hex']), tp.strategy_teacher_kind(b['kind']) if hasattr(tp, 'strategy_teacher_kind') else b['kind'], tp._structure_power(b)) for b in fb])
        touching = set()
        for grp in tp._fed_plan_groups(st, p, touching):
            hexes = [str(b['hex']) for b in grp]
            print('group power', sum(tp._structure_power(b) for b in grp), 'hexes', hexes, 'gaps', tp._fed_group_gaps(grp))
        groups = tp._fed_plan_groups(st, p, touching)
        for grp in groups:
            hexes = [str(b['hex']) for b in grp]
            near = []
            for coord, cell in st['board']['hexes'].items():
                planet = cell.get('planet')
                if not planet or planet['owner'] not in (None, s['player']) or cell['structures']:
                    continue
                d = min(tp._hex_distance(coord, h) for h in hexes)
                if d <= 2:
                    usable = tp._fed_plan_usable(st, p, planet, False)
                    near.append((coord, d, planet.get('kind') or planet.get('type'), usable, tp._mine_cost(st, p, coord)))
            print('  near', hexes, near)
        for goal in tp.fed_plan_goals(s):
            print('plan', goal.name, [getattr(x, 'name', x) for x in goal.steps])
        feds = [c['action'] for c in s['candidates'] if c['action'].get('type') == 'FormFederation']
        print('legal federations now', len(feds), sorted({len(a['satellite_hexes']) for a in feds}))
        break
    env.step(r['decision_id'], r['index'])
