"""205c pair-008: first divergent decision between the two seat-swapped games, and HadschHallas / Ambas moves after it.
Usage: scratch_205c_pair008.py <pair dir> [hh_seat_game0 ambas_seat_game0]"""
import gzip, json, sys, os

pair = sys.argv[1]
games = sorted(d for d in os.listdir(pair) if d.startswith('game-'))


def load(g):
    with gzip.open(os.path.join(pair, g, 'decisions.jsonl.gz'), 'rt') as f:
        return [json.loads(l) for l in f]


a, b = load(games[0]), load(games[1])
res = [json.load(open(os.path.join(pair, g, 'result.json'))) for g in games]
for g, r in zip(games, res):
    print(g, {k: r[k] for k in r if k in ('factions', 'seats', 'final_scores', 'scores')})
first = None
for i, (x, y) in enumerate(zip(a, b)):
    if x['chosen'] != y['chosen']:
        first = i
        break
print('decisions', len(a), len(b), 'first divergence index', first)
if first is not None:
    for d, g in ((a, games[0]), (b, games[1])):
        x = d[first]
        print(g, 'step', x['step'], 'R', x['round'], 'seat', x['seat'], 'arm', x['arm'], 'chosen', x['chosen'])
        print('   switch_hits', x.get('switch_hits'), 'blocked', str(x.get('blocked_reasons'))[:300])
    seat_filter = None
    for d, g in ((a, games[0]), (b, games[1])):
        print('---', g, 'after divergence')
        for x in d[first:first + 60]:
            if int(x['round']) > 3:
                break
            print(' ', x['step'], 'R' + str(x['round']), 's' + str(x['seat']), x['arm'], str(x['chosen'])[:150])
