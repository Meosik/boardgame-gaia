"""At each starting-booster pick of a run: the seat's first opening label, its planned big buildings, the tier value of
the big-building booster (4) vs the best other open booster, the booster taken, and big buildings actually held at the
round-1 pass (engine replay)."""
import gzip, json, sys, glob
from gaia_rl import Environment
import teacher_patches as tp
spec = json.load(open('gaia-rl/tools/teacher-current-allrules-advlead-cmp4-cap60-p2.json'))
tp.teacher_current(1, target_seconds=1, maximum_seconds=1, **spec['kwargs'])

def kind(s):
    k = s['kind']
    return k if isinstance(k, str) else list(k)[0]

for g in sorted(glob.glob(sys.argv[1] + '/pair-*/game-*')):
    res = json.load(open(g + '/result.json'))
    facs = res['factions'] if isinstance(res['factions'], list) else eval(res['factions'])
    env = Environment(res['seed'], 2000)
    info = {}
    for l in gzip.open(g + '/decisions.jsonl.gz', 'rt'):
        r = json.loads(l)
        s = json.loads(env.snapshot_json())
        seat = s['player']
        a = r['chosen'].get('action', {})
        if a.get('type') == 'SelectStartingBooster':
            player = s['state']['players'][seat]
            open_b = [c['action']['booster_id'] for c in s['candidates'] if c['action'].get('type') == 'SelectStartingBooster']
            vals = {b: tuple(round(x, 1) for x in tp.booster_tier_key(s, b)) for b in open_b}
            labels = tp._first_opening_labels(s, player)
            info[seat] = [facs[seat], labels[0] if labels else None, vals.get(4), max((v for b, v in vals.items() if b != 4), default=None), a['booster_id'], None]
        if a.get('type') == 'Pass' and r['round'] == 1 and seat in info:
            p = s['state']['players'][seat]
            info[seat][5] = sum(1 for x in p['structures'] if kind(x) in ('PlanetaryInstitute', 'Academy'))
        env.step(r['decision_id'], r['index'])
        if r['round'] >= 2:
            break
    for seat, v in sorted(info.items()):
        print(g.split('/')[-2], *v)
