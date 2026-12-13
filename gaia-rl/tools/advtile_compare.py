"""Do other advanced tech tiles enter the search comparisons when BalTaks takes an advanced tile?

  GAIA_ENGINE_FIXES_2=1 PYTHONPATH=python:baseline-teacher-20260917:tools .venv/bin/python tools/advtile_compare.py \\
      runs/<lab>/pair-000/game-0-A0123 --arm A --out runs/<lab>/metrics.json

Run with cwd = gaia-rl. Replays the game, finds the BalTaks decisions with an advanced-tile candidate,
runs explain_ab_decisions.py on all of them once, and counts per step the completed comparisons
(lines "  <goal> first=[i] <action> {extra}" under "-- comparisons") that start with an advanced tile.
Only decisions whose legal candidates offer 2+ distinct advanced tiles are eligible; the verdict's denominator is that count.
"""
import argparse
import gzip
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT/'tools'
TRACK_ORDER = ('Terraforming', 'Navigation', 'ArtificialIntelligence', 'GaiaProject', 'Economy', 'Science')
ADVANCED_KINDS = ('Advanced', 'LostFleetAdvanced')


def advanced_tile_id(state, action):
    """Tile id an Advanced / LostFleetAdvanced choice takes (as teacher_patches._bad_advanced reads it), else None."""
    choice = action.get('tech_tile_choice') if isinstance(action, dict) else None
    kind = choice.get('kind') if isinstance(choice, dict) else None
    if kind not in ADVANCED_KINDS:
        return None
    research = state.get('research_board') or {}
    if kind == 'LostFleetAdvanced':
        tile = research.get('lost_fleet_advanced_tech_tile')
        if isinstance(tile, dict) and len(tile) == 1:
            tile = next(iter(tile.values()))
        return tile if tile is not None else 'LostFleetAdvanced'
    track = choice.get('track')
    board = research.get('advanced_tech_tiles') or []
    if track not in TRACK_ORDER or len(board) <= TRACK_ORDER.index(track):
        return f'{track}?'
    return board[TRACK_ORDER.index(track)]


def advanced_candidates(state, candidates):
    """{candidate index: tile id} of the candidates taking an advanced tile."""
    out = {}
    for i, c in enumerate(candidates):
        tile = advanced_tile_id(state, c['action'])
        if tile is not None:
            out[i] = tile
    return out


def step_record(step, state, candidates, chosen_index):
    adv = advanced_candidates(state, candidates)
    if not adv:
        return None
    return {'step': step, 'round': state['round'],
            'chosen_tech_tile_choice': candidates[chosen_index]['action'].get('tech_tile_choice'),
            'chosen_tile': adv.get(chosen_index),
            'advanced_candidates': len(adv),
            'advanced_candidate_tiles': sorted({str(t) for t in adv.values()}),
            'advanced_by_index': {str(i): t for i, t in adv.items()}}


COMPARISON = re.compile(r'^\s+(?P<goal>\S.*?) first=\[(?P<first>\d+)\] ')
STEP_HEAD = re.compile(r'^=== step (?P<step>\d+) ')


def parse_explain(text):
    """{step: [{'goal', 'first', 'complete'}]} from explain_ab_decisions stdout. Plans in the audit are the completed
    comparisons; a line is dropped only when its extra dict says "complete": false."""
    out, step, in_cmp = {}, None, False
    for line in text.splitlines():
        m = STEP_HEAD.match(line)
        if m:
            step, in_cmp = int(m['step']), False
            out[step] = []
        elif line.startswith('-- '):
            in_cmp = line.startswith('-- comparisons')
        elif in_cmp and step is not None and (m := COMPARISON.match(line)):
            if '"complete": false' in line:
                continue
            out[step].append({'goal': m['goal'], 'first': int(m['first'])})
    return out


def summarize(steps, parsed):
    """Fills each step record with comparison counts and returns the summary dict."""
    two_plus = eligible_count = 0
    completed = []
    for rec in steps:
        rec['eligible'] = len(rec['advanced_candidate_tiles']) >= 2
        eligible_count += rec['eligible']
        adv = {int(i): t for i, t in rec['advanced_by_index'].items()}
        comps = parsed.get(rec['step'], [])
        adv_comps = [c for c in comps if c['first'] in adv]
        tiles = sorted({str(adv[c['first']]) for c in adv_comps})
        rec['comparisons_completed'] = len(comps)
        rec['comparisons_advanced_first'] = len(adv_comps)
        rec['advanced_tiles_compared'] = tiles
        two_plus += rec['eligible'] and len(tiles) >= 2
        completed.append(len(comps))
    verdict = 'hold' if eligible_count == 0 else 'compared' if two_plus*2 > eligible_count else 'not_compared'
    return {'decisions': len(steps), 'eligible_decisions': eligible_count,
            'decisions_with_2plus_advanced_compared': two_plus,
            'comparisons_completed_per_decision': completed, 'verdict': verdict}


def find_steps(game_dir):
    """Replays the game; returns (BalTaks decisions with an advanced candidate, result)."""
    from gaia_rl import Environment
    result = json.loads((game_dir/'result.json').read_text())
    env = Environment(result['seed'], 2000)
    with gzip.open(game_dir/'decisions.jsonl.gz', 'rt') as f:
        rows = [json.loads(line) for line in f]
    steps = []
    for step, row in enumerate(rows):
        snapshot = json.loads(env.snapshot_json())
        state = snapshot['state']
        if state['players'][snapshot['player']]['faction'] == 'BalTaks':
            rec = step_record(step, state, snapshot['candidates'], row['index'])
            if rec:
                steps.append(rec)
        env.step(row['decision_id'], row['index'])
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('game_dir', type=Path)
    parser.add_argument('--arm', choices='AB', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
    sys.path[:0] = [str(ROOT/'python'), str(TOOLS)]
    game_dir = args.game_dir.expanduser().resolve()
    steps = find_steps(game_dir)
    text = ''
    if steps:
        proc = subprocess.run([sys.executable, str(TOOLS/'explain_ab_decisions.py'), str(game_dir), '--arm', args.arm,
                               '--steps', *[str(r['step']) for r in steps], '--top', '3'],
                              cwd=ROOT, env=os.environ.copy(), capture_output=True, text=True)
        text = proc.stdout
        if proc.returncode:
            print(proc.stderr[-2000:], file=sys.stderr)
            raise SystemExit(f'explain_ab_decisions failed ({proc.returncode})')
    summary = summarize(steps, parse_explain(text))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({'steps': steps, 'explain_text': text, 'summary': summary},
                                   ensure_ascii=False, indent=1))
    print(f"BalTaks advanced-tile decisions: {summary['decisions']}; "
          f"eligible (2+ distinct advanced tiles legal): {summary['eligible_decisions']}; "
          f"with 2+ advanced tiles compared: {summary['decisions_with_2plus_advanced_compared']}; "
          f"verdict: {summary['verdict']}; "
          f"completed comparisons per decision: {summary['comparisons_completed_per_decision']}")


if __name__ == '__main__':
    main()
