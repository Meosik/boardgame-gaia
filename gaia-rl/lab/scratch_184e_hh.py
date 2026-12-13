"""Per-faction profile of one game by engine replay: VP by acting action type, per-round buildings/tokens/actions, PI round, tracks.
usage: scratch_184e_hh.py <game dir> <Faction>"""
import gzip, json, sys, collections
from gaia_rl import Environment
g, fac = sys.argv[1], sys.argv[2]
res = json.loads(open(g + '/result.json').read())
facs = res['factions'] if isinstance(res['factions'], list) else eval(res['factions'])
seat = facs.index(fac)
rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
env = Environment(res['seed'], 2000)

def me(s):
    return s['state']['players'][seat]

def tokens(p):
    pw = p['resources']['power']
    return pw['bowl1'] + pw['bowl2'] + pw['bowl3']

vp_by = collections.Counter()
acts = collections.Counter()
rstart = {}
pi_round = None
prev = json.loads(env.snapshot_json())
for r in rows:
    s = prev
    rnd = s['state'].get('round')
    if rnd not in rstart:
        p = me(s)
        rstart[rnd] = (len(p['structures']), tokens(p), p['vp'], p['resources']['credits'], p['resources']['ore'], p['resources']['knowledge'])
    c = s['candidates'][r['index']]
    a = c.get('action', c)
    t = a.get('type', '?')
    env.step(r['decision_id'], r['index'])
    nxt = json.loads(env.snapshot_json())
    d = me(nxt)['vp'] - me(s)['vp']
    if s['player'] == seat:
        key = t
        if t == 'Upgrade':
            to = a.get('to')
            key = 'Upgrade->' + (to if isinstance(to, str) else list(to)[0])
            if key.endswith('PlanetaryInstitute') and pi_round is None:
                pi_round = rnd
        vp_by[key] += d
        if t not in ('ChargePower',):
            acts[rnd] += 1
    else:
        vp_by['(other turn: charge/leech)'] += d
    prev = nxt
final = me(prev)
vp_by['(end: final scoring / remainder)'] += 0
print(f'{g.split("runs/")[-1]} {fac} seat {seat} final VP {final["vp"]} PI round {pi_round} feds {len(final["federation_tokens"])}')
print('  round: buildings tokens VP credits ore knowledge | own actions')
for k in sorted(x for x in rstart if x is not None):
    print(f'  R{k}: {rstart[k]} | {acts[k]}')
print('  VP by action:', ', '.join(f'{k} {v}' for k, v in vp_by.most_common() if v))
print('  tracks:', final['research_tracks'])
