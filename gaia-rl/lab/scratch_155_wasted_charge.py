"""155 BalTaks after the first federation: charges that could come in against the room in the bowls (bowl I token 2, bowl II token 1).
Leech = an opponent's build / upgrade within 2 hexes of one of ours: the highest power value of ours in range.  Income = the power part of
four_factions.value.production.  Upper estimate: leech costs VP above 1 and may be declined.
  scratch_155_wasted_charge.py <game dir> [faction]
"""
import gzip
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment
import teacher_patches as tp
from four_factions.value import production, RESOURCE_KEYS

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
facs, env = result['factions'], Environment(result['seed'], 2000)
me = facs.index(sys.argv[2] if len(sys.argv) > 2 else 'BalTaks')
print('production keys', RESOURCE_KEYS)
leech, room_at, last = defaultdict(list), defaultdict(list), None


def room(p):
    w = p['resources']['power']
    return 2*w['bowl1']+w['bowl2']


for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    st = json.loads(env.snapshot_json())['state']
    env.step(row['decision_id'], row['index'])
    after = json.loads(env.snapshot_json())['state']
    p, q = st['players'][me], after['players'][me]
    if st['round'] != last:
        last = st['round']
        w = p['resources']['power']
        print(f"R{last} start bowls {w['bowl1']}/{w['bowl2']}/{w['bowl3']} production without booster {[round(x, 1) for x in production(st, p, include_booster=False)]} booster {p['booster']}")
    a = row['chosen']['action']
    b, c = p['resources']['power'], q['resources']['power']
    if st['round'] >= 2 and b != c:  # every change of our bowls, whatever the source (income, booster, own action, leech)
        print(f"  {i} R{st['round']}->{after['round']} {facs[row['seat']]} bowls {b['bowl1']}/{b['bowl2']}/{b['bowl3']} gaia {b.get('gaia')} -> "
              f"{c['bowl1']}/{c['bowl2']}/{c['bowl3']} gaia {c.get('gaia')} {json.dumps(a)[:110]}")
    if after['round'] != st['round']:  # income is paid in this step with the booster just taken
        print(f"  income R{after['round']} with booster {q['booster']}: {[round(x, 1) for x in production(after, q)]}")
    if p['federated_hexes'] and row['seat'] != me and st['round'] >= 3:
        old = {(str(s['hex']), str(s['kind'])) for s in st['players'][row['seat']]['structures']}
        new = [s for s in after['players'][row['seat']]['structures'] if (str(s['hex']), str(s['kind'])) not in old]
        for s in new:
            near = [tp._fed_power(p, x) for x in p['structures'] if tp._hex_distance(str(x['hex']), str(s['hex'])) <= 2]
            if near:
                leech[st['round']].append((i, facs[row['seat']], max(near), room(p)))
for r, rows in leech.items():
    print(f'R{r} leech chances (row, who, charges, room in the bowls then):', rows, 'sum', sum(x[2] for x in rows), 'fits', sum(min(x[2], x[3]) for x in rows))
