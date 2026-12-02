"""154 Firaks R3-R5 (debate E468): at each own decision the legal federations and their satellites, the tokens held, and
the fewest satellites a federation would need if tokens were no limit (same state with 30 tokens in bowl 1). Read only.
  scratch_154_firaks_fed.py <game dir> [faction]
"""
import copy
import gzip
import json
import os
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]


def feds(snap):
    return sorted((len(c['action']['satellite_hexes']), len(c['action']['hexes'])) for c in snap['candidates']
                  if c['action'].get('type') == 'FormFederation')


def main():
    game = Path(sys.argv[1])
    who = sys.argv[2] if len(sys.argv) > 2 else 'Firaks'
    from gaia_rl import Environment
    result = json.loads((game/'result.json').read_text())
    env = Environment(result['seed'], 2000)
    seat = result['factions'].index(who)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        a = row['chosen']['action']
        if row['seat'] == seat and 3 <= row['round'] <= 5 and a.get('type') != 'ChargePower':
            snap = json.loads(env.snapshot_json())
            st = snap['state']
            p = st['players'][seat]
            w = p['resources']['power']
            rich = copy.deepcopy(st)
            rich['players'][seat]['resources']['power']['bowl1'] = 30
            free = feds(json.loads(Environment.from_state_json(json.dumps(rich), 2000).snapshot_json()))
            now = feds(snap)
            print(f"row{i} R{row['round']} {a.get('type')} {a.get('coord') or ''} {a.get('to') or ''} | tokens {w['bowl1']}/{w['bowl2']}/{w['bowl3']}={w['bowl1']+w['bowl2']+w['bowl3']} "
                  f"o{p['resources']['ore']} c{p['resources']['credits']} | legal {len(now)} min (satellites, buildings) {now[:1]} | tokens unlimited {len(free)} min {free[:1]}")
        env.step(row['decision_id'], row['index'])


main()
