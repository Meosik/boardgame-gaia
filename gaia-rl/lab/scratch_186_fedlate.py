"""186: decisions in R1-R3 where Ambas (seat 0) or Xenos (seat 2) had a legal FormFederation but did not form.
Per decision: satellites of the cheapest legal federation, its token options, bowls, resources, move played,
blocked reasons and menu of the decision row."""
import gzip, json
from gaia_rl import Environment
G = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-186-bigbooster-fed-one-game/pair-000/game-0-A02'
res = json.load(open(G + '/result.json'))
env = Environment(res['seed'], 2000)
for l in gzip.open(G + '/decisions.jsonl.gz', 'rt'):
    r = json.loads(l)
    s = json.loads(env.snapshot_json())
    if r['round'] > 4:
        break
    feds = [c['action'] for c in s['candidates'] if c['action'].get('type') == 'FormFederation']
    if feds and r['seat'] in (0, 2):
        p = s['state']['players'][r['seat']]
        best = min(feds, key=lambda a: len(a['satellite_hexes'])); sats = sorted({len(a['satellite_hexes']) for a in feds})
        toks = (best['hexes'], best['satellite_hexes'], sorted(p.keys())[:40] if r['step']==96 else '')
        res_ = {k: p.get(k) for k in ('credits', 'ore', 'knowledge', 'qic')}
        print(r['step'], 'R%d' % r['round'], 'seat', r['seat'], 'n_fed', len(feds), 'sats', sats[:4], 'tok', toks[:4])
        print('   power', p.get('power'), res_, '| played', json.dumps(r['chosen']['action'])[:70])
        print('   blocked', json.dumps(r.get('blocked_reasons'))[:200], '| menu', json.dumps(r.get('menu'))[:160])
    env.step(r['decision_id'], r['index'])
