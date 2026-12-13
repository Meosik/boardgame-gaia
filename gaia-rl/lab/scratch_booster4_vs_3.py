"""Pass VP of booster 4 (4 power + 4 VP per PI/academy) vs booster 3 (1 ore + 1 VP per mine), by engine replay.
For every pass: the booster held, its pass VP, and what the other booster would have paid at that moment.
usage: scratch_booster4_vs_3.py <run dir>   (PYTHONPATH = that run's engine copy)"""
import gzip, json, sys, glob, collections
from gaia_rl import Environment

def kind(s):
    k = s['kind']
    return k if isinstance(k, str) else list(k)[0]

out = collections.defaultdict(list)  # booster -> (faction, round, pass vp, other vp, mismatch)
for g in sorted(glob.glob(sys.argv[1] + '/pair-*/game-*')):
    res = json.load(open(g + '/result.json'))
    facs = res['factions'] if isinstance(res['factions'], list) else eval(res['factions'])
    rows = [json.loads(l) for l in gzip.open(g + '/decisions.jsonl.gz', 'rt')]
    env = Environment(res['seed'], 2000)
    held = {}
    bad = 0
    for r in rows:
        s = json.loads(env.snapshot_json())
        c = s['candidates'][r['index']]
        a = c.get('action', c)
        if a != r['chosen'].get('action'):
            bad += 1
        seat = s['player']
        t = a.get('type')
        if t == 'SelectStartingBooster':
            held[seat] = a['booster_id']
        if t == 'Pass':
            b = held.get(seat)
            p = s['state']['players'][seat]
            mines = sum(1 for x in p['structures'] if kind(x) == 'Mine') + len(p.get('artifact_mines') or [])
            big = sum(1 for x in p['structures'] if kind(x) in ('PlanetaryInstitute', 'Academy'))
            if b in (3, 4):
                vp, other = (mines, 4 * big) if b == 3 else (4 * big, mines)
                out[b].append((facs[seat], s['state'].get('round'), vp, other))
            held[seat] = a.get('booster_id')
        env.step(r['decision_id'], r['index'])
    if bad:
        print(g, 'replay mismatches', bad)
for b in (4, 3):
    L = out[b]
    if not L:
        continue
    byr = collections.defaultdict(list)
    for f, rd, vp, o in L:
        byr[rd].append((vp, o))
    print(f'booster {b}: holds {len(L)}, pass VP sum {sum(x[2] for x in L)}, other booster would pay {sum(x[3] for x in L)}')
    for rd in sorted(byr):
        v = byr[rd]
        print(f'  R{rd}: n {len(v)} mean VP {sum(x[0] for x in v)/len(v):.1f} vs other {sum(x[1] for x in v)/len(v):.1f}')
    print('  factions', collections.Counter(x[0] for x in L).most_common())
    print('  R1-R3 holds:', [(f, rd, vp, o) for f, rd, vp, o in L if rd <= 3])
