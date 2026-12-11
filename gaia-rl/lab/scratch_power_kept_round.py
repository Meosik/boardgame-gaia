"""E610 (가): scratch_power_kept.py with a wider window.  Same seat-rounds (best state 'gone, used by others' / 'power short',
R1-3, 163 / 171x2 / 172).  Two phases per seat-round:
  prev = the whole previous round of that seat (R>=2): bowl-3 power it spent on other things there (tokens carry over the round end);
  cur  = from the seat's first decision of the round (income order included) until the target action closes
         (another seat takes it, the seat passes or takes it, round ends).
Per seat-round: bowl 3 at the seat's last decision of the previous round and at its first decision of the round, reached cost
(4; Nevlas with PI 2 per token) in cur, reached if the bowl-3 tokens spent elsewhere (prev + cur up to then) were kept (approximation:
ignores token cycling and where charges land), and for bowl-3 power conversions whether the next main action needed them.
Result = possibility, not effect.  Run per game: scratch_engine_run.py <engine copy> scratch_power_kept_round.py <run dir> [...]"""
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


def keys_of(result, decisions):
    """Pass 1 (= scratch_closed_why.py): seat-rounds whose best state is in KEEP -> (seat, target)."""
    env = Environment(result['seed'], 2000)
    s = json.loads(env.snapshot_json())
    whys, seat, taken_by = defaultdict(list), {}, {}
    for row in decisions:
        st, me = s['state'], s['player']
        rnd, acts = st['round'], [c['action'] for c in s['candidates']]
        if rnd > 3:
            break
        a, who = acts[row['index']], result['factions'][me]
        if any(x['type'] == 'Pass' for x in acts) and rnd >= 1:
            p = st['players'][me]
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
                seat[who, rnd, need] = (me, i)
        if a['type'] == 'PowerAction' and a.get('id') in (3, 4):
            taken_by[(rnd, a['id'])] = who
        env.step(row['decision_id'], row['index'])
        s = json.loads(env.snapshot_json())
    out = {}
    for k, w in whys.items():
        best = next(x for x in ORDER if x in w)
        if best in KEEP:
            out[k] = dict(seat=seat[k][0], target=seat[k][1], best=best, open=True, kept=0, reached=False, reached_kept=False,
                          start_b3=None, prev_end_b3=None, spent={'prev': Counter(), 'cur': Counter()}, declined=0,
                          burned=0, checks=[], conv_from=None, acts={})
    return out


def legal_without(result, decisions, start, n, me, acts):
    """Replay to the first bowl-3 conversion, skip the seat's power conversions up to n, is the main action at n still legal?"""
    f = Environment(result['seed'], 2000)
    for d in decisions[:start]:
        f.step(d['decision_id'], d['index'])
    fs = json.loads(f.snapshot_json())
    for m in range(start, n):
        if fs['player'] != me:
            break
        am = acts.get(m)
        if am is None or am['type'] != 'FreeAction' or spends_power(am):
            continue
        cand = [c['action'] for c in fs['candidates']]
        if am in cand:
            f.step(fs['decision_id'], cand.index(am))
            fs = json.loads(f.snapshot_json())
    return fs['player'] == me and acts[n] in [c['action'] for c in fs['candidates']]


