import gzip, json, sys, collections
from gaia_rl import Environment
g = sys.argv[1]
SEAT = int(sys.argv[2]) if len(sys.argv) > 2 else 2
res = json.loads(open(g + '/result.json').read())
rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
env = Environment(res['seed'], 2000)
last_round = None
for i, r in enumerate(rows):
    s = json.loads(env.snapshot_json())
    st = s['state']
    rnd = st.get('round')
    p = st['players'][SEAT]
    if rnd != last_round:
        sts = p['structures']
        lst = sts if isinstance(sts, list) else list(sts.values())
        kinds = collections.Counter(json.dumps(x.get('kind') or x.get('structure') or x.get('type') or x)[:30] if isinstance(x, dict) else str(x)[:30] for x in lst)
        if rnd == 1 and lst:
            print('   sample', json.dumps(lst[0])[:200])
        res_ = p['resources']
        print(f'== round {rnd} step {i}: structures {dict(kinds)} res {res_} fed {len(p["federation_tokens"])} fedhex {len(p["federated_hexes"])}')
        if rnd == 1 or rnd == 0:
            print('   coords', [x.get('coord') for x in (sts if isinstance(sts, list) else []) if isinstance(x, dict)][:12])
        last_round = rnd
    if s['player'] == SEAT and rnd is not None and 2 <= rnd <= 4:
        feds = [c.get('action', c) for c in s['candidates'] if c.get('action', c).get('type') == 'FormFederation']
        if feds:
            sats = collections.Counter(len(a['satellite_hexes']) for a in feds)
            ch = rows[i]['chosen'].get('action', rows[i]['chosen'])
            print(f'step {i} R{rnd} feds {len(feds)} sats {dict(sorted(sats.items()))} sw {rows[i].get("switch_hits")} chosen {ch.get("type")} {ch.get("kind", "")}')
    env.step(r['decision_id'], r['index'])
