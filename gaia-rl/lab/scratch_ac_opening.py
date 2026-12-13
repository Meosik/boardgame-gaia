"""183 games: seats whose first opening label (at the starting-booster pick) has an academy — the label order, the needs
missing for each label, the booster taken, and at the round-1 pass: structures by kind and ore/credits/QIC left."""
import gzip, json, sys, glob, collections
from gaia_rl import Environment
import teacher_patches as tp
spec = json.load(open('gaia-rl/tools/teacher-current-allrules-advlead-cmp4-cap60-p2.json'))
tp.teacher_current(1, target_seconds=1, maximum_seconds=1, **spec['kwargs'])


def kind(s):
    k = s['kind']
    return k if isinstance(k, str) else list(k)[0]


for g in sorted(glob.glob(sys.argv[1] + '/pair-*/game-*')):
    res = json.load(open(g + '/result.json'))
    env = Environment(res['seed'], 2000)
    info = {}
    for l in gzip.open(g + '/decisions.jsonl.gz', 'rt'):
        r = json.loads(l)
        s = json.loads(env.snapshot_json())
        seat = s['player']
        a = r['chosen'].get('action', {})
        if a.get('type') == 'SelectStartingBooster':
            p = s['state']['players'][seat]
            labels = tp._first_opening_labels(s, p)
            if labels and 'AC' in labels[0]:
                info[seat] = [p['faction'], ' '.join(f"{x}{tp.opening_need_missing(s, x) or ''}" for x in labels), 'b', a['booster_id']]
        if a.get('type') == 'Pass' and r['round'] == 1 and seat in info:
            p = s['state']['players'][seat]
            c = collections.Counter(kind(x) for x in p['structures'])
            rs = p['resources']
            info[seat] += [dict(c), 'ore', rs.get('ore'), 'cr', rs.get('credits'), 'qic', rs.get('qic')]
        env.step(r['decision_id'], r['index'])
        if r['round'] >= 2:
            break
    for seat, v in sorted(info.items()):
        print(g.split('/')[-2], *v)
