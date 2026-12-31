"""E897 (ㄱ) step 1: the 7 long no_candidate windows of 211 (148 decisions).

Replays each game with the env it was recorded with (satellite cap 4,5 + one route), and at every
action-phase decision of a target seat inside its window rebuilds the candidate list from the same
state with both caps off (Environment.from_state_json). Also prints the free-building power total
(buildings not federated and not next to a federated hex - the engine graph's exclusion) and the
power tokens, as a first split before any route proof.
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
ENGINE = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-211-gate-ordinal-chances-engine'  # 211's build
os.environ['GAIA_ENGINE_COPY'] = str(ENGINE)
sys.path[:0] = [str(ENGINE), str(ROOT/'python'), str(ROOT/'tools'), str(ROOT/'baseline-teacher-20260917')]
from gaia_rl import Environment  # noqa: E402
from gaia_rl._native import evaluation_facts_json  # noqa: E402
from federation.teacher import power, minimum  # noqa: E402

RUNS = Path.home()/'projects/gaia-lab/gaia-rl/runs'
TARGETS = {  # run -> {seat: ordinal}
    'lab-207-gate-quartet-b-one-game': {1: 1, 2: 2, 0: 3},
    'lab-209-gate-quartet-d-one-game': {2: 2},
    'lab-208-gate-quartet-c-one-game': {2: 2, 3: 2},
    'lab-210-gate-quartet-e-one-game': {0: 2},
}
REST = {  # E898 (ㅁ): the 10 seats not judged yet (9 short R6 #3 windows + Nevlas #2)
    'lab-206-gate-quartet-a-one-game': {1: 3, 3: 3, 2: 2},
    'lab-208-gate-quartet-c-one-game': {0: 3, 1: 3},
    'lab-209-gate-quartet-d-one-game': {0: 3, 1: 3, 3: 3},
    'lab-210-gate-quartet-e-one-game': {1: 3, 2: 3},
}
if '--rest' in sys.argv:
    TARGETS = REST
CAPS = ('GAIA_FEDERATION_SATELLITE_CAP', 'GAIA_FEDERATION_ONE_ROUTE')


def key(c):
    if isinstance(c, str):
        q, r = map(int, c.split(','))
        return (q, r)
    return (c['q'], c['r'])


def neighbors(c):
    q, r = key(c)
    return {(q+1, r), (q-1, r), (q, r+1), (q, r-1), (q+1, r-1), (q-1, r+1)}


def route_possible(state, free, fed, tokens, need, slack):
    """Superset check: satellites may sit on ANY board hex that holds none of the seat's free or
    federated buildings (wider than the rules allow). Tries every satellite set of size <= tokens and
    asks whether some connected group of free buildings + those satellites reaches `need` power.
    False = no legal federation can exist (rules are stricter than this check)."""
    from itertools import combinations
    if tokens > 3:
        return None
    hexes = [key(h) for h in (state['board']['hexes'].keys() if isinstance(state['board']['hexes'], dict)
                              else [h['coord'] for h in state['board']['hexes']])]
    spots = [h for h in hexes if h not in free and h not in fed]
    # a useful satellite lies within distance (tokens) of some free building
    def dist(a, b):
        return max(abs(a[0]-b[0]), abs(a[1]-b[1]), abs(a[0]+a[1]-b[0]-b[1]))
    spots = [h for h in spots if any(dist(h, b) <= tokens for b in free)]

    def best(sats):
        nodes = set(free) | set(sats)
        seen, top = set(), 0
        for start in free:
            if start in seen:
                continue
            stack, total = [start], 0
            seen.add(start)
            while stack:
                v = stack.pop()
                total += free.get(v, 0)
                for n in neighbors(f'{v[0]},{v[1]}'):
                    if n in nodes and n not in seen:
                        seen.add(n)
                        stack.append(n)
            top = max(top, total)
        return top
    for k in range(0, tokens + 1):
        for sats in combinations(spots, k):
            if best(sats) + slack >= need:   # slack = lost planet mine (upper bound)
                return True
    return False


def uncapped(state):
    saved = {k: os.environ.pop(k) for k in CAPS}
    try:
        snap = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())
    finally:
        os.environ.update(saved)
    feds = [c['action'] for c in snap['candidates'] if c['action'].get('type') == 'FormFederation']
    return feds, snap.get('candidate_generation')


def main():
    total = 0
    summary = defaultdict(Counter)
    for run, seats in TARGETS.items():
        game = next((RUNS/run).glob('pair-*/game-*'))
        result = json.loads((game/'result.json').read_text())
        env = Environment(result['seed'], 2000)
        formed = Counter()
        with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
            rows = [json.loads(line) for line in f]
        for step, row in enumerate(rows):
            snap = json.loads(env.snapshot_json())
            state = snap['state']
            seat = snap.get('player')
            chosen = snap['candidates'][row['index']]['action']
            if 'ActionPhase' in str(state['phase']) and seat in seats and formed[seat] == seats[seat] - 1:
                total += 1
                capped = sum(c['action'].get('type') == 'FormFederation' for c in snap['candidates'])
                feds, diag = uncapped(state)
                p = state['players'][seat]
                facts = json.loads(evaluation_facts_json(json.dumps(state), seat))['federation']
                need = facts['minimum_power']
                fed = {key(c) for c in p['federated_hexes']}
                near = set().union(*[neighbors(c) for c in p['federated_hexes']]) if fed else set()
                free = {key(b['coord']): b['power'] for b in facts['buildings']
                        if key(b['coord']) not in fed and key(b['coord']) not in near}
                # facts power already has the Bescods / Moweyds / PI-AC tile bonuses; add the lost planet mine
                lost = state['board'].get('lost_planet')
                lost_k = key(lost) if lost else None
                slack = int(lost_k in free)
                pw = sum(free.values()) + slack
                supply = state['research_board']['federation_tokens']
                bowls = p['resources']['power']
                tokens = bowls['bowl1'] + bowls['bowl2'] + bowls['bowl3']
                tag = (f"{run[4:7]} s{seat} {result['factions'][seat]} #{seats[seat]}")
                if feds:
                    cls = 'uncapped>0'
                elif pw < need:
                    cls = 'power<min'
                else:
                    ok = route_possible(state, free, fed, tokens, need, slack)
                    cls = {False: 'route_impossible', True: 'route_found', None: 'undecided'}[ok]
                minimum_p = need
                summary[tag][cls] += 1
                if capped:
                    summary[tag]['CAPPED>0(replay?)'] += 1
                diag_s = json.dumps(diag)[:120] if diag and 'Limit' in json.dumps(diag) else ''
                if cls != 'power<min' or diag_s:
                    fewest = min((len(a.get('satellite_hexes', [])) for a in feds), default='-')
                    # debate 1/1: owner_bans FED_BUILDINGS_MAX 5 (E773) still applies when the cap is lifted
                    b5 = [a for a in feds if len(a.get('hexes') or []) <= 5]
                    fewest5 = min((len(a.get('satellite_hexes', [])) for a in b5), default='-')
                    sat7 = sum(len(a.get('satellite_hexes', [])) <= (6 if seats[seat] == 1 else 7) for a in b5)
                    fewest = f"{fewest} | bld<=5 {len(b5)} fewest {fewest5} within 6/7 {sat7}"
                    print(f"{tag} step {step} R{state['round']} uncapped {len(feds)} fewest_sat {fewest} "
                          f"{cls} free_power {pw}/{minimum_p} tokens {tokens} free_bld {len(free)} supply {len(supply)} {diag_s}")
            if chosen.get('type') == 'FormFederation' and seat is not None:
                formed[seat] += 1
            env.step(row['decision_id'], row['index'])
    print(f'\ntotal decisions {total}')
    for tag, c in summary.items():
        print(tag, dict(c))


if __name__ == '__main__':
    main()
