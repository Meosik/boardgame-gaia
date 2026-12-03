"""155 BalTaks row32 (R1, 3 ore / 4 credits / 4 knowledge / 1 QIC after the lab): could the academy and Gaia 4 be reached in round 1?
Engine steps only.  The opponents repeat the moves they really made (by action); if one is not legal the line says so.
Line 1: academy at once.  Line 2: research Gaia first, academy on the next turn.  Also the legal candidates of rows 32-35 by type.
  scratch_155_baltaks_r1.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
SEAT = 2


def stock(env):
    p = json.loads(env.snapshot_json())['state']['players'][SEAT]
    r, w = p['resources'], p['resources']['power']
    return (f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']} gaia {p['research_tracks']['gaia']} "
            f"formers {p['gaiaformers_total']} deployed {p['gaiaformers_deployed']} spent {r.get('spent_gaia_formers')}")


def take(env, want):
    snap = json.loads(env.snapshot_json())
    for j, c in enumerate(snap['candidates']):
        if snap.get('player') == SEAT and all(c['action'].get(k) == v for k, v in want.items()):
            env.step(snap['decision_id'], j)
            print('   ', want, '->', stock(env))
            return True
    print('    NOT LEGAL', want, 'actor', snap.get('player'), sorted({str(c['action'].get('type')) for c in snap['candidates']}))
    return False


def others(env, k):
    """Opponents repeat their recorded moves from row k on until BalTaks has a real action again."""
    while True:
        snap = json.loads(env.snapshot_json())
        kinds = {c['action'].get('type') for c in snap['candidates']}
        if snap.get('player') == SEAT:
            if 'ChargePower' in kinds:
                env.step(snap['decision_id'], next(j for j, c in enumerate(snap['candidates']) if c['action'] == {'type': 'ChargePower', 'accept': True}))
                continue
            return
        while rows[k]['seat'] == SEAT:
            k += 1
        want = rows[k]['chosen']['action']
        j = next((j for j, c in enumerate(snap['candidates']) if c['action'] == want), None)
        if j is None:
            print('    opponent move not legal', k, want)
            return
        print('    opponent row', k, want.get('type'))
        env.step(snap['decision_id'], j)
        k += 1


def free(kind, n=1):
    return {'type': 'FreeAction', 'kind': kind, 'count': n}


ACADEMY = {'type': 'Upgrade', 'coord': '-9,2', 'to': {'Academy': 'Qic'}}
GAIA = {'type': 'ResearchAdvance', 'track': 'GaiaProject'}


def academy(env):
    snap = json.loads(env.snapshot_json())
    opts = [c['action'] for c in snap['candidates'] if c['action'].get('type') == 'Upgrade' and 'Academy' in str(c['action'].get('to'))
            and (c['action'].get('tech_tile_choice') or {}).get('advance_track') == 'GaiaProject']
    print('    academy + Gaia tile variants', len(opts), [(a['to'], a['tech_tile_choice']['tile']) for a in opts][:8])
    if opts:
        take(env, opts[0])


env = Environment(result['seed'], 2000)
base = None
for i, row in enumerate(rows[:40]):
    if i == 32:
        snap = json.loads(env.snapshot_json())
        base = env
        break
    env.step(row['decision_id'], row['index'])
print('row32', stock(env))
for c in snap['candidates']:
    a = c['action']
    if a.get('type') in ('ResearchAdvance', 'FreeAction', 'PowerAction', 'GaiaFormation'):
        print('   legal', {k: v for k, v in a.items() if v is not None})
print('logged candidate field sample', str(rows[32].get('candidates'))[:600])


def copy():
    e = Environment(result['seed'], 2000)
    for row in rows[:32]:
        e.step(row['decision_id'], row['index'])
    return e


print('LINE 1: academy at once')
e = copy()
for step in (free('BurnPower', 2), free('PowerToOre'), free('PowerToCredit'), free('KnowledgeToCredit'), free('GaiaformerToQic'), free('QicToOre', 2)):
    if not take(e, step):
        break
academy(e)
print('LINE 2: research Gaia 3 first, academy next turn')
e = copy()
if take(e, GAIA):
    others(e, 36)
    print('    next turn', stock(e))
    for step in (free('BurnPower', 3), free('PowerToOre'), free('PowerToCredit', 2), free('GaiaformerToQic', 1), free('QicToOre', 2)):
        if not take(e, step):
            break
    academy(e)
