"""Count federated-building upgrades in lab games (read-only replay of decisions.jsonl.gz).

fed_up rule (owner 2026-12-01 / 12-14, E728): a federated building may only be upgraded
TradingStation -> ResearchLab, at most 2 times per seat per game, and only when no upgrade
outside the federation was available. E926 check for lab 228.

Every chosen action that upgrades a federated hex is listed, with classes:
  non_lab  : not a federated TS->RL (Academy, PI, Mine->TS, ...); always a violation
  over_cap : a federated TS->RL that is the 3rd or later one of that seat in the game
  outside  : a federated TS->RL while some candidate upgraded a non-federated hex
  lab_ok   : a federated TS->RL that is none of the above
A TS->RL can be both over_cap and outside; it is counted once in the TOTAL.

  GAIA_ENGINE_FIXES_2=1 GAIA_RESOURCE_BALANCE=1 GAIA_FEDERATION_SATELLITE_CAP=4,5 GAIA_FEDERATION_ONE_ROUTE=1 \\
  PYTHONPATH=python:tools .venv/bin/python tools/fedup_violations.py <run dir or game dir> [<more>...]
"""
import argparse
import collections
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'python'), str(ROOT/'tools')]

import teacher_patches as tp  # noqa: E402


def game_dirs(paths):
    found = []
    for path in paths:
        path = path.expanduser()
        if (path/'decisions.jsonl.gz').exists():
            found.append(path)
        else:
            found.extend(sorted(p.parent for p in path.rglob('decisions.jsonl.gz')))
    return found


def scan_game(game_dir, rel, stats):
    """Replay one game; print federated upgrades; return the violation count."""
    from gaia_rl import Environment
    result = json.loads((game_dir/'result.json').read_text())
    env = Environment(result['seed'], 2000)
    with gzip.open(game_dir/'decisions.jsonl.gz', 'rt') as f:
        rows = [json.loads(line) for line in f]
    labs = collections.Counter()
    violations = 0
    for step, row in enumerate(rows):
        snapshot = json.loads(env.snapshot_json())
        actor = snapshot['player']
        player = snapshot['state']['players'][actor]
        if not 0 <= row['index'] < len(snapshot['candidates']):
            # Recorded index outside this menu: the replay no longer matches (missing lab env vars?).
            print(f'{rel}: replay diverged at step {step}; game scan stopped')
            break
        action = snapshot['candidates'][row['index']]['action']
        recorded = (row.get('chosen') or {}).get('action')
        if recorded is not None and recorded != action:
            # Same index, different menu (teacher_ab writes chosen = candidates[index], debate 1/1).
            print(f'{rel}: replay diverged at step {step} (recorded move differs); game scan stopped')
            break
        target = tp._fed_up_target(action)
        federated = {str(h) for h in player.get('federated_hexes') or []}
        if target is not None and target[0] in federated:
            classes = []
            if not tp._fed_inside_lab(player, action):
                classes.append('non_lab')
            else:
                labs[actor] += 1
                if labs[actor] > 2:
                    classes.append('over_cap')
                for cand in snapshot['candidates']:
                    other = tp._fed_up_target(cand['action'])
                    if other is not None and other[0] not in federated:
                        classes.append('outside')
                        break
                if not classes:
                    classes.append('lab_ok')
            faction = player['faction']
            row_stats = stats[faction]
            row_stats['fed'] += 1
            for name in classes:
                row_stats[name] += 1
            violations += classes != ['lab_ok']
            text = json.dumps(action, separators=(',', ':'))[:100]
            print(f"{rel} step {step} R{snapshot['state']['round']} s{actor} {faction} {'+'.join(classes)} {text}")
        try:
            env.step(row['decision_id'], row['index'])
        except IndexError:
            print(f'{rel}: replay diverged at step {step}; game scan stopped')
            break
    return violations


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('paths', nargs='+', type=Path, help='run dir(s) or game dir(s)')
    args = parser.parse_args()
    stats = collections.defaultdict(collections.Counter)
    total = 0
    games = list(game_dirs(args.paths))
    if not games:
        print('replay diverged: no game found (0 games) - count invalid')
    for game_dir in games:
        rel = str(game_dir)
        for base in args.paths:
            try:
                rel = str(game_dir.relative_to(base.expanduser())) or game_dir.name
                break
            except ValueError:
                pass
        total += scan_game(game_dir, rel, stats)
    print(f"{'faction':<14}{'fed_up':>7}{'non_lab':>9}{'lab_ok':>8}{'over_cap':>10}{'outside':>9}")
    for faction, c in sorted(stats.items()):
        print(f"{faction:<14}{c['fed']:>7}{c['non_lab']:>9}{c['lab_ok']:>8}{c['over_cap']:>10}{c['outside']:>9}")
    print(f'TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): {total}')


if __name__ == '__main__':
    main()
