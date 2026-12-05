import json
R = 'gaia-rl/lab/results/'
names = {'165': '165-fedwide-search-picks', '166': '166-fedroundkeep-search-picks', '167': '167-fedwide-search-picks-repeat'}
data = {}
for k, n in names.items():
    rows = json.load(open(R + n + '.json'))['metrics']['rows']
    data[k] = {(r['game'], r['row'], r['arm']): r for r in rows}
    print(k, len(rows), 'has seat_moves', sum(1 for r in rows if r.get('seat_moves')), 'over60', sum(r.get('over_60s', 0) for r in rows))

def common(r):
    ff = {k: v for k, v in (r.get('first_federation') or {}).items() if k != 'decision'}
    return (json.dumps(r.get('queue_turns'), sort_keys=True), json.dumps(r.get('moves_of_the_round')), json.dumps(ff, sort_keys=True))

def seat(r):
    return [s['move'] for s in (r.get('seat_moves') or [])]

def first_div(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return None if len(a) == len(b) else min(len(a), len(b))

for x, y in (('165', '167'), ('166', '167'), ('165', '166')):
    keys = sorted(set(data[x]) & set(data[y]))
    diff = []
    for key in keys:
        a, b = data[x][key], data[y][key]
        parts = [nm for nm, u, v in zip(('queue_turns', 'moves_round', 'first_fed'), common(a), common(b)) if u != v]
        if parts:
            diff.append((key, parts, a.get('charges_to_r4'), b.get('charges_to_r4')))
    print(f'{x} vs {y}: scene-arms {len(keys)}, differ on common records {len(diff)}')
    for d in diff:
        print('  ', d)
        a, b = data[x][d[0]], data[y][d[0]]
        if 'queue_turns' in d[1]:
            print('     A', [(q['round'], q['move'], q['compared'], q['won']) for q in a['queue_turns']])
            print('     B', [(q['round'], q['move'], q['compared'], q['won']) for q in b['queue_turns']])
        if 'first_fed' in d[1]:
            print('     ff', a.get('first_federation'), b.get('first_federation'))
    sd = []
    for key in keys:
        a, b = seat(data[x][key]), seat(data[y][key])
        if a and b and a != b:
            i = first_div(a, b)
            dec = (data[x][key]['seat_moves'][i]['decision'], data[x][key]['seat_moves'][i]['round']) if i is not None and i < len(a) else None
            fd = (data[x][key].get('first_federation') or {}).get('decision')
            sd.append((key, 'idx', i, 'dec/round', dec, 'firstfed', fd))
    print(f'  seat_moves differ {len(sd)}')
    for s in sd:
        print('  ', s)
