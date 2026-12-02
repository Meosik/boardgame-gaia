"""154 BalTaks: both federations (rows 97, 168). Buildings inside, other legal federations at that moment by building mix,
and the upgrades that were legal outside federations in the same round. Also mines on the board per round. Read only.
  scratch_154_fed_options.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]


def kind(s):
    return next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']


def mix(p, hexes):
    at = {s['hex']: kind(s) for s in p['structures']}
    return tuple(sorted(Counter(at.get(h, '?') for h in hexes).items()))


def main():
    game = Path(sys.argv[1])
    from gaia_rl import Environment
    result = json.loads((game/'result.json').read_text())
    env = Environment(result['seed'], 2000)
    seat = result['factions'].index('BalTaks')
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        if row['seat'] == seat and row['round'] >= 2 and row['chosen']['action'].get('type') != 'ChargePower':
            snap = json.loads(env.snapshot_json())
            p = snap['state']['players'][seat]
            acts = [c['action'] for c in snap['candidates']]
            inside = set(p['federated_hexes'])
            mines = [s['hex'] for s in p['structures'] if kind(s) == 'Mine']
            feds = Counter((mix(p, a['hexes']), len(a['satellite_hexes'])) for a in acts if a.get('type') == 'FormFederation')
            ups = sorted({(a['coord'], kind({'kind': a['to']})) for a in acts if a.get('type') == 'Upgrade' and a['coord'] not in inside})
            print(f"row{i} R{row['round']} {acts[row['index']].get('type')} {acts[row['index']].get('coord') or ''} o{p['resources']['ore']} c{p['resources']['credits']} "
                  f"mines {len(mines)} (outside {sum(h not in inside for h in mines)}) tiles {p['tech_tiles']} upgrades outside {ups}")
            for (m, sats), n in sorted(feds.items(), key=lambda kv: (dict(kv[0][0]).get('Mine', 0), kv[0][1])):
                print('     legal federation', dict(m), 'satellites', sats, 'variants', n)
            if acts[row['index']].get('type') == 'FormFederation':
                a = acts[row['index']]
                print('     CHOSEN', dict(mix(p, a['hexes'])), 'satellites', len(a['satellite_hexes']))
        env.step(row['decision_id'], row['index'])


main()
