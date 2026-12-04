"""E559: every federation of recorded games: satellites, tokens in the bowls before and after, ore held, and the fewest satellites of any federation legal at
that moment; then the seat's ship entries after its first federation with the bowls and the ore at that moment (floor 2: would one ore have kept it?).
Replay of the logs, read only.  Run with scratch_162_run.py (engine copy).   scratch_fed_cost.py <run dir> [...]"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

FLOOR = 2


def bowls(p):
    w = p['resources']['power']
    return w['bowl1']+w['bowl2']+w['bowl3']+(w.get('brainstone') in ('Area1', 'Area2', 'Area3'))


count = Counter()
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        result = json.loads(file.read_text())
        env, formed = Environment(result['seed'], 2000), Counter()
        for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
            row, s = json.loads(line), json.loads(env.snapshot_json())
            seat, rnd, a = s['player'], s['state']['round'], s['candidates'][row['index']]['action']
            p, who = s['state']['players'][seat], result['factions'][seat]
            env.step(row['decision_id'], row['index'])
            q = json.loads(env.snapshot_json())['state']['players'][seat]
            if a['type'] == 'FormFederation':
                formed[seat] += 1
                used = len(a['satellite_hexes'])
                least = min(len(c['action']['satellite_hexes']) for c in s['candidates'] if c['action']['type'] == 'FormFederation')
                nth = 'first' if formed[seat] == 1 else 'later'
                count[nth, 'satellites', used] += 1
                count[nth, 'a cheaper one was legal'] += least < used
                if rnd < 6:
                    count[nth, 'R1-5, bowls below the floor after it'] += bowls(q) < FLOOR
                print(f"{run.name[4:7]} row{i} R{rnd} {who} #{formed[seat]} satellites {used} (least legal {least}) bowls {bowls(p)} -> {bowls(q)} ore {p['resources']['ore']}")
            elif 1 <= rnd <= 5 and bowls(q) < min(FLOOR, bowls(p)) and a['type'] != 'Pass':
                kind = a.get('kind') or a['type']
                ore = p['resources']['ore'] >= FLOOR-bowls(q)
                count['below the floor', kind, 'ore to fill' if ore else 'no ore'] += 1
                print(f"   {run.name[4:7]} row{i} R{rnd} {who} {kind} bowls {bowls(p)} -> {bowls(q)} ore {p['resources']['ore']}")
for k, v in sorted(count.items(), key=str):
    print(k, v)
