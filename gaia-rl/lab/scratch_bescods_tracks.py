"""Bescods: how far the tracks go per round (user 2026-12-04 「매드 안드로이드가 한번에 트랙을 2개씩 올리는지」, B13-S02: the ability
before any other advance, so that both go up the same track).  Engine replay of recorded games, read only.
Per round: every track level gained in order (* = by the ability), the rounds with two or more levels, with two on the same track.
  scratch_bescods_tracks.py <run dir> [...]
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]


def main():
    from gaia_rl import Environment
    total = Counter()
    for run in map(Path, sys.argv[1:]):
        for file in sorted(run.glob('**/result.json')):
            game, result = file.parent, json.loads(file.read_text())
            if 'Bescods' not in str(result.get('factions')) or not (game/'decisions.jsonl.gz').exists():
                continue
            env, rounds, before = Environment(result['seed'], 2000), {}, None
            try:
                for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
                    row, s = json.loads(line), json.loads(env.snapshot_json())
                    seat = next((i for i, p in enumerate(s['state']['players']) if p['faction'] == 'Bescods'), None)
                    action = s['candidates'][row['index']]['action']
                    env.step(row['decision_id'], row['index'])
                    if seat is None:
                        continue
                    old = s['state']['players'][seat]['research_tracks']
                    new = json.loads(env.snapshot_json())['state']['players'][seat]['research_tracks']
                    for track in new:
                        for level in range(old[track]+1, new[track]+1):
                            rounds.setdefault(s['state']['round'], []).append(
                                (track, level, s['player'] == seat and action['type'] == 'BescodsLowestResearchAdvance'))
                assert env.is_terminal(), 'not terminal'
            except Exception as error:
                print('no replay', run.name, game.parent.name, str(error)[:80])
                continue
            print(run.name[4:7], game.parent.name, result['seed'])
            for r in range(1, 7):
                ups = rounds.get(r, [])
                same = Counter(t for t, _, _ in ups)
                ability = [i for i, u in enumerate(ups) if u[2]]
                total['rounds'] += 1
                total['ability used'] += bool(ability)
                total['ability first'] += bool(ability) and ability[0] == 0
                total['two or more levels'] += len(ups) >= 2
                total['two on the same track'] += any(n >= 2 for n in same.values())
                total['ability, then the same track again'] += bool(ability) and any(u[0] == ups[ability[0]][0] for u in ups[ability[0]+1:])
                total['levels'] += len(ups)
                print(f'  R{r}', ' '.join(f"{t[:4]}{l}{'*' if a else ''}" for t, l, a in ups) or '-')
    print(dict(total))


main()
