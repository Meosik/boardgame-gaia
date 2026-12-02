"""153 R1-R2: Eclipse research boost (3 power + 2 knowledge -> one research step): ships on the map, who entered, when the
action was legal for BalTaks and at which root rank, who used it.  Replay only, read only.
  scratch_153_eclipse_research.py <game dir> [last round]
"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]


def main():
    game = Path(sys.argv[1])
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    result = json.loads((game/'result.json').read_text())
    from gaia_rl import Environment
    env = Environment(result['seed'], 2000)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if i == 0:
            print('factions', result['factions'], 'ship keys', [k for k in st if 'ship' in k.lower()],
                  'player ship keys', [k for k in st['players'][0] if 'ship' in k.lower()] if st['players'] else None)
            print('ships on board', {h: c['spaceship'] for h, c in st['board']['hexes'].items() if c.get('spaceship')})
        if st['round'] > hi:
            break
        acts = [c['action'] for c in snap['candidates']]
        chosen = acts[row['index']]
        faction = st['players'][seat]['faction'] if seat is not None and seat < len(st['players']) else None
        boost = [a.get('track') for a in acts if a.get('type') == 'EclipseResearchBoost']
        explore = [a for a in acts if a.get('type') == 'ExploreSpaceship']
        if chosen.get('type') in ('EclipseResearchBoost', 'ExploreSpaceship'):
            print(f"row{i} R{st['round']} {faction} CHOSE {json.dumps(chosen)}")
        if faction == 'BalTaks' and 'ActionPhase' in str(st['phase']):
            p = st['players'][seat]
            r = p['resources']
            print(f"row{i} R{st['round']} BalTaks gaia {p['research_tracks']['gaia']} kn {r['knowledge']} ore {r['ore']} cr {r['credits']} "
                  f"qic {r['qic']} power {r['power']} boost {boost} explore {json.dumps(explore)[:200]} -> {chosen.get('type')} "
                  f"{chosen.get('track') or chosen.get('to') or chosen.get('id') or ''}")
        env.step(row['decision_id'], row['index'])


main()
