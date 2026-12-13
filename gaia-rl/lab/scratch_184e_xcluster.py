"""Xenos R1-R2: for each own decision with Build candidates, hex distance of each build to nearest own building; chosen vs closest available."""
import gzip, json, sys
from gaia_rl import Environment
g, seat = sys.argv[1], int(sys.argv[2])
res = json.loads(open(g + '/result.json').read())
rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
env = Environment(res['seed'], 2000)

def xy(c):
    q, r = map(int, c.split(','))
    return q, r

def dist(a, b):
    (q1, r1), (q2, r2) = xy(a), xy(b)
    dq, dr = q1 - q2, r1 - r2
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2

BUILDS = ('Build', 'RoundBoosterRangeBuild', 'RoundBoosterTerraformBuild', 'PowerAction', 'EclipseAsteroidMine', 'TwilightRangeBuild', 'SpaceshipCreditTerraform')
for r in rows:
    s = json.loads(env.snapshot_json())
    rnd = s['state'].get('round')
    if s['player'] == seat and rnd in (1, 2, 3):
        own = [x['hex'] for x in s['state']['players'][seat]['structures']]
        opts = []
        for c in s['candidates']:
            a = c.get('action', c)
            if a.get('type') in BUILDS and a.get('coord'):
                opts.append((min(dist(a['coord'], o) for o in own), a['coord'], a['type']))
        ch = s['candidates'][r['index']]
        ch = ch.get('action', ch)
        if opts:
            opts.sort()
            chd = min(dist(ch['coord'], o) for o in own) if ch.get('coord') and ch.get('type') in BUILDS else None
            near = [o for o in opts if o[0] <= 2]
            print(f'step {r["step"]} R{rnd} own {own} | builds {len(opts)}, within 2: {[(d, c) for d, c, _ in near][:6]} | chosen {ch.get("type")} {ch.get("coord")} dist {chd}')
    env.step(r['decision_id'], r['index'])
