"""E900: Gleens 207 seat 3 - would an earlier upgrade have opened a federation inside the bans?
  scratch_213_gleens_upgrade.py legal          -> R2-R3 Gleens decisions up to step 117: legal upgrade candidates
  scratch_213_gleens_upgrade.py what STEP      -> at STEP, turn each unfederated mine (and TS) one level up in the state
                                                  (cost ignored) and regenerate the federation candidates; count
                                                  owner-pass (<=5 buildings, sats <=4 first) and teacher-pass
                                                  (owner-pass and not F5/F2/F1)
"""
import copy
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1',
                  GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-211-gate-ordinal-chances-engine'
os.environ['GAIA_ENGINE_COPY'] = str(ENGINE)
sys.path[:0] = [str(ENGINE), str(ROOT/'python'), str(ROOT/'tools'), str(ROOT/'baseline-teacher-20260917')]
GAME = next((Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-207-gate-quartet-b-one-game').glob('pair-*/game-*'))
SEAT = 3
UP = {'Mine': 'TradingStation', 'TradingStation': 'PlanetaryInstitute'}
from gaia_rl import Environment  # noqa: E402
import teacher_patches as tp  # noqa: E402


def kind(s):
    k = s['kind']
    return next(iter(k)) if isinstance(k, dict) else k


def rows():
    result = json.loads((GAME/'result.json').read_text())
    with gzip.open(GAME/'decisions.jsonl.gz', 'rt') as f:
        return Environment(result['seed'], 2000), [json.loads(line) for line in f]


def classify(state):
    player = state['players'][SEAT]
    try:
        snap = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())
    except Exception as e:  # noqa: BLE001
        return f'error {str(e)[:80]}'
    cands = snap['candidates']
    power = {str(s['hex']): tp._structure_power(s) + tp._gray_bonus(state, player, s['hex'])
             for s in tp._fed_buildings(state, player)}
    need = tp._fed_minimum(player)
    blocked = tp._prune_feds(state, player, cands)
    first = not player.get('federated_hexes')
    c = Counter()
    for i, cand in enumerate(cands):
        a = cand['action']
        if a.get('type') != 'FormFederation':
            continue
        c['feds'] += 1
        sats = len(a.get('satellite_hexes') or [])
        if len(a['hexes']) > 5 or sats > (4 if first else 5):
            continue
        c['owner_pass'] += 1
        built = [power.get(str(h), 0) for h in a['hexes'] if power.get(str(h), 0)]
        if state['round'] < 6 and sats >= 4:
            c['F5'] += 1
        elif built and sum(built) - min(built) >= need:
            c['F2'] += 1
        elif i in blocked:
            c['F1'] += 1
        else:
            c['teacher_pass'] += 1
            if AVOID and AVOID not in {str(h) for h in a['hexes']}:
                c['teacher_pass_without_' + AVOID] += 1
    return dict(c)


AVOID = sys.argv[3] if len(sys.argv) > 3 else None  # the R3 step 104 mine (-5,0): count passes that do not use it


if sys.argv[1] == 'legal':
    env, rs = rows()
    for step, row in enumerate(rs):
        if step > 117:
            break
        snap = json.loads(env.snapshot_json())
        st = snap['state']
        if snap.get('player') == SEAT and 'ActionPhase' in str(st['phase']) and st['round'] in (2, 3):
            ups = [c['action'] for c in snap['candidates'] if 'Upgrade' in c['action'].get('type', '')]
            res = st['players'][SEAT]['resources']
            played = snap['candidates'][row['index']]['action']
            print(f"step {step} R{st['round']} ore {res.get('ore')} credits {res.get('credits')} upgrades {len(ups)} "
                  f"{sorted(Counter(str(a.get('to') or a.get('target') or a.get('type')) for a in ups).items())} "
                  f"played {played.get('type')}")
        env.step(row['decision_id'], row['index'])
else:
    target = int(sys.argv[2])
    env, rs = rows()
    for step, row in enumerate(rs):
        if step == target:
            break
        env.step(row['decision_id'], row['index'])
    state = json.loads(env.snapshot_json())['state']
    p = state['players'][SEAT]
    if sys.argv[1] == 'cost':  # TS upgrades legal here: 3-credit price = opponent structure within 2 (ts_cheap)
        def d(a, b):
            (q1, r1), (q2, r2) = (tuple(map(int, str(x).split(','))) for x in (a, b))
            return max(abs(q1-q2), abs(r1-r2), abs(q1+r1-q2-r2))
        opp = [h for h, row in state['board']['hexes'].items()
               for e in row['structures'] if isinstance(e, dict) and e.get('player', e.get('owner')) not in (SEAT, None)]
        snap = json.loads(env.snapshot_json())
        for c in snap['candidates']:
            a = c['action']
            if 'Upgrade' in a.get('type', '') and 'TradingStation' in json.dumps(a):
                h = a.get('coord') or a.get('hex')
                print(h, 'cheap' if any(d(h, o) <= 2 for o in opp) else 'six', json.dumps(a)[:100])
        cheap = [s['hex'] for s in p['structures'] if kind(s) == 'Mine' and any(d(s['hex'], o) <= 2 for o in opp)]
        print('every own mine with the 3-credit price now:', cheap,
              '| ore', p['resources'].get('ore'), 'credits', p['resources'].get('credits'))
        print('opponent structure hexes', len(opp), 'sample row', next((r['structures'] for r in state['board']['hexes'].values() if r['structures']), None))
        sys.exit()
    if sys.argv[1] == 'dump':
        print(p['structures'][0])
        b = state['board']['hexes']
        print(type(b).__name__, list(b.items())[:2] if isinstance(b, dict) else b[:2])
        print(list(state['board']), [k for k in p if 'struct' in k or 'build' in k or 'fed' in k])
        sys.exit()
    fed = {str(h) for h in p.get('federated_hexes') or []}
    print(f"step {target} R{state['round']} as played: {classify(state)}")
    for idx, s in enumerate(p['structures']):
        if kind(s) not in UP or str(s['hex']) in fed:
            continue
        if kind(s) == 'TradingStation' and any(kind(x) == 'PlanetaryInstitute' for x in p['structures']):
            continue
        alt = copy.deepcopy(state)
        alt['players'][SEAT]['structures'][idx]['kind'] = UP[kind(s)]
        hexrow = alt['board']['hexes'][str(s['hex'])]['structures']
        hit = 0
        for e in hexrow:
            if isinstance(e, dict) and 'kind' in e and kind(e) == kind(s):
                e['kind'] = UP[kind(s)]
                hit += 1
        if not hit:
            print('  board row not changed', hexrow)
        print(f"  {kind(s)} {s['hex']} -> {UP[kind(s)]}: {classify(alt)}")
