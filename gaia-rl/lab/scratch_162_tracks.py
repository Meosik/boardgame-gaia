"""162: research levels, tokens and stock of the four seats at every round start and at the end.  Run with scratch_162_run.py.   scratch_162_tracks.py <game dir>"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

game = Path(sys.argv[1])
env, rnd = Environment(json.loads((game/'result.json').read_text())['seed'], 2000), None


def show(label, st):
    for p in st['players']:
        r = p['resources']
        print(label, p['faction'], ' '.join(f'{k[:4]}{v}' for k, v in p['research_tracks'].items()), '| sum', sum(p['research_tracks'].values()),
              f"| o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']}")


for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
    row, s = json.loads(line), json.loads(env.snapshot_json())
    if s['state']['round'] != rnd:
        rnd = s['state']['round']
        if rnd:
            show(f'R{rnd}', s['state'])
    env.step(row['decision_id'], row['index'])
last = json.loads(env.snapshot_json())['state']
show('end', last)
print('round tiles', last.get('round_tiles'), 'final', last.get('final_scoring_tiles'))
