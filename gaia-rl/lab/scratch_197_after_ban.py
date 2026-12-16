"""197: at every decision where ore_terraform fired: what was chosen, how many mine candidates (Build with coord)
existed, how many of them were ore-terraform (>=4 ore), how many cheap ones. Plus R1-R3 mines per seat-game 196 vs 197
with the ban hit count of that seat."""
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

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')


def kind(a):
    t = a.get('type')
    if t == 'Build':
        return 'Build:' + str(a.get('building') or a.get('kind') or '')
    if t == 'FreeAction':
        return 'Free:' + str(a.get('kind'))
    if t in ('PowerAction',):
        return 'Power:%s' % a.get('id')
    return str(t)


def mines(name, detail):
    per_seat = collections.Counter()
    chosen = collections.Counter()
    cheap_hist = collections.Counter()
    hits_seat = collections.Counter()
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        if not res.get('complete'):
            continue
        env = Environment(res['seed'], 2000)
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            row = json.loads(line)
            snap = json.loads(env.snapshot_json())
            state, seat = snap['state'], snap['player']
            p = state['players'][seat]
            key = (res['seed'], p['faction'])
            act = snap['candidates'][row['index']]['action']
            if 1 <= state['round'] <= 3:
                if act.get('type') == 'Build' and str(act.get('building') or act.get('kind') or 'Mine') in ('Mine', ''):
                    per_seat[key] += 1
                if detail and 'ore_terraform' in (row.get('switch_hits') or []):
                    hits_seat[key] += 1
                    ore0 = p['resources'].get('ore', 0)
                    n_mine = n_ore = 0
                    for i, c in enumerate(snap['candidates']):
                        a = c['action']
                        if a.get('type') == 'Build' and a.get('coord') is not None and str(a.get('building') or 'Mine') == 'Mine':
                            n_mine += 1
                            o1 = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']['players'][seat]['resources'].get('ore', 0)
                            if ore0 - o1 >= 4:
                                n_ore += 1
                    cheap = n_mine - n_ore
                    cheap_hist['cheap=%s' % ('0' if cheap == 0 else '1-2' if cheap <= 2 else '3+')] += 1
                    chosen[(kind(act), 'cheap0' if cheap == 0 else 'cheap>0')] += 1
            env.step(row['decision_id'], row['index'])
    return per_seat, chosen, cheap_hist, hits_seat


m196, _, _, _ = mines('lab-196-resbalance-183seeds-r3', False)
m197, chosen, cheap, hits = mines('lab-197-planbalance-oreterra-183seeds-r3', True)
print('ban decisions', sum(hits.values()), dict(cheap))
print('chosen at ban decisions:')
for k, n in chosen.most_common(20):
    print(' ', k, n)
print('seat-game mines R1-3 196 -> 197 (ban hits), changed seats only:')
keys = sorted(set(m196) | set(m197) | set(hits), key=lambda k: (k[1], k[0]))
for k in keys:
    if m196[k] != m197[k]:
        print('  %s %s %d -> %d hits %d' % (k[1], k[0], m196[k], m197[k], hits[k]))
gain = sum(m197[k] - m196[k] for k in keys if hits[k])
nohit = sum(m197[k] - m196[k] for k in keys if not hits[k])
print('mine change, seats with ban hits', gain, 'seats without', nohit)
