"""E902: same faction twice in the gate games - Xenos 208 vs 210, Terrans 208 vs 210.

Replays 208 and 210 with their recorded env; at the first decision of every round (= state after the
previous round's income) and at game end prints, per target seat: total building power (federation
cleared so the facts list every building), federated power, free power (not federated, not next to a
federated hex), power next to a federation but outside it, the federation minimum power, building
counts by kind, federations formed so far and power tokens in the bowls.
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
GAMES = ['lab-208-gate-quartet-c-one-game', 'lab-210-gate-quartet-e-one-game']
FACTIONS = ('Xenos', 'Terrans')


def key(c):
    if isinstance(c, str):
        q, r = map(int, c.split(','))
        return (q, r)
    return (c['q'], c['r'])


def neighbors(c):
    q, r = c
    return {(q+1, r), (q-1, r), (q, r+1), (q, r-1), (q+1, r-1), (q-1, r+1)}


def row(state, seat, formed, label):
    fed = {key(c) for c in state['players'][seat]['federated_hexes']}
    bare = json.loads(json.dumps(state))
    bare['players'][seat]['federated_hexes'] = []
    facts = json.loads(evaluation_facts_json(json.dumps(bare), seat))['federation']
    bp = {key(b['coord']): b['power'] for b in facts['buildings']}
    near = set().union(*[neighbors(c) for c in fed]) if fed else set()
    fedp = sum(v for k, v in bp.items() if k in fed)
    freep = sum(v for k, v in bp.items() if k not in fed and k not in near)
    nearp = sum(v for k, v in bp.items() if k not in fed and k in near)
    kinds = Counter()
    for h in state['board']['hexes'].values():
        for s in h.get('structures') or []:
            if s.get('owner') == seat:
                k = s['kind'] if isinstance(s['kind'], str) else next(iter(s['kind']))
                kinds[k[:3]] += 1
    b = state['players'][seat]['resources']['power']
    return (f"  {label}: total {sum(bp.values())} fed {fedp} free {freep} near {nearp} need {facts['minimum_power']} "
            f"feds {formed} bowls {b['bowl1']}/{b['bowl2']}/{b['bowl3']} {dict(kinds)}")


def main():
    for run in GAMES:
        game = next((RUNS/run).glob('pair-*/game-*'))
        result = json.loads((game/'result.json').read_text())
        seats = [i for i, f in enumerate(result['factions']) if f in FACTIONS]
        env = Environment(result['seed'], 2000)
        with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
            rows = [json.loads(line) for line in f]
        formed, last_round, out = Counter(), None, {s: [] for s in seats}
        for r in rows:
            snap = json.loads(env.snapshot_json())
            state = snap['state']
            if state['round'] != last_round and 'ActionPhase' in str(state['phase']):
                last_round = state['round']
                for s in seats:
                    out[s].append(row(state, s, formed[s], f"R{last_round} start"))
            chosen = snap['candidates'][r['index']]['action']
            if chosen.get('type') == 'FormFederation':
                formed[snap.get('player')] += 1
                if snap.get('player') in seats:
                    out[snap['player']].append(f"    form step R{state['round']} sats {len(chosen.get('satellite_hexes', []))}")
            env.step(r['decision_id'], r['index'])
        state = json.loads(env.snapshot_json())['state']
        for s in seats:
            out[s].append(row(state, s, formed[s], 'end'))
            print(f"{run[4:7]} s{s} {result['factions'][s]}")
            print('\n'.join(out[s]))


if __name__ == '__main__':
    main()
