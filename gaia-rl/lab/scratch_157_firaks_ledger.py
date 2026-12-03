"""E525: where one faction's ore and credits went, round by round (engine replay of the log, read only).  Every own action is booked by the change of
the stock it makes (what a tile gives at once is inside): negative = spent, positive = gained.  'relab' = a lab on a hex that was a lab before and was
taken down by the Firaks ability; 'new' = first lab there.  Income = stock at the round start minus stock at the end of the round before.
  scratch_157_firaks_ledger.py <faction> <game dir> [...]
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
MINES = ('Build', 'RoundBoosterRangeBuild', 'TwilightRangeBuild', 'SpaceshipCreditTerraform', 'EclipseAsteroidMine', 'PlaceLostPlanet', 'RoundBoosterTerraformBuild')


def kind(s):
    return next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']


def label(a, was):
    t, c = a['type'], str(a.get('coord'))
    if t in MINES or (t == 'PowerAction' and a.get('coord')):
        return 'mine'
    to = a.get('to')
    to = next(iter(to)) if isinstance(to, dict) else to
    if t == 'TwilightFreeResearchLab' or to == 'ResearchLab':
        return 'relab' if c in was else 'new lab'
    if t == 'RebellionFreeTradingStation' or to == 'TradingStation':
        return 'station'
    if to in ('PlanetaryInstitute', 'Academy'):
        return to
    return 'other'


def main():
    from gaia_rl import Environment
    for game in map(Path, sys.argv[2:]):
        result = json.loads((game/'result.json').read_text())
        seat, env = result['factions'].index(sys.argv[1]), Environment(result['seed'], 2000)
        rnd, end, was, total, n = 0, None, set(), defaultdict(Counter), Counter()
        book, gain, what = defaultdict(Counter), Counter(), Counter()

        def close(p):
            if rnd >= 1:
                w = p['resources']
                spent = ' '.join(f"{k} {-v['ore']}o{-v['credits']}c x{what[k]}" for k, v in sorted(book.items()))
                print(f"  R{rnd} start o{start[0]} c{start[1]} | {spent} | action gains o{gain['ore']} c{gain['credits']} | left o{w['ore']} c{w['credits']} "
                      f"| buildings {len(p['structures'])}")
        print('##', game.parts[-3], sys.argv[1])
        start = (0, 0)
        for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
            row, s = json.loads(line), json.loads(env.snapshot_json())
            st = s['state']
            p = st['players'][seat]
            if st['round'] != rnd:
                close(end or p)
                rnd, start = st['round'], (p['resources']['ore'], p['resources']['credits'])
                book, gain, what = defaultdict(Counter), Counter(), Counter()
            env.step(row['decision_id'], row['index'])
            after = json.loads(env.snapshot_json())['state']
            q = after['players'][seat]
            if s.get('player') == seat and rnd >= 1:
                a = s['candidates'][row['index']]['action']
                if a['type'] not in ('Pass', 'ChooseIncomeOrder') and after['round'] == rnd:
                    k = label(a, was)
                    if a['type'] == 'FiraksDowngradeResearchLab':
                        was.add(str(a['coord']))
                        n['ability'] += 1
                    d = {x: q['resources'][x]-p['resources'][x] for x in ('ore', 'credits')}
                    if k != 'other':
                        what[k] += 1
                        n[k] += 1
                        for x, v in d.items():
                            book[k][x] += v
                            total[k][x] += v
                    else:
                        for x, v in d.items():
                            if v < 0:
                                book['other'][x] += v
                                total['other'][x] += v
                            else:
                                gain[x] += v
            if s.get('player') == seat and s['candidates'][row['index']]['action']['type'] == 'Pass':
                end = p         # at the pass: the income of the next round is booked while the round number is still the old one
        close(end)
        print('  total', {k: f"{-v['ore']}o {-v['credits']}c x{n[k]}" for k, v in sorted(total.items())}, 'ability', n['ability'])


main()
