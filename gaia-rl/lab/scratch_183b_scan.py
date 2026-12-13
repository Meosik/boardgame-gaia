"""183b scan: over the 183 games, count (a) TS upgrades paying 6 credits and whether a 3-credit TS was legal,
(b) moves paying QIC (build/range/terraform) while navigation +1 would add range and knowledge >= 4.
Usage: {python} lab/scratch_183b_scan.py [--engine PATH] [--run DIR]"""
import gzip, json, os, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ['GAIA_ENGINE_FIXES_2'] = '1'
sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
args = sys.argv[1:]
if '--engine' in args:
    sys.path.insert(0, args[args.index('--engine') + 1])
run = Path(args[args.index('--run') + 1]) if '--run' in args else ROOT/'runs/lab-183-allrules-fed3-observe'
from gaia_rl import Environment

RANGE_UP = {1: True, 3: True, 4: True}   # nav level -> next level adds range (1->2, 3->4, 4->5)
SKIP = ('FreeAction', 'ResearchAdvance', 'TechTileSpecialAction', 'ExploreSpaceship', 'RebellionGainTechTile',
        'EclipsePlanetTypeBonus', 'TFMarsTechBonus', 'TwilightRangeExploreSpaceship')


def paid(env, did, i, seat, before):
    f = env.fork(did, i)
    a = json.loads(f.snapshot_json())['state']['players'][seat]['resources']
    return before['credits'] - a['credits'], before['qic'] - a['qic']


ts6, qicnav = [], []
c = Counter()
for g in sorted(run.glob('pair-*/game-*')):
    res = json.loads((g/'result.json').read_text())
    if not res.get('complete'):
        continue
    env = Environment(res['seed'], 2000)
    rows = sorted((json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
    for row in rows:
        snap = json.loads(env.snapshot_json())
        seat = snap.get('player')
        cands = snap['candidates']
        act = cands[row['index']]['action']
        t = act.get('type')
        if seat is not None:
            st = snap['state']; p = st['players'][seat]; r = p['resources']
            did = row['decision_id']
            if t == 'Upgrade' and act.get('to') == 'TradingStation':
                cr, _ = paid(env, did, row['index'], seat, r)
                c['ts'] += 1
                if cr >= 6:
                    alt = [cd['action']['coord'] for j, cd in enumerate(cands)
                           if j != row['index'] and cd['action'].get('type') == 'Upgrade' and cd['action'].get('to') == 'TradingStation'
                           and paid(env, did, j, seat, r)[0] < 6]
                    ts6.append((g.parent.name + '/' + g.name, row['step'], st['round'], p['faction'], act['coord'], 'alt3', alt))
            elif t not in SKIP and act.get('coord'):
                _, q = paid(env, did, row['index'], seat, r)
                nav = p['research_tracks']['navigation']
                if q > 0:
                    c['qic_coord'] += 1
                    navok = any(cd['action'].get('type') == 'ResearchAdvance' and cd['action'].get('track') == 'Navigation' for cd in cands)
                    if RANGE_UP.get(nav) and r['knowledge'] >= 4 and navok:
                        free = [cd['action']['coord'] for j, cd in enumerate(cands)
                                if cd['action'].get('type') == t and cd['action'].get('coord') and paid(env, did, j, seat, r)[1] == 0]
                        qicnav.append((g.parent.name + '/' + g.name, row['step'], st['round'], p['faction'], t, act['coord'],
                                       'qic', q, 'nav', nav, 'know', r['knowledge'], 'zero_qic_alts', len(free)))
        env.step(row['decision_id'], row['index'])
print(dict(c))
print('TS6', len(ts6))
for x in ts6: print(*x)
print('QICNAV', len(qicnav))
for x in qicnav: print(*x)