out = {k: Counter() for k in KEEP}
spent = {(k, ph): Counter() for k in KEEP for ph in ('prev', 'cur')}
rows = []
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        result = json.loads(file.read_text())
        decisions = [json.loads(x) for x in gzip.open(file.parent/'decisions.jsonl.gz', 'rt')]
        win = keys_of(result, decisions)
        env = Environment(result['seed'], 2000)
        s = json.loads(env.snapshot_json())
        for n, row in enumerate(decisions):
            st, me = s['state'], s['player']
            rnd, acts = st['round'], [c['action'] for c in s['candidates']]
            if rnd > 3:
                break
            a, who = acts[row['index']], result['factions'][me]
            p = st['players'][me]
            b3 = p['resources']['power']['bowl3']
            env.step(row['decision_id'], row['index'])
            s2 = json.loads(env.snapshot_json())
            after = s2['state']['players'][me]['resources']['power']['bowl3']
            for k, r in win.items():
                if r['seat'] != me or rnd not in (k[1]-1, k[1]) or (rnd == k[1] and not r['open']):
                    continue
                ph = 'prev' if rnd == k[1]-1 else 'cur'
                each = each_of(who, p)
                if ph == 'prev':
                    r['prev_end_b3'] = after
                else:
                    if r['start_b3'] is None:
                        r['start_b3'] = b3
                    if r.get('short_at_start') is None and any(x['type'] == 'Pass' for x in acts):
                        inc = production(st, p, include_booster=False)
                        r['short_at_start'] = short(p['resources']['ore']+inc[0], p['resources']['credits']+inc[1]) == k[2]
                    r['reached'] |= b3*each >= 4
                    r['reached_kept'] |= (b3+r['kept'])*each >= 4
                    r['reached_kept_cur'] = r.get('reached_kept_cur', False) or (b3+r.get('kept_cur', 0))*each >= 4
                d = after-b3
                if a['type'] == 'ChargePower':
                    r['declined'] += a.get('accept') is False and ph == 'cur'
                elif a['type'] == 'FreeAction' and a.get('kind') == 'BurnPower':
                    r['burned'] += a.get('count', 1) if ph == 'cur' else 0
                elif d < 0:
                    lab = label(a, r['target'])
                    r['spent'][ph][lab] -= d
                    if lab != 'target power action':
                        r['kept'] -= d
                        if ph == 'cur':
                            r['kept_cur'] = r.get('kept_cur', 0)-d
                r['acts'][n] = a
                if spends_power(a):
                    if r['conv_from'] is None:
                        r['conv_from'] = n
                elif a['type'] != 'FreeAction' and r['conv_from'] is not None:
                    r['checks'].append((ph, legal_without(result, decisions, r['conv_from'], n, me, r['acts'])))
                    r['conv_from'] = None
                if ph == 'cur' and (a['type'] == 'Pass' or (a['type'] == 'PowerAction' and a.get('id') == r['target'])):
                    r['open'] = False
            if a['type'] == 'PowerAction' and a.get('id') in (3, 4):
                for k, r in win.items():
                    if k[1] == rnd and r['target'] == a['id']:
                        r['open'] = False
            if s2['state']['round'] != rnd:
                for k, r in win.items():
                    if k[1] == rnd:
                        r['open'] = False
                    if k[1] == rnd+1:
                        r['conv_from'] = None
            s = s2
        for k, r in win.items():
            c = out[r['best']]
            c['seat-rounds'] += 1
            c['reached cost (round start..close)'] += r['reached']
            c['reached only if spends kept (prev+cur)'] += (not r['reached']) and r['reached_kept']
            c['spent bowl-3 elsewhere in prev round'] += sum(v for x, v in r['spent']['prev'].items() if x != 'target power action') > 0
            c['spent bowl-3 elsewhere in cur'] += sum(v for x, v in r['spent']['cur'].items() if x != 'target power action') > 0
            c['declined charges (cur)'] += r['declined']
            c['burned (cur)'] += r['burned']
            for ph, ok in r['checks']:
                c[f'{ph} conv -> next main action ' + ('legal without it' if ok else 'needed it')] += 1
            for ph in ('prev', 'cur'):
                spent[r['best'], ph].update(r['spent'][ph])
            c['short (same resource) at first main turn of the round'] += bool(r.get('short_at_start'))
            c['reached only if cur-round spends kept'] += (not r['reached']) and r.get('reached_kept_cur', False)
            c['reached only if prev-round spends undone too'] += (not r.get('reached_kept_cur', False)) and r['reached_kept']
            rows.append((run.name[4:7], k, r['best'][:5], 'short@start', r.get('short_at_start'), 'kept_cur', r.get('reached_kept_cur'), 'b3 prev_end', r['prev_end_b3'], 'start', r['start_b3'],
                         'reached', r['reached'], r['reached_kept'], dict(r['spent']['prev']), dict(r['spent']['cur']), r['checks']))
for k in KEEP:
    print(k, dict(out[k]))
    for ph in ('prev', 'cur'):
        print(f'  {ph} bowl-3 tokens spent by', dict(spent[k, ph]))
for x in rows:
    print(*x)
