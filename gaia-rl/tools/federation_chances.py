"""How often a seat could form a federation and what it played instead, per round.

User 2026-10-19 "교사가 아직도 연방을 3개도 못만든다고?": replays each game with snapshots and, at every
action-phase decision, checks whether a FormFederation candidate was legal. Counts per faction and
round: decisions with a legal federation, federations formed, and the move types played instead.

  .venv/bin/python tools/federation_chances.py ~/projects/gaia-lab/gaia-rl/runs/lab-084-ships-vs-byfaction-full
"""
import argparse
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'python'), str(ROOT/'tools')]


STATUSES = ('formed', 'legal_not_taken', 'no_candidate', 'unreached')


def classify_ordinals(events, max_ordinal=3):
    """events: the seat's (round, legal, played_federation) per action-phase decision, in order.
    Returns one dict per federation ordinal 1..max_ordinal (the ordinal a decision would form is
    the count of federations already formed + 1)."""
    out = [{'status': None, 'first_legal_round': None, 'legal_decisions': 0, 'decisions': 0,
            'formed_round': None, 'rounds': set()} for _ in range(max_ordinal)]
    k = 0
    for rnd, legal, played in events:
        if k >= max_ordinal:
            break
        o = out[k]
        o['decisions'] += 1
        o['rounds'].add(rnd)
        if legal:
            o['legal_decisions'] += 1
            if o['first_legal_round'] is None:
                o['first_legal_round'] = rnd
        if played:
            o['formed_round'] = rnd
            k += 1
    for i, o in enumerate(out):
        o['rounds'] = sorted(o['rounds'])
        if o['formed_round'] is not None:
            o['status'] = 'formed'
        elif i > 0 and out[i-1]['formed_round'] is None:
            o['status'] = 'unreached'
        elif o['legal_decisions'] > 0:
            o['status'] = 'legal_not_taken'
        else:
            o['status'] = 'no_candidate'
    return out


def replay_mismatch(snapshot, row):
    """None when the replayed snapshot matches the recorded decision row, else a message naming the
    field that differs (decision_id is only a counter, so a changed candidate list could pass)."""
    cands = snapshot['candidates']
    if 'seat' in row and snapshot.get('player') != row['seat']:
        return f"seat differs: replay {snapshot.get('player')!r} vs recorded {row['seat']!r}"
    if 'candidates' in row and len(cands) != row['candidates']:
        return f"candidate count differs: replay {len(cands)} vs recorded {row['candidates']}"
    if 'chosen' in row:
        if not 0 <= row['index'] < len(cands):
            return f"index {row['index']} out of range for {len(cands)} replayed candidates"
        if cands[row['index']] != row['chosen']:
            return f"chosen differs: replay {cands[row['index']]!r} vs recorded {row['chosen']!r}"
    return None


