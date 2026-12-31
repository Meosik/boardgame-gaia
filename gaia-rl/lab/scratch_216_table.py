"""E903: all 20 gate seats (206-210) - early building power vs first federation round and final count.

Per seat: at the start of R2, R3, R4 (first action-phase decision of the round) the total building
power (federation cleared so the facts list every building) and mine / building counts; first
FormFederation round and final FormFederation count (decision log). Code debate memo: R2 start =
state after R1, before any seat's first federation in this sample except R1 formers.
"""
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
from gaia_rl import Environment  # noqa: E402
from gaia_rl._native import evaluation_facts_json  # noqa: E402

RUNS = Path.home()/'projects/gaia-lab/gaia-rl/runs'
GAMES = ['lab-206-gate-quartet-a-one-game', 'lab-207-gate-quartet-b-one-game', 'lab-208-gate-quartet-c-one-game',
         'lab-209-gate-quartet-d-one-game', 'lab-210-gate-quartet-e-one-game']


def power_and_counts(state, seat):
    bare = json.loads(json.dumps(state))
    bare['players'][seat]['federated_hexes'] = []
    facts = json.loads(evaluation_facts_json(json.dumps(bare), seat))['federation']
    mines = blds = 0
    for h in state['board']['hexes'].values():
        for s in h.get('structures') or []:
            if s.get('owner') == seat:
                blds += 1
                mines += s['kind'] == 'Mine'
    return sum(b['power'] for b in facts['buildings']), mines, blds


def main():
    print('game seat faction | R2 pw/mine/bld | R3 pw/mine/bld | R4 pw/mine/bld | first_fed | feds')
    for run in GAMES:
        game = next((RUNS/run).glob('pair-*/game-*'))
        result = json.loads((game/'result.json').read_text())
        n = len(result['factions'])
        env = Environment(result['seed'], 2000)
        with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
            rows = [json.loads(line) for line in f]
        snapsr, first, feds, seen = {}, {}, Counter(), set()
        for r in rows:
            snap = json.loads(env.snapshot_json())
            state = snap['state']
            rd = state['round']
            if rd in (2, 3, 4) and rd not in seen and 'ActionPhase' in str(state['phase']):
                seen.add(rd)
                snapsr[rd] = [power_and_counts(state, s) for s in range(n)]
            chosen = snap['candidates'][r['index']]['action']
            if chosen.get('type') == 'FormFederation':
                p = snap.get('player')
                feds[p] += 1
                first.setdefault(p, rd)
            env.step(r['decision_id'], r['index'])
        for s in range(n):
            cells = ' | '.join('/'.join(map(str, snapsr[rd][s])) for rd in (2, 3, 4))
            print(f"{run[4:7]} s{s} {result['factions'][s]} | {cells} | R{first.get(s, '-')} | {feds[s]}")


if __name__ == '__main__':
    main()
