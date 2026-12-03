"""E530: final building power per seat against three federations (3 x the federation need, 21 for most), the buildings and federations formed.
Engine replay of recorded games, read only; a log that no longer replays is named and left out.
  scratch_power21.py <run dir> [...]
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def kind(s):
    return next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']


def main():
    import teacher_patches as tp
    from gaia_rl import Environment
    rows = defaultdict(list)
    for run in map(Path, sys.argv[1:]):
        for file in sorted(run.glob('**/result.json')):
            game, result = file.parent, json.loads(file.read_text())
            if not result.get('factions') or not (game/'decisions.jsonl.gz').exists():
                continue
            env, formed = Environment(result['seed'], 2000), Counter()
            try:
                for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
                    row, s = json.loads(line), json.loads(env.snapshot_json())
                    if s['candidates'][row['index']]['action']['type'] == 'FormFederation':
                        formed[s['player']] += 1
                    env.step(row['decision_id'], row['index'])
                assert env.is_terminal(), 'not terminal'
            except Exception as error:
                print('no replay', run.name, game.parent.name, str(error)[:80])
                continue
            state = json.loads(env.snapshot_json())['state']
            for i, p in enumerate(state['players']):
                power = sum(tp._fed_power(p, b) for b in p['structures'] if tp._structure_power(b))
                # what teacher_patches._fed_power leaves out (engine.rs bescods_home_planet_power_bonus, moweyds_power_ring_bonus; a space station is 1)
                names, extra = [kind(b) for b in p['structures']], 0
                planets = [(state['board']['hexes'].get(str(b['hex'])) or {}).get('planet') or {} for b in p['structures'] if kind(b) != 'Satellite']
                if p['faction'] == 'Bescods' and 'PlanetaryInstitute' in names:
                    extra = sum(x.get('planet_type') == 'Titanium' and not x.get('is_gaia_formed') for x in planets)
                elif p['faction'] == 'Moweyds':
                    extra = 2*len(p.get('moweyds_power_ring_hexes') or ())
                elif p['faction'] == 'Ivits':
                    extra = names.count('SpaceStation')
                power += extra
                rows[p['faction']].append((power, 3*tp._fed_threshold(p), formed[i], len(p['structures']), dict(Counter(map(kind, p['structures']))), run.name[4:7]))
    print('faction seats | mean power / max | need | seats at the need | mean federations | mean buildings')
    for faction, r in sorted(rows.items(), key=lambda x: -sum(a[0] for a in x[1])/len(x[1])):
        n = len(r)
        print(f"{faction:13} {n:2} | {sum(a[0] for a in r)/n:4.1f} / {max(a[0] for a in r)} | {sorted({a[1] for a in r})} | {sum(a[0] >= a[1] for a in r)} | "
              f"{sum(a[2] for a in r)/n:.2f} | {sum(a[3] for a in r)/n:.1f}  {[(a[5], a[0]) for a in r] if n <= 8 else ''}")


main()
