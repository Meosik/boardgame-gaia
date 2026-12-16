"""198: switch_hits counts, R1-3 mines per faction and run, mines paying >=3 terraform ore (outside Darkanians R1),
ban decisions (ore_terraform) with no allowed mine (<=2 terraform ore) and what was chosen."""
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
    if t == 'PowerAction':
        return 'Power:%s' % a.get('id')
    if t == 'Pass':
        return 'Pass:%s' % a.get('booster', '')
    return str(t)


def run(name, detail):
    mines = collections.Counter()
    over = []
    hits = collections.Counter()
    ban = noallowed = 0
    chosen = collections.Counter()
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        if not res.get('complete'):
            continue
        env = Environment(res['seed'], 2000)
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            row = json.loads(line)
            sw = row.get('switch_hits') or []
            snap = json.loads(env.snapshot_json())
            state, seat = snap['state'], snap['player']
            p = state['players'][seat]
            rnd = state['round']
            act = snap['candidates'][row['index']]['action']
            if 1 <= rnd <= 3:
                for s in sw:
                    if s.startswith('ore_terraform'):
                        hits[s] += 1
                if detail and 'ore_terraform' in sw:
                    ban += 1
                    ore0 = p['resources'].get('ore', 0)
                    allowed = 0
                    for i, c in enumerate(snap['candidates']):
                        a = c['action']
                        if a.get('type') == 'Build' and a.get('coord') is not None:
                            o1 = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']['players'][seat]['resources'].get('ore', 0)
                            if ore0 - o1 - 1 <= 2:
                                allowed += 1
                    if allowed == 0:
                        noallowed += 1
                        chosen[kind(act)] += 1
                if act.get('type') == 'Build' and act.get('coord') is not None:
                    ore0 = p['resources'].get('ore', 0)
                    env.step(row['decision_id'], row['index'])
                    extra = ore0 - json.loads(env.snapshot_json())['state']['players'][seat]['resources'].get('ore', 0) - 1
                    mines[p['faction']] += 1
                    if extra >= 3 and not (p['faction'] == 'Darkanians' and rnd == 1):
                        over.append((res['seed'], p['faction'], rnd, extra))
                    continue
            env.step(row['decision_id'], row['index'])
    return mines, over, hits, ban, noallowed, chosen


old = {n: run(n, False)[0] for n in ('lab-196-resbalance-183seeds-r3', 'lab-197-planbalance-oreterra-183seeds-r3')}
m, over, hits, ban, noallowed, chosen = run('lab-198-oreterra2-supply-183seeds-r3', True)
print('switch hits R1-3', dict(hits))
print('mines R1-3 total 196/197/198', sum(old['lab-196-resbalance-183seeds-r3'].values()),
      sum(old['lab-197-planbalance-oreterra-183seeds-r3'].values()), sum(m.values()))
print('ban decisions', ban, 'with no allowed mine', noallowed, 'chosen', dict(chosen.most_common()))
print('mines with >=3 terraform ore (not Darkanians R1)', len(over), over[:10])
for f in sorted(set(m) | set(old['lab-196-resbalance-183seeds-r3'])):
    print(' ', f, old['lab-196-resbalance-183seeds-r3'][f], old['lab-197-planbalance-oreterra-183seeds-r3'][f], m[f])
