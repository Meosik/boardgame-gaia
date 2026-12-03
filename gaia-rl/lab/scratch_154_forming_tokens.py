"""154, every Gaia formation played by any seat: tokens in the bowls before / after (user 2026-12-03: keep at least 2-3).
  scratch_154_forming_tokens.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env = Environment(result['seed'], 2000)
bowls = lambda p: sum(p['resources']['power'][k] for k in ('bowl1', 'bowl2', 'bowl3'))
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    a, seat = row['chosen']['action'], row['seat']
    if 'GaiaFormation' in a.get('type', ''):
        snap = json.loads(env.snapshot_json())
        p = snap['state']['players'][seat]
        q = json.loads(env.preview_state_json(snap['decision_id'], row['index']))['players'][seat]
        print(f"row{i} {result['factions'][seat]} R{row['round']} {a['type']} {a.get('coord')} gaia {p['research_tracks']['gaia']} "
              f"bowls {bowls(p)} -> {bowls(q)} | gaia area {p['resources']['power']['gaia_forming']} -> {q['resources']['power']['gaia_forming']}")
    env.step(row['decision_id'], row['index'])
