"""198: seats blocked by ore_terraform with no allowed mine (R1-2): where their bowl-III power went in that round
(chosen actions that lowered bowl3, by kind), charge offers taken/declined, bowl3 at their first turn next round."""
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

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-198-oreterra2-supply-183seeds-r3')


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


blocked = {}
spend = collections.defaultdict(collections.Counter)
gain = collections.Counter()
types = collections.Counter()
nextb3 = {}
for g in sorted(RUNS.glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    env = Environment(res['seed'], 2000)
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap['player']
        p = st['players'][seat]
        rnd = st['round']
        key = (res['seed'], p['faction'])
        act = snap['candidates'][row['index']]['action']
        if rnd <= 2 and 'ore_terraform' in (row.get('switch_hits') or []):
            ore0 = p['resources'].get('ore', 0)
            ok = 0
            for i, c in enumerate(snap['candidates']):
                a = c['action']
                if a.get('type') == 'Build' and a.get('coord') is not None:
                    o1 = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']['players'][seat]['resources'].get('ore', 0)
                    ok += ore0 - o1 - 1 <= 2
            if ok == 0 and (key, rnd) not in blocked:
                blocked[(key, rnd)] = pw(p)
        if (key, rnd - 1) in blocked and (key, rnd) not in nextb3:
            nextb3[(key, rnd)] = pw(p)
        b0 = pw(p)
        env.step(row['decision_id'], row['index'])
        b1 = pw(json.loads(env.snapshot_json())['state']['players'][seat])
        if rnd <= 2:
            types[kind(act)] += 0
            d3 = b0[2] - b1[2]
            if d3 > 0:
                spend[(key, rnd)][kind(act)] += d3
            moved = (b1[1] + 2 * b1[2]) - (b0[1] + 2 * b0[2])
            if moved > 0:
                gain[(key, rnd, kind(act))] += moved
tot_spend = collections.Counter()
tot_gain = collections.Counter()
for (key, rnd), b in blocked.items():
    tot_spend.update(spend[(key, rnd)])
    for (k2, r2, kd), v in gain.items():
        if k2 == key and r2 == rnd:
            tot_gain[kd] += v
print('blocked seat-rounds R1-2', len(blocked))
print('bowls at block', collections.Counter(b[2] for b in blocked.values()))
print('bowl3 next round first turn', collections.Counter(b[2] for b in nextb3.values()), 'of', len(nextb3))
print('bowl3 spent in blocked round by', dict(tot_spend.most_common()))
print('charge gained (b2+2*b3 up) in blocked round by', dict(tot_gain.most_common()))
for (key, rnd), b in sorted(blocked.items(), key=lambda x: x[0][1]):
    print(' ', key[1], key[0], 'R%d' % rnd, 'block', b, 'next', nextb3.get((key, rnd + 1)), dict(spend[(key, rnd)]))
