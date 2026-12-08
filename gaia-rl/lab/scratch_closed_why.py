"""E607 (ㄴ): R1-3 own turns where a seat is short (fill_short_goal's condition, BALANCE_SKIP applied) and the power action that fills it
(id 3 = 2 ore, id 4 = 7 credits) is closed: why.  Taken by me earlier this round / taken by another seat (who, at which of my turns) /
power short (only by burning or not even by burning).  Based on scratch_fill_short.py.  Run per game with its engine copy:
  scratch_engine_run.py <engine copy> scratch_closed_why.py <run dir> [...]"""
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
SKIP = {'HadschHallas': {'ore'}, 'Bescods': {'credits'}}   # teacher_patches.BALANCE_SKIP
ORDER = ['taken', 'open, not taken', 'only by burning', 'gone, we took it before', 'gone, used by others', 'power short']


def short(o, c):
    return 'credits' if c < o else 'ore' if c > 2*o else None


turns, seatrounds, takers, first_short = Counter(), Counter(), Counter(), Counter()
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        result = json.loads(file.read_text())
        env = Environment(result['seed'], 2000)
        s = json.loads(env.snapshot_json())
        seen = defaultdict(list)
        taken_by = {}          # (round, action id) -> faction that took it
        for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt'):
            row, st, me = json.loads(line), s['state'], s['player']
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
                    each = 2 if who == 'Nevlas' and any(x['kind'] == 'PlanetaryInstitute' for x in p['structures']) else 1
                    burns = max(0, 4//each-w['bowl3'])
                    can_burn = burns > 0 and 2*burns <= w['bowl2'] and w['bowl1']+w['bowl2']+w['bowl3']-burns >= 2
                    if a['type'] == 'PowerAction' and a.get('id') == i:
                        why = 'taken'
                    elif i in opened:
                        why = 'open, not taken'
                    elif i in set(st.get('used_power_actions') or ()):
                        t = taken_by.get((rnd, i), '?')
                        why = 'gone, we took it before' if t == who else 'gone, used by others'
                        if t != who:
                            takers[(need, f'{who} lost to {t}')] += 1
                    else:
                        why = 'only by burning' if can_burn else 'power short'
                    seen[who, rnd, need].append(why)
                    turns[(run.name[4:7], why)] += 1
                    turns[('all', why)] += 1
            if a['type'] == 'PowerAction' and a.get('id') in (3, 4):
                taken_by[(rnd, a['id'])] = who
            env.step(row['decision_id'], row['index'])
            s = json.loads(env.snapshot_json())
        for (who, rnd, need), whys in seen.items():
            best = next(x for x in ORDER if x in whys)
            seatrounds[(run.name[4:7], best)] += 1
            seatrounds[('all', best)] += 1
            first_short[(need, 'first short turn: ' + whys[0])] += 1
for name, c in (('turns', turns), ('seat-rounds (best state)', seatrounds), ('lost to', takers), ('first short turn', first_short)):
    print(name)
    for k, v in sorted(c.items()):
        print(' ', k, v)
