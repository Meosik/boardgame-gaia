"""199: tf_reserve activation — switch_hits counts R1-3, R1-3 mines (Build coord), blocked seats (ore_terraform, no allowed
mine, R1-2) and bowl III at their first turn next round, first federations by R3 (seat-games), same for 198."""
import collections
import gzip
import json
import os
import re
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
os.environ['GAIA_FEDERATION_SATELLITE_CAP'] = '4,5'
os.environ['GAIA_FEDERATION_ONE_ROUTE'] = '1'
ROOT = Path('/home/sohegi/projects/gaia-work/gaia-rl')
sys.path[:0] = [str(ROOT / 'python'), str(ROOT / 'baseline-teacher-20260917'), str(ROOT / 'tools')]
from gaia_rl import Environment  # noqa: E402

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')


def kind(a):
    t = a.get('type')
    if t == 'PowerAction':
        return 'Power:%s' % a.get('id')
    if t == 'FreeAction':
        return 'Free:%s' % a.get('kind')
    return str(t)


def pw(p):
    b = p['resources']['power']
    return b['bowl1'], b['bowl2'], b['bowl3']


def run(name):
    hits = collections.Counter()
    mines = collections.Counter()
    blocked, nextb3 = {}, {}
    spend = collections.Counter()
    games = ok = 0
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        games += 1
        ok += bool(res.get('complete'))
        env = Environment(res['seed'], 2000)
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            row = json.loads(line)
            sw = row.get('switch_hits') or []
            snap = json.loads(env.snapshot_json())
            st, seat = snap['state'], snap['player']
            p = st['players'][seat]
            rnd = st['round']
            key = (res['seed'], p['faction'])
            act = snap['candidates'][row['index']]['action']
            if 1 <= rnd <= 3:
                for s in sw:
                    hits[s] += 1
            if rnd <= 2 and 'ore_terraform' in sw and (key, rnd) not in blocked:
                ore0 = p['resources'].get('ore', 0)
                allowed = 0
                for i, c in enumerate(snap['candidates']):
                    a = c['action']
                    if a.get('type') == 'Build' and a.get('coord') is not None:
                        o1 = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']['players'][seat]['resources'].get('ore', 0)
                        allowed += ore0 - o1 - 1 <= 2
                if allowed == 0:
                    blocked[(key, rnd)] = pw(p)
            if (key, rnd - 1) in blocked and (key, rnd) not in nextb3:
                nextb3[(key, rnd)] = pw(p)
            b0 = pw(p)
            env.step(row['decision_id'], row['index'])
            b1 = pw(json.loads(env.snapshot_json())['state']['players'][seat])
            if (key, rnd) in blocked and b1[2] < b0[2]:
                spend[kind(act)] += b0[2] - b1[2]
            if 1 <= rnd <= 3 and act.get('type') == 'Build' and act.get('coord') is not None:
                mines[p['faction']] += 1
    return games, ok, hits, mines, blocked, nextb3, spend


def feds(md):
    t = Path(md).read_text()
    return sum(int(x) for x in re.findall(r'^\S+\s+(\d+) in \d+ seat-games', t, re.M))


for name, md in (('lab-198-oreterra2-supply-183seeds-r3', 'gaia-rl/lab/results/198-oreterra2-supply-183seeds-r3.md'),
                 ('lab-199-tfreserve-183seeds-r3', 'gaia-rl/lab/results/199-tfreserve-183seeds-r3.md')):
    games, ok, hits, mines, blocked, nextb3, spend = run(name)
    print('==', name, 'games', ok, '/', games)
    print(' switch hits R1-3', dict(hits.most_common()))
    print(' mines R1-3', sum(mines.values()), dict(sorted(mines.items())))
    print(' blocked seat-rounds R1-2', len(blocked), 'next-round bowl3>=3', sum(b[2] >= 3 for b in nextb3.values()), 'of', len(nextb3),
          collections.Counter(b[2] for b in nextb3.values()))
    print(' bowl3 spent in blocked rounds by', dict(spend.most_common(8)))
    print(' fed seat-games (md sum)', feds(md))
