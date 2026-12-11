"""E609 pre-check (no games): in the R1-3 seat-rounds of scratch_closed_why.py whose best state is 'gone, used by others' or
'power short', follow the seat from its first short turn until the target power action closes (another seat takes it, the seat
passes, or the round ends):
  - where its bowl-3 power went (other power actions, power conversions by kind, gaia formation, ...), burns, charges taken/declined;
  - reached: bowl-3 power covered the action cost (4; Nevlas with PI 2 per token) at one of its decisions before the close;
  - reached_if_kept: same with the bowl-3 tokens it spent elsewhere in the window added back (approximation: ignores that the
    spent tokens would not have cycled through bowl 1/2 and that charges would land differently);
  - for each bowl-3 power conversion in the window: was its next main action still legal without the conversion(s)
    (fork before the first one, replay the seat's non-power free actions, look for the same main action).
Result = possibility, not effect.  Run per game with its engine copy:
  scratch_engine_run.py <engine copy> scratch_power_kept.py <run dir> [...]"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment  # noqa: E402
from four_factions.value import production  # noqa: E402

ACT = {'ore': 3, 'credits': 4}
SKIP = {'HadschHallas': {'ore'}, 'Bescods': {'credits'}}
ORDER = ['taken', 'open, not taken', 'only by burning', 'gone, we took it before', 'gone, used by others', 'power short']
KEEP = ('gone, used by others', 'power short')


def short(o, c):
    return 'credits' if c < o else 'ore' if c > 2*o else None


def each_of(who, p):
    return 2 if who == 'Nevlas' and any(x['kind'] == 'PlanetaryInstitute' for x in p['structures']) else 1


def spends_power(a):
    return a['type'] == 'FreeAction' and a.get('kind', '').startswith('Power')


def label(a, target):
    if a['type'] == 'PowerAction':
        return 'target power action' if a.get('id') == target else f"other power action {a.get('id')}"
    if a['type'] == 'FreeAction':
        return 'conv ' + a['kind']
    return a['type']


out = {k: Counter() for k in KEEP}
spent = {k: Counter() for k in KEEP}
rows = []
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        result = json.loads(file.read_text())
        decisions = [json.loads(x) for x in gzip.open(file.parent/'decisions.jsonl.gz', 'rt')]
        env = Environment(result['seed'], 2000)
        s = json.loads(env.snapshot_json())
        whys = defaultdict(list)
        win = {}                    # (who, rnd, need) -> window record
        taken_by = {}
        for n, row in enumerate(decisions):
            st, me = s['state'], s['player']
            rnd, acts = st['round'], [c['action'] for c in s['candidates']]
            if rnd > 3:
                break
            a, who = acts[row['index']], result['factions'][me]
            p = st['players'][me]
            if any(x['type'] == 'Pass' for x in acts) and rnd >= 1:
                inc = production(st, p, include_booster=False)
                need = short(p['resources']['ore']+inc[0], p['resources']['credits']+inc[1])
                if need and need not in SKIP.get(who, ()):
                    i = ACT[need]
                    opened = {x['id'] for x in acts if x['type'] == 'PowerAction'}
                    w = p['resources']['power']
                    burns = max(0, 4//each_of(who, p)-w['bowl3'])
                    can_burn = burns > 0 and 2*burns <= w['bowl2'] and w['bowl1']+w['bowl2']+w['bowl3']-burns >= 2
                    if a['type'] == 'PowerAction' and a.get('id') == i:
                        why = 'taken'
                    elif i in opened:
                        why = 'open, not taken'
                    elif i in set(st.get('used_power_actions') or ()):
                        why = 'gone, we took it before' if taken_by.get((rnd, i)) == who else 'gone, used by others'
                    else:
                        why = 'only by burning' if can_burn else 'power short'
                    whys[who, rnd, need].append(why)
                    if (who, rnd, need) not in win:
                        win[who, rnd, need] = dict(seat=me, target=i, open=True, spent=Counter(), kept=0, reached=False,
                                                   reached_kept=False, declined=0, charged=0, burned=0, convs=[], fork=None)
            # this seat's open windows: account this decision
            mine = [k for k, r in win.items() if r['open'] and r['seat'] == me and k[1] == rnd]
            if mine:
                b3 = p['resources']['power']['bowl3']
                fork = n if spends_power(a) else None   # rebuilt lazily by replaying decisions[:n]
            if a['type'] == 'PowerAction' and a.get('id') in (3, 4):
                taken_by[(rnd, a['id'])] = who
            env.step(row['decision_id'], row['index'])
            s2 = json.loads(env.snapshot_json())
            for k in mine:
                r = win[k]
                each = each_of(who, p)
                if b3*each >= 4:
                    r['reached'] = True
                if (b3+r['kept'])*each >= 4:
                    r['reached_kept'] = True
                after = s2['state']['players'][me]['resources']['power']['bowl3']
                d = after-b3
                if a['type'] == 'ChargePower':
                    if a.get('accept') is False:
                        r['declined'] += 1
                    elif d > 0:
                        r['charged'] += d
                elif a['type'] == 'FreeAction' and a.get('kind') == 'BurnPower':
                    r['burned'] += a.get('count', 1)
                elif d < 0:
                    lab = label(a, r['target'])
                    r['spent'][lab] -= d
                    if lab != 'target power action':
                        r['kept'] -= d
                if spends_power(a):
                    r['convs'].append(n)
                    if r['fork'] is None:
                        r['fork'] = fork
                elif a['type'] != 'FreeAction' and r['fork'] is not None:
                    # main action after conversions: legal without the bowl-3 power conversions?
                    f, convs = Environment(result['seed'], 2000), r['convs']
                    for d_m in decisions[:r['fork']]:
                        f.step(d_m['decision_id'], d_m['index'])
                    fs = json.loads(f.snapshot_json())
                    # replay this seat's non-power free actions between the first conversion and the main action
                    for m in range(convs[0], n):
                        if fs['player'] != me:
                            break
                        # action chosen at m in the real game: recompute from the real candidate list stored in r
                        act_m = r.get('acts', {}).get(m)
                        if act_m is None or spends_power(act_m) or act_m['type'] != 'FreeAction':
                            continue
                        cand = [c['action'] for c in fs['candidates']]
                        if act_m in cand:
                            f.step(fs['decision_id'], cand.index(act_m))
                            fs = json.loads(f.snapshot_json())
                    cand = [c['action'] for c in fs['candidates']] if fs['player'] == me else []
                    r['conv_checks'] = r.get('conv_checks', []) + [(a['type'], a in cand)]
                    r['fork'], r['convs'] = None, []
                r.setdefault('acts', {})[n] = a
                if a['type'] == 'Pass' or (a['type'] == 'PowerAction' and a.get('id') == r['target']):
                    r['open'] = False
            if a['type'] == 'PowerAction' and a.get('id') in (3, 4):
                for k, r in win.items():
                    if r['open'] and k[1] == rnd and r['target'] == a['id']:
                        r['open'] = False
            if s2['state']['round'] != rnd:
                for k, r in win.items():
                    if k[1] == rnd:
                        r['open'] = False
            s = s2
        for k, r in win.items():
            best = next(x for x in ORDER if x in whys[k])
            if best not in KEEP:
                continue
            c = out[best]
            c['seat-rounds'] += 1
            c['reached cost before close'] += r['reached']
            c['reached only if bowl-3 spends kept'] += (not r['reached']) and r['reached_kept']
            c['spent bowl-3 elsewhere (>0)'] += r['kept'] > 0
            c['declined charges'] += r['declined']
            c['charge to bowl 3'] += r['charged']
            c['burned'] += r['burned']
            for chk in r.get('conv_checks', []):
                c['main action after conv: still legal without it' if chk[1] else 'main action after conv: needed it'] += 1
            spent[best].update(r['spent'])
            rows.append((run.name[4:7], k, best, dict(r['spent']), r['reached'], r['reached_kept'], r['declined'], r.get('conv_checks')))
for k in KEEP:
    print(k, dict(out[k]))
    print('  bowl-3 tokens spent by', dict(spent[k]))
for x in rows:
    print(*x)
