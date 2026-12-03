"""157 Firaks (E523): the first federation really declared in round 4 (row165, 6 satellites) against 'one mine -> trading station first, then the
federation with fewest satellites'.  From there the game goes on to its end in the engine in two ways, neither of them the teacher's search:
  record  every seat plays its recorded moves of the round in order, a move that is not legal (any more) is dropped
  quick   every seat plays the first place of the quick ranking (today's 157 factory, empty memory)
Each line prints our buildings outside federations, the power and the federation with fewest satellites now / with 20 more tokens.  Read only.
  scratch_157_firaks_fed.py <game dir> record|quick
"""
import gzip
import json
import os
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
SHORT = {'Mine': 'M', 'TradingStation': 'TS', 'ResearchLab': 'RL', 'PlanetaryInstitute': 'PI', 'Academy': 'AC'}
ROW, SEAT = 165, 0
GAME, HOW = Path(sys.argv[1]), sys.argv[2]


def snap(env):
    return json.loads(env.snapshot_json())


def dump(a):
    return json.dumps(a, sort_keys=True)


def kind(s):
    return next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id') if a.get(k) not in (None, ''))


def feds(s):
    n = [len(c['action']['satellite_hexes']) for c in s['candidates'] if c['action']['type'] == 'FormFederation']
    return min(n) if n else None


def outside(tp, st):
    from gaia_rl import Environment
    p = st['players'][SEAT]
    out = [x for x in p['structures'] if x['hex'] not in set(p['federated_hexes'])]
    rich = json.loads(json.dumps(st))
    rich['players'][SEAT]['resources']['power']['bowl1'] += 20
    w, r = p['resources']['power'], p['resources']
    return (f"o{r['ore']} c{r['credits']} q{r['qic']} tokens {w['bowl1']+w['bowl2']+w['bowl3']} out {' '.join(SHORT.get(kind(x), '?')+'@'+x['hex'] for x in out)} "
            f"power {sum(tp._fed_power(p, x) for x in out)}/{tp._fed_threshold(p)} | fewest satellites now {feds(snap(Environment.from_state_json(json.dumps(st), 2000)))} "
            f"with 20 more tokens {feds(snap(Environment.from_state_json(json.dumps(rich), 2000)))}")


def run(first):
    """first = None: the recorded federation; else the coord of the mine that becomes a trading station before it."""
    import teacher_patches as tp
    from current_actions.conservation import blocked
    from gaia_rl import Environment
    result = json.loads((GAME/'result.json').read_text())
    rows = [json.loads(x) for x in gzip.open(GAME/'decisions.jsonl.gz', 'rt')]
    getattr(tp, next(n for n in dir(tp) if n.endswith('_fednext_passalt_tsonward')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache, best_index
    env = Environment(result['seed'], 2000)
    for r in rows[:ROW]:
        env.step(r['decision_id'], r['index'])
    queue = defaultdict(list)
    for r in rows[ROW:]:
        queue[r['seat'], r['round']].append(r['chosen']['action'])
    out, formed = [f'### {"recorded: federation now" if first is None else "station first on "+first}'], 0
    declare = first is not None
    if declare:
        queue[SEAT, 4].pop(0)                   # the recorded declaration
    pol, dropped, last = Policies({}, cache=PolicyCache(), shared_factions=True), [], None
    for _ in range(500):
        s = snap(env)
        st, seat, act = s['state'], s.get('player'), [c['action'] for c in s['candidates']]
        if not act or seat is None:
            break
        if st['round'] != last:
            last = st['round']
            out.append(f'  start R{last}: '+outside(tp, st))
        i, types = None, {a['type'] for a in act}
        mine = seat == SEAT and not types & {'ChargePower', 'ChooseIncomeOrder'}
        if mine and first is not None:
            i = next((j for j, a in enumerate(act) if a['type'] == 'Upgrade' and a['coord'] == first and a['to'] == 'TradingStation'), None)
            assert i is not None
            first = None
        elif mine and declare:
            options = [j for j, a in enumerate(act) if a['type'] == 'FormFederation']
            if options:
                token = rows[ROW]['chosen']['action']['token']
                i = min(options, key=lambda j: (len(act[j]['satellite_hexes']), act[j]['token'] != token, len(act[j]['hexes'])))
                declare = False
        if i is None and HOW == 'record':
            todo = queue[seat, st['round']]
            if types & {'ChargePower', 'ChooseIncomeOrder'}:
                k = next((k for k, a in enumerate(todo) if a['type'] in types), None)
                want = todo.pop(k) if k is not None else None
                i = next((j for j, a in enumerate(act) if want is not None and dump(a) == dump(want)), 0)
            else:
                waiting = [a for a in todo if a['type'] not in ('ChargePower', 'ChooseIncomeOrder')]
                for want in waiting:
                    todo.remove(want)
                    i = next((j for j, a in enumerate(act) if dump(a) == dump(want)), None)
                    if i is not None:
                        break
                    if seat == SEAT:
                        dropped.append(f"R{st['round']} {short(want)}")
                if i is None:
                    i = next((j for j, a in enumerate(act) if a['type'] == 'Pass'), 0)
        if i is None:
            i = best_index(pol.rank(env, s), range(len(act)))
        a = act[i]
        if seat == SEAT and mine and a['type'] == 'FormFederation':
            formed += 1
            p = st['players'][SEAT]
            at = {x['hex']: SHORT.get(kind(x), '?') for x in p['structures']}
            out.append(f"  R{st['round']} FEDERATION {' '.join(at.get(h, '?')+'@'+h for h in a['hexes'])} satellites {len(a['satellite_hexes'])} {a['satellite_hexes']}")
        env.step(s['decision_id'], i)
    st = snap(env)['state']
    p = st['players'][SEAT]
    out.append(f"  end R{st['round']}: federations {formed} vp {p['vp']} {[q['vp'] for q in st['players']]} | "+outside(tp, st))
    if HOW == 'record':
        out.append(f'  our dropped moves {dropped}')
    return '\n'.join(out)


if __name__ == '__main__':
    with Pool(4) as pool:
        for text in pool.imap(run, [None, '-2,-4', '-3,-1', '0,-4'], chunksize=1):
            print(text, flush=True)
