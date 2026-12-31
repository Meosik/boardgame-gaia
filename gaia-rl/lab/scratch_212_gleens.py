"""E898 (ㄴ) / E899: Gleens #1 legal_not_taken (207 seat 3). With 211's engine build and env:
  scratch_212_gleens.py list               -> every decision where a federation was legal and what was played
  scratch_212_gleens.py prune S1,S2,...    -> per step: which pruning rule removes each federation (F5/F2/F1),
                                              what passes it, and the uncapped <=5-building federations
  scratch_212_gleens.py explain STEP [TOP] -> tools/explain_decision.py on that step (same engine/env)
"""
import gzip
import json
import os
import runpy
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
CAPS = ('GAIA_FEDERATION_SATELLITE_CAP', 'GAIA_FEDERATION_ONE_ROUTE')


def load():
    from gaia_rl import Environment
    result = json.loads((GAME/'result.json').read_text())
    with gzip.open(GAME/'decisions.jsonl.gz', 'rt') as f:
        rows = [json.loads(line) for line in f]
    return Environment, Environment(result['seed'], 2000), rows


def report(Environment, snap):
    """F5 = 4+ satellites in rounds 1-5, F2 = a building can be dropped, F1 = another layout of the same
    buildings + token has fewer satellites (teacher_patches._prune_feds); what passes is then checked
    against the owner limits (satellites 4 first / 5, buildings 5)."""
    import teacher_patches as tp
    state, cands = snap['state'], snap['candidates']
    player = state['players'][SEAT]
    power = {str(s['hex']): tp._structure_power(s) + tp._gray_bonus(state, player, s['hex'])
             for s in tp._fed_buildings(state, player)}
    need = tp._fed_minimum(player)
    blocked = tp._prune_feds(state, player, cands)
    first = not player.get('federated_hexes')
    why = Counter()
    for i, c in enumerate(cands):
        a = c['action']
        if a.get('type') != 'FormFederation':
            continue
        sats = len(a.get('satellite_hexes') or [])
        built = [power.get(str(h), 0) for h in a.get('hexes') or [] if power.get(str(h), 0)]
        if state['round'] < 6 and sats >= 4:
            why['F5'] += 1
        elif built and sum(built) - min(built) >= need:
            why['F2'] += 1
        elif i in blocked:
            why['F1'] += 1
        elif len(a['hexes']) > 5:
            why['pass prune -> owner buildings>5'] += 1
        elif sats > (4 if first else 5):
            why['pass prune -> owner sat cap'] += 1
        else:
            why['PASSES ALL'] += 1
    saved = {k: os.environ.pop(k) for k in CAPS}
    free = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())['candidates']
    os.environ.update(saved)
    b5 = [c['action'] for c in free if c['action'].get('type') == 'FormFederation' and len(c['action']['hexes']) <= 5]
    tokens = sum(player['resources']['power'][k] for k in ('bowl1', 'bowl2', 'bowl3'))
    print(f"R{state['round']} need {need} tokens {tokens} {dict(why)} | uncapped <=5 buildings {len(b5)} "
          f"fewest sats {min((len(a.get('satellite_hexes') or []) for a in b5), default='-')}")


if sys.argv[1] == 'list':
    Environment, env, rows = load()
    for step, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        if snap.get('player') == SEAT and 'ActionPhase' in str(snap['state']['phase']):
            feds = [c['action'] for c in snap['candidates'] if c['action'].get('type') == 'FormFederation']
            if feds:
                chosen = snap['candidates'][row['index']]['action']
                bowls = snap['state']['players'][SEAT]['resources']['power']
                print(f"step {step} R{snap['state']['round']} feds {len(feds)} "
                      f"fewest_sat {min(len(a.get('satellite_hexes', [])) for a in feds)} "
                      f"tokens {bowls['bowl1']}/{bowls['bowl2']}/{bowls['bowl3']} played {chosen.get('type')} "
                      f"{json.dumps({k: v for k, v in chosen.items() if k != 'type'})[:90]}")
        env.step(row['decision_id'], row['index'])
elif sys.argv[1] == 'prune':
    targets = set(int(t) for t in sys.argv[2].split(','))
    Environment, env, rows = load()
    for step, row in enumerate(rows):
        if step > max(targets):
            break
        if step in targets:
            print(f'step {step}: ', end='')
            report(Environment, json.loads(env.snapshot_json()))
        env.step(row['decision_id'], row['index'])
else:
    sys.argv = ['explain_decision.py', str(GAME), '--step', sys.argv[2], '--top', sys.argv[3] if len(sys.argv) > 3 else '8']
    runpy.run_path(str(ROOT/'tools/explain_decision.py'), run_name='__main__')
