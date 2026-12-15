"""196: Taklons / Nevlas / Xenos / Darkanians R2-R3 per seat: stock and income at round start and at pass, what was built,
whether a mine was legal at pass, legal mines during the round, blocked reasons. Replays every game."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
os.environ['GAIA_FEDERATION_SATELLITE_CAP'] = '4,5'
os.environ['GAIA_FEDERATION_ONE_ROUTE'] = '1'
ROOT = Path('/home/sohegi/projects/gaia-work/gaia-rl')
sys.path[:0] = [str(ROOT / 'python'), str(ROOT / 'baseline-teacher-20260917'), str(ROOT / 'tools')]
from gaia_rl import Environment  # noqa: E402
from four_factions import value as v  # noqa: E402

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
WATCH = ('Taklons', 'Nevlas', 'Xenos', 'Darkanians')
name = sys.argv[1] if len(sys.argv) > 1 else 'lab-196-resbalance-183seeds-r3'


def short(a):
    t = a.get('type')
    if t == 'FreeAction':
        return 'F:' + str(a.get('kind'))
    if t in ('PowerAction',):
        return 'PA%s' % a.get('id')
    if t == 'Build':
        return 'Mine'
    if t == 'Upgrade':
        return 'Up:' + str(a.get('to') or a.get('building') or '')
    return t


def res(p):
    r = p['resources']
    pw = r.get('power') or {}
    return 'o%d c%d k%d q%d p%s' % (r.get('ore', 0), r.get('credits', 0), r.get('knowledge', 0), r.get('qic', 0),
                                    '/'.join(str(pw.get(b, 0)) for b in ('bowl1', 'bowl2', 'bowl3')))


types = collections.Counter()
for g in sorted((RUNS / name).glob('pair-*/game-*')):
    result = json.loads((g / 'result.json').read_text())
    if not result.get('complete'):
        continue
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
    log = collections.defaultdict(list)
    first = {}
    for row in rows:
        snap = json.loads(env.snapshot_json())
        state, seat = snap['state'], snap['player']
        rd = state['round']
        p = state['players'][seat]
        fac = p['faction']
        cands = [c['action'] for c in snap['candidates']]
        act = cands[row['index']]
        types[act.get('type')] += 1
        if fac in WATCH and rd in (2, 3) and snap.get('phase', state.get('phase')) != 'Setup':
            key = (fac, seat, rd)
            if key not in first:
                inc = v.production(state, p, include_booster=False)
                first[key] = 1
                tr = p.get('research_tracks') or {}
                log[key].append('start %s inc o%s c%s tf%s nav%s' % (res(p), inc[0], inc[1] if len(inc) > 1 else '?',
                                                                    tr.get('terraforming'), tr.get('navigation')))
            nmine = sum(1 for c in cands if c.get('type') == 'Build')
            bl = row.get('blocked_reasons') or {}
            note = short(act) + ('[m%d]' % nmine)
            if bl:
                note += '{' + ','.join(sorted(set(str(x)[:14] for x in (bl.values() if isinstance(bl, dict) else bl))))[:60] + '}'
            if act.get('type') == 'Pass':
                note += ' @' + res(p)
            log[key].append(note)
        env.step(row['decision_id'], row['index'])
    for key in sorted(log):
        print(result['seed'][-11:], *key, '|', ' '.join(log[key]))
print('types', dict(types))
