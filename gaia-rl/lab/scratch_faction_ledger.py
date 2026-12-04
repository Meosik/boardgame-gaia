"""E566: ore and credits of rounds 1-3 by faction (mean over recorded games): stock at the start, income, what actions gave and what they went into,
left at the end of round 3, and buildings at the end of each round.  Every own action is booked by the change of the stock it makes (a tile's or
track's gift is inside).  Income = the stock change at every engine step that is not this seat's own action, and at its own pass / income order.
Replay of the logs, read only.  Run with scratch_162_run.py (engine copy).   scratch_faction_ledger.py <run dir> [...]"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

MINES = ('Build', 'RoundBoosterRangeBuild', 'TwilightRangeBuild', 'SpaceshipCreditTerraform', 'EclipseAsteroidMine', 'PlaceLostPlanet', 'RoundBoosterTerraformBuild')
BUILDINGS = ('mine', 'station', 'lab', 'institute', 'academy')


def label(a):
    t, to = a['type'], a.get('to')
    to = next(iter(to)) if isinstance(to, dict) else to
    if t in MINES or (t == 'PowerAction' and a.get('coord')):
        return 'mine'
    if t == 'TwilightFreeResearchLab' or to == 'ResearchLab':
        return 'lab'
    if t == 'RebellionFreeTradingStation' or to == 'TradingStation':
        return 'station'
    if to in ('PlanetaryInstitute', 'Academy'):
        return {'PlanetaryInstitute': 'institute', 'Academy': 'academy'}[to]
    return a.get('kind') if t == 'FreeAction' else f"{t}{a.get('id', '')}" if t == 'PowerAction' else t


def stock(p):
    return {'ore': p['resources']['ore'], 'credits': p['resources']['credits']}


seats = defaultdict(list)
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        result = json.loads(file.read_text())
        env = Environment(result['seed'], 2000)
        s = json.loads(env.snapshot_json())
        book = [{'spent': defaultdict(Counter), 'got': defaultdict(Counter), 'n': Counter(), 'income': Counter(), 'start': None, 'left': None,
                 'built': {}, 'pass': {}, 'round': defaultdict(Counter)} for _ in result['factions']]
        for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt'):
            row, rnd = json.loads(line), s['state']['round']
            if rnd > 3:
                break
            a, me, before = s['candidates'][row['index']]['action'], s['player'], s['state']['players']
            env.step(row['decision_id'], row['index'])
            s = json.loads(env.snapshot_json())
            for i, p in enumerate(s['state']['players']):
                b = book[i]
                if rnd == 0:
                    b['start'] = stock(p)
                    continue
                old, new = stock(before[i]), stock(p)
                b['built'][rnd] = len(p['structures'])
                if i == me and a['type'] == 'Pass':
                    b['pass'][rnd] = old                        # the next income is booked while the round number is still the old one
                    if rnd == 3:
                        b['left'] = old
                if b['left'] is not None:
                    continue                                    # after the pass of round 3: income of round 4
                own = i == me and a['type'] not in ('Pass', 'ChooseIncomeOrder') and s['state']['round'] == rnd
                if own:
                    b['n'][label(a)] += 1
                    sites = len(p['structures'])-len(before[i]['structures'])
                    b['round'][rnd]['sites'] += sites
                    if sites != (label(a) == 'mine'):
                        print('new sites', sites, run.name[4:7], f'R{rnd}', result['factions'][i], json.dumps(a)[:230])
                    if label(a) in BUILDINGS:
                        b['round'][rnd][label(a)] += 1
                        b['round'][rnd]['ore'] += old['ore']-new['ore']
                        b['round'][rnd]['credits'] += old['credits']-new['credits']
                for x in old:
                    d = new[x]-old[x]
                    if d and own:
                        b['spent' if d < 0 or label(a) in BUILDINGS else 'got'][label(a)][x] += d
                    elif d:
                        b['income'][x] += d
        for who, b in zip(result['factions'], book):
            for x in ('ore', 'credits'):
                total = b['start'][x]+b['income'][x]+sum(v[x] for v in b['got'].values())+sum(v[x] for v in b['spent'].values())
                assert total == b['left'][x], (run.name, who, x, total, b['left'][x])
            seats[who].append(b)

for who in sorted(seats, key=lambda w: -sum(b['built'][3] for b in seats[w])/len(seats[w])):
    g = seats[who]
    m = lambda f: round(sum(f(b) for b in g)/len(g), 1)
    print(f"## {who} ({len(g)} games)  buildings at the end of R1-3: {[m(lambda b, r=r: b['built'][r]) for r in (1, 2, 3)]}")
    for x in ('ore', 'credits'):
        print(f"  {x}: start {m(lambda b: b['start'][x])}  income {m(lambda b: b['income'][x])}  left {m(lambda b: b['left'][x])}")
        for side in ('got', 'spent'):
            keys = {k for b in g for k in b[side]}
            rows = sorted(((m(lambda b, k=k: b[side][k][x] if k in b[side] else 0), k) for k in keys), key=lambda r: -abs(r[0]))
            print(f"    {side} {round(sum(b[side][k][x] for b in g for k in list(b[side]))/len(g), 1)}:", ', '.join(f'{k} {v}' for v, k in rows if abs(v) >= 0.2))
    for r in (1, 2, 3):
        print(f"  R{r}:", ', '.join(f"{k} {m(lambda b, k=k: b['round'][r][k])}" for k in ('sites', *BUILDINGS, 'ore', 'credits')),
              f"| left at the pass ore {m(lambda b: b['pass'][r]['ore'])} credits {m(lambda b: b['pass'][r]['credits'])}")
    two = [b for b in g if b['round'][2]['sites'] == 0]
    print('  rounds 2 without a new site:', len(two), 'of', len(g), '| ore, credits at that pass:', [tuple(b['pass'][2].values()) for b in two],
          '| stock after the income of R2 (ore, credits):', [(b['pass'][2]['ore']+b['round'][2]['ore'], b['pass'][2]['credits']+b['round'][2]['credits']) for b in g])
    print('  count:', ', '.join(f'{k} {m(lambda b, k=k: b["n"][k])}' for k in (*BUILDINGS, 'PowerAction3', 'ResearchAdvance', 'ExploreSpaceship', 'FormFederation')))
