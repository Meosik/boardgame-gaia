"""E904: R1-R3 chosen actions by kind for the 20 gate seats (206-210).

Per seat and round 1-3: counts of chosen action types in the action phase, pass order within the round
and resources left when passing (ore / credits / knowledge / QIC / bowl-3 tokens). Also cumulative mine
builds (BuildMine-like actions) before the seat's first FormFederation (code memo 2: mines held drop
when upgraded). `--types` prints every action type seen, to map names.
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1',
                  GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-211-gate-ordinal-chances-engine'
os.environ['GAIA_ENGINE_COPY'] = str(ENGINE)
sys.path[:0] = [str(ENGINE), str(ROOT/'python'), str(ROOT/'tools'), str(ROOT/'baseline-teacher-20260917')]
from gaia_rl import Environment  # noqa: E402

RUNS = Path.home()/'projects/gaia-lab/gaia-rl/runs'
GAMES = ['lab-206-gate-quartet-a-one-game', 'lab-207-gate-quartet-b-one-game', 'lab-208-gate-quartet-c-one-game',
         'lab-209-gate-quartet-d-one-game', 'lab-210-gate-quartet-e-one-game']
SHORT = {'BuildMine': 'M', 'Upgrade': 'U', 'AdvanceResearch': 'R', 'PowerAction': 'P', 'Pass': 'X',
         'FormFederation': 'F', 'QicAction': 'Q', 'SpecialAction': 'S'}


def main():
    types = Counter()
    for run in GAMES:
        game = next((RUNS/run).glob('pair-*/game-*'))
        result = json.loads((game/'result.json').read_text())
        n = len(result['factions'])
        env = Environment(result['seed'], 2000)
        with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
            rows = [json.loads(line) for line in f]
        acts = defaultdict(Counter)          # (seat, round) -> type counts
        passes = {}                          # (seat, round) -> text
        order = Counter()
        mines_before, fed_seen = Counter(), set()
        for r in rows:
            snap = json.loads(env.snapshot_json())
            state = snap['state']
            seat, rd = snap.get('player'), state['round']
            a = snap['candidates'][r['index']]['action']
            t = a.get('type', '?')
            if 'ActionPhase' in str(state['phase']) and seat is not None:
                types[t] += 1
                if rd <= 3:
                    acts[(seat, rd)][t] += 1
                if t == 'Pass' and rd <= 3:
                    order[rd] += 1
                    res = state['players'][seat]['resources']
                    passes[(seat, rd)] = (f"p{order[rd]} o{res.get('ore')} c{res.get('credits')} "
                                          f"k{res.get('knowledge')} q{res.get('qic')} b3:{res['power']['bowl3']}")
                if t == 'FormFederation':
                    fed_seen.add(seat)
                if ('Mine' in t or 'Build' in t) and seat not in fed_seen:   # Build / *RangeBuild / *Mine
                    mines_before[seat] += 1
            env.step(r['decision_id'], r['index'])
        for s in range(n):
            cells = []
            for rd in (1, 2, 3):
                c = acts[(s, rd)]
                cells.append(' '.join(f"{SHORT.get(k, k)}{v}" for k, v in sorted(c.items())) + f" [{passes.get((s, rd), '-')}]")
            tot = sum((acts[(s, rd)] for rd in (1, 2, 3)), Counter())
            newb = sum(v for k, v in tot.items() if 'Mine' in k or 'Build' in k or k in
                       ('RebellionFreeTradingStation', 'TwilightFreeResearchLab', 'IvitsPlaceSpaceStation'))
            print(f"{run[4:7]} s{s} {result['factions'][s]} mines_before_first_fed {mines_before[s]} | R1-3 "
                  f"mine-builds {sum(v for k, v in tot.items() if 'Mine' in k or 'Build' in k)} "
                  f"upgrades {tot['Upgrade']} free-buildings {newb - sum(v for k, v in tot.items() if 'Mine' in k or 'Build' in k)} "
                  f"research {tot['ResearchAdvance']} power {tot['PowerAction']} turns {sum(tot.values()) - tot['FreeAction']}")
            if '--summary' in sys.argv:
                continue
            for rd, cell in zip((1, 2, 3), cells):
                print(f"    R{rd}: {cell}")
    if '--types' in sys.argv:
        print(dict(types))


if __name__ == '__main__':
    main()
