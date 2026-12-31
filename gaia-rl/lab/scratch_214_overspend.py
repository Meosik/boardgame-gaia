"""E901: the 15 power-short seats of E899 - build shortage vs overspend on earlier federations.

Replays the five gate games (206-210) with their recorded env. For every FormFederation of a target
seat: building power absorbed by the chosen federation, and the cheapest legal alternative at that
same decision (all FormFederation candidates the teacher saw, power = facts building power on the
candidate's hexes). At game end: total building power, federated building power, later-added power
(federated now - absorbed at formations), free power (not federated, not next to a federated hex).
"""
import gzip
import json
import os
import sys
from collections import defaultdict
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
TARGETS = {  # E899 power-short seats (Baltak 207 s1, Terran 210 s0, Gleens 207 s3 excluded)
    'lab-206-gate-quartet-a-one-game': [1, 2, 3],
    'lab-207-gate-quartet-b-one-game': [0, 2],
    'lab-208-gate-quartet-c-one-game': [0, 1, 2, 3],
    'lab-209-gate-quartet-d-one-game': [0, 1, 2, 3],
    'lab-210-gate-quartet-e-one-game': [1, 2],
}


def key(c):
    if isinstance(c, str):
        q, r = map(int, c.split(','))
        return (q, r)
    return (c['q'], c['r'])


def neighbors(c):
    q, r = c
    return {(q+1, r), (q-1, r), (q, r+1), (q, r-1), (q+1, r-1), (q-1, r+1)}


def bpower(state, seat):
    facts = json.loads(evaluation_facts_json(json.dumps(state), seat))['federation']
    return {key(b['coord']): b['power'] for b in facts['buildings']}, facts['minimum_power']


def fed_power(action, bp):
    return sum(bp.get(key(h), 0) for h in action.get('hexes') or [])


def main():
    for run, seats in TARGETS.items():
        game = next((RUNS/run).glob('pair-*/game-*'))
        result = json.loads((game/'result.json').read_text())
        env = Environment(result['seed'], 2000)
        forms = defaultdict(list)
        coords = defaultdict(set)  # debate 1/1: building coords absorbed at formation
        at_form = defaultdict(dict)  # coord -> power when its federation formed
        with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
            rows = [json.loads(line) for line in f]
        for step, row in enumerate(rows):
            snap = json.loads(env.snapshot_json())
            seat = snap.get('player')
            chosen = snap['candidates'][row['index']]['action']
            if chosen.get('type') == 'FormFederation' and seat in seats:
                state = snap['state']
                bp, need = bpower(state, seat)
                alts = [fed_power(c['action'], bp) for c in snap['candidates']
                        if c['action'].get('type') == 'FormFederation']
                forms[seat].append((step, state['round'], fed_power(chosen, bp), min(alts), len(alts), need,
                                    len(chosen.get('satellite_hexes', []))))
                coords[seat] |= {key(h) for h in chosen.get('hexes') or [] if key(h) in bp}
                at_form[seat].update({key(h): bp[key(h)] for h in chosen.get('hexes') or [] if key(h) in bp})
            env.step(row['decision_id'], row['index'])
        state = json.loads(env.snapshot_json())['state']
        for seat in seats:
            fed = {key(c) for c in state['players'][seat]['federated_hexes']}
            # facts skip federated buildings: clear the seat's federation to see every building's power
            bare = json.loads(json.dumps(state))
            bare['players'][seat]['federated_hexes'] = []
            bp, need = bpower(bare, seat)
            near = set().union(*[neighbors(c) for c in fed]) if fed else set()
            fedp = sum(v for k, v in bp.items() if k in fed)
            freep = sum(v for k, v in bp.items() if k not in fed and k not in near)
            nearp = sum(v for k, v in bp.items() if k not in fed and k in near)
            absorbed = sum(f[2] for f in forms[seat])
            over = sum(f[2] - f[3] for f in forms[seat])
            # debate 1/1: split later-added coords from upgrades/bonuses on formation coords
            joined = sum(v for k, v in bp.items() if k in fed and k not in coords[seat])
            grown = sum(v for k, v in bp.items() if k in coords[seat]) - absorbed
            print(f"    split: joined_after {joined} (coords {sorted(k for k in bp if k in fed and k not in coords[seat])}) "
                  f"growth_on_formation_coords {grown}")
            hexes = state['board']['hexes']
            for k, v in at_form[seat].items():
                if bp.get(k, 0) != v:
                    st = hexes.get(f'{k[0]},{k[1]}', {}).get('structures')
                    print(f"      grew {k}: {v} -> {bp.get(k)} now {str(st)[:90]}")
            print(f"{run[4:7]} s{seat} {result['factions'][seat]}: total {sum(bp.values())} fed {fedp} "
                  f"(absorbed {absorbed}, later {fedp - absorbed}) free {freep} near_unfed {nearp} need {need} "
                  f"overspend_sum {over} free+over {freep + over}")
            for f in forms[seat]:
                print(f"    step {f[0]} R{f[1]} took {f[2]} cheapest {f[3]} of {f[4]} cands need {f[5]} sats {f[6]}")


if __name__ == '__main__':
    main()
