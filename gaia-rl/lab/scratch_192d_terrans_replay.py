"""192d Terrans: replay with the run's engine copy and flags; at Terrans R2-R3 action decisions print resources,
power bowls, buildings, legal FormFederation count and legal build/upgrade/other moves."""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

RUN = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192d-cap15-p4-seed2-one-game')
os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path.insert(0, str(Path(str(RUN) + '-engine')))
from gaia_rl import Environment  # noqa: E402

g = RUN / 'pair-000/game-0-A02'
res = json.loads((g / 'result.json').read_text())
env = Environment(res['seed'], 2000)
rows = sorted((json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
SEAT = 1
WATCH = {int(s) for s in sys.argv[1:]} or {111, 117, 126, 130, 136}


def short(a):
    rest = {k: v for k, v in a.items() if k not in ('type', 'tech_tile_choice')}
    return f"{a.get('type')}{json.dumps(rest)[:40]}"


for row in rows:
    snap = json.loads(env.snapshot_json())
    if row['step'] in WATCH and snap.get('player') == SEAT:
        st = snap['state']
        p = st['players'][SEAT]
        r = p['resources']
        print(f"== R{st['round']} step {row['step']} {p['faction']} played {short(snap['candidates'][row['index']]['action'])}")
        print('  res', {k: v for k, v in r.items() if k != 'power'}, 'power', r['power'])
        blds = p.get('buildings') or p.get('structures')
        print('  buildings', json.dumps(blds)[:300])
        acts = [c['action'] for c in snap['candidates']]
        print('  types', dict(Counter(a.get('type') for a in acts)))
        feds = [a for a in acts if a.get('type') == 'FormFederation']
        print('  legal feds', len(feds), [len(a.get('satellite_hexes', [])) for a in feds][:10])
        for a in acts:
            if a.get('type') in ('Build', 'Upgrade', 'PowerAction', 'TwilightRangeBuild', 'EclipseAsteroidMine',
                                 'RoundBoosterTerraformBuild', 'FormFederation'):
                print('   ', short(a))
    env.step(row['decision_id'], row['index'])
    if row['step'] >= max(WATCH):
        break