def describe_ordinal(i, o):
    head = f'#{i+1} {o["status"]}'
    first = f'R{o["first_legal_round"]}' if o['first_legal_round'] is not None else '-'
    counts = f'{o["legal_decisions"]}/{o["decisions"]}'
    if o['status'] == 'formed':
        return f'{head} R{o["formed_round"]} (first legal {first}, legal {counts})'
    if o['status'] == 'legal_not_taken':
        return f'{head} (first legal {first}, legal {counts})'
    if o['status'] == 'no_candidate':
        rounds = o['rounds']
        span = 'no decisions' if not rounds else (f'R{rounds[0]}' if rounds[0] == rounds[-1]
                                                  else f'R{rounds[0]}-R{rounds[-1]}')
        return f'{head} ({counts}, {span})'
    return head


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('run_dir', type=Path, nargs='+')
    parser.add_argument('--by-ordinal', action='store_true', help='per seat-game and per faction: for the 1st, '
                        '2nd, 3rd federation, was it formed / legal but not taken / never legal / not reached')
    parser.add_argument('--list', metavar='TYPE', help='also print each decision that played TYPE while a '
                        'federation was legal (game, 0-based step, round, seat, faction)')
    parser.add_argument('--by-arm', action='store_true', help='count each faction per A/B arm (089: the mixed '
                        'table could not show whether the B arm formed more)')
    args = parser.parse_args()
    from gaia_rl import Environment
    chances = Counter()        # (faction, round) -> decisions with a legal federation
    formed = Counter()         # (faction, round) -> federations formed
    seats = Counter()          # faction -> seat-games
    first_chance = defaultdict(list)   # faction -> round of the seat's first legal federation
    instead = defaultdict(Counter)     # faction -> move types played while a federation was legal
    cheapest = defaultdict(list)       # faction -> fewest satellites among the legal federations, per decision
    used = defaultdict(list)           # faction -> (satellites, buildings, fewest legal) of each formed one
    ordinal_lines = []
    ordinal_table = defaultdict(lambda: [Counter() for _ in range(3)])   # faction -> per ordinal status counts
    game_dirs = []
    for run_dir in args.run_dir:
        run_dir = run_dir.expanduser()
        game_dirs += [(run_dir, g) for g in sorted(run_dir.glob('pair-*/game-*'))]
    for run_dir, game_dir in game_dirs:
        result = json.loads((game_dir/'result.json').read_text())
        if not result.get('complete'):
            continue
        env = Environment(result['seed'], 2000)
        seen = {}
        events = defaultdict(list)

        def label(seat):
            faction = result['factions'][seat]
            if not args.by_arm:
                return faction
            return f"{faction} {'A' if seat in result['a_seats'] else 'B'}"
        for seat in range(len(result['factions'])):
            seats[label(seat)] += 1
        with gzip.open(game_dir/'decisions.jsonl.gz', 'rt') as f:
            rows = [json.loads(line) for line in f]
        for step, row in enumerate(rows):
            snapshot = json.loads(env.snapshot_json())
            state = snapshot['state']
            problem = replay_mismatch(snapshot, row)
            if problem:
                raise SystemExit(f'replay mismatch in {game_dir} step {step}: {problem}')
            if 'ActionPhase' in str(state['phase']) and snapshot.get('player') is not None:
                seat = snapshot['player']
                faction = label(seat)
                feds = [c['action'] for c in snapshot['candidates'] if c['action'].get('type') == 'FormFederation']
                legal = bool(feds)
                chosen = snapshot['candidates'][row['index']]['action']
                played = chosen.get('type')
                events[seat].append((state['round'], legal, played == 'FormFederation'))
                if legal:
                    cheapest[faction].append(min(len(a.get('satellite_hexes', [])) for a in feds))
                if played == 'FormFederation':
                    used[faction].append((len(chosen.get('satellite_hexes', [])), len(chosen.get('hexes', [])),
                                          min(len(a.get('satellite_hexes', [])) for a in feds)))
                if legal:
                    chances[(faction, state['round'])] += 1
                    if seat not in seen:
                        seen[seat] = state['round']
                        first_chance[faction].append(state['round'])
                    if played != 'FormFederation':
                        instead[faction][played] += 1
                    if played == args.list:
                        arm = 'A' if seat in result['a_seats'] else 'B'
                        shown = game_dir.relative_to(run_dir) if len(args.run_dir) == 1 \
                            else Path(run_dir.name)/game_dir.relative_to(run_dir)
                        print(f"{shown} step {step} R{state['round']} "
                              f"seat {seat} {faction} ({arm})")
                if played == 'FormFederation':
                    formed[(faction, state['round'])] += 1
            env.step(row['decision_id'], row['index'])
        for seat in range(len(result['factions'])):
            if seat not in seen:
                first_chance[label(seat)].append(None)
            classes = classify_ordinals(events[seat])
            for i, o in enumerate(classes):
                ordinal_table[label(seat)][i][o['status']] += 1
            ordinal_lines.append(f"{run_dir.name}/{game_dir.relative_to(run_dir)} seat {seat} {label(seat)}: "
                                 + ', '.join(describe_ordinal(i, o) for i, o in enumerate(classes)))
    print('per seat-game: decisions with a legal federation / federations formed, by round')
    print(f"{'':14s}" + ''.join(f'{"R"+str(r):>11}' for r in range(1, 7)) + f"{'never legal':>13}")
    for faction in sorted(seats):
        n = seats[faction]
        cells = ''.join(f'{chances[(faction, r)]/n:>6.1f}/{formed[(faction, r)]/n:<4.1f}' for r in range(1, 7))
        never = sum(r is None for r in first_chance[faction])
        print(f'{faction:14s}{cells}{never:>8}/{n}')
    print('\nsatellites: formed federations (mean satellites / buildings / fewest legal at that decision), '
          'and the fewest-satellite legal federation at every decision with one')
    for faction in sorted(seats):
        formed_rows = used[faction]
        mean = (lambda i: sum(r[i] for r in formed_rows)/len(formed_rows)) if formed_rows else (lambda i: float('nan'))
        dist = Counter(cheapest[faction])
        print(f'{faction:14s}formed {len(formed_rows):>3}: sat {mean(0):.1f} / bld {mean(1):.1f} / fewest {mean(2):.1f}'
              f'   fewest legal: ' + ', '.join(f'{k} sat x{v}' for k, v in sorted(dist.items())))
    print('\nmoves played while a federation was legal (top 6)')
    for faction in sorted(instead):
        print(f'{faction:14s}' + ', '.join(f'{k} {v}' for k, v in instead[faction].most_common(6)))
    if args.by_ordinal:
        print('\nby federation ordinal, per seat-game')
        for line in ordinal_lines:
            print(line)
        print('\nby federation ordinal, per faction (formed / legal_not_taken / no_candidate / unreached)')
        for faction in sorted(ordinal_table):
            cells = '   '.join(f'#{i+1} ' + '/'.join(str(ordinal_table[faction][i][s]) for s in STATUSES)
                               for i in range(3))
            print(f'{faction:14s}{cells}')


if __name__ == '__main__':
    main()
