"""One seat, rounds 1-3, side by side for several games: growth in charges per round (charge_rounds.charges), stock and buildings at each round
start, power offers taken / declined, own moves in order, opponents' buildings within 2 hexes of the seat's buildings.  Replay of the log, read only.
  scratch_161_seat.py <faction> <game dir> [...]
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]
SHORT = {'Mine': 'M', 'TradingStation': 'TS', 'ResearchLab': 'RL', 'PlanetaryInstitute': 'PI', 'Academy': 'AC'}


def kind(s):
    k = next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']
    return SHORT.get(k, k)


def dist(a, b):
    (q, r), (x, y) = (tuple(map(int, h.split(','))) for h in (a, b))
    return (abs(q-x)+abs(r-y)+abs(q+r-x-y))//2


def label(a):
    t = a['type']
    extra = [a[k] if isinstance(a[k], (str, int)) else json.dumps(a[k]) for k in ('coord', 'to', 'track', 'kind', 'action', 'tech_tile_choice', 'ship') if a.get(k) is not None]
    return t+('('+' '.join(map(str, extra))+')' if extra else '')


def show(who, game):
    import charge_rounds as cr
    from gaia_rl import Environment
    result = json.loads((game/'result.json').read_text())
    seat = result['factions'].index(who) if result.get('factions') else None
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    print('\n#####', game.parts[-3], who)
    rnd, last, seq, took = 0, None, [], Counter()
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        st = snap['state']
        if rnd < 5 and st['round'] != rnd and cr.round_started(st, rnd+1):
            p = st['players'][seat]
            now = cr.charges(st, seat)
            if rnd:
                print(f'  R{rnd} gained {now-last:.1f} | offers {dict(took)} | '+' > '.join(seq))
            mine = [s['hex'] for s in p['structures']]
            near = Counter(f"{q['faction']}:{kind(s)}" for j, q in enumerate(st['players']) if j != seat for s in q['structures'] if min(dist(s['hex'], h) for h in mine) <= 2)
            r, w = p['resources'], p['resources']['power']
            print(f"start R{st['round']} value {now:.1f} vp{p['vp']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']} "
                  f"| {dict(Counter(map(kind, p['structures'])))} | tiles {p['tech_tiles']} | research {json.dumps(p.get('research') or p.get('research_levels') or p.get('tracks'))} | near {dict(near)}")
            rnd, last, seq, took = st['round'], now, [], Counter()
            if rnd > 3:
                return
        if snap.get('player') == seat and rnd:
            a = snap['candidates'][row['index']]['action']
            if 'Charge' in a['type']:
                took[('taken ' if a.get('accept', True) else 'declined ')+str(a.get('amount', ''))] += 1
            elif a['type'] != 'ChooseIncomeOrder':
                seq.append(f'{i}:{label(a)}')
        env.step(row['decision_id'], row['index'])


for g in sys.argv[2:]:
    show(sys.argv[1], Path(g))
