"""203: replay one game; per seat: tech tiles gained (round), ore->credit conversions, PI round, Itars power/gaia at passes, resources at pass."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = ['gaia-rl/python']
from gaia_rl import Environment

RUN = sys.argv[1] if len(sys.argv) > 1 else 'lab-203-gimt-e817-one-game'
g = sorted(Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/' + RUN).glob('pair-*/game-*'))[0]
res = json.loads((g / 'result.json').read_text())
F = res['factions']
env = Environment(res['seed'], 2000)


def tiles(p):
    return [str(t) for t in (p.get('tech_tiles') or [])] + [str(t) for t in (p.get('advanced_tech_tiles') or [])]


def pw(p):
    w = p['resources']['power']
    return f"{w['bowl1']}/{w['bowl2']}/{w['bowl3']} g{w.get('gaia_forming')}"


conv = collections.Counter()
types = collections.defaultdict(collections.Counter)
for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    s0 = json.loads(env.snapshot_json())['state']
    a = r['chosen']['action']
    seat, rd = r['seat'], r['round']
    t = a.get('type') or a.get('kind') or ''
    blob = json.dumps(a)
    if 'Ore' in blob and ('Credit' in blob or 'credit' in blob) and ('Convert' in blob or 'conver' in blob.lower()):
        conv[(seat, blob[:80])] += 1
    if 'PlanetaryInstitute' in blob or ('Upgrade' in t and 'Planetary' in blob):
        print(f'R{rd} s{r["step"]} {F[seat]} PI? {blob[:90]}')
    p0 = s0['players'][seat]
    env.step(r['decision_id'], r['index'])
    p1 = json.loads(env.snapshot_json())['state']['players'][seat]
    new = [x for x in tiles(p1) if x not in tiles(p0)]
    if new:
        print(f'R{rd} {F[seat]} tile {new}')
    if t == 'Pass':
        rs = p0['resources']
        print(f'R{rd} {F[seat]} pass ore{rs.get("ore")} cr{rs.get("credits")} kn{rs.get("knowledge")} qic{rs.get("qic")} pw {pw(p0)}')
print('conversions with ore+credit', dict(conv) or 0)
